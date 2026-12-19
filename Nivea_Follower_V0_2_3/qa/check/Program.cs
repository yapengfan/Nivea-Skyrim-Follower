using Mutagen.Bethesda;
using Mutagen.Bethesda.Skyrim;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Plugins.Binary.Parameters;
using Mutagen.Bethesda.Strings;
using System.Text;
using System.Security.Cryptography;

static void Require(bool ok,string why){if(!ok) throw new InvalidDataException(why);}
var path=Path.GetFullPath("build/Data/NiveaFollower.esp");
var key=ModKey.FromNameAndExtension("NiveaFollower.esp");
var utf=new MutagenEncodingWrapper(new UTF8Encoding(false,true));
var options=new BinaryReadParameters{ StringsParam=new StringsReadParameters{
    NonLocalizedEncodingOverride=utf, NonTranslatedEncodingOverride=utf
}};
var mod=SkyrimMod.CreateFromBinary(new ModPath(key,path), SkyrimRelease.SkyrimSE,options);
var q=mod.Quests.Single();
var v=mod.VoiceTypes.Single();
Require(q.EditorID=="Niv02Dlg" && q.Flags.HasFlag(Quest.Flag.StartGameEnabled) && q.Stages.Count==3,"quest");
Require(v.Flags==VoiceType.Flag.Female&&mod.Npcs.Single().Voice.FormKey==v.FormKey,"VTCK or default dialogue");
var records=mod.EnumerateMajorRecords().ToDictionary(x=>x.FormKey);
var links=records.Values.SelectMany(x=>x.EnumerateFormLinks()).Where(x=>!x.FormKey.IsNull).ToArray();
foreach(var f in links.Where(x=>x.FormKey.ModKey==key))Require(records.ContainsKey(f.FormKey),"missing local link "+f.FormKey);
var master=ModKey.FromNameAndExtension("Skyrim.esm");
Require(links.All(x=>x.FormKey.ModKey==key||x.FormKey.ModKey==master),"undeclared dependency");
Console.WriteLine("Mutagen.Bethesda.Skyrim 0.49.0 / SkyrimSE / strict UTF-8");
Console.WriteLine("ESP SHA256 "+Convert.ToHexString(SHA256.HashData(File.ReadAllBytes(path))));
Console.WriteLine($"{records.Count} records, {links.Length} non-null links, {q.EditorID} stages {string.Join("/",q.Stages.Select(s=>s.Index))}, {v.EditorID} {v.Flags}");
Console.WriteLine($"NPC {mod.Npcs.Single().FormKey} race {mod.Npcs.Single().Race.FormKey} voice {mod.Npcs.Single().Voice.FormKey}");
var scripts=new HashSet<string>(); int vmads=0;
foreach(var b in mod.DialogBranches){
    Require(b.Quest.FormKey==q.FormKey&&b.Flags==DialogBranch.Flag.TopLevel,"branch");
    var top=mod.DialogTopics.Single(t=>t.FormKey==b.StartingTopic.FormKey);
    Require(top.Branch.FormKey==b.FormKey,"top mismatch");
}
foreach(var t in mod.DialogTopics){
    Require(t.Quest.FormKey==q.FormKey,"wrong quest");
    Console.WriteLine($"{t.FormKey} {t.EditorID} {t.Category}/{t.Subtype} {t.Name} ({t.Responses.Count})");
    foreach(var r in t.Responses){
        var a=r.VirtualMachineAdapter;
        var text=r.Responses.Single().Text?.String;
        var subtitle=text??"";
        Require(subtitle.Length>0 && subtitle.Any(x=>x>0x3000),"not Chinese");
        var fn=r.Conditions.Select(c=>c.Data.GetType().Name.Replace("ConditionData","")).ToArray();
        Require(fn.Take(3).SequenceEqual(new[]{"GetIsID","GetIsReference","GetIsVoiceType"}),"missing identity guard");
        Require(!fn.Contains("Unknown"),"unknown condition");
        string action="";
        if(a!=null){
            var script=a.Scripts.Single();
            var fragments=a.ScriptFragments!;
            var fragment=fragments.OnBegin??fragments.OnEnd!;
            Require(fragment.FragmentName=="Fragment_0"&&fragment.ScriptName==script.Name&&fragments.FileName==script.Name,"fragment metadata");
            Require((fragments.OnEnd!=null)==(script.Name=="Niv02_FOLLOW_004"),"trade should be on end");
            scripts.Add(script.Name); vmads++;
            action=$"{(fragments.OnBegin!=null?"Begin":"End")} {fragment.ScriptName}.{fragment.FragmentName}";
        }
        Console.WriteLine($"  {r.FormKey} {r.Flags?.Flags} {action} {subtitle} -> {string.Join(" ",r.LinkTo.Select(l=>l.FormKey))}");
        Console.WriteLine("    "+string.Join(" ",fn));
    }
}
Require(vmads==9 && scripts.Count==8,"script count");
Console.WriteLine($"PASS {mod.DialogBranches.Count} top levels, {mod.DialogTopics.Count} topics, {mod.DialogTopics.Sum(t=>t.Responses.Count)} INFO, {vmads} VMAD / {scripts.Count} scripts");

using Mutagen.Bethesda;
using Mutagen.Bethesda.Skyrim;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Plugins.Binary.Parameters;
using Mutagen.Bethesda.Strings;
using System.Text;
using System.Security.Cryptography;


static void Require(bool ok,string why){if(!ok) throw new InvalidDataException(why);}
try{
    var root=Path.GetFullPath(Path.Combine(AppContext.BaseDirectory, "../../../../.."));
    var pluginOnly=args.Contains("--plugin-only");
    var path=Path.GetFullPath(args.Where(a=>a!="--plugin-only").SingleOrDefault() ?? Path.Combine(root, "build/Data/NiveaFollower.esp"));
    var key=ModKey.FromNameAndExtension("NiveaFollower.esp");
    var master=ModKey.FromNameAndExtension("Skyrim.esm");
    var utf=new MutagenEncodingWrapper(new UTF8Encoding(false,true));
    var options=new BinaryReadParameters{ StringsParam=new StringsReadParameters{
        NonLocalizedEncodingOverride=utf, NonTranslatedEncodingOverride=utf
    }};
    var mod=SkyrimMod.CreateFromBinary(new ModPath(key,path), SkyrimRelease.SkyrimSE,options);
    var records=mod.EnumerateMajorRecords().ToDictionary(x=>x.FormKey);
    var links=records.Values.SelectMany(x=>x.EnumerateFormLinks()).Where(x=>!x.FormKey.IsNull).ToArray();
    foreach(var f in links.Where(x=>x.FormKey.ModKey==key))Require(records.ContainsKey(f.FormKey),"missing local link "+f.FormKey);
    Require(links.All(x=>x.FormKey.ModKey==key||x.FormKey.ModKey==master),"undeclared dependency");
    Console.WriteLine("Mutagen.Bethesda.Skyrim 0.49.0 / SkyrimSE / strict UTF-8");
    Console.WriteLine("ESP SHA256 "+Convert.ToHexString(SHA256.HashData(File.ReadAllBytes(path))));
    Console.WriteLine($"{records.Count} records, {links.Length} non-null links");
    var q=mod.Quests.Single(q=>q.FormKey.ID==0xC00);
    var a=q.Aliases.Single();
    var qa=q.VirtualMachineAdapter!;
    var va=qa.Aliases.Single();
    Console.WriteLine($"{q.EditorID} {q.Flags} {qa.Scripts.Single().Name} alias={a.ID}/{a.Type}/{a.ForcedReference.FormKey} VMAD={va.Property.Object.FormKey}/{va.Property.Alias}/{va.Scripts.Single().Name}");
    Require(q.EditorID=="NivD1" && q.Flags.HasFlag(Quest.Flag.StartGameEnabled), "D1 not enabled");
    Require(qa.Version==5 && qa.ObjectFormat==2 && qa.Scripts.Single().Name=="NivD1Controller", "controller");
    var player = new FormKey(master, 0x14);
    Require(a.ID==0 && a.Type==QuestAlias.TypeEnum.Reference && a.ForcedReference.FormKey==player && q.NextAliasID==1, "Player binding");
    Require(va.Version==5 && va.ObjectFormat==2 && va.Property.Object.FormKey==q.FormKey && va.Property.Alias==0 && va.Scripts.Single().Name=="NivD1Player", "alias VMAD");
    Require(q.DialogConditions.Count==1 && q.DialogConditions[0].Data is GetIsIDConditionData
            && SingleTarget(q.DialogConditions[0])==new FormKey(key,0x803),"quest NPC condition");
    var legacy=mod.Quests.Single(t=>t.EditorID=="Niv02Dlg");
    Require(legacy.FormKey.ID==0x807 && legacy.Stages.Select(t=>(int)t.Index).SequenceEqual(new[]{0,10,20}),"legacy stages");
    var voice=mod.VoiceTypes.Single();
    Require(voice.FormKey.ID==0x806 && voice.Flags==VoiceType.Flag.Female && mod.Npcs.Single().Voice.FormKey==voice.FormKey,"voice");
    Require(mod.Globals.Count>=116,"global count");
    var globals = new[]{"Greeting","Chat","Bark","Reply","Quiet","Bond","Points"};
    for(int j=0;j<globals.Length;j++){
        var glob=mod.Globals.Single(x=>x.FormKey.ID==0xC01+j);
        Require(glob.EditorID=="NivD1"+globals[j] && glob.RawFloat==0,"D1 global "+j);
    }
    Legacy.Validate(File.ReadAllBytes(path));
    Console.WriteLine("PASS 87 legacy records against normalized 0.2.4 digest, 7 globals, SGE quest and Player alias");
    var allTopics=mod.DialogTopics.ToDictionary(t=>t.FormKey);
    var branchSet=mod.DialogBranches.ToDictionary(t=>t.FormKey);
    foreach(var b in mod.DialogBranches){
        if(b.FormKey.ID is >=0x3800 and <0x4100 or >=0x6000)continue;
        var topic=allTopics[b.StartingTopic.FormKey];
        Require(b.Quest.FormKey==topic.Quest.FormKey && b.Flags==DialogBranch.Flag.TopLevel && topic.Branch.FormKey==b.FormKey,"branch "+b.FormKey);
    }
    var reply=new Dictionary<int,int>();
    for(int i=13;i<=38;i+=5){reply[i+1]=i;reply[i+3]=i;}
    for(int i=43;i<=100;i+=3){reply[i+1]=i;reply[i+2]=i;}
    int[] hello={1,3,4,11}, chat={2,8,10};
    var active=Enumerable.Range(1,174).ToHashSet();
    var idle=active.Except(hello).Except(chat).Except(reply.Keys).ToArray();
    var slots=Table(Path.Combine(root,"r1/data/slots.tsv")).ToDictionary(r=>int.Parse(r["Slot"]),r=>r["LineID"]);
    var lines=Table(Path.Combine(root,"r1/data/Nivea_Daily_01.tsv")).ToDictionary(r=>r["LineID"]);
    Require(slots.Count==174 && lines.Count==174 && lines.Keys.ToHashSet().SetEquals(slots.Values),"catalogue");
    var seen=new HashSet<int>();
    var d2=Table(Path.Combine(root,"d2/integration.tsv")).ToArray();
    var secondSeen=new HashSet<int>();
    int r8=0, vanilla=0, r8ct=0, n8ct=0;
    int d2Choices=0, auto=0, playerTalk=0, d2Ctda=0, observers=0;
    int oldInfo=0, wild=0, recruitment=0, vmads=0, newCtda=0, begin=0, end=0;
    var counts=new Dictionary<string,int>();
    foreach(var t in mod.DialogTopics){
        if(t.FormKey.ModKey==key && t.FormKey.ID>=0x4100)continue;
        if(t.FormKey.ID>=0x3000 || t.FormKey.ModKey!=key){
            if(t.FormKey.ID<0x3800 && t.FormKey.ModKey==key){
                Require(t.Quest.FormKey==q.FormKey,"R8 quest");
                foreach(var info in t.Responses){
                    r8++;
                    r8ct+=info.Conditions.Count;
                    var n=info.FormKey.ID-0x3000;
                    var names=info.Conditions.Select(c=>c.Data.GetType().Name.Replace("ConditionData","")).ToArray();
                    Require(n>=1 && n<=113 && names.Contains("GetGlobalValue") && names.Contains("GetIsReference") && !names.Any(v=>v.Contains("Unknown")),"R8 identity/gate");
                    Require(info.Responses.Single().Text?.String?.Length>0,"R8 text");
                    Require(info.VirtualMachineAdapter?.ScriptFragments?.OnEnd!=null && info.VirtualMachineAdapter.ScriptFragments.OnBegin!=null, "R8 timing");
                    Require(SingleTarget(info.Conditions[3])==new FormKey(key,0x3300+n),"R8 private gate");
                }
            }else{
                Require(t.Quest.FormKey.ModKey==master,"marriage owner");
                foreach(var info in t.Responses){
                    vanilla++;
                    n8ct+=info.Conditions.Count;
                    var id8=info.FormKey.ID;
                    Require(id8>=0x3840 && id8<=0x3848 && info.FormKey.ModKey==key,"native INFO");
                    var nn=info.Conditions.Select(c=>c.Data.GetType().Name.Replace("ConditionData","")).ToArray();
                    Require(nn.Take(3).SequenceEqual(new[]{"GetIsID","GetIsReference","GetIsVoiceType"}) && !nn.Any(n=>n.Contains("Unknown")),"native identity");
                    Require(info.Responses.Single().Text?.String?.Length>0,"spouse subtitle");
                    Console.WriteLine($"R01 native {id8:X6} {t.FormKey} [{string.Join(",",nn)}] {info.VirtualMachineAdapter?.ScriptFragments?.FileName}");
                }
            }
            continue;
        }
        string ed=t.EditorID??throw new InvalidDataException("DIAL with no EDID");
        Require(t.Quest.FormKey==(t.FormKey.ID>=0x1200?q.FormKey:legacy.FormKey),ed+" quest");
        if(!t.Branch.FormKey.IsNull)Require(branchSet[t.Branch.FormKey].Quest.FormKey==t.Quest.FormKey,ed+" branch");
        var previous=FormKey.Null;
        foreach(var info in t.Responses){
            var id=info.FormKey.ID;
            bool d1=id is >=0x1000 and <=0x10ff;
            string where=ed+" #"+id.ToString("X6");
            Require(info.PreviousDialog.FormKey==previous,where+" previous dialog");
            previous=info.FormKey;
            foreach(var link in info.LinkTo)Require(allTopics[link.FormKey].Branch.FormKey==t.Branch.FormKey,where+" invalid topic link");
            var line=info.Responses.Single();
            var text=line.Text?.String??"";
            Require(line.ResponseNumber==1 && text.Any(c=>c>='\u3400'&&c<='\u9fff') && !text.Contains('\uFFFD'),where+" Chinese subtitle");
            var ct=info.Conditions;
            var names=ct.Select(c=>c.Data.GetType().Name.Replace("ConditionData","")).ToArray();
            Require(names.Take(3).SequenceEqual(new[]{"GetIsID","GetIsReference","GetIsVoiceType"}),where+" identity");
            uint[] expected={0x803,0x805,0x806};
            for(int j=0;j<3;j++){
                var c=ct[j];
                Require(c is ConditionFloat f && f.ComparisonValue==1 && c.CompareOperator==CompareOperator.EqualTo
                    && c.Data.RunOnType.ToString()=="Subject" && SingleTarget(c)==new FormKey(key,expected[j]),where+" identity parameter");
            }
            Require(!names.Any(s=>s.Contains("Unknown")),where+" unknown CTDA");
            var adapter=info.VirtualMachineAdapter;
            var fragments=adapter?.ScriptFragments;
            string? script=adapter?.Scripts.Single().Name;
            if(adapter!=null){
                Require(adapter.Version==5 && adapter.ObjectFormat==2 && script==fragments?.FileName,where+" VMAD metadata");
                Require(fragments?.OnBegin!=null || fragments?.OnEnd!=null,where+" empty VMAD");
                foreach(var f in new[]{fragments?.OnBegin,fragments?.OnEnd}.OfType<ScriptFragment>())
                    Require(f.ScriptName==script && !string.IsNullOrEmpty(f.FragmentName),where+" bad fragment");
                vmads++;
            }
            int n=d1 ? (int)id-0x1000 : 0;
            if(d1 || ed=="Niv02Wild"){
                Require(script==$"NivD1I{n:000}" && fragments?.OnBegin?.FragmentName=="Fragment_0" && fragments?.OnEnd?.FragmentName=="Fragment_1",where+" D1 fragments");
            }
            var gate=new Dictionary<uint,float>();
            for(int j=0;j<ct.Count;j++){
                var c=ct[j];
                if(id<0x2001 && !d1 && ed!="Niv02Wild")continue;
                Require(c is ConditionFloat fc && float.IsFinite(fc.ComparisonValue) && (int)c.Flags==0 && !c.Data.UseAliases && !c.Data.UsePackageData,where+" CTDA flags");
                if(names[j]=="GetGlobalValue"){
                    var g=SingleTarget(c);
                    Require(g.ModKey==key && g.ID>=0xc01 && g.ID<=0xc06 && c.Data.RunOnType.ToString()=="Subject"
                        && c.CompareOperator==(g.ID==0xc06?CompareOperator.GreaterThanOrEqualTo:CompareOperator.EqualTo),where+" GetGlobalValue");
                    gate.Add(g.ID,((ConditionFloat)c).ComparisonValue);
                }
                if(d1)counts[names[j]]=counts.GetValueOrDefault(names[j])+1;
            }
            if(id>=0x2001){
                int slot=(int)id-0x2000;
                Require(slot<=220 && secondSeen.Add(slot),where+" D2 slot");
                var v=d2[slot-1];
                Require(text==v["ResponseZH"] && script==$"NivD2I{slot:000}",where+" caption/fragment");
                Require(fragments?.OnBegin?.FragmentName=="Fragment_0" && fragments?.OnEnd?.FragmentName=="Fragment_1",where+" begin/end");
                int bond=v["MinBond"]=="旅伴"?1:v["MinBond"]=="挚友"?2:3;
                Require(gate[0xc06u]==bond,where+" stage");
                if(v["Mode"]=="玩家接话"){
                    int start=Array.FindIndex(d2,x=>x["LineID"]==v["RequiresHeard"])+1;
                    Require(start>0 && gate[0xc04]==1000+start && gate.Count==2 && ed==$"ND2R{slot:000}" && t.Name?.String==v["PlayerZH"],where+" branch");
                    d2Choices++;
                }else if(v["Mode"]=="主动闲聊"){
                    Require(ed=="ND2Talk" && !t.Branch.FormKey.IsNull && gate[0xc02]==1000+slot && gate[0xc04]==0,where+" talk");
                    playerTalk++;
                }else{
                    Require(ed=="ND2Idle" && t.Branch.FormKey.IsNull && gate[0xc03]==1000+slot && gate[0xc04]==0,where+" idle");
                    auto++;
                }
                foreach(var fn in new[]{"GetDead","IsInCombat","GetCombatState","IsInScene","GetIsAlerted","IsSneaking"})
                    Require(names.Count(s=>s==fn)==2,where+" unsafe "+fn);
                Require(names.Contains("GetPlayerTeammate") && names.Contains("GetStage") && names.Contains("GetDistance"),where+" recruitment");
                d2Ctda+=ct.Count;
                continue;
            }
            if(id is 0xa33 or 0xa37){
                Require(script==(id==0xa33?"NivD2I221":"NivD2I222") && fragments?.OnBegin!=null && fragments?.OnEnd!=null,where+" combat hooks");
                observers++;
            }
            if(!d1){
                oldInfo++;
                if(ed=="Niv02Wild"){
                    wild++;
                    Require(gate.Count==3 && gate[0xc03]==0 && gate[0xc04]==0 && gate[0xc05]==0,where+" cooldown");
                }
                if(ed is "Niv02JoinCmd" or "Niv02InviteCmd"){
                    recruitment++;
                    Require(script=="Niv02_RECRUIT_001" && fragments?.OnBegin?.FragmentName=="Fragment_0" && !names.Contains("GetGlobalValue"), where+" recruitment");
                }
                continue;
            }
            Require(active.Contains(n) && seen.Add(n),where+" unexpected or repeated D1 ID");
            begin+=fragments?.OnBegin==null?0:1;
            end+=fragments?.OnEnd==null?0:1;
            var row=lines[slots[n]];
            Require(row["ResponseZH"]==text && (row["MinBond"]=="挚友" ? gate.GetValueOrDefault(0xc06u)==2 : !gate.ContainsKey(0xc06)),where+" source or bond");
            string expectedTopic=hello.Contains(n)?"Niv02Hello":chat.Contains(n)?"Niv02Chat":reply.ContainsKey(n)?$"ND1R{n:000}":"ND1Idle";
            Require(expectedTopic==ed,where+" wrong topic");
            if(reply.ContainsKey(n))Require(t.Name?.String==row["PlayerZH"] && row["PlayerZH"].Length>0,where+" player option");
            uint group=hello.Contains(n)?0xc01u:chat.Contains(n)?0xc02u:idle.Contains(n)?0xc03u:0xc04u;
            Require(gate.Count==(group==0xc03?2:1)+(row["MinBond"]=="挚友"?1:0) && gate[group]==reply.GetValueOrDefault(n,n),where+" global slot");
            if(group==0xc03)Require(gate[0xc04]==0,where+" pending reply");
            foreach(var fn in new[]{"GetDead","IsInCombat","GetCombatState","IsInScene","GetIsAlerted","IsSneaking"}){
                var pair=ct.Where((c,j)=>names[j]==fn).ToArray();
                Require(pair.Length==2 && pair.All(c=>c.CompareOperator==CompareOperator.EqualTo && ((ConditionFloat)c).ComparisonValue==0)
                    && pair.Count(c=>c.Data.RunOnType.ToString()=="Subject" && c.Data.Reference.FormKey.IsNull)==1
                    && pair.Count(c=>c.Data.RunOnType.ToString()=="Reference" && c.Data.Reference.FormKey==player)==1,where+" invalid pair "+fn);
            }
            var teammate=ct.Where((c,j)=>names[j]=="GetPlayerTeammate").Single();
            Require(((ConditionFloat)teammate).ComparisonValue==1 && teammate.CompareOperator==CompareOperator.EqualTo, where+" teammate");
            var rank=ct.Where((c,j)=>names[j]=="GetFactionRank").Single();
            var faction=ct.Where((c,j)=>names[j]=="GetInFaction").Single();
            var current=new FormKey(master,0x5C84E);
            Require(SingleTarget(rank)==current && SingleTarget(faction)==current
                    && rank.CompareOperator==CompareOperator.GreaterThanOrEqualTo && ((ConditionFloat)rank).ComparisonValue==0
                    && faction.CompareOperator==CompareOperator.EqualTo && ((ConditionFloat)faction).ComparisonValue==1,where+" current faction");
            var waiting=ct.Where(c=>c.Data is GetActorValueConditionData).ToArray();
            if(chat.Contains(n))Require(waiting.Length==0,where+" both follower states");
            else Require(waiting.Length==1 && ((GetActorValueConditionData)waiting[0].Data).ActorValue==ActorValue.WaitingForPlayer
                         && waiting[0].CompareOperator==CompareOperator.EqualTo && ((ConditionFloat)waiting[0]).ComparisonValue==(n==4?1:0),where+" wait state");
            var stage=ct.Where((c,j)=>names[j]=="GetStage").Single();
            Require(SingleTarget(stage)==legacy.FormKey && stage.CompareOperator==CompareOperator.GreaterThanOrEqualTo && ((ConditionFloat)stage).ComparisonValue==20,where+" stage gate");
            var distance=ct.Where((c,j)=>names[j]=="GetDistance").Single();
            Require(SingleTarget(distance)==player && distance.CompareOperator==CompareOperator.LessThan && ((ConditionFloat)distance).ComparisonValue==650,where+" distance gate");
            newCtda+=ct.Count;
            Console.WriteLine($"{id:X6} {row["LineID"]} {ed} {script} CTDA={ct.Count} GLOB={group:X3}:{gate[group]} {text}");
        }
    }
    Require(seen.SetEquals(active)&&oldInfo==39&&wild==2&&recruitment==2,"old or new response count");
    Require(secondSeen.Count==220 && d2Choices==88 && auto==124 && playerTalk==8 && observers==2, "D2 counts");
    Console.WriteLine($"D2 {secondSeen.Count} INFO / {d2Ctda} CTDA / {d2Choices} options / {auto} idle / {playerTalk} talk / {observers} combat observers");
    Console.WriteLine($"R01 custom {r8}, CTDA {r8ct}, native {vanilla}, CTDA {n8ct}");
    var old=records.Where(p=>p.Key.ModKey!=key || p.Key.ID<0x4100).ToArray();
    Require(r8==109 && vanilla==9 && old.Length==1204 && old.Count(p=>p.Value is DialogTopic)==275
        && old.Count(p=>p.Value is DialogBranch)==249,"0.2.8 major record totals");
    var inheritedRecords=records.Values.Where(x=>x.FormKey.ModKey!=key || x.FormKey.ID<0x6000).ToArray();
    Require(inheritedRecords.Length==1406 && inheritedRecords.OfType<DialogTopic>().Count()==333 && inheritedRecords.OfType<DialogBranch>().Count()==261,"0.2.9 major record totals");
    Talks.Validate(root,path,mod,Table,pluginOnly);
    Native30.Validate(root,path,mod,Table,pluginOnly);
    Story30.Validate(root,path,mod,Table,pluginOnly);
    Console.WriteLine("D1 CTDA: "+string.Join(", ",counts.OrderBy(kv=>kv.Key).Select(kv=>$"{kv.Key}={kv.Value}")));
    Console.WriteLine($"PASS {mod.DialogBranches.Count} branches, {mod.DialogTopics.Count} topics, {oldInfo} old + {seen.Count} D1 INFO, {newCtda} D1 CTDA, {vmads} pre-R01 INFO VMAD; D1 begin/end={begin}/{end}; both recruitment routes and {wild} cooldowns.");
    Console.WriteLine("Static plugin readback only. No game, scripts or audio were run.");

}catch(Exception failure){ Console.Error.WriteLine("FAIL "+failure.Message); Environment.ExitCode=1; }
static FormKey SingleTarget(Condition c)=>c.EnumerateFormLinks().Select(f=>f.FormKey).Single(k=>!k.IsNull);
static IEnumerable<Dictionary<string,string>> Table(string path){
    using var reader=new StreamReader(path,new UTF8Encoding(false,true),true);
    var header=reader.ReadLine()!.Split('\t');
    while(reader.ReadLine() is string line){
        var fields=line.Split('\t');
        Require(fields.Length==header.Length,"TSV width: "+Path.GetFileName(path));
        yield return header.Select((name,j)=>(name,j)).ToDictionary(p=>p.name,p=>fields[p.j]);
    }
}

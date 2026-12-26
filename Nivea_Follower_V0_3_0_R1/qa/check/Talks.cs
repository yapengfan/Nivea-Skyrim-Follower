using System.IO.Compression;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;
using Row = System.Collections.Generic.Dictionary<string,string>;

// Independent readback of the private talks. No generated graph or builder module is used.
static class Talks
{
    const string BaseDigest = "6AFDF435D7FFB0737C240D63449E392D56E99A85D3FC903B5358BFB67BCFF3F4";
    static void Check(bool ok, string reason)
    {
        if (!ok) throw new InvalidDataException("T9 " + reason);
    }

    // Retain record headers, flags, bytes and parent group identity. A group grows
    // as new records are added, so group sizes cannot participate in the comparison.
    static Dictionary<uint,(string Parent,ReadOnlyMemory<byte> Raw)> Index(byte[] buf)
    {
        var rows = new Dictionary<uint,(string,ReadOnlyMemory<byte>)>();
        void Parse(int p, int end, string parent)
        {
            while (p < end)
            {
                Check(end - p >= 24, "truncated record header");
                var type = Encoding.ASCII.GetString(buf,p,4);
                var size = BitConverter.ToInt32(buf,p+4);
                var group = type == "GRUP";
                int next = checked(p + size + (group ? 0 : 24));
                Check(next >= p+24 && next <= end, "unbounded " + type);
                if (group)
                    Parse(p+24,next,parent+"/"+Convert.ToHexString(buf,p+8,8));
                else if (type != "TES4")
                    rows.Add(BitConverter.ToUInt32(buf,p+12),(parent,buf.AsMemory(p,next-p)));
                p = next;
            }
        }
        Parse(0,buf.Length,"");
        return rows;
    }

    static void CompareBase(string root, string esp)
    {
        var file = Path.Combine(root,"inputs/NiveaFollower_SE_0.2.9_Talks_NFF_EN_ZH_TEST_Full.zip");
        using var archive = ZipFile.OpenRead(file);
        using var stream = archive.GetEntry("NiveaFollower.esp")!.Open();
        using var buffer = new MemoryStream();
        stream.CopyTo(buffer);
        var bytes = buffer.ToArray();
        Check(Convert.ToHexString(SHA256.HashData(bytes))==BaseDigest,"0.2.9 ESP baseline digest");
        var old = Index(bytes);
        var current = Index(File.ReadAllBytes(esp));
        Check(old.Count==1406 && current.Count>=1461,"baseline or candidate count");
        foreach (var (id,row) in old)
            Check(current.TryGetValue(id,out var now) && row.Parent==now.Parent &&
                row.Raw.Span.SequenceEqual(now.Raw.Span),$"0.2.9 record or parent changed {id:X8}");
        Console.WriteLine("PASS 1406/1406 full 0.2.9 records byte-identical in original groups, including NFF recruitment and native overrides");
    }

    public static void CheckConditions(DialogResponses info, FormKey gate, int? code)
    {
        var ct = info.Conditions;
        var key = info.FormKey.ModKey;
        var player = new FormKey(ModKey.FromNameAndExtension("Skyrim.esm"),0x14);
        Check(ct.Count==(code==null ? 17 : 18),info.FormKey+" CTDA count");
        void ConditionAt(int i, string name, int value, FormKey parameter=default,
                         CompareOperator op=CompareOperator.EqualTo, bool onPlayer=false)
        {
            var c = ct[i];
            var target = c.EnumerateFormLinks().Select(x=>x.FormKey).Where(k=>!k.IsNull).ToArray();
            var expected = onPlayer ? player : parameter;
            Check(c.Data.GetType().Name==name+"ConditionData" && c is ConditionFloat f &&
                  f.ComparisonValue==value && c.CompareOperator==op && (int)c.Flags==0 &&
                  !c.Data.UseAliases && !c.Data.UsePackageData &&
                  c.Data.RunOnType.ToString()==(onPlayer ? "Reference" : "Subject") &&
                  (onPlayer ? c.Data.Reference.FormKey==player : c.Data.Reference.FormKey.IsNull) &&
                  (expected.IsNull ? target.Length==0 : target.Length==1 && target[0]==expected),
                  $"{info.FormKey} CTDA[{i}] {name}");
        }
        ConditionAt(0,"GetIsID",1,new FormKey(key,0x803));
        ConditionAt(1,"GetIsReference",1,new FormKey(key,0x805));
        ConditionAt(2,"GetIsVoiceType",1,new FormKey(key,0x806));
        ConditionAt(3,"GetDistance",620,player,CompareOperator.LessThan);
        ConditionAt(4,"GetGlobalValue",0,new FormKey(key,0xC04));
        string[] unsafeStates = {"GetDead","IsInCombat","GetCombatState","GetIsAlerted","IsSneaking","IsInScene"};
        for (int j=0;j<unsafeStates.Length;j++)
        {
            ConditionAt(5+j,unsafeStates[j],0);
            ConditionAt(11+j,unsafeStates[j],0,onPlayer:true);
        }
        if (code.HasValue) ConditionAt(17,"GetGlobalValue",code.Value,gate);
    }

    static void CheckVM(DialogResponses info, int slot, string? data)
    {
        var vm = info.VirtualMachineAdapter;
        var fragments = vm?.ScriptFragments;
        var script = $"NivT9I{slot:000}";
        Check(vm is { Version:5, ObjectFormat:2 } && vm.Scripts.Single().Name==script &&
              fragments?.FileName==script && fragments.OnBegin?.ScriptName==script &&
              fragments.OnBegin.FragmentName=="Fragment_0" &&
              (slot<=55 ? fragments.OnEnd?.ScriptName==script && fragments.OnEnd.FragmentName=="Fragment_1"
                        : fragments.OnEnd==null),info.FormKey+" VMAD "+script);
        if (data!=null)
        {
            var file = Path.Combine(data,"Scripts",script+".pex");
            using var input = File.OpenRead(file);
            Span<byte> header = stackalloc byte[4];
            input.ReadExactly(header);
            Check(header.SequenceEqual(new byte[]{0xFA,0x57,0xC0,0xDE}),script+" PEX header");
        }
    }

    static string Hash(ReadOnlySpan<byte> bytes) => Convert.ToHexString(SHA256.HashData(bytes)).ToLowerInvariant();
    public static void CheckFuz(string path, Row? row, string root)
    {
        var bytes = File.ReadAllBytes(path);
        var lipSize = BitConverter.ToInt32(bytes,8);
        Check(bytes.AsSpan(0,4).SequenceEqual("FUZE"u8) && BitConverter.ToInt32(bytes,4)==1 &&
              lipSize>=0 && lipSize<=bytes.Length-24 &&
              bytes.AsSpan(lipSize+12,4).SequenceEqual("RIFF"u8) &&
              bytes.AsSpan(lipSize+20,4).SequenceEqual("XWMA"u8),path+" FUZ container");
        if (row==null)
        {
            var report = File.ReadAllText(Path.Combine(root,"voice/bridge/check.json"));
            using var proof = JsonDocument.Parse(report);
            var audio = proof.RootElement;
            Check(lipSize==0 && audio.GetProperty("decoded_nonzero").GetInt32()==0 &&
                  audio.GetProperty("seconds").GetDouble() is >=0.25 and <=0.4 &&
                  audio.GetProperty("native").GetProperty("StreamEnd").GetString()=="1" &&
                  Hash(bytes)==audio.GetProperty("sha256").GetString(),path+" silent IDAT carrier");
        }
        else
            Check(lipSize>0 && Hash(bytes)==row["FuzSHA256"] && Hash(bytes.AsSpan(12,lipSize))==row["LipSHA256"],
                  path+" FUZ or LIP hash");
    }

    public static void Validate(string root, string path, SkyrimMod mod,
                                Func<string,IEnumerable<Row>> table, bool pluginOnly)
    {
        CompareBase(root,path);
        root=Path.Combine(root,"baseline");
        var data = pluginOnly ? null : Path.GetDirectoryName(path);
        var key = mod.ModKey;
        FormKey Local(int id) => new(key,checked((uint)id));
        var topics = mod.DialogTopics.ToDictionary(t=>t.FormKey);
        var branches = mod.DialogBranches.ToDictionary(b=>b.FormKey);
        var globals = mod.Globals.ToDictionary(g=>g.FormKey);
        var additions = mod.EnumerateMajorRecords().Where(x=>x.FormKey.ModKey==key && x.FormKey.ID>=0x4100 && x.FormKey.ID<0x6000).ToArray();
        Check(additions.Length==202 && additions.All(r=>!r.IsDeleted && r.FormVersion==44) &&
              additions.OfType<GlobalFloat>().Count()==12 && additions.OfType<DialogBranch>().Count()==12 &&
              additions.OfType<DialogTopic>().Count()==58 && additions.OfType<DialogResponses>().Count()==120,
              "major record types or form version");
        Check(mod.ModHeader.MasterReferences.Single().Master.FileName.String=="Skyrim.esm","master list");

        Row[] Read(string name) => table(Path.Combine(root,"data/handoff",name+".tsv")).ToArray();
        var talks = Read("talks");
        var routes = Read("routes");
        var lines = Read("voices");
        var parts = Read("parts");
        var fuz = table(Path.Combine(root,"voice/fuz-check.tsv")).ToDictionary(r=>r["LineID"]);
        Check(lines.Length==55 && parts.Length==55 && talks.Length==12 && fuz.Count==55 &&
              routes.Length==65 && routes.Count(r=>r["kind"]=="P")==30 &&
              routes.Count(r=>r["kind"]=="I")==2 && routes.Count(r=>r["kind"]=="F")==33,
              "handoff totals");
        var byId = lines.Select((v,i)=>(v,i)).ToDictionary(p=>p.v["LineID"],p=>p.i+1);
        var bySlot = parts.ToDictionary(r=>byId[r["ref"]]);
        var byNode = parts.ToLookup(r=>r["key"]);
        var actions = routes.Where(r=>r["kind"]=="I").Select((r,i)=>(r,i)).ToDictionary(p=>p.r["route"],p=>p.i+56);
        var next = Enumerable.Range(1,57).ToDictionary(n=>n,_=>new List<int>());
        var prompt = new Dictionary<int,string>();
        var roots = new Dictionary<int,int>();
        var automatic = new HashSet<int>();
        var terminal = new HashSet<int>();
        int Entry(string node, string write) =>
            byId[byNode[node].Where(x=>x["guard"]=="" || x["guard"]==write).MinBy(x=>int.Parse(x["seq"]))!["ref"]];
        for (int t=1;t<=12;t++)
        {
            int start = Entry(talks[t-1]["root"],"");
            roots.Add(t,start);
            prompt.Add(start,talks[t-1]["openZH"]);
        }
        for (int n=1;n<=55;n++)
        {
            var current = bySlot[n];
            var node = current["key"];
            var line = lines[n-1];
            Check(current["guard"]==line["Guard"] && node==line["Node"] &&
                  line["Speaker"]=="妮薇娅" && line["VoiceEN"]==fuz[line["LineID"]]["VoiceEN"],
                  line["LineID"]+" guard, speaker or English text");
            var tail = byNode[node].Where(r=>r["guard"]=="" && int.Parse(r["seq"])>int.Parse(current["seq"]));
            if (tail.Any())
            {
                automatic.Add(n);
                next[n].Add(byId[tail.MinBy(r=>int.Parse(r["seq"]))!["ref"]]);
                continue;
            }
            foreach (var r in routes.Where(r=>r["src"]==node))
            {
                if (r["kind"]=="F" && r["dst"]=="SIDE_END")
                {
                    terminal.Add(n);
                    continue;
                }
                int target = r["kind"]=="I" ? actions[r["route"]] : Entry(r["dst"],r["write"]);
                next[n].Add(target);
                if (r["kind"]=="F") automatic.Add(n);
                else
                {
                    string label = r["kind"]=="I" ? "〔"+r["zh"]+"〕" : r["zh"];
                    Check(prompt.TryAdd(target,label) || prompt[target]==label,"ambiguous player label");
                }
            }
        }
        int[] Choices(int n) => automatic.Contains(n) ? [] : next[n].ToArray();
        var owner = new Dictionary<int,int>();
        void Traverse(int t, int n, HashSet<int> path)
        {
            Check(path.Add(n),"cyclic route at "+n);
            Check(owner.TryAdd(n,t) || owner[n]==t,"cross-topic route at "+n);
            foreach (int child in next[n]) Traverse(t,child,path);
            path.Remove(n);
        }
        foreach (var (t,n) in roots) Traverse(t,n,new());
        Check(owner.Count==57 && automatic.Count==25 && terminal.Count==11 && prompt.Count==44 &&
              owner.Keys.Count(n=>Choices(n).Length>0)==19,"graph reachability or visibility");

        var shared = Local(0x443A);
        int ctda=0, links=0, vm=0, silent=0, resume=0;
        void Wiring(DialogResponses info, int[] targets, bool auto)
        {
            var flags = info.Flags ?? throw new InvalidDataException("missing ENAM "+info.FormKey);
            Check((auto ? flags.Flags==DialogResponses.Flag.InvisibleContinue : (int)flags.Flags==0)
                  && flags.ResetHours==0 && (!auto || targets.Length==1) &&
                  info.LinkTo.Select(x=>x.FormKey).SequenceEqual(targets.Select(slot=>Local(0x4300+slot))),
                  info.FormKey+" ENAM or TCLT");
            links+=targets.Length;
            ctda+=info.Conditions.Count;
        }
        void Pause(DialogResponses info)
        {
            Check(info.ResponseData.FormKey==shared && info.Responses.Count==0,info.FormKey+" DNAM");
            silent++;
        }
        for (int t=1;t<=12;t++)
        {
            var gate = globals[Local(0x4100+t)];
            var branch = branches[Local(0x4200+t)];
            var entry = Local(0x4300+roots[t]);
            Check(gate.EditorID==$"NivT9Gate{t:00}" && gate is GlobalFloat && gate.RawFloat==0,"gate "+t);
            Check(branch.Quest.FormKey==Local(0xC00) && branch.Flags==DialogBranch.Flag.TopLevel &&
                  branch.StartingTopic.FormKey==entry && branch.EditorID==topics[entry].EditorID+"Branch","DLBR "+t);
        }
        for (int n=1;n<=58;n++)
        {
            var topic = topics[Local(0x4300+n)];
            var info = topic.Responses.First();
            Check(topic.EditorID==$"NT9T{n:000}" && topic.Quest.FormKey==Local(0xC00) &&
                  (int)topic.TopicFlags==0 && info.FormKey==Local(0x4400+n) &&
                  info.PreviousDialog.FormKey.IsNull && info.Prompt==null,"DIAL/INFO "+n);
            if (n<=55 || n==58)
            {
                var response = info.Responses.Single();
                string text = n==58 ? " " : lines[n-1]["ResponseZH"];
                Check(response.Text?.String==text && response.ResponseNumber==1 && response.Sound.FormKey.IsNull &&
                      info.ResponseData.FormKey.IsNull,"response "+n);
                if (data!=null)
                {
                    var filename = $"NivD1_{topic.EditorID}_{info.FormKey.ID:X8}_{response.ResponseNumber}.fuz";
                    CheckFuz(Path.Combine(data,"Sound/Voice/NiveaFollower.esp/Niv02Voice",filename),
                             n==58 ? null : fuz[lines[n-1]["LineID"]],root);
                }
            }
            if (n==58)
            {
                Check(topic.Subtype==DialogTopic.SubtypeEnum.SharedInfo && topic.SubtypeName.ToString()=="IDAT" &&
                      topic.Category==DialogTopic.CategoryEnum.Misc && topic.Branch.FormKey.IsNull &&
                      topic.Name==null && topic.Responses.Count==1 && info.EditorID=="NivT9Pause" &&
                      info.VirtualMachineAdapter==null && info.Conditions.Count==0,"shared IDAT type or data");
                Wiring(info,[],false);
                continue;
            }
            int t = owner[n];
            bool start = roots[t]==n;
            Check(topic.Subtype==DialogTopic.SubtypeEnum.Custom && topic.SubtypeName.ToString()=="CUST" &&
                  topic.Category==DialogTopic.CategoryEnum.Topic && topic.Branch.FormKey==Local(0x4200+t) &&
                  topic.Name?.String==prompt.GetValueOrDefault(n),"CUST branch or player option "+n);
            if (n>55) Pause(info);
            CheckVM(info,n,data);
            vm++;
            CheckConditions(info,Local(0x4100+t),start ? 1 : null);
            Wiring(info,next[n].ToArray(),automatic.Contains(n));
            if (!start)
            {
                Check(topic.Responses.Count==1,"non-root response count "+n);
                continue;
            }
            // Derive each allowable resume from the source, including single-action choice menus.
            var expected = new Dictionary<FormKey,(int Code, int[] Targets, bool Auto)>();
            foreach (int s in owner.Keys.Where(s=>owner[s]==t && s<=55))
            {
                if (s!=n) expected.Add(Local(0x4600+100+s),(100+s,[s],true));
                if (Choices(s).Length>0) expected.Add(Local(0x4600+200+s),(200+s,Choices(s),false));
            }
            var previous = info.FormKey;
            foreach (var r in topic.Responses.Skip(1))
            {
                Check(expected.Remove(r.FormKey,out var rule),"unexpected resume "+r.FormKey);
                Check(r.PreviousDialog.FormKey==previous && r.VirtualMachineAdapter==null &&
                      r.Prompt?.String=="〔接着聊〕"+talks[t-1]["label"],r.FormKey+" PNAM, VMAD or RNAM");
                CheckConditions(r,Local(0x4100+t),rule.Code);
                Pause(r);
                Wiring(r,rule.Targets,rule.Auto);
                previous = r.FormKey;
                resume++;
            }
            Check(expected.Count==0,"missing resumes "+t);
        }
        Check(vm==57 && resume==62 && silent==64 && ctda==2097,"VMAD, resume, DNAM or CTDA total");
        Console.WriteLine($"PASS T9 12 GLOB, 12 DLBR, 58 DIAL, 120 INFO, {ctda} CTDA, {links} TCLT, {vm} VMAD");
        Console.WriteLine($"PASS T9 55 spoken, 30 player replies, 2 actions, 22 auto links + 3 intra-node links, 11 endings, {resume} RNAM, {silent} DNAM -> 1 IDAT");
        Console.WriteLine(pluginOnly ? "PLUGIN ONLY: skipped PEX/FUZ files" :
            "PASS T9 57 PEX headers, 55 FUZ/LIP hashes and 1 silent FUZ matched to the decoded bridge report");
    }
}

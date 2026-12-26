using Mutagen.Bethesda;
using Mutagen.Bethesda.Skyrim;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Row = System.Collections.Generic.Dictionary<string,string>;

// Recreate the dialogue graph from the review tables. Never import a generated slot list.
static class Story30
{
    static void Must(bool ok,string why)
    {
        if(!ok) throw new InvalidDataException("Q30 dialogue "+why);
    }
    record Option(int Slot,int Code,string Title,int Lead,int Action);
    public static void Validate(string root,string path,SkyrimMod mod,Func<string,IEnumerable<Row>> table,bool pluginOnly)
    {
        var key=mod.ModKey;
        FormKey Id(int id)=>new(key,checked((uint)id));
        string Tag(int id)=>$"NQ30T{id:000}";
        var dials=mod.DialogTopics.ToDictionary(t=>t.FormKey);
        var branches=mod.DialogBranches.ToDictionary(b=>b.FormKey);
        var additions=mod.EnumerateMajorRecords().Where(x=>x.FormKey.ModKey==key && x.FormKey.ID>=0x6800).ToArray();
        Must(additions.Length==493 && additions.OfType<DialogTopic>().Count()==130 &&
            additions.OfType<DialogBranch>().Count()==5 && additions.OfType<GlobalFloat>().Count()==2 &&
            additions.OfType<DialogResponses>().Count()==356,"record counts");
        foreach(var (idx,name) in new[]{(0x6801,"NivQ30Gate"),(0x6802,"NivQ30Read")}){
            var g=additions.OfType<GlobalFloat>().Single(x=>x.FormKey==Id(idx));
            Must(g.EditorID==name && g.RawFloat==0,name);
        }
        Row[] Source(string name)=>table(Path.Combine(root,"data/handoff",name+".tsv")).ToArray();
        var voices=Source("voices");
        var nodes=Source("nodes");
        var parts=Source("parts").ToLookup(row=>row["key"]);
        var routes=Source("routes");
        var pages=Source("texts");
        var captions=Source("captions");
        var cues=Source("cues").Select(x=>x["node"]).ToHashSet();
        var ui=Source("ui").ToDictionary(x=>x["id"],x=>x["zh"]);
        var memories=Source("memories").ToDictionary(x=>x["base"],x=>x["variant"]);
        var sourceSlot=voices.Select((v,j)=>(v,j)).ToDictionary(x=>x.v["LineID"],x=>x.j+1);
        var entry=nodes.Select((n,j)=>(n,j)).ToDictionary(x=>x.n["key"],x=>x.j+1);
        var voicePaths=pluginOnly ? null : table(Path.Combine(root,"voice/fuz-check.tsv")).ToDictionary(r=>r["LineID"]);
        Must(voices.Length==125 && memories.Count==3 && cues.Count==3,"source size");
        var next=new Dictionary<int,int>();
        int From(string node,int complete,string known)
        {
            if(complete==0 && cues.Contains(node))return 0;
            foreach(var row in parts[node].OrderBy(r=>int.Parse(r["seq"])).Skip(complete)){
                string guard=row["guard"];
                if(guard!="" && guard!=known){
                    if(known!="" && guard.Split('=')[0]==known.Split('=')[0])continue;
                    return 0;
                }
                if(row["type"]!="line" || memories.ContainsKey(row["ref"]))return 0;
                return sourceSlot[row["ref"]];
            }
            return 0;
        }
        foreach(var node in nodes)
        foreach(var row in parts[node["key"]].Where(p=>p["type"]=="line")){
            var slot=sourceSlot[row["ref"]];
            var lead=From(node["key"],int.Parse(row["seq"]),row["guard"]);
            next.Add(slot,lead);
            if(memories.TryGetValue(row["ref"],out var variant))next.Add(sourceSlot[variant],lead);
        }
        Must(next.Count==125,"missing source line");
        var sections=Enumerable.Range(0,5).Select(_=>new List<Option>()).ToArray();
        for(int i=1;i<=125;i++)sections[0].Add(new(200+i,i,i==1?ui["start"]:ui["resume"],i,0));
        void Prompt(int code,string text)=>sections[0].Add(new(600+code,code,text,0,code));
        for(int j=0;j<pages.Length;j++)Prompt(201+j,"〔阅读〕"+pages[j]["title"]);
        for(int j=0;j<captions.Length;j++)Prompt(301+j,"〔守风者〕继续");
        for(int j=0;j<3;j++)Prompt(410+j,"〔继续〕最后一个回来的人");
        foreach(var (i,text) in new[]{(601,"第一封信有回音了吗？"),(602,"第二批信有回音了吗？"),(603,"〔继续〕收好校样")})
            sections[0].Add(new(1100+i,i,text,0,i));
        sections[4].Add(new(1800,1,ui["read"],0,604));
        var choices=new Dictionary<string,int>();
        foreach(var (edge,j) in routes.Select((r,j)=>(r,j+1))){
            string src=edge["src"],dst=edge["dst"];
            if(edge["kind"]=="F")continue;
            var col=choices[src]=choices.GetValueOrDefault(src)+1;
            int lead=0;
            if(entry.TryGetValue(dst,out int pos) && (nodes[pos-1]["site"]=="TRIP" || nodes[pos-1]["site"]==edge["at"]))
                lead=From(dst,0,edge["write"]);
            sections[col].Add(new(400+j,500+entry[src],edge["kind"]=="I"?"〔"+edge["zh"]+"〕":edge["zh"],lead,j));
        }

        int links=0, ct=0, shared=0, vm=0, calls=0;
        var unique=new HashSet<(string,string)>();
        void CheckInfo(DialogResponses r,int id,int lead,int code,bool archive,int action,FormKey previous,string? prompt)
        {
            Must(r.FormKey==Id(0x7000+id) && r.Flags!=null && r.Flags.ResetHours==0 &&
                (int)r.Flags.Flags==(lead==0?0:64) && r.Prompt?.String==prompt && r.PreviousDialog.FormKey==previous,
                r.FormKey+" id/flags/prompt/PNAM");
            Must(r.LinkTo.Select(x=>x.FormKey).SequenceEqual(lead==0?Array.Empty<FormKey>():new[]{Id(0x6900+lead)}),
                r.FormKey+" continuation");
            if(lead!=0)links++;
            Talks.CheckConditions(r,Id(archive?0x6802:0x6801),code==0?null:code);
            ct+=r.Conditions.Count;
            if(code!=0){
                Must(r.ResponseData.FormKey==Id(0x443A) && r.Responses.Count==0,r.FormKey+" shared pause");
                shared++;
                if(action==0){
                    Must(r.VirtualMachineAdapter==null,r.FormKey+" resume should not run actions");
                    return;
                }
            }
            var script=code==0?"NivQ30Speech":"NivQ30Action";
            var begin="Fragment_"+(code==0?2*id:action);
            var vmad=r.VirtualMachineAdapter;
            var fn=vmad?.ScriptFragments;
            Must(vmad is {Version:5,ObjectFormat:2} && vmad.Scripts.Single().Name==script &&
                fn?.FileName==script && fn.OnBegin?.ScriptName==script && fn.OnBegin.FragmentName==begin &&
                (code!=0 ? fn.OnEnd==null : fn.OnEnd?.ScriptName==script && fn.OnEnd.FragmentName=="Fragment_"+(2*id+1)),
                r.FormKey+" VMAD "+script+"."+begin);
            Must(unique.Add((script,begin)),r.FormKey+" duplicate begin");
            if(code==0)Must(unique.Add((script,"Fragment_"+(2*id+1))),r.FormKey+" duplicate end");
            vm++;
            calls+=code==0?2:1;
        }
        DialogTopic Topic(int index,int col,string? title)
        {
            var t=dials[Id(0x6900+index)];
            Must(t.Subtype==DialogTopic.SubtypeEnum.Custom && t.SubtypeName.ToString()=="CUST" &&
                t.Category==DialogTopic.CategoryEnum.Topic && t.Quest.FormKey==Id(0xC00) &&
                t.EditorID==Tag(index) && t.Branch.FormKey==Id(0x6810+col) && (int)t.TopicFlags==0 &&
                t.Name?.String==title,t.FormKey+" topic ownership");
            return t;
        }
        for(int i=1;i<=125;i++){
            var t=Topic(i,0,null);
            var r=t.Responses.Single();
            var response=r.Responses.Single();
            CheckInfo(r,i,next[i],0,false,0,FormKey.Null,null);
            Must(response.Text?.String==voices[i-1]["ResponseZH"] && response.ResponseNumber==1 &&
                r.ResponseData.FormKey.IsNull && response.Sound.FormKey.IsNull,r.FormKey+" subtitle");
            if(voicePaths!=null){
                var file=$"NivD1_{Tag(i)}_{r.FormKey.ID:X8}_1.fuz";
                var source=voicePaths[voices[i-1]["LineID"]];
                Must(source["VoiceEN"]==voices[i-1]["VoiceEN"],r.FormKey+" English voice");
                Talks.CheckFuz(Path.Combine(Path.GetDirectoryName(path)!,"Sound/Voice/NiveaFollower.esp/Niv02Voice",file),source,root);
            }
        }
        for(int j=0;j<5;j++){
            var b=branches[Id(0x6810+j)];
            var t=Topic(200+j,j,sections[j].First().Title);
            Must(b.Flags==DialogBranch.Flag.TopLevel && b.Quest.FormKey==Id(0xC00) &&
                b.StartingTopic.FormKey==t.FormKey && b.EditorID==t.EditorID+"Branch",b.FormKey+" branch");
            var expected=sections[j];
            Must(expected.Count==t.Responses.Count && expected.Select(x=>x.Code).Distinct().Count()==expected.Count,
                b.FormKey+" ambiguous prompt");
            var previous=FormKey.Null;
            foreach(var (option,index) in expected.Select((x,i)=>(x,i))){
                var r=t.Responses[index];
                CheckInfo(r,option.Slot,option.Lead,option.Code,j==4,option.Action,previous,option.Title);
                previous=r.FormKey;
            }
        }
        Must(shared==231 && vm==231 && calls==356 && ct==6283,"coverage totals");
        if(!pluginOnly){
            foreach(var script in new[]{"NivQ30Action","NivQ30Speech"}){
                var bytes=File.ReadAllBytes(Path.Combine(Path.GetDirectoryName(path)!,"Scripts",script+".pex"));
                Must(bytes.AsSpan(0,4).SequenceEqual(new byte[]{0xFA,0x57,0xC0,0xDE}),script+" PEX header");
            }
        }
        Console.WriteLine($"PASS Q30 2 GLOB, 5 DLBR, 130 CUST, 356 INFO, {ct} CTDA, {links} TCLT, {shared} shared silence");
        Console.WriteLine($"PASS Q30 {vm} VMAD and {calls} distinct fragment targets, all 125 subtitles, 34 player replies and 36 action prompts");
        Console.WriteLine(pluginOnly?"PLUGIN ONLY: skipped Q30 PEX/FUZ checks":"PASS Q30 FUZ, LIP and English text for 125 routed lines; both PEX headers");
    }
}

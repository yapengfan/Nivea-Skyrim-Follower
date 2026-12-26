using Mutagen.Bethesda;
using Mutagen.Bethesda.Skyrim;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Row = System.Collections.Generic.Dictionary<string,string>;

// Independent native readback from the review TSV exports.  The ESP builder reads quest.json.
static class Native30
{
    static void Check(bool ok, string reason)
    {
        if (!ok) throw new InvalidDataException("Q30 " + reason);
    }
    public static void Validate(string root, string path, SkyrimMod mod, Func<string,IEnumerable<Row>> table,bool pluginOnly)
    {
        var plugin=mod.ModKey;
        FormKey Id(int id) => new(plugin,checked((uint)id));
        var skyrim=ModKey.FromNameAndExtension("Skyrim.esm");
        var additions=mod.EnumerateMajorRecords().Where(x=>x.FormKey.ModKey==plugin && x.FormKey.ID>=0x6000).ToArray();
        Check(additions.All(x=>x.FormVersion==44 && !x.IsDeleted && x.FormKey.ID<0x8000),"invalid version, status or local ID");
        Check(additions.Where(x=>x.FormKey.ID>=0x6800).All(x=>x is GlobalFloat or DialogBranch or DialogTopic or DialogResponses),
            "unexpected new dialogue record type");
        var native=additions.Where(x=>x.FormKey.ID<0x6800).ToArray();
        Check(native.Length==55 && native.OfType<Quest>().Count()==1 && native.OfType<Book>().Count()==1 &&
            native.OfType<Message>().Count()==53,"native record counts");
        Check(mod.EnumerateMajorRecords().Count()==1406+additions.Length,"unexpected base-game override or out-of-range record");
        Row[] Input(string name)=>table(Path.Combine(root,"data/handoff",name+".tsv")).ToArray();
        var texts=Input("texts");
        var captions=Input("captions");
        var ui=Input("ui");
        var nodes=Input("nodes");
        var routes=Input("routes");
        var buttons=ui.ToDictionary(x=>x["id"],x=>x["zh"]);
        Check(texts.Length==18 && captions.Length==11 && ui.Length==13 && nodes.Length==51 && routes.Length==71,
            "input counts");
        var q=native.OfType<Quest>().Single();
        Check(q.FormKey==Id(0x6000) && q.Name?.String=="最后一个回来的人" && q.EditorID=="NivQ30" &&
            q.Flags==Quest.Flag.RunOnce && q.Type==Quest.TypeEnum.SideQuest && q.Priority==30 &&
            q.VirtualMachineAdapter==null && q.Event==null && q.DialogConditions.Count==0 &&
            q.EventConditions.Count==0,"background journal isolation");
        // Independent destination IDs from the local master audit. Only the coast is bound at runtime.
        (string name,uint reference)[] destinations={
            ("NivQ30Whiterun",0x1A6F4), ("NivQ30Dawnstar",0x31805),
            ("NivQ30Windward",0xC2EEB), ("NivQ30Coast",0)
        };
        Check(q.NextAliasID==destinations.Length && q.Aliases.Count==destinations.Length,"navigation alias count");
        foreach(var (a,i) in q.Aliases.Select((a,i)=>(a,i))){
            var (name,reference)=destinations[i];
            Check(a.ID==i && a.Name==name && a.Type==QuestAlias.TypeEnum.Reference &&
                a.Flags==(QuestAlias.Flag.Optional|QuestAlias.Flag.AllowReserved),"navigation alias identity or flags "+i);
            Check(reference==0 ? !a.ForcedReference.FormKeyNullable.HasValue :
                a.ForcedReference.FormKey==new FormKey(skyrim,reference),"navigation reference "+i);
            Check(a.VoiceTypes.FormKey.IsNull && a.AliasIDToForceIntoWhenFilled==null &&
                a.SpecificLocation.FormKey.IsNull && a.UniqueActor.FormKey.IsNull && a.Location==null &&
                a.External==null && a.CreateReferenceToObject==null && a.FindMatchingRefNearAlias==null &&
                a.FindMatchingRefFromEvent==null && a.Conditions.Count==0 && (a.Keywords?.Count??0)==0 &&
                (a.Items?.Count??0)==0 && a.Spells.Count==0 && a.Factions.Count==0 && a.PackageData.Count==0 &&
                a.DisplayName.FormKey.IsNull && a.SpectatorOverridePackageList.FormKey.IsNull &&
                a.ObserveDeadBodyOverridePackageList.FormKey.IsNull && a.GuardWarnOverridePackageList.FormKey.IsNull &&
                a.CombatOverridePackageList.FormKey.IsNull,"navigation alias side effects "+i);
        }
        if(!pluginOnly){
            var seq=File.ReadAllBytes(Path.Combine(Path.GetDirectoryName(path)!,"SEQ/NiveaFollower.seq"));
            Check(seq.SequenceEqual(Convert.FromHexString("07080001000C0001")),"SEQ changed or new auto-starting quest");
            Console.WriteLine("PASS SEQ contains only Niv02Dlg and NivD1");
        }
        var stages=nodes.Select(n=>int.Parse(n["stage"])).Append(210).Distinct().Order().ToArray();
        Check(q.Stages.Select(s=>(int)s.Index).SequenceEqual(stages),"branch stage map");
        foreach(var stage in q.Stages){
            var log=stage.LogEntries.Single();
            Check((int)stage.Flags==0 && log.Conditions.Count==0 && (int?)log.Flags==(stage.Index==210?1:0),
                "unexpected stage side effect "+stage.Index);
            Check((stage.Index is 10 or 50 or 100 or 130 or 170 or 210)==!String.IsNullOrEmpty(log.Entry?.String),
                "missing or unsolicited journal log "+stage.Index);
        }
        var expectedTargets=Enumerable.Range(1,51).Concat(new[]{109,123,128,156});
        Check(q.Objectives.Select(o=>(int)o.Index).SequenceEqual(expectedTargets),"node and travel objective indices");
        var targets=table(Path.Combine(root,"qa/native30_objectives.tsv")).ToDictionary(x=>int.Parse(x["Index"]));
        Check(targets.Count==55,"objective map size");
        var markers=new Dictionary<int,int>{
            [109]=0,[46]=0, [14]=1,[128]=1,[156]=1, [23]=2, [123]=3,[33]=3
        };
        foreach(var o in q.Objectives){
            var id=o.Index;
            var expected=targets[id];
            var n=id<=51?nodes[id-1]:routes[id-101];
            Check((int?)o.Flags==0 && o.DisplayText?.String==expected["GameZH"] &&
                expected["NodeOrRoute"]==n[id<=51?"key":"route"] && expected["Site"]==n[id<=51?"site":"at"] &&
                expected["SourceEN"]==n[id<=51?"objectiveEN":"en"],"objective text "+id);
            if(markers.TryGetValue(id,out var alias)){
                Check(o.Targets.Count==1 && o.Targets[0].AliasID==alias,"navigation target "+id);
                var marker=o.Targets[0];
                Check((int)marker.Flags==0,"navigation flags "+id);
                if(alias is 0 or 1){
                    var interior=new FormKey(skyrim,alias==0?0x1605Eu:0x13A7Fu);
                    Check(marker.Conditions.Count==1 && marker.Conditions[0] is ConditionFloat f &&
                        f.ComparisonValue==0 && f.CompareOperator==CompareOperator.EqualTo && (int)f.Flags==0 &&
                        f.Data is GetInCellConditionData cell && cell.Cell.Link.FormKey==interior &&
                        cell.RunOnType==Condition.RunOnType.Reference && cell.Reference.FormKey==new FormKey(skyrim,0x14) &&
                        cell.RunOnTypeIndex==-1 && !cell.UseAliases && !cell.UsePackageData &&
                        cell.SecondUnusedIntParameter==0,"navigation inn condition "+id);
                } else Check(marker.Conditions.Count==0,"unexpected navigation condition "+id);
            } else Check(o.Targets.Count==0,"unexpected navigation target "+id);
            if(id==14 || id==46)Check(o.DisplayText!.String!.Contains("两日"),"48 hour journal prompt "+id);
        }
        var proof=texts.Single(x=>x["item"]=="PROOF");
        var book=native.OfType<Book>().Single();
        Check(book.FormKey==Id(0x6001) && book.EditorID=="NivQ30Proof" && book.Name?.String==proof["title"] &&
            book.Model?.File.ToString()!.EndsWith(@"Clutter\Books\JournalLowPoly01.nif",StringComparison.OrdinalIgnoreCase)==true &&
            book.BookText?.String==proof["zh"].Replace("~","\r\n\r\n") && book.VirtualMachineAdapter==null &&
            book.InventoryArt.FormKey==new FormKey(skyrim,0xB7E3D) &&
            book.Keywords!.Single().FormKey==new FormKey(skyrim,0x937A2) &&
            book.Type==Book.BookType.BookOrTome && (int)book.Flags==0 && book.Teaches is BookTeachesNothing &&
            book.Value==0 && book.Weight==0f,"inventory proof");
        var messages=native.OfType<Message>().ToDictionary(m=>m.FormKey);
        void Box(int code,string kind,string body,string[] actions){
            var m=messages[Id(code)];
            Check(m.EditorID==$"NivQ30{kind}{code&255:00}" && m.Description?.String==body &&
                m.Flags==Message.Flag.MessageBox && m.DisplayTime==null && m.Quest.FormKey.IsNull &&
                m.MenuButtons.Select(b=>b.Text?.String).SequenceEqual(actions) && m.MenuButtons.All(b=>b.Conditions.Count==0),
                $"message {code:X4} / {kind}");
        }
        string[] normal={buttons["next"],buttons["back"]};
        string[] archive={"下一页",buttons["prev"],buttons["back"]};
        foreach(var (row,j) in texts.Select((x,j)=>(x,j))){
            string text=row["title"]+"\r\n\r\n"+row["zh"].Replace("~","\r\n");
            Box(0x6101+j,"Page",text,normal);
            Box(0x6401+j,"Archive",text,archive);
        }
        foreach(var (row,j) in captions.Select((x,j)=>(x,j))){
            Check(row["speaker"]=="守风者","caption identity");
            Box(0x6201+j,"Caption",row["speaker"]+"\r\n\r\n"+row["zh"],normal);
        }
        foreach(int j in Enumerable.Range(7,6))Box(0x6301+j,"Cue",ui[j]["zh"],normal);
        Console.WriteLine($"PASS Q30 {stages.Length} stages, 55 objectives, 1 completion, 1 readable journal, 18 pages + 18 archive views + 11 captions + 6 prompts");
        Console.WriteLine($"PASS Q30 {markers.Count} navigation targets, 5 player GetInCell exclusions, {q.Objectives.Count-markers.Count} unmarked objectives, {q.Aliases.Count} optional non-reserving aliases (3 fixed, 1 runtime)");
        Console.WriteLine($"PASS 1406 inherited records + {additions.Length} new records, no added override or world edit");
    }
}

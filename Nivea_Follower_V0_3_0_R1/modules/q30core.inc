Int q30Version
Int q30Node
Int q30Seq
Int q30Current
Int q30Objective
Int q30Playing
Int q30Epoch
Int q30Session
Int q30BookPhase
Float q30Post1
Float q30Post2
Float q30Duration
Bool q30Ready
Bool q30Busy
Bool q30Published
Int q30Linked
Bool q30HasPages
Bool q30DoneNotice
Bool q30Writing
Int[] q30Values
Int[] q30Taken
Int[] q30Memory
Bool[] q30Played
Bool[] q30Read
Bool[] q30Captions
Bool[] q30Cues
Bool[] q30Once
Cell q30Room
Quest q30Quest
Form q30Book
GlobalVariable q30Gate
GlobalVariable q30Archive
; FUNCTIONS
Function Q30Init()
    q30Ready = False
    q30Writing = False
    If !q30Version
        q30Values = new Int[43]
        q30Taken = new Int[52]
        q30Memory = new Int[4]
        q30Played = new Bool[126]
        q30Read = new Bool[19]
        q30Captions = new Bool[12]
        q30Cues = new Bool[14]
        q30Once = new Bool[12]
        q30Version = 1
    EndIf
    q30Quest = Game.GetFormFromFile(0x6000, "NiveaFollower.esp") as Quest
    q30Book = Game.GetFormFromFile(0x6001, "NiveaFollower.esp")
    q30Gate = Game.GetFormFromFile(0x6801, "NiveaFollower.esp") as GlobalVariable
    q30Archive = Game.GetFormFromFile(0x6802, "NiveaFollower.esp") as GlobalVariable
    Q30Release()
    q30Ready = q30Version == 1 && q30Quest && q30Book && q30Gate && q30Archive && q30Values && q30Taken
    If q30Ready && q30Node
        ; Never issue a book or open a menu on load. Reconcile the journal only.
        Q30Normalize()
        Q30Journal()
    EndIf
EndFunction

Function Q30Hide()
    q30Published = False
    If q30Gate && q30Gate.GetValue()
        q30Gate.SetValue(0.0)
    EndIf
    If q30Archive && q30Archive.GetValue()
        q30Archive.SetValue(0.0)
    EndIf
EndFunction

Function Q30Release()
    q30Epoch += 1
    q30Linked = 0
    If q30Playing && line == 4000 + q30Playing
        line = -1
        interrupted = True
    EndIf
    q30Playing = 0
    q30Busy = False
    q30Room = None
    Q30Hide()
EndFunction

Function Q30Watch()
    If !q30Ready
        Return
    EndIf
    If q30Busy && (!T9WithNiv() || hero.GetParentCell() != q30Room || (q30Playing && line != 4000 + q30Playing))
        Q30Release()
    ElseIf !q30Busy && q30Published && (!Member() || !Near() || niv.GetActorValue("WaitingForPlayer") >= 0.5)
        Q30Hide()
    EndIf
EndFunction

Function Q30Menu(String menu, Bool begin)
    If !q30Ready
        Return
    EndIf
    If menu == "Dialogue Menu"
        If !begin || !T9WithNiv()
            Q30Release()
        ElseIf !q30Busy && !q30Published
            Q30Publish()
        EndIf
    ElseIf begin
        Q30Release()
    EndIf
EndFunction

Bool Function Q30Free()
    If !q30Ready || !ready || t9Focus || !T9Priority() || hero.IsSwimming() || niv.IsSwimming()
        Return False
    EndIf
    ; Only use the old observation within its own publication pass, never at commit.
    If t9Updating && t9Checking && !q30Busy && !UI.IsMenuOpen("Dialogue Menu")
        If !t9Safe
            Return False
        EndIf
    ElseIf !T9Common()
        Return False
    EndIf
    Return b6Level >= 2 && Together()
EndFunction

Bool Function Q30Here(Int wanted)
    Return Q30Site(wanted)
EndFunction

Int Function Q30Wanted()
    If !q30Node
        Return 1
    ElseIf q30Node == 52
        Return 3
    ElseIf q30Current
        Return Q30BodySite(q30Node)
    EndIf
    Return Q30ExitSite(q30Node)
EndFunction

Int Function Q30Code()
    If !q30Node
        Return 1
    ElseIf q30Node == 52
        If !q30DoneNotice
            Return 603
        EndIf
        Return 0
    ElseIf q30Current
        Return q30Current
    ElseIf q30Node == 14 && (!q30Once[1] || Utility.GetCurrentGameTime() < q30Post1 + 2.0)
        Return 601
    ElseIf q30Node == 46 && (!q30Once[8] || Utility.GetCurrentGameTime() < q30Post2 + 2.0)
        Return 602
    EndIf
    Return 500 + q30Node
EndFunction

Function Q30Publish()
    If !q30Ready || q30Busy || q30Writing
        Return
    EndIf
    Int session = q30Epoch
    Int code = 0
    Int archive = 0
    Bool here = line < 0 && Q30Here(Q30Wanted())
    If line < 0 && (q30HasPages || here) && Q30Free()
        If here
            code = Q30Code()
        EndIf
        If q30HasPages
            archive = 1
        EndIf
    EndIf
    If q30Busy || q30Writing || session != q30Epoch
        Return
    EndIf
    q30Published = code || archive
    If q30Gate.GetValue() != code
        q30Gate.SetValue(code as Float)
    EndIf
    If q30Archive.GetValue() != archive
        q30Archive.SetValue(archive as Float)
    EndIf
EndFunction

Bool Function Q30Match(Int session)
    Return q30Busy && q30Epoch == session && hero.GetParentCell() == q30Room && T9WithNiv() && Q30Free()
EndFunction

Bool Function Q30Take(Int code, ObjectReference who)
    If !q30Ready || who != niv || line >= 0 || q30Busy || q30Writing || !T9WithNiv()
        Return False
    EndIf
    Int session = q30Epoch
    If code == 604
        If !q30HasPages || !q30Archive.GetValue()
            Return False
        EndIf
    ElseIf !code || (q30Gate.GetValue() != code && q30Linked != code) || code != Q30Code() || !Q30Here(Q30Wanted())
        Return False
    EndIf
    If !Q30Free() || q30Busy || session != q30Epoch || line >= 0 || !T9WithNiv()
        Return False
    EndIf
    q30Busy = True
    q30Linked = 0
    q30Room = hero.GetParentCell()
    q30Session = session
    Q30Hide()
    T9Hide()
    R8Hide()
    If code <= 125
        T9Quiet()
    EndIf
    Return True
EndFunction

Function Q30Leave(Int session)
    If q30Epoch != session
        Return
    EndIf
    q30Busy = False
    q30Room = None
    If T9WithNiv()
        Q30Publish()
    EndIf
EndFunction

Function Q30Snapshot(Int node)
    If node == 6 && !q30Memory[1]
        q30Memory[1] = 1
        If t9Played && t9Played.Length > 20 && t9Played[20] > 0
            q30Memory[1] = 2
        EndIf
    ElseIf node == 24 && !q30Memory[2]
        q30Memory[2] = 1
        If t9Played && t9Played.Length > 8 && t9Played[6] > 0 && t9Played[8] > 0
            q30Memory[2] = 2
        EndIf
    ElseIf node == 51 && !q30Memory[3]
        q30Memory[3] = 1
        If q30Values[41] == 1 && t9Played && t9Played.Length > 44 && t9Played[44] > 0
            q30Memory[3] = 2
        EndIf
    EndIf
EndFunction

Function Q30Normalize()
    q30Current = 0
    If q30Node < 1 || q30Node > 51
        Return
    EndIf
    Q30Snapshot(q30Node)
    If q30Seq < 1
        q30Seq = 1
    EndIf
    Int part = Q30Lookup(q30Node,q30Seq)
    While part < 0 && q30Seq < 12
        q30Seq += 1
        part = Q30Lookup(q30Node,q30Seq)
    EndWhile
    If !part && q30Node == 13
        ; The sole automatic edge, after the final complete line of A26.
        q30Taken[13] = 21
        q30Values[12] = 1
        q30Node = 14
        q30Seq = 1
    Else
        q30Current = part
    EndIf
EndFunction

Function Q30Journal()
    If !q30Ready || !q30Node || !q30Quest || q30Writing
        Return
    EndIf
    q30Writing = True
    If q30Beacon && q30Node > 33
        Q30RetireBeacon()
    EndIf
    If q30Node == 52
        If q30Objective
            q30Quest.SetObjectiveDisplayed(q30Objective,False,False)
            q30Objective = 0
        EndIf
        If !q30Quest.IsCompleted()
            q30Quest.SetStage(210)
        EndIf
    ElseIf q30Quest.IsRunning()
        Int stageNo = Q30Stage(q30Node)
        If q30Quest.GetStage() < stageNo
            q30Quest.SetStage(stageNo)
        EndIf
        Int goal = q30Node
        If !q30Current && Q30Travel(q30Node)
            goal = Q30Travel(q30Node)
        EndIf
        If q30Objective && q30Objective != goal
            q30Quest.SetObjectiveDisplayed(q30Objective,False,False)
        EndIf
        Q30Guide(goal)
        q30Objective = goal
        If !q30Quest.IsObjectiveDisplayed(goal)
            q30Quest.SetObjectiveDisplayed(goal,True,False)
        EndIf
    EndIf
    q30Writing = False
EndFunction

Function Q30Step()
    q30Seq += 1
    Q30Normalize()
    If !q30Current
        Q30Journal()
    EndIf
EndFunction

Function Q30Begin(Int n, ObjectReference who, Float audioSeconds)
    If !q30Ready || who != niv || n < 1 || n > 125 || q30Played[n]
        Return
    EndIf
    Float began = Utility.GetCurrentRealTime()
    If q30Playing && Q30Next(q30Playing) == n
        Q30End(q30Playing, who)
    EndIf
    ; A native continuation can beat a preceding latent journal call.
    ; Bounded hand-off only during this same active response, never a registered update.
    Int epoch = q30Epoch
    Int turns = 0
    While q30Busy && !q30Playing && q30Linked == n && epoch == q30Epoch && turns < 8
        Utility.WaitMenuMode(0.05)
        turns += 1
    EndWhile
    If epoch != q30Epoch || !Q30Take(n,who)
        Return
    EndIf
    Int session = q30Session
    If !q30Node
        If n != 1 || q30Quest.IsCompleted()
            Q30Leave(session)
            Return
        EndIf
        If !q30Quest.IsRunning()
            q30Quest.Start()
        EndIf
        If !q30Quest.IsRunning()
            Q30Leave(session)
            Return
        EndIf
        q30Node = 1
        q30Seq = 1
        Q30Normalize()
        Q30Journal()
    EndIf
    If q30Current != n || !Q30Match(session)
        Q30Leave(session)
        Return
    EndIf
    q30Playing = n
    q30Duration = audioSeconds
    line = 4000 + n
    interrupted = False
    startTime = began
    timeout = clock + 30
EndFunction

Function Q30End(Int n, ObjectReference who)
    If who != niv || n < 1 || n != q30Playing || line != 4000 + n
        Return
    EndIf
    Int session = q30Session
    Float elapsed = Utility.GetCurrentRealTime() - startTime
    Bool valid = elapsed >= q30Duration - 0.20 && elapsed < q30Duration + 3.0 && Q30Match(session) && Q30Here(Q30BodySite(q30Node))
    If q30Epoch != session || n != q30Playing || line != 4000 + n
        Return
    EndIf
    q30Playing = 0
    line = -1
    If valid && !interrupted && q30Current == n && !q30Played[n]
        q30Linked = Q30Next(n)
        q30Played[n] = True
        Q30Step()
        If q30Current > 300 && q30Current < 400
            Q30Display(session)
        EndIf
    EndIf
    Q30Leave(session)
EndFunction

Int Function Q30Show(Int formId)
    Message note = Game.GetFormFromFile(formId, "NiveaFollower.esp") as Message
    If !note
        Return -1
    EndIf
    Return note.Show(0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0)
EndFunction

Function Q30Display(Int session)
    ; Each click confirms just one page, named caption or cue. Closing preserves the cursor.
    While q30Current > 200 && q30Current < 500 && Q30Match(session) && Q30Here(Q30BodySite(q30Node))
        Int before = q30Current
        Int result = Q30Show(Q30Message(before))
        If result != 0 || !Q30Match(session) || before != q30Current || !Q30Here(Q30BodySite(q30Node))
            Return
        EndIf
        If before < 300
            q30Read[before - 200] = True
            q30HasPages = True
        ElseIf before < 400
            q30Captions[before - 300] = True
        Else
            q30Cues[before - 400] = True
        EndIf
        Q30Step()
    EndWhile
EndFunction

Function Q30Browse(Int session)
    Int itemNo = 0
    Int direction = 1
    While q30HasPages && Q30Match(session)
        Int count = 0
        Bool found = False
        While count < 18 && !found
            itemNo += direction
            If itemNo > 18
                itemNo = 1
            ElseIf itemNo < 1
                itemNo = 18
            EndIf
            found = q30Read[itemNo]
            count += 1
        EndWhile
        If !found
            Return
        EndIf
        Int button = Q30Show(0x6400 + itemNo)
        If button == 0
            direction = 1
        ElseIf button == 1
            direction = -1
        Else
            Return
        EndIf
    EndWhile
EndFunction

Function Q30Done(Int session)
    If q30Node == 52 && !q30DoneNotice && Q30Match(session)
        q30DoneNotice = True
        Q30Show(0x630D)
    EndIf
EndFunction

Function Q30Commit(Int route, Int session)
    Int node = q30Node
    If node < 1 || node > 51 || route == 21 || Q30Source(route) != node || q30Current || q30Taken[node] || Q30Code() != 500 + node
        Return
    EndIf
    Int stampNo = Q30Stamp(route)
    If stampNo && q30Once[stampNo]
        Return
    EndIf
    Int dest = Q30Dest(route)
    Int fieldNo = Q30Field(route)
    Int valueNo = Q30Value(route)
    Float postedAt = Utility.GetCurrentGameTime()
    If !dest || !Q30Match(session) || !Q30Here(Q30ExitSite(node)) || q30Node != node || q30Taken[node] || session != q30Epoch
        Return
    EndIf
    q30Linked = Q30AutoLead(route)
    If route == 71
        If !q30Read[18] || !q30Once[10]
            Return
        EndIf
        ; A pending grant can be recovered without producing a duplicate.
        If !q30BookPhase
            q30BookPhase = 1
        EndIf
        If q30BookPhase == 1
            If hero.GetItemCount(q30Book) == 0
                hero.AddItem(q30Book,1,True)
            EndIf
            If hero.GetItemCount(q30Book) < 1
                Return
            EndIf
            q30BookPhase = 2
        EndIf
    EndIf
    ; No latent calls between decision, postmark, receipt and destination.
    If route == 16
        q30Post1 = postedAt
    ElseIf route == 64
        q30Post2 = postedAt
    EndIf
    If stampNo
        q30Once[stampNo] = True
    EndIf
    If fieldNo
        q30Values[fieldNo] = valueNo
    EndIf
    q30Taken[node] = route
    q30Node = dest
    q30Seq = 1
    Q30Normalize()
    Q30Journal()
    If dest == 52
        Q30Done(session)
    ElseIf q30Current > 400
        Q30Display(session)
    EndIf
EndFunction

Function Q30Select(Int act, ObjectReference who)
    If !q30Ready || who != niv || act <= 0
        Return
    EndIf
    Int gateNo = act
    If act <= 71
        If act == 21 || Q30Source(act) != q30Node
            Return
        EndIf
        gateNo = 500 + q30Node
    EndIf
    If !Q30Take(gateNo,who)
        Return
    EndIf
    Int session = q30Session
    If act <= 71
        Q30Commit(act,session)
    ElseIf act == 604
        Q30Browse(session)
    ElseIf act == 603
        Q30Done(session)
    ElseIf act == 601 || act == 602
        Q30Show(0x6308 + act - 601)
    ElseIf act == q30Current && act > 200 && act < 500
        Q30Display(session)
    EndIf
    Q30Leave(session)
EndFunction

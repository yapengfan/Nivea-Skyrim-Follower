Quest n8Court
Quest n8Wedding
Quest n8Fin
Quest n8BreakUp
Quest n8Purchase
Faction n8Married
Faction n8Candidate
Faction n8Excluded
Faction n8Courting
Faction n8Parent
Location n8Temple
GlobalVariable n8CourtGate
GlobalVariable n8RetryGate
GlobalVariable n8HouseGate
Bool n8OwnCandidate
Bool n8Witness
Bool n8Absent
Bool n8Attended
Bool n8Failed
Bool n8TimedOut
Int n8VisitDay
; FUNCTIONS
Function N8Init()
    n8Court = Game.GetForm(0x74793) as Quest
    n8Wedding = Game.GetForm(0x7404E) as Quest
    n8Fin = Game.GetForm(0x21382) as Quest
    n8BreakUp = Game.GetForm(0x7431B) as Quest
    n8Purchase = Game.GetForm(0xA7B33) as Quest
    n8Married = Game.GetForm(0xC6472) as Faction
    n8Candidate = Game.GetForm(0x19809) as Faction
    n8Excluded = Game.GetForm(0x47A01) as Faction
    n8Courting = Game.GetForm(0x7431A) as Faction
    n8Temple = Game.GetForm(0x2264E) as Location
    n8Parent = Game.GetFormFromFile(0x42B0, "HearthFires.esm") as Faction
    n8CourtGate = Game.GetFormFromFile(0x3800, "NiveaFollower.esp") as GlobalVariable
    n8RetryGate = Game.GetFormFromFile(0x3801, "NiveaFollower.esp") as GlobalVariable
    n8HouseGate = Game.GetFormFromFile(0x3802, "NiveaFollower.esp") as GlobalVariable
    If n8Wedding
        PO3_Events_Form.RegisterForQuestStage(Self, n8Wedding)
    EndIf
EndFunction

Actor Function N8Alias(Quest owner, Int slot = 0)
    If owner && owner.IsRunning()
        ReferenceAlias a = owner.GetAlias(slot) as ReferenceAlias
        If a
            Return a.GetActorReference()
        EndIf
    EndIf
    Return None
EndFunction

; The native post-wedding stage 500 occurs after both outcomes.
; Never interpret the numeric ordering of these stages as a result.
Int Function N8Status()
    If !hero || !niv || !n8Court || !n8Wedding || !n8Fin || !n8BreakUp || !n8Married || !n8Candidate || !n8Excluded || !n8Courting
        Return 0
    EndIf
    If niv.IsDead() || hero.IsDead() || niv.IsDisabled()
        Return 0
    EndIf
    Actor spouse = N8Alias(n8Fin)
    Actor partner = N8Alias(n8Court)
    Actor bride = N8Alias(n8Wedding)
    Actor previous = N8Alias(n8BreakUp)
    If (spouse && spouse != niv) || (partner && partner != niv) || (bride && bride != niv) || (previous && previous != niv)
        Return 5
    EndIf
    Bool married = hero.IsInFaction(n8Married)
    If n8Fin.IsRunning()
        If n8BreakUp.IsRunning() || (n8Wedding.IsRunning() && (bride != niv || !n8Wedding.GetStageDone(100) || n8Wedding.GetStageDone(200)))
            Return 0
        EndIf
        If spouse == niv && married && niv.IsInFaction(n8Married) && !n8Fin.GetStageDone(200)
            Return 3
        EndIf
        Return 0
    EndIf
    If married || niv.IsInFaction(n8Married) || !n8Court.IsRunning()
        Return 0
    EndIf
    If niv.IsInFaction(n8Excluded)
        Return 5
    EndIf
    If n8Wedding.IsRunning()
        If bride != niv || n8Wedding.GetStageDone(100)
            Return 0
        EndIf
        If n8Wedding.GetStageDone(200)
            Return 4
        EndIf
        If n8Wedding.GetStageDone(150) || n8Wedding.GetStageDone(500) || n8Wedding.GetStageDone(1000) || n8BreakUp.IsRunning() || partner != niv || !n8Court.GetStageDone(30)
            Return 0
        EndIf
        Return 2
    EndIf
    If n8BreakUp.IsRunning()
        If previous == niv && partner == niv && n8Failed && n8BreakUp.GetStage() == 0
            Return 4
        EndIf
        Return 0
    EndIf
    If partner || n8Court.GetStageDone(20) || n8Court.GetStageDone(30) || n8Court.GetStageDone(100) || n8Court.GetStageDone(250) || niv.IsInFaction(n8Courting)
        ; Includes stage 20 after accepting the amulet, before Maramal books.
        Return 0
    EndIf
    If niv.GetRelationshipRank(hero) < 1 || niv.IsHostileToActor(hero)
        Return 0
    EndIf
    Return 1
EndFunction

Function N8Observe()
    If !n8Witness
        n8Witness = True
        n8Failed = False
        n8Absent = False
        n8TimedOut = False
        n8VisitDay = 0
        n8Attended = False
    EndIf
    If n8Wedding.GetStageDone(20) || (n8Wedding.GetStage() == 10 && n8Temple && hero.GetCurrentLocation() == n8Temple)
        n8Attended = True
        n8Absent = False
    ElseIf !n8Attended && !n8VisitDay && n8Temple && n8Wedding.GetStage() == 10 && niv.GetCurrentLocation() == n8Temple && hero.GetCurrentLocation()
        n8VisitDay = Today()
        n8Absent = True
    EndIf
EndFunction

Function N8Stage(Quest q, Int stage)
    If !n8Wedding || q != n8Wedding || !niv || !hero || N8Alias(q) != niv
        Return
    EndIf
    If stage == 0
        n8Witness = False
        N8Observe()
    ElseIf stage == 10
        N8Observe()
    ElseIf stage == 20
        n8Attended = True
        n8Absent = False
        n8TimedOut = False
    ElseIf stage == 100
        n8Witness = False
        n8Failed = False
        n8TimedOut = False
    ElseIf stage == 150 || stage == 200
        If n8Absent && n8VisitDay && Today() > n8VisitDay && n8Temple && !q.GetStageDone(20) && q.GetStageDone(150)
            n8TimedOut = niv.GetCurrentLocation() == n8Temple && hero.GetCurrentLocation() && hero.GetCurrentLocation() != n8Temple
        EndIf
        If stage == 200 && q.GetStageDone(200) && !q.GetStageDone(100)
            n8Failed = True
            n8Witness = False
        EndIf
    EndIf
EndFunction

Bool Function N8MissKnown()
    Return n8Failed && n8TimedOut && N8Status() == 4
EndFunction

Bool Function N8CanRetry()
    Return N8Status() == 4 && N8Alias(n8BreakUp) == niv && n8BreakUp.GetStage() == 0 && !n8BreakUp.GetStageDone(100) && !n8BreakUp.GetStageDone(200)
EndFunction

Bool Function N8HouseReady()
    Return n8Parent && !hero.IsInFaction(n8Parent) && n8Purchase && n8Purchase.GetStageDone(10) && n8Wedding.GetStageDone(100) && !n8Wedding.GetStageDone(200) && !n8Fin.GetStageDone(10)
EndFunction

Bool Function N8Settling()
    Return n8Temple && hero.GetCurrentLocation() == n8Temple && niv.GetCurrentLocation() == n8Temple && N8Status() == 3 && N8HouseReady()
EndFunction

Bool Function N8Home()
    If N8Status() != 3 || !n8Fin.GetStageDone(10)
        Return False
    EndIf
    Location here = hero.GetCurrentLocation()
    If !here || here != niv.GetCurrentLocation() || hero.GetParentCell() != niv.GetParentCell()
        Return False
    EndIf
    ; MoveSpouse fills the chosen house ReferenceAlias with the spouse.
    If here == Game.GetForm(0x1F86F)
        Return N8Alias(n8Fin, 4) == niv
    ElseIf here == Game.GetForm(0x1F313)
        Return N8Alias(n8Fin, 5) == niv
    ElseIf here == Game.GetForm(0x20555)
        Return N8Alias(n8Fin, 6) == niv
    ElseIf here == Game.GetForm(0x20098)
        Return N8Alias(n8Fin, 7) == niv
    ElseIf here == Game.GetForm(0x5E0FD)
        Return N8Alias(n8Fin, 8) == niv
    EndIf
    LocationAlias homeAlias = n8Fin.GetAlias(10) as LocationAlias
    Return homeAlias && homeAlias.GetLocation() == here && hero.IsInInterior()
EndFunction

Bool Function N8Ring()
    Form ring = Game.GetForm(0xC5809)
    Return ring && N8Status() == 3 && niv.GetItemCount(ring) > 0
EndFunction

Function N8Gate(GlobalVariable gate, Bool enabled)
    If gate && gate.GetValue() != (enabled as Float)
        gate.SetValue(enabled as Float)
    EndIf
EndFunction

Function N8Sync()
    Int result = N8Status()
    Bool n8Requested = R8Planning()
    If result == 2
        N8Observe()
    ElseIf result == 4
        If n8Witness
            N8Stage(n8Wedding, 200)
        EndIf
        n8Failed = True
        n8Witness = False
    ElseIf result == 3 || result == 5 || result == 1
        n8Failed = False
        n8Witness = False
        n8TimedOut = False
    EndIf
    ; Never edit a native quest, spouse flag, relationship rank, or team state.
    ; An existing nomination by another mod belongs to that mod.
    If n8Requested && (result == 1 || (result == 4 && N8CanRetry()))
        If !niv.IsInFaction(n8Candidate)
            niv.AddToFaction(n8Candidate)
            n8OwnCandidate = True
        EndIf
    ElseIf n8OwnCandidate && (result == 1 || result == 5) && N8Alias(n8Court) != niv && N8Alias(n8Wedding) != niv && N8Alias(n8Fin) != niv && N8Alias(n8BreakUp) != niv
        If niv.IsInFaction(n8Candidate)
            niv.RemoveFromFaction(n8Candidate)
        EndIf
        n8OwnCandidate = False
    EndIf
    N8Gate(n8CourtGate, n8Requested && result == 1 && niv.IsInFaction(n8Candidate))
    N8Gate(n8RetryGate, n8Requested && result == 4 && N8CanRetry())
    N8Gate(n8HouseGate, result == 3 && N8HouseReady())
EndFunction

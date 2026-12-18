Scriptname Niv02_RECRUIT_001 Extends TopicInfo Hidden

Function Fragment_0(ObjectReference akSpeakerRef)
    Form rawForm
    rawForm = Game.GetFormFromFile(0x805, "NiveaFollower.esp")
    ObjectReference expectedRef = rawForm As ObjectReference
    If !expectedRef
        Return
    EndIf
    If expectedRef != akSpeakerRef
        Return
    EndIf
    Actor speaker = akSpeakerRef As Actor
    If !speaker
        Return
    EndIf
    Bool unavailable = speaker.IsDead()
    If unavailable
        Return
    EndIf
    unavailable = speaker.IsInCombat()
    If unavailable
        Return
    EndIf
    Quest owner = Self.GetOwningQuest()
    If !owner
        Return
    EndIf
    Int stageNow = owner.GetStage()
    rawForm = Game.GetForm(0x5C84E)
    Faction currentFaction = rawForm As Faction
    If !currentFaction
        Return
    EndIf
    Bool isMate
    Int rank
    isMate = speaker.IsPlayerTeammate()
    rank = speaker.GetFactionRank(currentFaction)
    If stageNow != 10
        Return
    EndIf
    If isMate
        Return
    EndIf
    If rank >= 0
        Return
    EndIf
    rawForm = Game.GetForm(0x750BA)
    Quest followerQuest = rawForm As Quest
    If !followerQuest
        Return
    EndIf
    Bool running = followerQuest.IsRunning()
    If !running
        Return
    EndIf
    DialogueFollowerScript controller = followerQuest As DialogueFollowerScript
    If !controller
        Return
    EndIf
    Alias slot = followerQuest.GetAlias(0)
    ReferenceAlias primarySlot = slot As ReferenceAlias
    If !primarySlot
        Return
    EndIf
    ObjectReference occupant = primarySlot.GetReference()
    If occupant
        Return
    EndIf
    rawForm = Game.GetForm(0xBCC98)
    GlobalVariable countGlobal = rawForm As GlobalVariable
    If !countGlobal
        Return
    EndIf
    Float countNow = countGlobal.GetValue()
    If countNow != 0.0
        Return
    EndIf
    controller.SetFollower(akSpeakerRef)
    Int attempts = 0
    While attempts < 6
        isMate = speaker.IsPlayerTeammate()
        rank = speaker.GetFactionRank(currentFaction)
        If isMate
            If rank >= 0
                stageNow = owner.GetStage()
                If stageNow < 20
                    owner.SetStage(20)
                EndIf
                Return
            EndIf
        EndIf
        Utility.WaitMenuMode(0.2)
        attempts = attempts + 1
    EndWhile
    isMate = speaker.IsPlayerTeammate()
    rank = speaker.GetFactionRank(currentFaction)
    If !isMate
        Return
    EndIf
    If rank < 0
        Return
    EndIf
    stageNow = owner.GetStage()
    If stageNow < 20
        owner.SetStage(20)
    EndIf
EndFunction

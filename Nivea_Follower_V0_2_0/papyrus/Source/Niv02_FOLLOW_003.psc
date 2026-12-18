Scriptname Niv02_FOLLOW_003 Extends TopicInfo Hidden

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
    If !isMate
        Return
    EndIf
    If rank < 0
        Return
    EndIf
    Float waiting = speaker.GetActorValue("WaitingForPlayer")
    If waiting != 1.0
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
        If occupant != akSpeakerRef
            Return
        EndIf
    EndIf
    rawForm = Game.GetFormFromFile(0x434F, "nwsFollowerFramework.esp")
    Quest nff = rawForm As Quest
    If nff
        running = nff.IsRunning()
        If !running
            Return
        EndIf
        slot = nff.GetAlias(2)
        ReferenceAlias speakerSlot = slot As ReferenceAlias
        If !speakerSlot
            Return
        EndIf
        ObjectReference nffSpeaker = speakerSlot.GetReference()
        If nffSpeaker != akSpeakerRef
            Return
        EndIf
    Else
        If !occupant
            Return
        EndIf
    EndIf
    controller.FollowerFollow()
EndFunction

Scriptname Niv02_GREETING_003 Extends TopicInfo Hidden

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
    stageNow = owner.GetStage()
    If stageNow < 20
        owner.SetStage(20)
    EndIf
EndFunction

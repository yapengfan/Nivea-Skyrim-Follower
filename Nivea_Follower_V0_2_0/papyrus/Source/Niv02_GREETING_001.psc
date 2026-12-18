Scriptname Niv02_GREETING_001 Extends TopicInfo Hidden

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
    If stageNow == 0
        owner.SetStage(10)
    EndIf
EndFunction

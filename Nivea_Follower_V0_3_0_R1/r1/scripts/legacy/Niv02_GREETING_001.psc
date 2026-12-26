Scriptname Niv02_GREETING_001 Extends TopicInfo Hidden

Function Fragment_0(ObjectReference akSpeakerRef)
    Debug.Trace("[Niv022] GREETING_001 begin", 0)
    Form rawForm
    rawForm = Game.GetFormFromFile(0x805, "NiveaFollower.esp")
    ObjectReference expectedRef = rawForm As ObjectReference
    If !expectedRef
        Debug.Trace("[Niv022] GREETING_001 STOP missing expectedRef", 0)
        Return
    EndIf
    If expectedRef != akSpeakerRef
        Debug.Trace("[Niv022] GREETING_001 STOP wrong reference", 0)
        Return
    EndIf
    Actor speaker = akSpeakerRef As Actor
    If !speaker
        Debug.Trace("[Niv022] GREETING_001 STOP missing speaker", 0)
        Return
    EndIf
    Bool unavailable = speaker.IsDead()
    If unavailable
        Debug.Trace("[Niv022] GREETING_001 STOP dead", 0)
        Return
    EndIf
    unavailable = speaker.IsInCombat()
    If unavailable
        Debug.Trace("[Niv022] GREETING_001 STOP in combat", 0)
        Return
    EndIf
    Quest owner = Self.GetOwningQuest()
    If !owner
        Debug.Trace("[Niv022] GREETING_001 STOP missing owner", 0)
        Return
    EndIf
    Int stageNow = owner.GetStage()
    If stageNow < 10
        Bool recorded = owner.SetStage(10)
        If !recorded
            Debug.Trace("[Niv022] GREETING_001 STOP stage 10 not recorded", 0)
            Return
        EndIf
        Debug.Trace("[Niv022] GREETING_001 wrote stage 10", 0)
    EndIf
    Debug.Trace("[Niv022] GREETING_001 done", 0)
EndFunction

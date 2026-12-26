Scriptname Niv02_FOLLOW_005 Extends TopicInfo Hidden

Function Fragment_0(ObjectReference akSpeakerRef)
    Debug.Trace("[Niv022] FOLLOW_005 begin", 0)
    Form rawForm
    rawForm = Game.GetFormFromFile(0x805, "NiveaFollower.esp")
    ObjectReference expectedRef = rawForm As ObjectReference
    If !expectedRef
        Debug.Trace("[Niv022] FOLLOW_005 STOP missing expectedRef", 0)
        Return
    EndIf
    If expectedRef != akSpeakerRef
        Debug.Trace("[Niv022] FOLLOW_005 STOP wrong reference", 0)
        Return
    EndIf
    Actor speaker = akSpeakerRef As Actor
    If !speaker
        Debug.Trace("[Niv022] FOLLOW_005 STOP missing speaker", 0)
        Return
    EndIf
    Bool unavailable = speaker.IsDead()
    If unavailable
        Debug.Trace("[Niv022] FOLLOW_005 STOP dead", 0)
        Return
    EndIf
    unavailable = speaker.IsInCombat()
    If unavailable
        Debug.Trace("[Niv022] FOLLOW_005 STOP in combat", 0)
        Return
    EndIf
    Quest owner = Self.GetOwningQuest()
    If !owner
        Debug.Trace("[Niv022] FOLLOW_005 STOP missing owner", 0)
        Return
    EndIf
    Int stageNow = owner.GetStage()
    rawForm = Game.GetForm(0x5C84E)
    Faction currentFaction = rawForm As Faction
    If !currentFaction
        Debug.Trace("[Niv022] FOLLOW_005 STOP missing currentFaction", 0)
        Return
    EndIf
    Bool isMate
    Int rank
    isMate = speaker.IsPlayerTeammate()
    rank = speaker.GetFactionRank(currentFaction)
    rawForm = Game.GetFormFromFile(0x434F, "nwsFollowerFramework.esp")
    Quest nffQuest = rawForm As Quest
    If !nffQuest
        Debug.Trace("[Niv022] FOLLOW_005 STOP missing nffQuest", 0)
        Return
    EndIf
    Bool running = nffQuest.IsRunning()
    If !running
        Debug.Trace("[Niv022] FOLLOW_005 STOP NFF quest not running", 0)
        Return
    EndIf
    nwsFollowerControllerScript controller = nffQuest As nwsFollowerControllerScript
    If !controller
        Debug.Trace("[Niv022] FOLLOW_005 STOP missing controller", 0)
        Return
    EndIf
    rawForm = Game.GetFormFromFile(0x38895D, "nwsFollowerFramework.esp")
    GlobalVariable maxFollowers = rawForm As GlobalVariable
    If !maxFollowers
        Debug.Trace("[Niv022] FOLLOW_005 STOP missing maxFollowers", 0)
        Return
    EndIf
    Float limit = maxFollowers.GetValue()
    If limit < 1.0
        Debug.Trace("[Niv022] FOLLOW_005 STOP NFF max below 1", 0)
        Return
    EndIf
    If limit > 10.0
        Debug.Trace("[Niv022] FOLLOW_005 STOP unsupported NFF max above 10", 0)
        Return
    EndIf
    ReferenceAlias memberSlot = controller.SearchAlias(speaker, 1)
    If !memberSlot
        Debug.Trace("[Niv022] FOLLOW_005 STOP no NFF member alias", 0)
        Return
    EndIf
    ObjectReference memberRef = memberSlot.GetReference()
    If memberRef != akSpeakerRef
        Debug.Trace("[Niv022] FOLLOW_005 STOP NFF member mismatch", 0)
        Return
    EndIf
    If !isMate
        Debug.Trace("[Niv022] FOLLOW_005 STOP not teammate", 0)
        Return
    EndIf
    If rank < 0
        Debug.Trace("[Niv022] FOLLOW_005 STOP current faction rank negative", 0)
        Return
    EndIf
    Debug.Trace("[Niv022] FOLLOW_005 NFF RemoveFollower", 0)
    controller.RemoveFollower(speaker, 0, 0)
    memberSlot = controller.SearchAlias(speaker, 1)
    If memberSlot
        Debug.Trace("[Niv022] FOLLOW_005 STOP still managed by NFF", 0)
        Return
    EndIf
    isMate = speaker.IsPlayerTeammate()
    rank = speaker.GetFactionRank(currentFaction)
    If isMate
        Debug.Trace("[Niv022] FOLLOW_005 STOP still teammate", 0)
        Return
    EndIf
    If rank >= 0
        Debug.Trace("[Niv022] FOLLOW_005 STOP still in current faction", 0)
        Return
    EndIf
    Debug.Trace("[Niv022] FOLLOW_005 done", 0)
EndFunction

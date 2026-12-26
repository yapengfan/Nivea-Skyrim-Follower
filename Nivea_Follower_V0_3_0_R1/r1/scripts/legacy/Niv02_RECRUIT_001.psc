Scriptname Niv02_RECRUIT_001 Extends TopicInfo Hidden

Function Fragment_0(ObjectReference akSpeakerRef)
    Debug.Trace("[Niv022] RECRUIT_001 begin", 0)
    Form rawForm
    rawForm = Game.GetFormFromFile(0x805, "NiveaFollower.esp")
    ObjectReference expectedRef = rawForm As ObjectReference
    If !expectedRef
        Debug.Trace("[Niv022] RECRUIT_001 STOP missing expectedRef", 0)
        Return
    EndIf
    If expectedRef != akSpeakerRef
        Debug.Trace("[Niv022] RECRUIT_001 STOP wrong reference", 0)
        Return
    EndIf
    Actor speaker = akSpeakerRef As Actor
    If !speaker
        Debug.Trace("[Niv022] RECRUIT_001 STOP missing speaker", 0)
        Return
    EndIf
    Bool unavailable = speaker.IsDead()
    If unavailable
        Debug.Trace("[Niv022] RECRUIT_001 STOP dead", 0)
        Return
    EndIf
    unavailable = speaker.IsInCombat()
    If unavailable
        Debug.Trace("[Niv022] RECRUIT_001 STOP in combat", 0)
        Debug.Notification("Nivea: try after combat.")
        Return
    EndIf
    Quest owner = Self.GetOwningQuest()
    If !owner
        Debug.Trace("[Niv022] RECRUIT_001 STOP missing owner", 0)
        Debug.Notification("Nivea: dialogue quest unavailable.")
        Return
    EndIf
    Int stageNow = owner.GetStage()
    rawForm = Game.GetForm(0x5C84E)
    Faction currentFaction = rawForm As Faction
    If !currentFaction
        Debug.Trace("[Niv022] RECRUIT_001 STOP missing currentFaction", 0)
        Debug.Notification("Nivea: check NFF follower status.")
        Return
    EndIf
    Bool isMate
    Int rank
    isMate = speaker.IsPlayerTeammate()
    rank = speaker.GetFactionRank(currentFaction)
    If stageNow != 0
        If stageNow != 10
            Debug.Trace("[Niv022] RECRUIT_001 STOP not stage 0 or 10", 0)
            Debug.Notification("Nivea: reopen dialogue.")
            Return
        EndIf
    EndIf
    If isMate
        Debug.Trace("[Niv022] RECRUIT_001 STOP already teammate", 0)
        Debug.Notification("Nivea: check NFF follower status.")
        Return
    EndIf
    If rank >= 0
        Debug.Trace("[Niv022] RECRUIT_001 STOP already in current faction", 0)
        Debug.Notification("Nivea: check NFF follower status.")
        Return
    EndIf
    rawForm = Game.GetFormFromFile(0x434F, "nwsFollowerFramework.esp")
    Quest nffQuest = rawForm As Quest
    If !nffQuest
        Debug.Trace("[Niv022] RECRUIT_001 STOP missing nffQuest", 0)
        Debug.Notification("Nivea: NFF controller unavailable.")
        Return
    EndIf
    Bool running = nffQuest.IsRunning()
    If !running
        Debug.Trace("[Niv022] RECRUIT_001 STOP NFF quest not running", 0)
        Debug.Notification("Nivea: NFF controller unavailable.")
        Return
    EndIf
    nwsFollowerControllerScript controller = nffQuest As nwsFollowerControllerScript
    If !controller
        Debug.Trace("[Niv022] RECRUIT_001 STOP missing controller", 0)
        Debug.Notification("Nivea: NFF controller unavailable.")
        Return
    EndIf
    rawForm = Game.GetFormFromFile(0x38895D, "nwsFollowerFramework.esp")
    GlobalVariable maxFollowers = rawForm As GlobalVariable
    If !maxFollowers
        Debug.Trace("[Niv022] RECRUIT_001 STOP missing maxFollowers", 0)
        Debug.Notification("Nivea: NFF controller unavailable.")
        Return
    EndIf
    Float limit = maxFollowers.GetValue()
    If limit < 1.0
        Debug.Trace("[Niv022] RECRUIT_001 STOP NFF max below 1", 0)
        Debug.Notification("Nivea: no free NFF follower slot.")
        Return
    EndIf
    If limit > 10.0
        Debug.Trace("[Niv022] RECRUIT_001 STOP unsupported NFF max above 10", 0)
        Debug.Notification("Nivea: unsupported NFF slot limit.")
        Return
    EndIf
    ReferenceAlias memberSlot = controller.SearchAlias(speaker, 1)
    If memberSlot
        Debug.Trace("[Niv022] RECRUIT_001 STOP already managed by NFF", 0)
        Debug.Notification("Nivea: check NFF follower status.")
        Return
    EndIf
    ReferenceAlias vacancy = controller.SearchAlias(speaker, 0)
    If !vacancy
        Debug.Trace("[Niv022] RECRUIT_001 STOP NFF capacity reached", 0)
        Debug.Notification("Nivea: no free NFF follower slot.")
        Return
    EndIf
    ObjectReference occupant = vacancy.GetReference()
    If occupant
        Debug.Trace("[Niv022] RECRUIT_001 STOP NFF vacancy occupied", 0)
        Debug.Notification("Nivea: no free NFF follower slot.")
        Return
    EndIf
    Debug.Trace("[Niv022] RECRUIT_001 NFF RecruitAction auto-slot", 0)
    controller.RecruitAction(speaker, 1, -1)
    memberSlot = controller.SearchAlias(speaker, 1)
    isMate = speaker.IsPlayerTeammate()
    rank = speaker.GetFactionRank(currentFaction)
    If !memberSlot
        Debug.Trace("[Niv022] RECRUIT_001 STOP no NFF member alias", 0)
        Debug.Notification("Nivea: check NFF follower status.")
        Return
    EndIf
    ObjectReference memberRef = memberSlot.GetReference()
    If memberRef != akSpeakerRef
        Debug.Trace("[Niv022] RECRUIT_001 STOP NFF member mismatch", 0)
        Debug.Notification("Nivea: check NFF follower status.")
        Return
    EndIf
    If !isMate
        Debug.Trace("[Niv022] RECRUIT_001 STOP not teammate", 0)
        Debug.Notification("Nivea: check NFF follower status.")
        Return
    EndIf
    If rank < 0
        Debug.Trace("[Niv022] RECRUIT_001 STOP current faction rank negative", 0)
        Debug.Notification("Nivea: check NFF follower status.")
        Return
    EndIf
    If stageNow < 20
        Bool recorded = owner.SetStage(20)
        If !recorded
            Debug.Trace("[Niv022] RECRUIT_001 STOP stage 20 not recorded", 0)
            Debug.Notification("Nivea: check quest stage.")
            Return
        EndIf
        Debug.Trace("[Niv022] RECRUIT_001 wrote stage 20", 0)
    EndIf
    Debug.Trace("[Niv022] RECRUIT_001 done", 0)
EndFunction

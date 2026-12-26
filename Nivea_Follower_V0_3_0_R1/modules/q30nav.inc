; Native journal targets, evaluated only when Q30Journal publishes or restores a goal.
; This field can only receive the result of our own XMarker creation.
ObjectReference q30Beacon
; FUNCTIONS
Bool Function Q30OwnBeacon()
    Return q30Beacon && q30Beacon.GetFormID() < 0 && q30Beacon.GetBaseObject() == Game.GetForm(0x3B)
EndFunction

Bool Function Q30BeaconAtShore()
    Return q30Beacon.GetWorldSpace() == Game.GetForm(0x3C) && Math.Abs(q30Beacon.GetPositionX() - 24682.667) < 4.0 && Math.Abs(q30Beacon.GetPositionY() - 109546.667) < 4.0 && Math.Abs(q30Beacon.GetPositionZ() + 13807.667) < 4.0
EndFunction

Function Q30RetireBeacon()
    ReferenceAlias coast = q30Quest.GetAlias(3) as ReferenceAlias
    If coast && q30Beacon && coast.GetReference() == q30Beacon
        coast.Clear()
    EndIf
    If Q30OwnBeacon()
        q30Beacon.DisableNoWait(False)
        q30Beacon.Delete()
    EndIf
    q30Beacon = None
EndFunction

Function Q30CoastTarget(ReferenceAlias coast)
    ObjectReference occupied = coast.GetReference()
    If occupied && occupied != q30Beacon
        Return
    EndIf
    If !q30Beacon
        ; Create at a loaded reference. No persistent cell edits, no actor movement.
        ObjectReference origin = Game.GetForm(0xC2EEB) as ObjectReference
        Form pin = Game.GetForm(0x3B)
        If !origin || !pin || origin.GetWorldSpace() != Game.GetForm(0x3C) || !hero
            Return
        EndIf
        q30Beacon = hero.PlaceAtMe(pin, 1, False, False)
        If !Q30OwnBeacon()
            q30Beacon = None
            Return
        EndIf
        ; Offset from an exterior reference, independent of the current room and camera.
        q30Beacon.MoveTo(origin, 24682.667 - origin.GetPositionX(), 109546.667 - origin.GetPositionY(), -13807.667 - origin.GetPositionZ(), False)
    EndIf
    If !Q30OwnBeacon() || !Q30BeaconAtShore()
        ; Never show a marker left at the player, or move someone else's reference.
        Q30RetireBeacon()
        Return
    EndIf
    If !occupied
        coast.ForceRefTo(q30Beacon)
    EndIf
EndFunction

Function Q30Guide(Int goal)
    Int slot = 0
    Int targetId = 0
    If goal == 109 || goal == 46
        targetId = 0x1A6F4
    ElseIf goal == 14 || goal == 128 || goal == 156
        slot = 1
        targetId = 0x31805
    ElseIf goal == 23
        slot = 2
        targetId = 0xC2EEB
    ElseIf goal == 123 || goal == 33
        slot = 3
    Else
        Return
    EndIf
    ReferenceAlias waypoint = q30Quest.GetAlias(slot) as ReferenceAlias
    If !waypoint
        Return
    EndIf
    If slot == 3
        Q30CoastTarget(waypoint)
    ElseIf !waypoint.GetReference()
        ; Forced aliases normally fill at start. Recover an empty slot on an older journal.
        ObjectReference destination = Game.GetForm(targetId) as ObjectReference
        If destination
            waypoint.ForceRefTo(destination)
        EndIf
    EndIf
EndFunction

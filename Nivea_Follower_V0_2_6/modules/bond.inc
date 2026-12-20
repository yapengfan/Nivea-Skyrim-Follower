Int b6Points
Int b6Level
Int b6Travel
Int b6Paid
Int b6Battles
Int b6LastFight = -300
Int b6LastTalk = -300
Int b6Story = -1
Int b6BattleTicks
Int b6Places
Int b6Index
Int b6NextPlace
Int b6BondChoices
Int b6Together
Int b6LastPlaceDay
Int b6PlaceToday
Float b6X
Float b6Y
Float b6LastTime
Bool b6Sample
Bool b6WasFighting
Location[] b6Log
GlobalVariable b6StageDisplay
GlobalVariable b6PointsDisplay
; FUNCTIONS
Function BondInit()
    If !b6Log
        b6Log = new Location[64]
    EndIf
    b6StageDisplay = Game.GetFormFromFile(0xC06, "NiveaFollower.esp") as GlobalVariable
    b6PointsDisplay = Game.GetFormFromFile(0xC07, "NiveaFollower.esp") as GlobalVariable
    BondBreak()
    BondSync()
EndFunction

Function BondBreak()
    b6Sample = False
    b6BattleTicks = 0
    b6WasFighting = False
EndFunction

Int Function GetBondStage()
    Return b6Level
EndFunction

Int Function GetBondPoints()
    Return b6Points
EndFunction

Function BondSync()
    If b6Level < 1 && Member()
        b6Level = 1
    EndIf
    If b6Level >= 1 && b6Level < 2 && b6Points >= tuneFriend && b6Travel >= tuneFriendTime && (b6Places >= 2 || b6Battles > 0 || b6BondChoices >= 1)
        b6Level = 2
    EndIf
    If b6Level == 2 && b6Points >= tuneTrust && b6Travel >= tuneTrustTime && b6Battles >= 2 && (b6BondChoices >= 2 || b6Places >= 5)
        b6Level = 3
    EndIf
    If b6StageDisplay && b6StageDisplay.GetValue() != b6Level
        b6StageDisplay.SetValue(b6Level as Float)
    EndIf
    If b6PointsDisplay && b6PointsDisplay.GetValue() != b6Points
        b6PointsDisplay.SetValue(b6Points as Float)
    EndIf
EndFunction

; One award per ascending narrative milestone. Cannot bypass travel prerequisites.
Bool Function RecordStoryMilestone(Int chapter)
    If chapter <= b6Story || chapter < 0 || chapter > 999 || !Together()
        Return False
    EndIf
    b6Story = chapter
    b6Points += tuneStory
    BondSync()
    Return True
EndFunction

Function BondTalk(Int n)
    If ParentLine(n)
        b6BondChoices += 1
        b6Points += tuneAnswer
    ElseIf FollowLine(n)
        b6Points += tuneEcho
    ElseIf n > 0 && n <= 12 && clock - b6LastTalk >= tuneTalkGap && b6Together >= 45
        b6LastTalk = clock
        b6Together = 0
        b6Points += 1
    EndIf
    BondSync()
EndFunction

Function BondTick()
    If b6Level == 0
        BondSync()
    EndIf
    If !Near() || niv.GetActorValue("WaitingForPlayer") >= 0.5 || Utility.IsInMenuMode() || UI.IsMenuOpen("Dialogue Menu") || !Game.IsMovementControlsEnabled() || niv.GetCurrentScene() || hero.GetCurrentScene()
        BondBreak()
        Return
    EndIf
    If hero.IsInCombat() && niv.IsInCombat() && !hero.IsHostileToActor(niv)
        b6BattleTicks += tickStep
        b6WasFighting = True
    ElseIf b6WasFighting && !hero.IsInCombat() && !niv.IsInCombat()
        If b6BattleTicks >= 4 && clock - b6LastFight >= tuneBattleGap && !niv.IsDead() && !hero.IsDead()
            b6LastFight = clock
            b6Battles += 1
            b6Points += tuneBattle
            BondSync()
        EndIf
        b6BattleTicks = 0
        b6WasFighting = False
    EndIf
    Float x = hero.GetPositionX()
    Float y = hero.GetPositionY()
    Float now = Utility.GetCurrentGameTime()
    Float dx = x - b6X
    Float dy = y - b6Y
    Float d = dx * dx + dy * dy
    ; Reject stationary waiting, clock jumps, cell/fast-travel teleports and cutscenes.
    If b6Sample && d >= 1600.0 && d < 2500000.0 && now >= b6LastTime && now - b6LastTime < 0.003 && !hero.IsInCombat() && !niv.IsInCombat() && !hero.IsSwimming()
        b6Travel += tickStep
        b6Together += tickStep
        If b6Travel - b6Paid >= tuneTravelStep
            b6Paid += tuneTravelStep
            b6Points += 1
            BondSync()
        EndIf
        If b6Travel >= b6NextPlace
            Location place = hero.GetCurrentLocation()
            If place && place == niv.GetCurrentLocation() && b6Log.Find(place) < 0
                If b6LastPlaceDay != Today()
                    b6LastPlaceDay = Today()
                    b6PlaceToday = 0
                EndIf
                b6Log[b6Index] = place
                b6Index = (b6Index + 1) % 64
                If b6PlaceToday < tunePlaceCap
                    b6Places += 1
                    b6Points += tunePlace
                    b6PlaceToday += 1
                    BondSync()
                EndIf
                b6NextPlace = b6Travel + 45
            EndIf
        EndIf
    EndIf
    b6Sample = True
    b6X = x
    b6Y = y
    b6LastTime = now
EndFunction

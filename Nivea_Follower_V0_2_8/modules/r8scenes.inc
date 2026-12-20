; R01. Scene evidence only. The route machine owns all decisions and native claims.
; Retained across loads: conversation boundaries, commitments and completed date anchor.
Int s8Conversation
Int s8ThinkTalk = -1
Int s8FirstTalk = -1
Int s8DateTalk = -1
Int s8PairDay
Int s8DateDay
Int s8AskDay
Int s8VowDay
Int s8MarriageDay
Int s8DateKind
Int s8LoveAt = -999
Cell s8DateRoom
WorldSpace s8DateWorld
Float s8DateX
Float s8DateY
Bool s8DateLeft
; Transient observation. Clock deadlines share the R1 non-paused clock.
Cell s8LastRoom
Bool s8LastInside
Int s8QuietFrom
Int s8SnowUntil
Int s8SnowMark
Int s8FireUntil
Int s8Matched
Int s8StepUntil
Int s8Foot
Int s8ForkUntil
Int s8DoorUntil
Int s8ReadUntil
Int s8BookD1
Int s8BookD2
Int s8CraftUntil
Cell s8CraftRoom
Cell s8BookRoom
Cell s8ReadRoom
Cell s8SleepRoom
Cell s8WakeRoom
Float s8SleepDate
Int s8WakeDay
Int s8WakeUntil
Bool s8BedShared
Bool s8BedNow
ObjectReference s8Bed
ObjectReference s8Shelf
Int s8Sorted
Int s8Before
Int s8SideStart
Int s8SideUntil
Cell s8SideRoom
Int s8Trade
Bool s8Talk
Int s8SeatUntil
Cell s8SeatRoom
Bool s8SeatHeld
; Cache an audience sample for a single menu refresh, never across map, dialog or tick boundaries.
Float s8AudienceUntil
Cell s8AudienceRoom
Bool s8Audience
Bool s8Public
Actor s8Jala
Actor s8Evette
Actor s8Hillevi
; FUNCTIONS
Function R8SceneInit()
    s8Jala = Game.GetForm(0x198AF) as Actor
    s8Evette = Game.GetForm(0x198B3) as Actor
    s8Hillevi = Game.GetForm(0x1B12E) as Actor
    s8Conversation += 1
    R8SceneReset()
EndFunction

Function R8SceneReset()
    s8LastRoom = None
    s8AudienceRoom = None
    s8LastInside = False
    s8QuietFrom = 0
    s8SnowUntil = 0
    s8FireUntil = 0
    s8Matched = 0
    s8StepUntil = 0
    s8Foot = 0
    s8ForkUntil = 0
    s8DoorUntil = 0
    s8ReadUntil = 0
    s8ReadRoom = None
    s8BookRoom = None
    s8CraftUntil = 0
    s8CraftRoom = None
    s8SleepRoom = None
    s8WakeRoom = None
    s8WakeDay = 0
    s8WakeUntil = 0
    s8BedShared = False
    s8BedNow = False
    s8Bed = None
    s8Shelf = None
    s8Sorted = 0
    s8SideStart = 0
    s8SideUntil = 0
    s8SideRoom = None
    s8Trade = 0
    s8Talk = False
    s8SeatUntil = 0
    s8SeatHeld = False
    s8SeatRoom = None
EndFunction

Function R8SceneAway()
    If s8LastRoom || s8Talk || s8SleepRoom || s8SideStart || s8ReadRoom || s8CraftRoom || s8WakeRoom
        s8Conversation += 1
        R8SceneReset()
    EndIf
EndFunction

Bool Function S8Present()
    If !hero || !niv || !hero.Is3DLoaded() || !niv.Is3DLoaded() || hero.IsDead() || niv.IsDead() || niv.IsDisabled() || niv.IsHostileToActor(hero) || hero.IsHostileToActor(niv) || hero.GetDistance(niv) > 450.0
        Return False
    EndIf
    If hero.GetParentCell() != niv.GetParentCell() && (hero.IsInInterior() || niv.IsInInterior() || hero.GetWorldSpace() != niv.GetWorldSpace())
        Return False
    EndIf
    Return (Member() && niv.GetActorValue("WaitingForPlayer") < 0.5) || (R8Spouse() && N8Home()) || R8WeddingVisit()
EndFunction

Bool Function S8Rest()
    Return Lodging() || (R8Spouse() && N8Home()) || AtFire()
EndFunction

Bool Function S8Night()
    Float h = Hour()
    Return h >= 19.0 || h < 5.0
EndFunction

Bool Function S8Day()
    Float h = Hour()
    Return h >= 7.0 && h < 18.0
EndFunction

Bool Function S8Vendor(Actor who)
    Return who && (who == s8Jala || who == s8Evette || who == s8Hillevi) && !who.GetCurrentScene() && !who.GetDialogueTarget() && !who.IsInDialogueWithPlayer() && !who.IsHostileToActor(hero) && !who.IsInCombat() && !who.IsPlayerTeammate() && PO3_SKSEFunctions.GetOffersServices(who)
EndFunction

Bool Function S8NoListeners()
    Float now = Utility.GetCurrentRealTime()
    Cell here = hero.GetParentCell()
    If s8AudienceRoom == here && now < s8AudienceUntil && now >= s8AudienceUntil - 0.25
        Return s8Audience
    EndIf
    s8AudienceRoom = here
    s8AudienceUntil = now + 0.25
    s8Public = False
    s8Audience = False
    ObjectReference[] around = PO3_SKSEFunctions.FindAllReferencesOfFormType(hero, 62, 860.0)
    If !around || !around.Length
        around = PO3_SKSEFunctions.FindAllReferencesOfFormType(hero, 43, 860.0)
    EndIf
    Int i = around.Length
    Bool found = False
    While i > 0
        i -= 1
        Actor a = around[i] as Actor
        If a == niv
            found = True
        ElseIf a && a != hero && !a.IsDead() && !a.IsDisabled() && a.Is3DLoaded() && a.GetSleepState() != 3
            If a.IsPlayerTeammate() || a.GetDistance(hero) < 365.0 || a.GetDistance(niv) < 365.0
                If S8Vendor(a)
                    s8Public = True
                Else
                    Return False
                EndIf
            EndIf
        EndIf
    EndWhile
    s8Audience = found
    Return found
EndFunction

Bool Function R8Private()
    If !S8Present() || !Calm(hero) || !Calm(niv) || hero.IsTrespassing() || hero.IsOnMount() || niv.IsOnMount() || hero.IsBleedingOut() || niv.IsBleedingOut() || !niv.HasLOS(hero) || !hero.HasLOS(niv)
        Return False
    EndIf
    ObjectReference target = Game.GetDialogueTarget()
    If target && target != niv || hero.GetDialogueTarget() && hero.GetDialogueTarget() != niv || niv.GetDialogueTarget() && niv.GetDialogueTarget() != hero
        Return False
    EndIf
    If UI.IsMenuOpen("Dialogue Menu")
        If target != niv && hero.GetDialogueTarget() != niv && !niv.IsInDialogueWithPlayer()
            Return False
        EndIf
    ElseIf Utility.IsInMenuMode() || !Game.IsMovementControlsEnabled() || !Game.IsActivateControlsEnabled()
        Return False
    EndIf
    If UI.IsMenuOpen("Book Menu") || UI.IsMenuOpen("BarterMenu") || UI.IsMenuOpen("Crafting Menu") || UI.IsMenuOpen("ContainerMenu") || UI.IsMenuOpen("InventoryMenu") || UI.IsMenuOpen("Sleep/Wait Menu") || UI.IsMenuOpen("MapMenu") || UI.IsMenuOpen("Loading Menu") || UI.IsMenuOpen("Training Menu") || UI.IsMenuOpen("Lockpicking Menu") || Music()
        Return False
    EndIf
    Return S8NoListeners()
EndFunction

Bool Function S8BothSit()
    If hero.GetSitState() == 3 && niv.GetSitState() == 3
        Return True
    EndIf
    Return s8Talk && s8SeatHeld && s8SeatRoom == hero.GetParentCell() && s8SeatUntil > clock && UI.IsMenuOpen("Dialogue Menu") && hero.GetDistance(niv) < 350.0
EndFunction

Bool Function S8Apart()
    Return S8BothSit() && hero.GetDistance(niv) >= 135.0 && hero.GetDistance(niv) < 345.0
EndFunction

Bool Function S8NightStop()
    Return S8Night() && Member() && !w6Moving(hero) && !w6Moving(niv) && AtInn() && d6PaidCell == hero.GetParentCell() && d6InnUntil >= Today() && (Hour() < 5.0 || d6InnUntil > Today())
EndFunction

; The two chosen Skyrim.esm cells are on RiverWaterFlowNE at Z=-250.
; Only accept their low bank, near the placed riverbed boulders on both sight lines.
Bool Function S8Bank()
    If !S8Day() || hero.GetWorldSpace() != p6Tamriel || hero.IsInInterior() || !w6Still() || w6Bridge() || hero.IsSwimming() || niv.IsSwimming()
        Return False
    EndIf
    Float x = hero.GetPositionX()
    Float y = hero.GetPositionY()
    Float z = hero.GetPositionZ()
    Int baseID = 0
    If Math.Abs(x - 14061.0) < 470.0 && Math.Abs(y + 47273.0) < 470.0
        baseID = 0xA2967
    ElseIf Math.Abs(x - 15007.0) < 470.0 && Math.Abs(y + 44029.0) < 470.0
        baseID = 0x58EFB
    EndIf
    If !baseID
        Return False
    EndIf
    Float water = hero.GetParentCell().GetActualWaterLevel()
    If Math.Abs(water + 250.0) > 24.0 || z < water - 12.0 || z > water + 120.0 || Math.Abs(niv.GetPositionZ() - water) > 150.0
        Return False
    EndIf
    ObjectReference marker = w6Find(baseID, 440.0)
    Return marker && hero.HasLOS(marker) && niv.HasLOS(marker) && niv.GetDistance(marker) < 590.0
EndFunction

Bool Function S8Market()
    Float h = Hour()
    If h < 8.0 || h >= 18.0 || hero.IsInInterior() || !w6Still() || !p6Peace() || UI.IsMenuOpen("BarterMenu")
        Return False
    EndIf
    WorldSpace ws = hero.GetWorldSpace()
    Bool open = False
    If ws == Game.GetForm(0x37EDF)
        open = (S8Vendor(s8Jala) && p6Present(s8Jala, 640.0) || S8Vendor(s8Evette) && p6Present(s8Evette, 640.0)) && NearbyBase(0x64B87, 455.0)
    ElseIf ws == Game.GetForm(0x1691D)
        open = S8Vendor(s8Hillevi) && p6Present(s8Hillevi, 570.0) && (NearbyBase(0xF3C72, 440.0) || NearbyBase(0xF3C73, 440.0))
    EndIf
    If !open
        Return False
    EndIf
    ObjectReference apple = w6Find(0x64B2E, 325.0)
    If !apple
        apple = w6Find(0x64B2F, 325.0)
    EndIf
    Return apple && hero.HasLOS(apple) && niv.HasLOS(apple)
EndFunction

Bool Function S8TableBase(Int id)
    Return id == 0x24CB9 || id == 0x2F239 || id == 0x2EC1F || id == 0x8C4B1 || id == 0xC1113 || id == 0xC1114 || id == 0xC29DE || id == 0xD4A2C || id == 0xE2604 || id == 0xDEE3C || id == 0xE29F4 || id == 0xC4D58 || id == 0xC57AA || id == 0xC29E0
EndFunction

Bool Function S8Cup(Int id)
    Return id == 0x319E3 || id == 0xB9BDC || id == 0xB9BDA || id == 0x98621 || id == 0x98620 || id == 0xF08F8 || id == 0xF08F9
EndFunction

Bool Function S8TableItems(ObjectReference table, Int count, Bool meal)
    Int category = 32
    If meal
        category = 46
    EndIf
    ObjectReference[] items = PO3_SKSEFunctions.FindAllReferencesOfFormType(table, category, 137.0)
    Int i = items.Length
    While i > 0
        i -= 1
        ObjectReference item = items[i]
        If w6Live(item) && item.GetBaseObject()
            Float dz = item.GetPositionZ() - table.GetPositionZ()
            If dz >= 22.0 && dz <= 87.0 && ((meal && Soup(item.GetBaseObject())) || (!meal && S8Cup(item.GetBaseObject().GetFormID())))
                count -= 1
                If count <= 0
                    Return True
                EndIf
            EndIf
        EndIf
    EndWhile
    Return False
EndFunction

Bool Function S8Table(Int count, Bool meal)
    If !meal && (!AtInn() || !S8BothSit())
        Return False
    EndIf
    ObjectReference[] tables = PO3_SKSEFunctions.FindAllReferencesOfFormType(hero, 34, 240.0)
    Int i = tables.Length
    While i > 0
        i -= 1
        ObjectReference table = tables[i]
        If w6Live(table) && table.GetBaseObject() && S8TableBase(table.GetBaseObject().GetFormID()) && niv.GetDistance(table) < 250.0 && S8TableItems(table, count, meal)
            Return True
        EndIf
    EndWhile
    Return False
EndFunction


; Keep the actual bed reference. Waiting or sleeping in another bed is insufficient.
Bool Function S8SharedBed(ObjectReference bed)
    If !bed || !bed.GetBaseObject() || bed != niv.GetFurnitureReference() || niv.GetSleepState() != 3 || !w6Live(bed) || !bed.IsFurnitureInUse(False) || bed.GetDistance(hero) > 205.0
        Return False
    EndIf
    Int id = bed.GetBaseObject().GetFormID()
    Return id == 0x3B6E8 || id == 0x6B3D3 || id == 0xC2A0E || id == 0x21376 || id == 0x42AC7 || id == 0x66023
EndFunction

Function R8SceneSleepStart(Float start)
    s8SleepRoom = None
    s8WakeRoom = None
    s8WakeDay = 0
    s8WakeUntil = 0
    s8BedShared = False
    s8BedNow = False
    If !S8Present() || !hero.IsInInterior() || !S8Rest() || hero.IsInCombat() || niv.IsInCombat()
        Return
    EndIf
    s8SleepRoom = hero.GetParentCell()
    s8SleepDate = start
    ObjectReference usingBed = hero.GetFurnitureReference()
    If !usingBed
        usingBed = Game.GetCurrentCrosshairRef()
    EndIf
    If !usingBed
        usingBed = s8Bed
    EndIf
    s8BedNow = R8Spouse() && N8Home() && S8SharedBed(usingBed)
EndFunction

Function R8SceneSleepStop(Bool aborted)
    Cell slept = s8SleepRoom
    s8SleepRoom = None
    s8Bed = None
    Float now = Utility.GetCurrentGameTime()
    If aborted || !slept || slept != hero.GetParentCell() || !S8Present() || now - s8SleepDate < 0.125 || now - s8SleepDate > 0.625
        Return
    EndIf
    Float h = Hour()
    Float hStart = (s8SleepDate - (s8SleepDate as Int)) * 24.0
    If h < 5.0 || h >= 10.0 || (hStart < 17.0 && hStart >= 5.0)
        Return
    EndIf
    s8WakeRoom = slept
    s8WakeDay = Today()
    s8WakeUntil = clock + 180
    s8BedShared = s8BedNow && R8Spouse() && N8Home()
EndFunction

Function R8SceneRead(Book item)
    If !item || !UI.IsMenuOpen("Book Menu") || !S8Present() || !S8Rest() || item.GetSpell() || !item.HasKeyword(Game.GetForm(0x937A2) as Keyword) || hero.GetItemCount(item) < 1 || S7QuestItem(item)
        Return
    EndIf
    Int id = item.GetFormID()
    If id == 0xF456D || id == 0xEB090 || id == 0xEF53E || id == 0xED607 || id == 0xED605 || id == 0xED604 || id == 0xED030 || id == 0xED02E
        s8BookRoom = hero.GetParentCell()
        s8BookD1 = Heard(13) + Heard(15)
        s8BookD2 = D2Heard(176) + D2Heard(179)
    EndIf
EndFunction

Function R8SceneCraft(ObjectReference bench, Form item)
    If !bench || !item || !bench.GetBaseObject() || !S8Present() || !R8Spouse() || !N8Home() || bench.GetParentCell() != hero.GetParentCell() || bench.GetDistance(niv) > 500.0
        Return
    EndIf
    Form base = bench.GetBaseObject()
    If base.HasKeyword(Game.GetForm(0x88105) as Keyword) || base.HasKeyword(Game.GetForm(0xADB78) as Keyword) || base.HasKeyword(Game.GetForm(0x88108) as Keyword) || base == Game.GetForm(0xBAD0D) || base == Game.GetForm(0xD5501) || base == Game.GetForm(0xCAE0B)
        s8CraftRoom = hero.GetParentCell()
        s8CraftUntil = clock + 50
    EndIf
EndFunction

Function R8SceneMenu(String menu, Bool opening)
    s8AudienceRoom = None
    If menu == "Dialogue Menu"
        If opening
            s8Talk = Game.GetDialogueTarget() == niv || hero.GetDialogueTarget() == niv || niv.IsInDialogueWithPlayer()
            If s8Talk
                s8SeatHeld = s8SeatRoom == hero.GetParentCell() && s8SeatUntil >= clock && s8SeatRoom != None
                If s8SeatHeld
                    s8SeatUntil = clock + 35
                EndIf
            EndIf
        Else
            s8Conversation += 1
            s8Talk = False
            s8SeatHeld = False
        EndIf
        Return
    ElseIf menu == "Loading Menu" && opening
        s8BookRoom = None
        s8ReadUntil = 0
        s8CraftUntil = 0
        s8WakeUntil = 0
        s8SeatUntil = 0
        s8SideUntil = 0
        s8Sorted = 0
        s8Bed = None
        s8Shelf = None
        Return
    ElseIf menu == "Sleep/Wait Menu" && opening
        s8Bed = Game.GetCurrentCrosshairRef()
        s8WakeUntil = 0
        s8SideUntil = 0
        s8CraftUntil = 0
        s8ReadUntil = 0
        Return
    ElseIf menu == "BarterMenu" && opening
        s8Trade = 1
        Return
    EndIf
    If !S8Present()
        Return
    EndIf
    ; A new activity is a new event, even before the item callback arrives.
    If menu == "Book Menu" && opening
        s8BookRoom = None
        s8ReadRoom = None
        s8ReadUntil = 0
        If s8SideStart == 88
            s8SideUntil = 0
        EndIf
    ElseIf menu == "Book Menu" && !opening
        If s8BookRoom == hero.GetParentCell() && s8BookRoom
            s8ReadRoom = s8BookRoom
            s8ReadUntil = clock + 75
        EndIf
        s8BookRoom = None
    ElseIf menu == "Crafting Menu" && opening
        s8CraftUntil = 0
        s8CraftRoom = None
        If s8SideStart == 99
            s8SideUntil = 0
        EndIf
    ElseIf menu == "ContainerMenu"
        If opening
            s8Shelf = None
            s8Sorted = 0
            If s8SideStart == 105
                s8SideUntil = 0
            EndIf
            If R8Spouse() && N8Home()
                ObjectReference shelf = PO3_SKSEFunctions.GetMenuContainer()
                If shelf && shelf.GetBaseObject() == Game.GetForm(0xDC9E7) && shelf.GetDistance(hero) < 270.0
                    s8Shelf = shelf
                    s8Before = shelf.GetNumItems()
                EndIf
            EndIf
        ElseIf s8Shelf
            If s8Before != s8Shelf.GetNumItems() && N8Home() && s8Shelf.GetDistance(hero) < 270.0
                s8Sorted = clock + 55
            EndIf
            s8Shelf = None
        EndIf
    EndIf
EndFunction

Function R8SceneCommit(Int edge)
    If edge == 10 || edge == 11 || edge == 15
        s8PairDay = Today()
        s8LoveAt = clock
        s8WakeUntil = 0
    ElseIf edge == 12
        s8ThinkTalk = s8Conversation
    ElseIf edge == 20 || edge == 21 || edge == 22
        s8FirstTalk = s8Conversation
    ElseIf edge >= 24 && edge <= 32
        s8DateKind = 0
        s8DateRoom = None
        s8DateWorld = None
        s8DateDay = 0
        s8DateLeft = False
        s8DateTalk = -1
    ElseIf edge == 34 || edge == 35 || edge == 37 || edge == 38 || edge == 40 || edge == 41
        s8DateKind = (edge - 34) / 3 + 1
        s8DateRoom = hero.GetParentCell()
        s8DateWorld = hero.GetWorldSpace()
        s8DateX = hero.GetPositionX()
        s8DateY = hero.GetPositionY()
        s8DateDay = Today()
        s8DateTalk = s8Conversation
        s8DateLeft = False
        s8Trade = 0
    ElseIf edge == 43 || edge == 44 || edge == 48 || edge == 49 || edge == 51 || edge == 55 || edge == 65
        s8AskDay = Today()
        If edge == 43 || edge == 44
            s8LoveAt = clock
        EndIf
    ElseIf edge == 59
        s8MarriageDay = Today()
    ElseIf edge == 70 || edge == 71
        s8VowDay = Today()
    ElseIf edge == 81
        s8LoveAt = clock
    EndIf
    If edge == 76 || edge == 82 || edge == 85 || edge == 88 || edge == 96 || edge == 99 || edge == 102 || edge == 105
        s8SideStart = edge
        s8SideRoom = hero.GetParentCell()
        s8SideUntil = clock + 90
    ElseIf edge > 75 && edge < 108
        s8SideStart = 0
        s8SideRoom = None
        s8SideUntil = 0
    EndIf
EndFunction

Bool Function S8Departed()
    If !s8DateRoom
        Return False
    EndIf
    If s8DateKind == 3
        Return s8DateRoom != hero.GetParentCell()
    EndIf
    If hero.IsInInterior() || s8DateWorld != hero.GetWorldSpace()
        Return True
    EndIf
    Float dx = hero.GetPositionX() - s8DateX
    Float dy = hero.GetPositionY() - s8DateY
    Return dx * dx + dy * dy >= 810000.0
EndFunction

Function S8Door()
    If Hour() >= 17.0 && Hour() < 22.0 && (Lodging() || (R8Spouse() && N8Home())) && !hero.IsOnMount()
        ObjectReference[] doors = PO3_SKSEFunctions.FindAllReferencesOfFormType(hero, 29, 260.0)
        Int j = doors.Length
        While j > 0
            j -= 1
            ObjectReference door = doors[j]
            If w6Live(door) && !door.IsLocked() && Math.Abs(hero.GetHeadingAngle(door)) < 70.0
                ObjectReference dest = PO3_SKSEFunctions.GetDoorDestination(door)
                If dest && !dest.IsInInterior()
                    s8DoorUntil = clock + 12
                    Return
                EndIf
            EndIf
        EndWhile
    EndIf
EndFunction

Function S8Movement()
    If hero.IsOnMount() || niv.IsOnMount() || hero.IsSneaking() || niv.IsSneaking()
        s8Foot = 0
        s8Matched = 0
        Return
    EndIf
    If w6Moving(hero)
        If !hero.IsRunning() && !hero.IsSprinting() && w6Moving(niv) && !niv.IsRunning() && !niv.IsSprinting()
            s8Foot = clock + 12
            Float angle = Math.Abs(hero.GetHeadingAngle(niv))
            If angle >= 50.0 && angle < 130.0 && hero.GetDistance(niv) < 245.0
                s8Matched += 2
            Else
                s8Matched = 0
            EndIf
        Else
            s8Matched = 0
        EndIf
    Else
        If s8Matched >= 6 && s8Foot > clock && D2Heard(174) && D2Heard(174) < Today()
            s8StepUntil = clock + 14
        EndIf
        If s8Foot > clock && AtFork()
            s8ForkUntil = clock + 16
        EndIf
        s8Matched = 0
    EndIf
EndFunction

Function R8SceneTick()
    s8AudienceRoom = None
    If !S8Present()
        Return
    EndIf
    If !s8MarriageDay && R8Spouse()
        ; Start timing future walks for an existing spouse. Do not invent a recent wedding.
        s8MarriageDay = Today()
    EndIf
    If hero.IsInCombat() || niv.IsInCombat() || hero.IsAlerted() || niv.IsAlerted()
        s8QuietFrom = clock + 30
        s8StepUntil = 0
        s8SideUntil = 0
        s8ReadUntil = 0
        s8CraftUntil = 0
        s8WakeUntil = 0
        s8Matched = 0
        Return
    EndIf
    If UI.IsMenuOpen("Dialogue Menu") || Utility.IsInMenuMode()
        Return
    EndIf
    Cell room = hero.GetParentCell()
    Bool inside = hero.IsInInterior()
    If s8LastRoom != room
        If s8LastRoom && !s8LastInside && inside && s8SnowUntil > clock && s8SnowMark && s8SnowMark == D2Heard(193)
            s8FireUntil = clock + 75
        ElseIf s8LastRoom && (s8LastInside || inside)
            s8FireUntil = 0
        EndIf
        If inside || s8LastInside
            s8ForkUntil = 0
            s8DoorUntil = 0
            s8StepUntil = 0
            s8SeatUntil = 0
            s8Sorted = 0
        EndIf
        s8LastRoom = room
        s8LastInside = inside
    EndIf
    If s8DateRoom && !s8DateLeft && S8Departed()
        s8DateLeft = True
    EndIf
    If hero.GetSitState() == 3 && niv.GetSitState() == 3
        s8SeatRoom = room
        s8SeatUntil = clock + 5
    EndIf
    If inside
        S8Door()
    Else
        If w6Class(Weather.GetCurrentWeather()) == 3
            s8SnowUntil = clock + 14
            s8SnowMark = D2Heard(193)
        EndIf
        S8Movement()
        If s8Trade && (hero.GetWorldSpace() != Game.GetForm(0x37EDF) && hero.GetWorldSpace() != Game.GetForm(0x1691D) || !NearbyBase(0x64B87, 780.0) && !NearbyBase(0xF3C72, 780.0) && !NearbyBase(0xF3C73, 780.0))
            s8Trade = 0
        EndIf
    EndIf
EndFunction


Bool Function S8Morning()
    Return s8WakeDay == Today() && s8WakeUntil > clock && s8WakeRoom == hero.GetParentCell() && Hour() >= 5.0 && Hour() < 10.0 && S8Rest()
EndFunction

Bool Function S8BookTime(Bool s8PendingRead)
    If !s8ReadRoom || s8ReadRoom != hero.GetParentCell() || (s8ReadUntil <= clock && !s8PendingRead) || !S8Rest() || UI.IsMenuOpen("Book Menu")
        Return False
    EndIf
    If s8BookD1 != Heard(13) + Heard(15) || s8BookD2 != D2Heard(176) + D2Heard(179)
        Return False
    EndIf
    Return request != 13 && request != 15 && request != 1176 && request != 1179 && opened != 13 && opened != 1176 && d2TalkSlot != 211
EndFunction

Bool Function S8MatchedParent(Int edge)
    Int first = 0
    If edge == 77 || edge == 78
        first = 76
    ElseIf edge == 83 || edge == 84
        first = 82
    ElseIf edge == 86 || edge == 87
        first = 85
    ElseIf edge == 89 || edge == 90
        first = 88
    ElseIf edge == 97 || edge == 98
        first = 96
    ElseIf edge == 100 || edge == 101
        first = 99
    ElseIf edge == 103 || edge == 104
        first = 102
    ElseIf edge == 106 || edge == 107
        first = 105
    Else
        Return True
    EndIf
    Return first == s8SideStart && s8SideRoom == hero.GetParentCell() && s8SideUntil > clock
EndFunction

Bool Function S8ReplyWindow(Int edge)
    Return s8SideStart == edge && s8SideUntil > clock && s8SideRoom == hero.GetParentCell()
EndFunction

; Called after R8Private for spoken custom routes. 58..61 are native results.
Bool Function R8Scene(Int edge)
    If edge < 1 || edge > 113
        Return False
    ElseIf edge >= 58 && edge <= 61
        Return True
    ElseIf s8Public && (edge < 36 || edge > 38) && edge != 92
        ; A stall holder is part of a shopping scene, not a private confidant.
        Return False
    ElseIf edge == 1 || edge == 3 || edge == 5
        Return S8Night()
    ElseIf edge == 8
        Return S8Rest()
    ElseIf edge == 10
        Return S8Apart()
    ElseIf edge == 11
        Return !S8Apart()
    ElseIf edge == 13 || edge == 16
        Return S8NightStop()
    ElseIf edge == 14 || edge == 17
        Return !S8NightStop()
    ElseIf edge == 18
        Return s8ThinkTalk >= 0 && s8ThinkTalk != s8Conversation
    ElseIf edge == 19
        Return s8PairDay > 0 && Today() == s8PairDay + 1 && S8Morning() && s8QuietFrom <= clock
    ElseIf edge == 22
        Return s8PairDay > 0 && Today() > s8PairDay && (Today() > s8PairDay + 1 || Hour() >= 5.0) && !(Today() == s8PairDay + 1 && S8Morning()) && s8QuietFrom <= clock && w6Still()
    ElseIf edge == 23
        Return s8FirstTalk >= 0 && s8FirstTalk != s8Conversation
    ElseIf edge >= 33 && edge <= 35
        Return S8Bank()
    ElseIf edge >= 36 && edge <= 38
        Return S8Market()
    ElseIf edge >= 39 && edge <= 41
        Return S8Table(1, False)
    ElseIf edge == 42
        Return s8DateKind > 0 && s8DateTalk != s8Conversation && s8DateLeft && S8Departed()
    ElseIf edge == 45 || edge == 46 || edge == 52
        Return s8AskDay > 0 && Today() > s8AskDay && s8QuietFrom <= clock
    ElseIf edge >= 72 && edge <= 74
        Return s8VowDay > 0 && Today() > s8VowDay && s8QuietFrom <= clock && w6Still()
    ElseIf edge <= 80
        Return S8MatchedParent(edge)
    ElseIf !S8MatchedParent(edge)
        Return False
    ElseIf edge == 81
        Return clock - s8LoveAt >= 150 && s8QuietFrom <= clock
    ElseIf edge <= 84
        Return (edge != 82 || s8DoorUntil > clock || S8ReplyWindow(82)) && Hour() >= 17.0 && Hour() < 22.0 && (Lodging() || (R8Spouse() && N8Home())) && clock - s8LoveAt >= 90 && s8QuietFrom <= clock
    ElseIf edge <= 87
        Return Member() && (edge != 85 || s8ForkUntil > clock || S8ReplyWindow(85)) && AtFork() && w6Still() && !hero.IsOnMount() && !niv.IsOnMount()
    ElseIf edge <= 90
        Return S8BookTime(S8ReplyWindow(88))
    ElseIf edge == 91
        Return s8DateKind == 1 && s8DateDay > 0 && Today() > s8DateDay && s8DateLeft && S8Bank() && w6Pair()
    ElseIf edge == 92
        Return s8DateKind == 2 && s8DateLeft && !s8Trade && S8Market()
    ElseIf edge == 93
        Return s8DateKind == 3 && s8DateDay > 0 && Today() > s8DateDay && s8DateLeft && S8Table(2, False)
    ElseIf edge == 94
        Return s8FireUntil > clock && s8SnowMark == D2Heard(193) && s8SnowMark > 0 && AtFire() && hero.IsInInterior() && S8BothSit() && request != 1193 && request != 20
    ElseIf edge == 95
        Return s8StepUntil > clock && w6Still() && w6Pair() && D2Heard(174) && Today() > D2Heard(174)
    ElseIf edge <= 98
        Return AtInn() && !N8Home() && EmptySeat() && !Music() && w6Still()
    ElseIf edge <= 101
        Return s8CraftRoom && hero.GetParentCell() == s8CraftRoom && (edge != 99 || s8CraftUntil > clock || S8ReplyWindow(99)) && N8Home() && !hero.GetFurnitureReference() && !UI.IsMenuOpen("Crafting Menu") && Hour() >= 16.0 && Hour() < 20.0
    ElseIf edge <= 104
        Return (AtInn() || N8Home()) && request != 1181 && request != 1184 && request != 1185 && opened != 1181
    ElseIf edge <= 107
        Return (edge != 105 || s8Sorted > clock || S8ReplyWindow(105)) && N8Home() && w6Shelf()
    ElseIf edge == 108
        Return s8BedShared && N8Home() && S8Morning()
    ElseIf edge == 109
        Return s8VowDay > 0 && Today() > s8VowDay && !S7Live(140) && request != 1186 && N8Home() && S8Table(1, True)
    ElseIf edge == 110
        Return s8VowDay > 0 && s8QuietFrom <= clock && w6Still()
    ElseIf edge == 111
        Return S8BookTime(False) && (AtInn() || N8Home())
    ElseIf edge == 112
        Return N8Ring()
    EndIf
    Return s8MarriageDay > 0 && Today() > s8MarriageDay && clock - s8LoveAt >= 150 && S8Day() && w6Moving(hero) && !hero.IsRunning() && w6Moving(niv) && S7Road() && w6Pair()
EndFunction

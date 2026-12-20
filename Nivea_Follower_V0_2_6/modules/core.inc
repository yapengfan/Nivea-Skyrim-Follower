Actor hero
Actor niv
Actor far
Faction team
Quest baseQuest
GlobalVariable greeting
GlobalVariable chat
GlobalVariable bark
GlobalVariable reply
GlobalVariable quiet
Keyword innTag
Keyword houseTag
Cell palace
WorldSpace whiterun
Scene[] songs
Int[] lastDay
Float[] proof
Cell[] proofAt
Int clock
Int nextBark
Int lastAuto
Int lastHello
Int lastChat
Int firstTalk = -1
Int lastWait
Int request
Int expires
Int opened
Int until
Int line = -1
Int timeout
Int dayOfLine
Float startTime
Cell context
Cell lastCell
Cell lastSpoken
Cell lastHome
Cell readAt
Cell sleepAt
Float sleepStart
Float farTalk
Int farDay
Int seen
Int farExit
Int waitingSince = -1
Int wet
Int sneak
Int ticksHere
Bool wasMember
Bool wetBefore
Bool togetherSwimming
Bool interrupted
Bool working
Bool initialized
Bool wasLodging
Bool wasInside
Bool ready

Int[] d6Middle
Int d6NextSample
Int d6LastPlaceTime = -600
Int d6Tie
Int d6Manual
Float d6ManualAt
; FUNCTIONS
Event OnInit()
    If !initialized
        hero = Game.GetPlayer()
        niv = Game.GetFormFromFile(0x805, "NiveaFollower.esp") as Actor
        baseQuest = Game.GetFormFromFile(0x807, "NiveaFollower.esp") as Quest
        greeting = Game.GetFormFromFile(0xC01, "NiveaFollower.esp") as GlobalVariable
        chat = Game.GetFormFromFile(0xC02, "NiveaFollower.esp") as GlobalVariable
        bark = Game.GetFormFromFile(0xC03, "NiveaFollower.esp") as GlobalVariable
        reply = Game.GetFormFromFile(0xC04, "NiveaFollower.esp") as GlobalVariable
        quiet = Game.GetFormFromFile(0xC05, "NiveaFollower.esp") as GlobalVariable
        team = Game.GetForm(0x5C84E) as Faction
        far = Game.GetForm(0x1A67E) as Actor
        palace = Game.GetForm(0x165A3) as Cell
        whiterun = Game.GetForm(0x1A26F) as WorldSpace
        innTag = Game.GetForm(0x1CB87) as Keyword
        houseTag = Game.GetForm(0xFC1A3) as Keyword
        songs = new Scene[20]
        songs[0] = Game.GetForm(0x83DA2) as Scene
        songs[1] = Game.GetForm(0xCF8FA) as Scene
        songs[2] = Game.GetForm(0xCF8FB) as Scene
        songs[3] = Game.GetForm(0xCF8FC) as Scene
        songs[4] = Game.GetForm(0xD0842) as Scene
        songs[5] = Game.GetForm(0xD0843) as Scene
        songs[6] = Game.GetForm(0xD0844) as Scene
        songs[7] = Game.GetForm(0xD0845) as Scene
        songs[8] = Game.GetForm(0x6E5AE) as Scene
        songs[9] = Game.GetForm(0x95889) as Scene
        songs[10] = Game.GetForm(0x106007) as Scene
        songs[11] = Game.GetForm(0x1069C2) as Scene
        songs[12] = Game.GetForm(0x107511) as Scene
        songs[13] = Game.GetForm(0x107512) as Scene
        songs[14] = Game.GetForm(0x108ED2) as Scene
        songs[15] = Game.GetForm(0x108ED3) as Scene
        songs[16] = Game.GetForm(0x109C6A) as Scene
        songs[17] = Game.GetForm(0x109C6B) as Scene
        songs[18] = Game.GetForm(0x10C67A) as Scene
        songs[19] = Game.GetForm(0x10C67B) as Scene
        lastDay = new Int[128]
        proof = new Float[5]
        proofAt = new Cell[5]
        initialized = True
        Restore()
    EndIf
EndEvent

Function Restore()
    If !initialized || !niv || !baseQuest || !hero || !bark || !quiet || !reply || !greeting || !chat || !team
        Return
    EndIf
    d6Manual = 0
    d6NextSample = clock
    If !d6Middle
        d6Middle = new Int[75]
    EndIf
    Configure()
    ready = True
    UnregisterForUpdate()
    UnregisterForKey(33)
    BondInit()
    CitiesInit()
    WorldInit()
    PeopleInit()
    DailyClear()
    working = False
    line = -1
    ClearWindow()
    ResetEvidence()
    greeting.SetValue(0.0)
    chat.SetValue(0.0)
    RegisterForMenu("Dialogue Menu")
    RegisterForMenu("Book Menu")
    RegisterForMenu("BarterMenu")
    RegisterForMenu("Training Menu")
    RegisterForMenu("Crafting Menu")
    RegisterForMenu("Lockpicking Menu")
    RegisterForMenu("InventoryMenu")
    RegisterForMenu("ContainerMenu")
    RegisterForMenu("Sleep/Wait Menu")
    RegisterForMenu("MapMenu")
    RegisterForMenu("Loading Menu")
    RegisterForSleep()
    PO3_Events_Form.RegisterForOnPlayerFastTravelEnd(Self)
    PO3_Events_Form.RegisterForBookRead(Self)
    PO3_Events_Form.RegisterForItemHarvested(Self)
    PO3_Events_Form.RegisterForItemCrafted(Self)
    RegisterForSingleUpdate(1.0)
EndFunction

Function ResetEvidence()
    readAt = None
    sleepAt = None
    farTalk = 0.0
    farExit = 0
    wet = 0
    sneak = 0
    togetherSwimming = False
    wasLodging = False
    wetBefore = False
    lastCell = None
    waitingSince = -1
    proof = new Float[5]
    proofAt = new Cell[5]
EndFunction

Function ClearWindow()
    request = 0
    opened = 0
    context = None
    bark.SetValue(0.0)
    reply.SetValue(0.0)
EndFunction

Int Function Today()
    ; Use a positive stamp so that zero always means "never heard".
    Return (Utility.GetCurrentGameTime() as Int) + 1
EndFunction

Float Function Hour()
    Float d = Utility.GetCurrentGameTime()
    Return (d - (d as Int)) * 24.0
EndFunction

Int Function Key(Int id)
    If id >= 130
        Return id - 60
    EndIf
    Return id
EndFunction

Bool Function Member()
    Return ready && niv.IsPlayerTeammate() && niv.GetFactionRank(team) >= 0 && baseQuest.GetStage() >= 20
EndFunction

Bool Function Near()
    Return Member() && niv.Is3DLoaded() && !hero.IsDead() && !niv.IsDead() && !niv.IsDisabled() && niv.GetDistance(hero) < 620.0 && (niv.GetParentCell() == hero.GetParentCell() || (!hero.IsInInterior() && !niv.IsInInterior() && niv.GetWorldSpace() == hero.GetWorldSpace()))
EndFunction

Bool Function Together()
    Return Near() && niv.GetActorValue("WaitingForPlayer") < 0.5 && niv.HasLOS(hero)
EndFunction

Bool Function Calm(Actor who)
    Return !who.IsInCombat() && who.GetCombatState() == 0 && !who.IsAlerted() && !who.IsSneaking() && !who.IsArrested() && !who.IsSwimming() && !who.GetCurrentScene() && !who.IsWeaponDrawn() && who.GetSleepState() == 0
EndFunction

Bool Function Safe()
    Return Together() && Calm(hero) && Calm(niv) && !hero.IsTrespassing() && Game.IsMovementControlsEnabled() && Game.IsActivateControlsEnabled() && !Game.GetDialogueTarget() && !niv.GetDialogueTarget() && !UI.IsMenuOpen("Dialogue Menu") && !UI.IsMenuOpen("Book Menu") && !Utility.IsInMenuMode() && !UI.IsMenuOpen("BarterMenu") && !UI.IsMenuOpen("Crafting Menu") && !UI.IsMenuOpen("InventoryMenu") && !UI.IsMenuOpen("ContainerMenu") && !UI.IsMenuOpen("Lockpicking Menu") && !UI.IsMenuOpen("Training Menu") && !UI.IsMenuOpen("MapMenu") && !UI.IsMenuOpen("Sleep/Wait Menu") && !UI.IsMenuOpen("Loading Menu")
EndFunction

Bool Function Music()
    Int i = 0
    While i < songs.Length
        If !songs[i] || songs[i].IsPlaying()
            Return True
        EndIf
        i += 1
    EndWhile
    Return False
EndFunction

Bool Function AtInn()
    Location place = hero.GetCurrentLocation()
    Return place && place.HasKeyword(innTag) && !place.HasKeyword(houseTag) && hero.IsInInterior()
EndFunction

Bool Function AtHome()
    Location place = hero.GetCurrentLocation()
    Cell room = hero.GetParentCell()
    Return place && room && hero.IsInInterior() && place.HasKeyword(houseTag) && (room.GetActorOwner() == hero.GetActorBase() || room.GetFactionOwner() == Game.GetForm(0xDB1))
EndFunction

Bool Function Lodging()
    Return AtInn() || AtHome()
EndFunction


Int Function Heard(Int id)
    If id >= 55 && id < 130
        Return d6Middle[id - 55]
    EndIf
    Return lastDay[Key(id)]
EndFunction

Function Stamp(Int id, Int day)
    If id >= 55 && id < 130
        d6Middle[id - 55] = day
    Else
        lastDay[Key(id)] = day
    EndIf
EndFunction

Bool Function Eligible(Int n)
    If n < 1 || n > 174 || (FriendLine(n) && b6Level < 2)
        Return False
    EndIf
    Int ownerSlot = ParentLine(n)
    If ownerSlot && (!Heard(ownerSlot) || Answered(ownerSlot))
        Return False
    EndIf
    Int source = FollowLine(n)
    If source && !Heard(source)
        Return False
    EndIf
    Int stampDay = Heard(n)
    If stampDay && IsOpener(n) && !Answered(n)
        Return Today() > stampDay
    EndIf
    Return stampDay == 0 || (Rare(n) && Today() - stampDay >= tuneRepeat && lastAuto != n)
EndFunction

Int Function Rank(Int n)
    If FollowLine(n)
        Return 6
    ElseIf n >= 43 && n <= 102
        Return 5
    ElseIf n >= 13 && n <= 42
        Return 4
    ElseIf (n >= 130 && n <= 141) || n == 154 || n == 155 || n == 159 || n == 163 || n == 164 || n == 165
        Return 4
    ElseIf n >= 103 && n <= 129
        Return 3
    ElseIf n >= 142
        Return 2
    EndIf
    Return 1
EndFunction

Bool Function ContextOK(Int n)
    If ParentLine(n)
        n = ParentLine(n)
    EndIf
    If n >= 43 && n <= 102
        Return PeopleOK(n)
    EndIf
    If !context || (hero.GetParentCell() != context && (hero.IsInInterior() || context.IsInterior()))
        Return False
    EndIf
    If n >= 103 && n <= 129
        Return CitiesOK(n)
    ElseIf (n >= 142 && n <= 153) || n >= 166 || n == 157 || n == 158 || n == 161 || n == 162
        Return WorldOK(n)
    ElseIf n == 13 || n == 17 || n == 159
        Return Lodging()
    ElseIf n == 18
        Return hero.IsInInterior() && Weather.GetCurrentWeather().GetClassification() == 2
    ElseIf n == 20
        Return hero.IsInInterior()
    ElseIf n == 23
        Return (AtHome() || (AtInn() && d6InnUntil >= Today())) && Hour() >= 22.0
    ElseIf n == 22 || n == 25 || n == 27 || n == 164
        Return Hour() >= 5.0 && Hour() < 10.0
    ElseIf n == 160 || n == 165
        Return AtHome()
    EndIf
    Return DailyOK(n)
EndFunction

Function Offer(Int n)
    ; Only expose an engine idle candidate. Never initiate player dialogue.
    Int life = 16
    If n == 25 || n == 27 || n == 164 || (n >= 43 && n <= 102)
        life = tuneWindow
    EndIf
    If line >= 0 || opened || !Eligible(n) || !Together() || clock + life <= nextBark
        Return
    EndIf
    If request && clock < expires
        If request == n || Rank(n) < Rank(request)
            Return
        ElseIf Rank(n) == Rank(request)
            d6Tie += 1
            If Utility.RandomInt(1, d6Tie) != 1
                Return
            EndIf
        EndIf
    Else
        d6Tie = 1
    EndIf
    If lastSpoken == hero.GetParentCell() && Rank(n) < 4 && clock - d6LastPlaceTime < 240
        Return
    EndIf
    context = hero.GetParentCell()
    request = n
    expires = clock + life

    bark.SetValue(0.0)
EndFunction

Function Refresh()
    If opened
        If clock >= until || !ContextOK(opened) || !Together() || !Calm(hero) || !Calm(niv)
            ClearWindow()
        ElseIf !UI.IsMenuOpen("Dialogue Menu")
            If Safe() && !Music()
                reply.SetValue(opened as Float)
            Else
                reply.SetValue(0.0)
            EndIf
        EndIf
    ElseIf request
        If clock >= expires || !ContextOK(request) || !Eligible(request) || !Together()
            ClearWindow()
        ElseIf clock >= nextBark && Safe() && !Music()
            If request && line < 0 && !opened && clock >= nextBark
                quiet.SetValue(1.0)
                bark.SetValue(request as Float)
            EndIf
        Else
            bark.SetValue(0.0)
        EndIf
    EndIf
EndFunction

Function BeginLine(Int n, ObjectReference who)
    If !ready || who != niv
        Return
    EndIf
    If n == 1 || n == 3 || n == 4 || n == 11
        lastHello = n
        firstTalk = Today()
        d6Miss = False
        If n == 4
            lastWait = waitingSince
        EndIf
        greeting.SetValue(0.0)
    ElseIf n == 2 || n == 8 || n == 10
        lastChat = n
        d6LastChat = clock
        chat.SetValue(0.0)
    EndIf
    If ManualLine(n)
        d6Manual = n
        d6ManualAt = Utility.GetCurrentRealTime()
        Return
    EndIf
    If line >= 0
        interrupted = True
        Return
    EndIf
    Int rootSlot = ParentLine(n)
    If rootSlot
        Bool pairOK = opened == rootSlot && Heard(rootSlot) > 0 && Eligible(n)
        If !pairOK || clock >= until || !ContextOK(opened)
            ClearWindow()
            Return
        EndIf
        opened = 0
        reply.SetValue(0.0)
    Else
        If n && (request != n || clock >= expires || !ContextOK(n))
            ClearWindow()
            Return
        EndIf
        nextBark = clock + Utility.RandomInt(tuneCoolMin, tuneCoolMax)
        d6LastPlaceTime = clock
        lastSpoken = hero.GetParentCell()
        quiet.SetValue(1.0)
        request = 0
        bark.SetValue(0.0)
    EndIf
    interrupted = False
    startTime = Utility.GetCurrentRealTime()
    dayOfLine = Today()
    timeout = clock + 25
    line = n
    Debug.Trace("[NivD1] begin " + n, 0)
EndFunction

Function EndLine(Int n, ObjectReference who, Float seconds)
    If ready && who == niv && ManualLine(n) && d6Manual == n
        Float manualTime = Utility.GetCurrentRealTime() - d6ManualAt
        d6Manual = 0
        If manualTime >= seconds - 0.20 && manualTime < seconds + 3.0 && Near()
            Stamp(n, Today())
            BondTalk(n)
        EndIf
        Return
    EndIf
    If !ready || line != n || who != niv
        Return
    EndIf
    Float elapsed = Utility.GetCurrentRealTime() - startTime
    ; A skipped line can still send OnEnd. Only book a plausible completed turn.
    Bool done = n > 0 && !interrupted && elapsed >= seconds - 0.20 && elapsed < seconds + 3.0 && Together() && Calm(hero) && Calm(niv) && ContextOK(n)
    If done && !interrupted && line == n
        Stamp(n, dayOfLine)
        RememberDaily(n)
        BondTalk(n)
        If n >= 103 && n <= 129
            CitiesHeard(n)
        EndIf
        If IsOpener(n)
            opened = n
            until = clock + tuneWindow
            reply.SetValue(n as Float)
        Else
            context = None
        EndIf
        If !ParentLine(n)
            lastAuto = n
        EndIf
        Debug.Trace("[NivD1] heard " + n, 0)
    Else
        ClearWindow()
        Debug.Trace("[NivD1] unconfirmed " + n, 0)
    EndIf
    line = -1
EndFunction

Function Manual()
    If UI.IsMenuOpen("Dialogue Menu")
        Return
    EndIf
    Int h = 0
    Int t = 0
    Float nowHour = Hour()
    If Near() && Calm(hero) && Calm(niv)
        If niv.GetActorValue("WaitingForPlayer") >= 0.5
            If waitingSince < 0
                waitingSince = clock
            ElseIf clock - waitingSince >= 30 && lastWait != waitingSince && lastHello != 4
                h = 4
            EndIf
        Else
            waitingSince = -1
            If b6Level >= 2 && d6Miss && lastHello != 11
                h = 11
            ElseIf nowHour >= 5.0 && nowHour < 12.0 && firstTalk != Today() && lastHello != 1
                h = 1
            ElseIf !hero.IsInInterior() && lastHello != 3
                h = 3
            EndIf
        EndIf
        If b6Level >= 2 && clock - d6LastChat < 35 && lastChat != 10
            t = 10
        ElseIf nowHour >= 18.0 && AtInn() && lastChat != 8
            t = 8
        ElseIf lastChat != 2
            t = 2
        EndIf
    EndIf
    If !UI.IsMenuOpen("Dialogue Menu")
        greeting.SetValue(h as Float)
        chat.SetValue(t as Float)
    EndIf
EndFunction

Event OnMenuOpen(String menu)
    If !ready
        Return
    EndIf
    D6Menu(menu, True)
    PeopleMenu(menu, True)
    If menu == "Crafting Menu"
        RegisterForKey(33)
    EndIf
    If line >= 0
        interrupted = True
    EndIf
    bark.SetValue(0.0)
    If menu == "Dialogue Menu"
        ObjectReference target = Game.GetDialogueTarget()
        If !target
            target = hero.GetDialogueTarget()
        EndIf
        If target == niv
            firstTalk = Today()
            d6Miss = False
            If opened && (!Together() || !ContextOK(opened) || Music())
                ClearWindow()
            EndIf
            If greeting.GetValue() == 0.0
                lastHello = 0
            EndIf
            If chat.GetValue() == 0.0
                lastChat = 0
            EndIf
        Else
            reply.SetValue(0.0)
        EndIf
    EndIf
EndEvent

Event OnKeyDown(Int code)
    If ready && code == 33 && d6EnchantMenu
        Utility.WaitMenuMode(0.20)
        If UI.IsTextInputEnabled()
            NameKey()
        EndIf
    EndIf
EndEvent

Event OnPlayerFastTravelEnd(Float hours)
    BondBreak()
    WorldBreak()
    PeopleClear()
    CitiesClear()
    DailyClear()
    ClearWindow()
    ResetEvidence()
EndEvent

Event OnMenuClose(String menu)
    If !ready
        Return
    EndIf
    D6Menu(menu, False)
    PeopleMenu(menu, False)
    If menu == "Crafting Menu"
        UnregisterForKey(33)
    EndIf
    If menu == "Dialogue Menu"
        Manual()
    ElseIf menu == "Book Menu"
        Cell previous = readAt
        readAt = None
        If previous && previous == hero.GetParentCell() && Together()
            If lastDay[14] && Today() > lastDay[14] && Eligible(15)
                Offer(15)
            ElseIf Lodging() && Eligible(13)
                Offer(13)
            ElseIf AtHome() && Hour() < 4.0 && Eligible(165)
                Offer(165)
            Else
                Offer(130)
            EndIf
        EndIf
    EndIf
EndEvent

Event OnBookRead(Book item)
    If !ready || !item || !UI.IsMenuOpen("Book Menu") || !Together() || !Calm(niv) || !Calm(hero)
        Return
    EndIf
    ; Whitelist ordinary Skyrim books. Exclude tomes, letters, quest copies and unowned books.
    Int id = item.GetFormID()
    If id != 0xF456D && id != 0xEB090 && id != 0xEF53E && id != 0xED607 && id != 0xED605 && id != 0xED604 && id != 0xED030 && id != 0xED02E
        Return
    EndIf
    If hero.GetItemCount(item) <= 0 || !item.HasKeyword(Game.GetForm(0x937A2) as Keyword) || item.GetSpell()
        Return
    EndIf
    Form[] questItems = PO3_SKSEFunctions.GetQuestItems(hero, False, False)
    If questItems && questItems.Find(item) >= 0
        Return
    EndIf
    If UI.IsMenuOpen("Book Menu")
        readAt = hero.GetParentCell()
    EndIf
EndEvent

Function Witness(Int kind)
    If !ready || !Together() || !Calm(niv) || !Calm(hero)
        Return
    EndIf
    ; Pair two distinct events; a mere inventory change cannot trigger a comment.
    Float now = Utility.GetCurrentRealTime()
    Int other = 1
    If kind == 1
        other = 2
    ElseIf kind == 3
        other = 4
    ElseIf kind == 4
        other = 3
    EndIf
    Cell here = hero.GetParentCell()
    proofAt[kind] = here
    proof[kind] = now
    If proof[other] > 0.0 && Math.Abs(now - proof[other]) <= 2.0 && proofAt[other] == here
        proof[kind] = 0.0
        proof[other] = 0.0
        If kind >= 3
            Offer(132)
        ElseIf Lodging()
            If lastDay[16] && Eligible(17)
                Offer(17)
            Else
                Offer(159)
            EndIf
        EndIf
    EndIf
EndFunction

Event OnItemHarvested(Form item)
    If ready && Together()
        CitiesHarvest(item)
    EndIf
    If item == Game.GetForm(0x77E1C)
        Witness(4)
    EndIf
EndEvent

Event OnSleepStart(Float start, Float finish)
    sleepAt = None
    BondBreak()
    WorldBreak()
    If ready && Together() && hero.IsInInterior()
        sleepAt = hero.GetParentCell()
        sleepStart = start
        ClearWindow()
    EndIf
EndEvent

Event OnSleepStop(Bool aborted)
    Cell previous = sleepAt
    sleepAt = None
    If aborted || !previous || previous != hero.GetParentCell() || !Together() || Hour() < 5.0 || Hour() >= 10.0
        Return
    EndIf
    If lastDay[24] == Today() - 1 && lastDay[24] == (sleepStart as Int) + 1 && Eligible(25)
        Offer(25)
    ElseIf lastDay[26] == Today() - 1 && lastDay[26] == (sleepStart as Int) + 1 && Eligible(27)
        Offer(27)
    ElseIf Utility.GetCurrentGameTime() - sleepStart >= 0.25
        Offer(164)
    EndIf
EndEvent

Function Observe()
    Cell here = hero.GetParentCell()
    Bool inside = hero.IsInInterior()
    If hero.IsSwimming() && niv.IsSwimming()
        togetherSwimming = True
    ElseIf togetherSwimming && !hero.IsSwimming() && !niv.IsSwimming()
        togetherSwimming = False
        Offer(134)
    EndIf
    If hero.IsSneaking()
        sneak += tickStep
    Else
        If sneak >= 12
            Offer(141)
        EndIf
        sneak = 0
    EndIf
    DailyEntry(here, inside)
    If lastCell != here
        ticksHere = 0
        If lastSpoken != here
            lastSpoken = None
        EndIf
        If lastCell && inside && !wasInside && wetBefore
            If lastDay[19] && Eligible(20)
                Offer(20)
            ElseIf Weather.GetCurrentWeather().GetClassification() == 2
                Offer(18)
            EndIf
        ElseIf lastCell && !inside && wasLodging && lastDay[21] && Today() > lastDay[21] && Hour() >= 5.0 && Hour() < 10.0
            Offer(22)
        EndIf
        If AtHome()
            If lastHome == here && lastCell
                Offer(160)
            EndIf
            lastHome = here
        EndIf
        wasLodging = Lodging()
        wasInside = inside
        lastCell = here
    EndIf
    ticksHere += tickStep
    If inside
        wet = 0
        wetBefore = False
        If ticksHere >= 12 && Hour() >= 22.0 && Eligible(23) && !request && (AtHome() || (AtInn() && d6InnUntil >= Today()))
            Offer(23)
        EndIf
    Else
        Weather sky = Weather.GetCurrentWeather()
        If sky && sky.GetClassification() == 2 && Weather.GetCurrentWeatherTransition() >= 0.90 && niv.HasLOS(hero)
            wet += tickStep
            If wet >= 10
                wetBefore = True

            EndIf
        Else

            wetBefore = False
            wet = 0
        EndIf
    EndIf
EndFunction

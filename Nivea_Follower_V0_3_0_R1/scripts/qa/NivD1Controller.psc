Scriptname NivD1Controller extends Quest
; V0.2.9 - assembled from the pinned V0.2.8 controller and modules/*.inc.
; core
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
; bond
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
; daily
Int d6LastChat = -200
Int d6Away
Bool d6Miss
Bool d6SawShop
Bool d6Bought
Bool d6Chill
Int d6Run
Int d6Walk
Int d6Stationary
Int d6LastMove
Int d6ForkTime = -9999
Int d6LastTea
Int d6QuietTrip
Int d6Smith
Int d6Busy
Int d6Wood
Int d6WoodAt
Int d6Gold
Int d6CoinAt
Int d6RoomAt
Int d6Rename
Int d6BardStart
Int d6InnUntil
Float d6ForkX
Float d6ForkY
Bool d6Over
Bool d6OverKnown
Bool d6SmithUsed
Bool d6Song
Bool d6Renting
Bool d6Beggars
Bool d6EnchantMenu
Bool d6EnchantDone
Bool d6LockSeen
Bool d6BusyHouse
Bool d6Trade
Cell d6LockCell
Cell d6WorkCell
Cell d6PaidCell
Actor d6Seller
Actor d6Beggar
ObjectReference d6Box
ObjectReference d6Wheel
ObjectReference d6Station
; actions
Int a6MadeBefore
Bool a6SeenName
Int a6Result
Int a6ResultUntil
Int a6CraftStart
; cities
; Persistent shared visits. Index 0 means outside all nine towns.
Int[] c6Trips
Int[] c6Away
Int[] c6ProofTrip
Int c6Town
Bool c6Return
Bool c6Exited
; Observation history is intentionally short-lived.
Cell c6Here
WorldSpace c6World
Int c6Seen
Float c6Y
Float c6Z
Int c6Sky
Int c6Rain
Int c6Day
Int c6Door
Int c6SnowDoor
Int c6View
Int c6Slope
Int c6Pod
Cell c6PodCell
; people
; Only one first-hand impression can wait for a private moment.
Actor[] p6Who
Form p6Hood
Quest p6Cure
Form p6Sword
Faction p6Ruling
Faction p6Exiled
Faction p6Court
Faction p6House
Location p6College
Location p6City
WorldSpace p6Tamriel
WorldSpace p6Rift
Cell p6Blue
Cell p6Dour
Cell p6Kings
Cell p6Shop
Cell p6Library
Quest p6Return
Quest p6Tour
Quest p6Trial
Quest p6Siege
Quest p6War
Quest p6Dragon
Scene p6Walk
Scene p6Crowd
Scene p6Extend
Scene p6Ending
Scene p6Demo
Int p6SceneId
Int p6Samples
Int p6Action
Bool p6Speech
Int p6SceneDay
Cell p6First
Bool p6Moved
Int p6Last
Int p6Talk
Float p6Start
Int p6TourLimit
Int p6TalkDay
Int p6Before
Int p6Service
Float p6Skill
Int p6Bare
Int p6BareDay
Int p6Wait
Int p6Weight
Int p6Day
Int p6Look
Int p6LookDay
Actor p6Reply
; world
; D1 weather and travel. All observer state is disposable on load or time skip.
Cell w6Room
Bool w6Inside
Bool w6Tomb
Bool w6HaveSample
Int w6Sample
Float w6Date
Int w6Entered
Int w6Exit
Int w6Night
Int w6Dawn
Int w6Steps
Bool w6Late
Float w6TravelX
Float w6TravelY
Float w6DeckX
Float w6DeckY
Int w6Crossing
Int w6Sky = -1
Int w6Snow
Int w6Footsteps
Int w6Wet
Int w6Soaked
Int w6Dry
ObjectReference w6Altar
Int w6Blessed
Int w6Stay
Int w6Round
; update

Int tickStep
Int tuneCoolMin
Int tuneCoolMax
Int tuneFriend
Int tuneTrust
Int tuneFriendTime
Int tuneTrustTime
Int tuneBattle
Int tuneBattleGap
Int tunePlace
Int tunePlaceCap
Int tuneTalkGap
Int tuneAnswer
Int tuneEcho
Int tuneStory
Int tuneTravelStep
Int tuneWindow
Int tuneRepeat

; core
Int[] d2PageOne
Int[] d2PageTwo
Bool d2WasNear
Int d2TalkSlot
Int d2TalkUntil
Cell d2TalkCell
Int d2CriticalUntil
Int d2Cry
Float d2CryAt
Bool d2Ready
; Event evidence and bounded foreground candidates. No writes to vanilla quests or actors.
Int[] q7Due
Int[] q7Mark
Int[] q7Pending
Int q7Slot
Int q7Next
Int q7Departure
Int q7Pledge
Int q7CrownSide
Int q7SeenSoul
Int q7SpokenLoot
Int q7Contact
Int q7Before
Int q7Sold
Int q7Trade
Int q7PathCount
Int q7HiveCount
Int q7UrnState
Int q7Side
Int q7Song
Int q7Duel
Int q7Patrol
Int q7Fight
Float q7Begin
Float q7Height
Float q7StartX
Float q7StartY
Actor q7Talker
Actor q7Client
Actor q7Victim
Actor q7Escort
Actor q7Captive
Actor q7Corpse
Actor q7LastPatrol
Actor q7Dragon
ObjectReference q7Tablet
ObjectReference q7Fog
Cell q7Room
WorldSpace q7Map
; D2 page two. Only first-hand, short-lived evidence enters the candidate ring.
; Persistent facts below survive Restore. Absolute deadlines use the R1 activity clock.
Bool s7Prayer
Bool s7Request
Bool s7SawMage
Bool s7WithSerana
Bool s7Killed
Bool s7LydiaHome
Int s7LeaveDay
Int s7Join
Int s7Reunion
Int s7Trip
Int s7Depart
Int s7HomeTrip
Int s7PalaceVisits
Int s7ReturnTrip
Int s7BreezeTrips
Int s7BreezeAnswer
Int s7SeranaTrips
Int s7SeranaAnswer
Bool s7SeranaNear
Cell s7Lodged
Cell s7HomeAnswer
Bool[] s7Entered
Form s7Taken
ObjectReference s7Original
Int s7Stolen
Float s7OX
Float s7OY
Float s7OZ
Bool s7Returned
Bool s7Lost
; Cached actors and quest pointers. No alias filling, no vanilla writes.
Actor s7Lydia
Actor s7Serana
Actor s7Meeko
Actor s7Aela
Actor s7Mjoll
Actor s7Elf
Actor s7Sven
Actor s7Erik
Actor s7Merc
Actor s7Mage
Actor s7Cat
Actor s7Lucan
Actor s7Camilla
Actor s7Danica
Actor s7Maurice
Actor s7Saadia
Actor s7Kematu
Actor s7Ruki
Actor s7Fenrig
Actor s7Mralki
Actor s7Carlotta
Quest s7Tree
Quest s7Letter
Quest s7Love
Quest s7Claw
Quest s7Stable
Quest s7Father
Quest s7Thief
Cell s7House
ObjectReference s7Door
ObjectReference s7Castle
Keyword s7Toy
Faction s7Family
; Transient event state. A cell transition is not a fast travel.
Int[] s7Expiry
Int[] s7Queue
Int s7Index
Int s7Next
Int s7LastNear
Cell s7Here
Bool s7Inside
Int s7Arrival
Int s7LastTalk
Int s7SeranaMet
Actor s7Target
Actor s7Bandit
Float s7Started
Bool s7Quote
Bool s7Brave
Bool s7Honest
Bool s7Trading
Bool s7Pot
Int s7Cash
Cell s7BookCell
Bool s7Bag
Bool s7Fed
Bool s7Eat
Int s7Morning
Actor s7Kid
Int s7Panic
Int s7Fight
Int s7Run
Int s7LastWar
Bool s7Arrow
Bool s7Hit
Bool s7Incoming
Int s7HealAt
Actor s7Patient
Float s7HP
Int s7Snow
Int s7MeekoRain
Int s7RiftRain
Int s7DogBack
Int s7DogFar
Float s7DogRange
Int s7Creep
Int s7Sneak
Bool s7Walked
Int s7Walk
Int s7Behind
Int s7Stop
Int s7Singer
Int s7Tune
Bool s7SongKnown
Bool s7SingerHere
Bool s7SeraHere
Int s7Encore
Int s7SongDay
Int s7Lovers
Int s7Sap
Int s7Trap
Int s7SawKematu
Cell s7KematuRoom
Int s7FirstMeet
Int s7Minute
Int s7Check
Int s7Approach
ObjectReference s7Stock
Int s7Count
Int s7Sight
ObjectReference s7Drop
Int s7DropUntil

Int r8Version
Int r8Node
Int r8Origin
Int r8Date
Int r8Plan
Int r8PlanVersion
Int r8Nick
Int r8Promise
Bool r8Accepted
Bool r8Friends
Bool r8NoPrompt
Bool r8Legacy
Int r8Authority
Int r8Wedding
Int r8Booking
Int r8Whispered
Int r8FreeSince
Int r8Failure
Int r8Epoch
Int r8Session
Int r8Recent
Int r8D2Session
Int r8Side
Int r8SideUntil
Cell r8SideCell
Int[] r8Heard
Int[] r8Edges
GlobalVariable[] r8Gates
Int[] r8Live
Int r8Count
Int r8Turn
Int r8Token
Int r8Active
Bool r8Busy
Bool r8Ready
Int r8Idle
Int r8LastCall
Int r8LastSession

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

Quest n8Court
Quest n8Wedding
Quest n8Fin
Quest n8BreakUp
Quest n8Purchase
Faction n8Married
Faction n8Candidate
Faction n8Excluded
Faction n8Courting
Faction n8Parent
Location n8Temple
GlobalVariable n8CourtGate
GlobalVariable n8RetryGate
GlobalVariable n8HouseGate
Bool n8OwnCandidate
Bool n8Witness
Bool n8Absent
Bool n8Attended
Bool n8Failed
Bool n8TimedOut
Int n8VisitDay

Int t9Version
Int[] t9Cursor
Int[] t9Played
Int[] t9Taken
Int[] t9Done
Int t9Time
Int t9Wish
Int t9Map
Int t9Focus
Int t9Playing
Int t9Visit
Int t9Token
Int t9Last
Float t9Duration
Bool t9Ready
Bool t9Updating
Cell t9Room
GlobalVariable[] t9Gates

; Site memory. Samples, distances and dialogue focus never grant relationship progress.
Bool t9Checking
Bool t9Safe
Bool t9LeftCity
Bool t9Returned
Int t9SoloAtGate
WorldSpace t9WalkWorld
Float t9WalkX
Float t9WalkY
Int t9WalkUntil
Bool t9Walking
WorldSpace t9Traded
Bool t9MarriedSeen
Bool t9LaterVisit
Int[] t9OldUntil
Int[] t9NewUntil


Int q30Version
Int q30Node
Int q30Seq
Int q30Current
Int q30Objective
Int q30Playing
Int q30Epoch
Int q30Session
Int q30BookPhase
Float q30Post1
Float q30Post2
Float q30Duration
Bool q30Ready
Bool q30Busy
Bool q30Published
Int q30Linked
Bool q30HasPages
Bool q30DoneNotice
Bool q30Writing
Int[] q30Values
Int[] q30Taken
Int[] q30Memory
Bool[] q30Played
Bool[] q30Read
Bool[] q30Captions
Bool[] q30Cues
Bool[] q30Once
Cell q30Room
Quest q30Quest
Form q30Book
GlobalVariable q30Gate
GlobalVariable q30Archive

; Place checks only. Q30 callers supply quest, companion and safety gates.
; No objects, menus, registrations, redirects, alias edits or per-save state.

; Native journal targets, evaluated only when Q30Journal publishes or restores a goal.
; This field can only receive the result of our own XMarker creation.
ObjectReference q30Beacon

Bool q30TestMode
Int q30TestMemory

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
    D2Init()
    DailyClear()
    R8Init()
    T9Init()
    Q30Init()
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
    If id > 1000
        Return D2Heard(id - 1000)
    EndIf
    If id >= 55 && id < 130
        Return d6Middle[id - 55]
    EndIf
    Return lastDay[Key(id)]
EndFunction

Function Stamp(Int id, Int day)
    If t9Ready
        T9SitesHeard(id)
    EndIf
    If id > 1000
        D2Stamp(id - 1000, day)
        Return
    EndIf
    If id >= 55 && id < 130
        d6Middle[id - 55] = day
    Else
        lastDay[Key(id)] = day
    EndIf
EndFunction

Bool Function Eligible(Int n)
    If n > 1000
        Return D2Eligible(n - 1000)
    EndIf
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
    If n > 1000
        Return D2Rank(n - 1000)
    EndIf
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
    If n > 1000
        Return D2Context(n - 1000)
    EndIf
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
    If t9Ready && (q30Busy || t9Focus || T9SitesHold(n))
        Return
    EndIf
    ; Only expose an engine idle candidate. Never initiate player dialogue.
    Int life = 16
    If n > 1000 && Rank(n) >= 4
        life = tuneWindow
    EndIf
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
    If n > 1000 && D2Manual(n - 1000)
        If d2TalkSlot != n - 1000 || !D2TalkOK()
            D2ResetTalk()
            Return
        EndIf
        ClearWindow()
        context = d2TalkCell
        request = n
        expires = d2TalkUntil
        D2ResetTalk()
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
    If n == 1212 || n == 1213
        r8D2Session = r8Session
    EndIf
EndFunction

Function EndLine(Int n, ObjectReference who, Float seconds)
    If ready && who == niv && ManualLine(n) && d6Manual == n
        Float manualTime = Utility.GetCurrentRealTime() - d6ManualAt
        d6Manual = 0
        If manualTime >= seconds - 0.20 && manualTime < seconds + 3.0 && Near()
            Stamp(n, Today())
            BondTalk(n)
        EndIf
        If t9Ready && T9WithNiv()
            T9Publish()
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
        If n > 1000
            D2Confirm(n - 1000)
        EndIf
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
    If n == 1212 || n == 1213
        R8Publish()
    EndIf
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
        If d2TalkSlot && D2TalkOK()
            t = 1000 + d2TalkSlot
        EndIf
        chat.SetValue(t as Float)
    EndIf
EndFunction

Event OnMenuOpen(String menu)
    If !ready
        Return
    EndIf
    If d2Ready
        Q7Menu(menu, True)
        S7Menu(menu, True)
    EndIf
    D6Menu(menu, True)
    R8Menu(menu, True)
    T9Menu(menu, True)
    Q30Menu(menu, True)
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
            If d2TalkSlot && !D2TalkOK()
                D2ResetTalk()
            EndIf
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
    Q30Release()
    T9Break()
    If r8Ready
        R8SceneReset()
    EndIf
    D2Break()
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
    If d2Ready
        Q7Menu(menu, False)
        S7Menu(menu, False)
    EndIf
    D6Menu(menu, False)
    R8Menu(menu, False)
    T9Menu(menu, False)
    Q30Menu(menu, False)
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
    If r8Ready
        R8SceneRead(item)
    EndIf
    If d2Ready && item && Together()
        Q7Read(item)
        S7Read(item)
    EndIf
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
    Q30Release()
    T9Break()
    If r8Ready
        R8SceneSleepStart(start)
    EndIf
    D2Break()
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
    If r8Ready
        R8SceneSleepStop(aborted)
    EndIf
    If d2Ready
        S7Sleep(aborted)
    EndIf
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

; bond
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

; daily
Function DailyClear()
    a6Result = 0
    d6Station = None
    d6Wheel = None
    d6WoodAt = 0
    d6Bought = False
    d6SawShop = False
    d6Chill = False
    d6WorkCell = None
    d6BusyHouse = False
    d6Stationary = 0
    d6Run = 0
    d6Walk = 0
    d6CoinAt = 0
    d6RoomAt = 0
    d6Wood = 0
    d6OverKnown = False
    d6Seller = None
    d6Beggar = None
    d6LockSeen = False
    d6Box = None
    d6Song = False
    d6SmithUsed = False
    d6Trade = False
    d6Renting = False
    d6Beggars = False
    d6EnchantMenu = False
    d6EnchantDone = False
    d6LastTea = 0
    d6InnUntil = 0
    d6Rename = 0
    d6LastChat = -200
EndFunction

Bool Function InStore()
    Location loc = hero.GetCurrentLocation()
    Return loc && hero.IsInInterior() && loc.HasKeyword(Game.GetForm(0x1CB86) as Keyword) && !Lodging()
EndFunction

Bool Function BreadNear()
    Return NearbyBase(0x65C97, 260.0) || NearbyBase(0x65C98, 260.0)
EndFunction

Bool Function RestingPair()
    ; A seated player plus a seated or stationary companion at the same table/fire.
    Return hero.GetSitState() == 3 && (niv.GetSitState() == 3 || (!niv.IsRunning() && niv.GetDistance(hero) < 290.0)) && (!niv.GetDialogueTarget() || (line > 0 && niv.GetDialogueTarget() == hero))
EndFunction

Bool Function EmptySeat()
    ObjectReference[] seats = PO3_SKSEFunctions.FindAllReferencesOfFormType(hero, 40, 350.0)
    Int i = 0
    While seats && i < seats.Length && i < 12
        ObjectReference chair = seats[i]
        If chair && chair.Is3DLoaded() && !chair.IsDisabled() && !chair.IsFurnitureInUse(False)
            If SeatBase(chair.GetBaseObject().GetFormID())
                Return True
            EndIf
        EndIf
        i += 1
    EndWhile
    Return False
EndFunction

Bool Function CarryIssue()
    Return hero.GetActorValue("InventoryWeight") > hero.GetActorValue("CarryWeight") && niv.GetActorValue("CarryWeight") - niv.GetActorValue("InventoryWeight") >= 5.0 && niv.GetActorValue("WaitingForPlayer") < 0.5
EndFunction

Bool Function AtTable(Int n)
    ; Accept standing up to speak, and the speaker addressing the player.
    If opened == n || (line > 0 && ParentLine(line) == n)
        Actor target = niv.GetDialogueTarget()
        Return (!target || target == hero) && hero.GetDistance(niv) < 450.0
    EndIf
    Return RestingPair()
EndFunction

Bool Function DailyOK(Int n)
    If n == 5
        Return !hero.IsRunning() && clock - d6LastMove < 20
    ElseIf n == 6
        Return !InStore() && !d6Bought
    ElseIf n == 7
        Return Lodging() && !hero.IsRunning()
    ElseIf n == 9 || n == 12
        Return AtHome()
    ElseIf n == 28 || n == 32
        Return !hero.IsInInterior() && AtFork()
    ElseIf n == 30
        Return WildArea() && clock - d6ForkTime < 600
    ElseIf n == 33 || n == 35 || n == 37
        Return Lodging() && BreadNear() && (n != 33 || AtTable(n))
    ElseIf n == 38 || n == 40
        Return (AtHome() || AtFire()) && AtTable(n) && (Hour() >= 18.0 || Hour() < 5.0)
    ElseIf n == 42
        Return Lodging() && RestingPair()
    ElseIf n == 131
        Return CarryIssue()
    ElseIf n == 133
        Return d6Box && !d6Box.IsLocked() && !hero.IsTrespassing() && d6LockCell == hero.GetParentCell()
    ElseIf n == 135
        Return WildArea() && !hero.IsRunning() && !hero.IsSprinting()
    ElseIf n == 136 || n == 137 || n == 138 || n == 163
        Return !UI.IsMenuOpen("Crafting Menu") && !hero.GetFurnitureReference()
    ElseIf n == 139
        Return d6Beggar && !d6Beggar.IsDead() && !d6Beggar.IsHostileToActor(hero) && hero.GetDistance(d6Beggar) > 600.0
    ElseIf n == 140
        Return !hero.GetFurnitureReference() && !hero.IsWeaponDrawn()
    ElseIf n == 154 || n == 155
        Return AtInn() && !Music()
    ElseIf n == 156
        Return AtInn() && hero.GetSitState() == 3 && EmptySeat()
    EndIf
    Return True
EndFunction

Function RememberDaily(Int n)
    If n == 29
        d6ForkTime = clock
        d6ForkX = hero.GetPositionX()
        d6ForkY = hero.GetPositionY()
    ElseIf n == 41
        d6QuietTrip = b6Travel
    EndIf
EndFunction

Function DailyEntry(Cell here, Bool inside)
    If lastCell != here
        If d6SawShop && !inside
            If !d6Bought
                Offer(6)
            EndIf
            d6SawShop = False
        EndIf
        If InStore()
            d6SawShop = True
            d6Bought = False
        EndIf
        If lastCell && !wasInside && inside
            If d6Chill && Lodging()
                d6LastTea = clock + 22
            EndIf
            If AtHome() && Hour() >= 17.0 && Hour() < 21.0
                Offer(12)
            EndIf
            d6Chill = False
        EndIf
        d6Song = False
        d6Stationary = 0
        If d6PaidCell != here
            d6RoomAt = 0
        EndIf
        If d6WorkCell != here
            d6BusyHouse = False
        EndIf
    EndIf
    If !inside
        d6Chill = Weather.GetCurrentWeather().GetClassification() == 3 || wetBefore
    EndIf
EndFunction

Function DailyWalk()
    Bool moving = hero.IsRunning() || hero.IsSprinting()
    If moving
        d6Run += tickStep
        d6LastMove = clock
        d6Stationary = 0
        d6Walk = 0
    Else
        d6Stationary += tickStep
        If d6Run >= 10 && b6Sample && !hero.IsInInterior() && WildArea()
            Float dx = hero.GetPositionX() - b6X
            Float dy = hero.GetPositionY() - b6Y
            If dx * dx + dy * dy >= 900.0
                d6Walk += tickStep
                If d6Walk >= 6
                    Offer(135)
                    d6Run = 0
                EndIf
            ElseIf d6Stationary >= 4
                If d6Run >= 24 && niv.GetDistance(hero) < 350.0
                    Offer(5)
                EndIf
                d6Run = 0
            EndIf
        EndIf
        If d6Stationary >= 4 && d6LastTea > clock
            Offer(7)
            d6LastTea = 0
        EndIf
    EndIf
    If Heard(29) && Eligible(30) && clock - d6ForkTime >= 120 && clock - d6ForkTime < 600 && WildArea()
        If Math.Abs(hero.GetPositionX() - d6ForkX) + Math.Abs(hero.GetPositionY() - d6ForkY) > 1200.0
            Offer(30)
        EndIf
    EndIf
EndFunction

Function DailyRest()
    If !hero.IsInInterior() && !hero.IsRunning() && !hero.IsSprinting() && d6Stationary >= 4 && (Eligible(28) || (Heard(31) && Today() > Heard(31) && Eligible(32))) && WildArea() && AtFork()
        If Heard(31) && Today() > Heard(31)
            Offer(32)
        Else
            Offer(28)
        EndIf
    EndIf
    If b6Level >= 2
        If Lodging() && BreadNear()
            If Heard(34) && Today() > Heard(34)
                Offer(35)
            ElseIf Heard(36) && Today() > Heard(36)
                Offer(37)
            ElseIf RestingPair() && d6Stationary >= 8
                Offer(33)
            EndIf
        EndIf
        If RestingPair()
            If Heard(41) && b6Travel - d6QuietTrip >= 180 && Lodging()
                Offer(42)
            ElseIf (Hour() >= 18.0 || Hour() < 5.0) && (AtHome() || AtFire())
                If Heard(39) && Today() > Heard(39)
                    Offer(40)
                ElseIf Hour() >= 21.0 || Hour() < 5.0
                    Offer(38)
                EndIf
            EndIf
        EndIf
    EndIf
    If AtInn()
        Bool playing = Music()
        If !d6Song && playing
            d6BardStart = clock
        ElseIf d6Song && !playing && clock - d6BardStart >= 10
            Offer(155)
        EndIf
        d6Song = playing
        If !playing && hero.GetSitState() == 3 && Eligible(156) && EmptySeat()
            Offer(156)
        EndIf
    EndIf
EndFunction

; actions
Function D6Menu(String menu, Bool opening)
    If menu == "Sleep/Wait Menu" || menu == "Loading Menu" || menu == "MapMenu"
        BondBreak()
        If menu == "Loading Menu"
            WorldLoading()
        Else
            WorldBreak()
            d6Run = 0
        EndIf
        Return
    EndIf
    If !Near() || niv.GetActorValue("WaitingForPlayer") >= 0.5
        Return
    EndIf
    If menu == "Dialogue Menu"
        If opening
            d6Seller = Game.GetDialogueTarget() as Actor
            If !d6Seller
                d6Seller = hero.GetDialogueTarget()
            EndIf
            d6Gold = hero.GetItemCount(Game.GetForm(15))
            d6Beggars = d6Seller && d6Seller.IsInFaction(Game.GetForm(0x60028) as Faction) && niv.HasLOS(d6Seller)
            d6Renting = d6Seller && d6Seller.IsInFaction(Game.GetForm(0x9CC97) as Faction) && AtInn() && niv.HasLOS(d6Seller)
            d6Trade = False
        Else
            Int delta = d6Gold - hero.GetItemCount(Game.GetForm(15))
            If d6Beggars && delta == 1 && !d6Trade && d6Seller && hero.HasSpell(Game.GetForm(0xEEF58))
                d6Beggar = d6Seller
                d6CoinAt = clock + 55
            EndIf
            If d6Renting && !d6Trade && d6Seller && delta > 0 && AtInn()
                GlobalVariable rate = Game.GetForm(0x9CC98) as GlobalVariable
                Quest rent = Game.GetForm(0xA3C4B) as Quest
                If delta == (rate.GetValue() as Int) || rent.IsRunning()
                    d6RoomAt = clock + 35
                    d6PaidCell = hero.GetParentCell()
                    d6InnUntil = Today() + 1
                EndIf
            EndIf
            d6Beggars = False
            d6Renting = False
        EndIf
    ElseIf menu == "BarterMenu"
        d6Trade = True
        If opening
            ; A barter window without proof of no sale is not window-shopping.
            d6Bought = True
        EndIf
    ElseIf menu == "Lockpicking Menu"
        If opening
            d6Box = Game.GetCurrentCrosshairRef()
            If !d6Box
                d6Box = PO3_SKSEFunctions.GetMenuContainer()
            EndIf
            d6LockSeen = d6Box && d6Box.IsLocked() && d6Box.GetBaseObject().GetType() == 28 && !d6Box.GetActorOwner() && !d6Box.GetFactionOwner() && !hero.IsTrespassing() && !hero.IsSneaking() && niv.HasLOS(hero)
            d6LockCell = hero.GetParentCell()
        ElseIf d6LockSeen && d6Box && !d6Box.IsLocked() && !hero.IsSneaking() && !hero.IsTrespassing() && !hero.IsAlerted()
            d6LockSeen = False
            Offer(133)
        EndIf
    ElseIf menu == "Crafting Menu"
        If opening
            d6Station = hero.GetFurnitureReference()
            d6WorkCell = hero.GetParentCell()
            d6EnchantMenu = False
            a6SeenName = False
            d6EnchantDone = False
            a6MadeBefore = Game.QueryStat("Magic Items Made")
            a6CraftStart = Utility.GetCurrentRealTime() as Int
            If d6Station
                WorkStart(d6Station)
            EndIf
        Else
            If d6Station && d6WorkCell == hero.GetParentCell() && AtHome() && (Utility.GetCurrentRealTime() as Int) - a6CraftStart >= 12
                d6BusyHouse = True
                d6Busy = clock + 20
            EndIf
            If d6EnchantMenu && Game.QueryStat("Magic Items Made") > a6MadeBefore
                d6EnchantDone = True
            EndIf
            If d6EnchantDone && a6SeenName
                d6Rename = clock + 20
            EndIf
            d6EnchantMenu = False
        EndIf
    ElseIf menu == "InventoryMenu" || menu == "ContainerMenu"
        CheckWeight()
    EndIf
EndFunction

Function WorkStart(ObjectReference bench)
    If !ready || !bench || !Near()
        Return
    EndIf
    Form baseItem = bench.GetBaseObject()
    If !baseItem
        Return
    EndIf
    If baseItem.HasKeyword(Game.GetForm(0x88108) as Keyword) || baseItem == Game.GetForm(0x6E9C2)
        d6Wheel = bench
        d6SmithUsed = True
        d6Smith = clock
    EndIf
    If baseItem == Game.GetForm(0xBAD0D) || baseItem == Game.GetForm(0xD5501)
        d6EnchantMenu = True
    EndIf
    If baseItem.HasKeyword(Game.GetForm(0x72DFB) as Keyword)
        d6Wood = 0
        d6WoodAt = clock + 120
    EndIf
    d6Station = bench
    d6WorkCell = hero.GetParentCell()
EndFunction

Function WoodGained(Int amount)
    If ready && amount > 0 && d6WoodAt > clock && d6Station && d6Station.GetBaseObject().HasKeyword(Game.GetForm(0x72DFB) as Keyword) && Near()
        d6Wood += amount
    EndIf
EndFunction

Function NameKey()
    If d6EnchantMenu && UI.IsMenuOpen("Crafting Menu")
        a6SeenName = True
    EndIf
EndFunction

Function CheckWeight()
    Bool overloaded = hero.GetActorValue("InventoryWeight") > hero.GetActorValue("CarryWeight")
    If d6OverKnown && !d6Over && overloaded && CarryIssue()
        Offer(131)
    EndIf
    d6OverKnown = True
    d6Over = overloaded
EndFunction

Function ActivityTick()
    CheckWeight()
    If d6CoinAt > clock && d6Beggar && !d6Beggar.IsDead() && hero.GetDistance(d6Beggar) > 600.0
        Offer(139)
        d6CoinAt = 0
    EndIf
    If d6RoomAt > clock && d6PaidCell == hero.GetParentCell() && AtInn() && !Game.GetDialogueTarget()
        Offer(154)
        d6RoomAt = 0
    EndIf
    If !hero.GetFurnitureReference() && !UI.IsMenuOpen("Crafting Menu") && d6WorkCell == hero.GetParentCell()
        If a6Result && a6ResultUntil >= clock
            Offer(a6Result)
            a6Result = 0
        EndIf
        If d6SmithUsed && d6Wheel && d6Wheel.GetDistance(hero) < 580.0 && clock - d6Smith < 90
            Offer(136)
            d6SmithUsed = False
        EndIf
        If d6Wood >= 6 && d6WoodAt > clock && !hero.IsWeaponDrawn()
            Offer(140)
            d6Wood = 0
        EndIf
        If d6Rename > clock
            Offer(138)
            d6Rename = 0
        EndIf
        If d6BusyHouse && d6Busy > clock && AtHome()
            Offer(9)
            d6BusyHouse = False
        EndIf
    EndIf
EndFunction

Bool Function Soup(Form food)
    Int id = food.GetFormID()
    Return id == 0xF431E || id == 0xF431D || id == 0xF431C || id == 0xF431B || id == 0xF4315 || id == 0xF4314 || id == 0xEBA02 || id == 0xEBA01
EndFunction

Event OnItemCrafted(ObjectReference bench, Location place, Form created)
    If r8Ready
        R8SceneCraft(bench, created)
    EndIf
    If !ready || !created || !bench || place != hero.GetCurrentLocation() || bench.GetDistance(niv) >= 500.0 || !Together()
        Return
    EndIf
    If bench.GetBaseObject() == Game.GetForm(0xBAD0D) || bench.GetBaseObject() == Game.GetForm(0xD5501)
        d6EnchantDone = True
        ; A generated enchant with an independent display name is additional evidence.
        If UI.IsTextInputEnabled()
            a6SeenName = True
        EndIf
        If a6SeenName
            d6Rename = clock + 20
        EndIf
        Return
    EndIf
    Potion brew = created as Potion
    If brew && !brew.IsPoison() && hero.GetItemCount(brew) > 0
        Int result = 0
        If !brew.IsFood()
            result = 137
        ElseIf Soup(created) && hero.IsInInterior()
            result = 163
        EndIf
        If result
            If UI.IsMenuOpen("Crafting Menu") || hero.GetFurnitureReference()
                a6Result = result
                a6ResultUntil = clock + 45
                d6WorkCell = hero.GetParentCell()
            Else
                Offer(result)
            EndIf
        EndIf
    EndIf
EndEvent

; cities
Function CitiesInit()
    If !c6Trips
        c6Trips = new Int[10]
        c6Away = new Int[10]
        c6ProofTrip = new Int[10]
    EndIf
    CitiesClear()
EndFunction

Function CitiesClear()
    ; A dismissal, load or interruption is not evidence of leaving a town.
    c6Here = None
    c6World = None
    c6Seen = 0
    c6Sky = -1
    c6Rain = 0
    c6Door = 0
    c6SnowDoor = 0
    c6View = 0
    c6Slope = 0
    c6Pod = 0
    c6PodCell = None
EndFunction

Int Function c6Place(Cell room, WorldSpace world, Float x, Float y)
    ; Explicit interiors and city worldspaces. Other interiors do not prove departure.
    Int roomID = room.GetFormID()
    Int wsID = 0
    If world
        wsID = world.GetFormID()
    EndIf
    If room == palace || wsID == 0x1A26F
        Return 1
    ElseIf wsID == 0x37EDF || roomID == 0x16A0F
        Return 2
    ElseIf wsID == 0x1691D || roomID == 0x16789
        Return 3
    ElseIf wsID == 0x16BB4
        Return 4
    ElseIf wsID == 0x16D71 || roomID == 0x16DFE
        Return 5
    ElseIf roomID == 0x13814
        Return 6
    ElseIf roomID == 0x2C778 || roomID == 0x2C779
        Return 7
    ElseIf hero.IsInInterior()
        Return c6Town
    ElseIf wsID != 0x3C
        Return 0
    EndIf
    ; Boundaries include the approach, not entire holds. Keep the Solitude
    ; docks, stables road and main gate on one continuous visit.
    If x > -67800.0 && x < -62500.0 && y > 92100.0 && y < 99800.0
        Return 2
    ElseIf c6Town == 2 && x > -76600.0 && x < -59200.0 && y > 91700.0 && y < 107000.0
        Return 2
    ElseIf x > 133400.0 && x < 139000.0 && y > 27500.0 && y < 36200.0
        Return 3
    ElseIf x > 106500.0 && x < 115400.0 && y > 99200.0 && y < 110800.0
        Return 6
    ElseIf x > 25900.0 && x < 35600.0 && y > 101200.0 && y < 109500.0
        Return 7
    ElseIf x > -42300.0 && x < -33700.0 && y > 61600.0 && y < 72700.0
        Return 8
    ElseIf x > -37100.0 && x < -25600.0 && y > -91800.0 && y < -82000.0
        Return 9
    EndIf
    Return 0
EndFunction

Function c6Arrive(Int town)
    If c6Town == town
        Return
    EndIf
    If c6Town > 0
        c6Away[c6Town] = Today()
    EndIf
    c6Town = town
    c6Return = False
    If town > 0
        c6Return = c6Away[town] > 0 && Today() > c6Away[town]
        c6Trips[town] = c6Trips[town] + 1
    EndIf
    c6Door = 0
    c6SnowDoor = 0
    c6View = 0
    c6Slope = 0
EndFunction

Function CitiesHeard(Int n)
    ; Called only after successful completion, never at offer time.
    If n == 104 || n == 113 || n == 116 || n == 124
        Int town = ((n - 103) / 3) + 1
        c6ProofTrip[town] = c6Trips[town]
    EndIf
EndFunction

Bool Function c6Previous(Int n, Int town)
    Return Heard(n) > 0 && Heard(n) < Today() && c6ProofTrip[town] > 0 && c6ProofTrip[town] < c6Trips[town]
EndFunction

Bool Function c6Quiet(Int id)
    Scene act = Game.GetForm(id) as Scene
    Return act && !act.IsPlaying()
EndFunction

Bool Function c6Vendor(Int id, Float radius)
    Actor seller = Game.GetForm(id) as Actor
    Return seller && seller.Is3DLoaded() && !seller.IsDisabled() && !seller.IsDead() && !seller.IsHostileToActor(hero) && !seller.IsInCombat() && !seller.GetCurrentScene() && !seller.GetDialogueTarget() && seller.GetWorldSpace() == hero.GetWorldSpace() && (!hero.IsInInterior() || seller.GetParentCell() == hero.GetParentCell()) && niv.GetDistance(seller) < radius && niv.HasLOS(seller)
EndFunction

Bool Function c6Object(Int id, Float radius)
    ObjectReference target = Game.GetForm(id) as ObjectReference
    Return target && target.Is3DLoaded() && !target.IsDisabled() && hero.GetDistance(target) < radius && niv.GetDistance(target) < radius + 350.0
EndFunction

Bool Function c6Visible(Int id, Float radius)
    ObjectReference target = Game.GetForm(id) as ObjectReference
    Return target && c6Object(id, radius) && hero.HasLOS(target)
EndFunction

Bool Function c6Mining(Int id)
    ObjectReference marker = Game.GetForm(id) as ObjectReference
    Return marker && !marker.IsDisabled() && marker.GetParentCell() == hero.GetParentCell() && niv.GetDistance(marker) < 900.0 && marker.IsFurnitureInUse(True)
EndFunction

Int Function c6Weather()
    Weather sky = Weather.GetCurrentWeather()
    If sky && Weather.GetCurrentWeatherTransition() >= 0.85
        Return sky.GetClassification()
    EndIf
    Return -1
EndFunction

Bool Function c6Swamp(Float x, Float y)
    ; The western fungal beds and the wet fringes outside the town centre.
    Return x > -49150.0 && x < -33200.0 && y > 62000.0 && y < 74800.0 && (x < -41300.0 || x > -36200.0 || y > 70500.0)
EndFunction

Function CitiesHarvest(Form item)
    If item == Game.GetForm(0x7E8B7) && !hero.IsInInterior() && hero.GetWorldSpace() == Game.GetForm(0x3C) && c6Swamp(hero.GetPositionX(), hero.GetPositionY()) && Together() && Calm(hero) && Calm(niv)
        c6Pod = clock + 18
        c6PodCell = hero.GetParentCell()
        If Eligible(125) && CitiesOK(125)
            Offer(125)
        EndIf
    EndIf
EndFunction

Bool Function CitiesOK(Int n)
    If n < 103 || n > 129 || !c6Trips || !Together()
        Return False
    EndIf
    Cell room = hero.GetParentCell()
    WorldSpace world = hero.GetWorldSpace()
    Float x = hero.GetPositionX()
    Float y = hero.GetPositionY()
    Float z = hero.GetPositionZ()
    If n == 125
        Return clock < c6Pod && c6PodCell == room && world == Game.GetForm(0x3C) && !hero.IsInInterior() && c6Swamp(x, y) && hero.GetItemCount(Game.GetForm(0x7E8B7)) > 0
    EndIf
    Int town = ((n - 103) / 3) + 1
    If !room || town != c6Town || c6Place(room, world, x, y) != town || c6Trips[town] < 1
        Return False
    EndIf
    Int first = 100 + town * 3
    If (n == first && c6Trips[town] != 1) || (n == first + 2 && !c6Return)
        Return False
    EndIf
    Float h = Hour()
    Bool light = h >= 7.0 && h < 19.0
    Bool night = h >= 21.0 || h < 5.0
    If n == 108
        Return room == Game.GetForm(0x16A0F) && c6Door > clock && !UI.IsMenuOpen("BarterMenu") && (c6Vendor(0x198AC, 1050.0) || c6Vendor(0x198AD, 1050.0))
    ElseIf n == 111
        Return room == Game.GetForm(0x16789) && c6SnowDoor > clock && ((z > 230.0 && c6Object(0xCB949, 530.0)) || (z < 190.0 && c6Object(0xF485C, 450.0)))
    ElseIf n == 116
        Return room == Game.GetForm(0x16DFE) && (c6Visible(0x7939F, 580.0) || c6Visible(0x7A668, 580.0) || c6Visible(0x7A68A, 580.0) || c6Visible(0x7A6B6, 580.0))
    ElseIf n == 117
        Return room == Game.GetForm(0x16DFE) && c6Door > clock && !UI.IsMenuOpen("BarterMenu") && c6Previous(116, 5)
    ElseIf n == 120
        Return room == Game.GetForm(0x13814) && c6Door > clock && night
    ElseIf n == 122
        If room == Game.GetForm(0x2C778)
            Return c6Mining(0x876E0) || c6Mining(0xEE07B) || c6Mining(0xEE024) || c6Mining(0xEE033) || c6Mining(0xEE05A) || c6Mining(0xEE05C)
        ElseIf room == Game.GetForm(0x2C779)
            Return c6Mining(0xEDF73) || c6Mining(0xEDF71) || c6Mining(0xEDF97) || c6Mining(0xEDF9A) || c6Mining(0xEDFBA) || c6Mining(0x877AD) || c6Mining(0x877AC)
        EndIf
        Return False
    ElseIf hero.IsInInterior()
        Return False
    EndIf
    If n == 103
        Return world == whiterun && light && c6View > clock && x > 24900.0 && x < 27550.0 && y > -1140.0 && y < 1040.0 && z > -2350.0
    ElseIf n == 104 || n == 105
        Return world == whiterun && c6Slope > clock && x > 23900.0 && x < 26100.0 && y > -7200.0 && y < -750.0 && z < -2100.0 && z > -3790.0 && (n == 104 || c6Previous(104, 1))
    ElseIf n == 106
        Float az = hero.GetAngleZ()
        Return world == Game.GetForm(0x3C) && x > -67100.0 && x < -63000.0 && y > 92900.0 && y < 97200.0 && z > -14010.0 && z < -13200.0 && (az >= 335.0 || az < 93.0) && c6Weather() == 0
    ElseIf n == 107
        Return world == Game.GetForm(0x37EDF) && light && c6Object(0x37F41, 920.0)
    ElseIf n == 109
        Return world == Game.GetForm(0x3C) && x > 134550.0 && x < 135510.0 && y > 28300.0 && y < 33750.0 && z > -12800.0 && z < -12100.0 && c6Weather() == 3
    ElseIf n == 110
        Return world == Game.GetForm(0x1691D) && light && x > 138430.0 && x < 140780.0 && y > 38590.0 && y < 40200.0 && z > -13400.0 && z < -12600.0 && c6Quiet(0xA195C) && c6Quiet(0xE73BD)
    ElseIf n == 112
        Return light && x > 172580.0 && x < 174160.0 && y > -97730.0 && y < -96000.0 && z > 11060.0 && z < 11300.0 && c6Quiet(0x20E0A) && c6Quiet(0x20DF4) && c6Quiet(0x20E11) && c6Quiet(0x20E13) && c6Quiet(0x4EF26) && (c6Vendor(0x21EA6, 1150.0) || c6Vendor(0x4E0B3, 1150.0) || c6Vendor(0x19DDC, 1150.0))
    ElseIf n == 113 || n == 114
        Return x > 172090.0 && x < 175000.0 && y > -98600.0 && y < -94100.0 && z > 10628.0 && z < 10900.0 && (x > 173780.0 || y > -95250.0 || y < -97650.0) && (n == 113 || c6Previous(113, 4))
    ElseIf n == 115
        Actor attacker = Game.GetForm(0x9C8AB) as Actor
        Return attacker && attacker.IsDead() && c6Quiet(0xAF760) && c6Quiet(0xAB6F7) && ((Math.Abs(x + 177430.0) < 1150.0 && Math.Abs(y - 2190.0) < 980.0) || (Math.Abs(x + 178800.0) < 1020.0 && Math.Abs(y - 4060.0) < 870.0))
    ElseIf n == 118
        Return (c6Visible(0xDAF3F, 970.0) || c6Visible(0xDAF40, 970.0) || c6Visible(0xDAECD, 970.0)) && (c6Object(0xDAEC0, 1500.0) || c6Object(0xDAEC1, 1500.0) || c6Object(0xDAEC5, 1500.0))
    ElseIf n == 119
        Actor guard = Game.GetForm(0x1C1A5) as Actor
        Return Math.Abs(x - 109885.0) < 660.0 && Math.Abs(y - 105811.0) < 840.0 && z > -9110.0 && guard && !guard.GetCurrentScene() && !guard.IsInDialogueWithPlayer() && c6Quiet(0x6E0B6)
    ElseIf n == 121 || n == 123
        If x < 28100.0 || x > 31050.0 || y < 105500.0 || y > 108500.0 || z < -14005.0 || z > -13500.0
            Return False
        EndIf
        If n == 121
            Return light && c6Weather() == 0 && c6Object(0xD67EC, 1880.0) && c6Visible(0x99AE9, 1760.0)
        EndIf
        Return night && c6Weather() == 0 && !hero.IsSwimming() && ((x < 29500.0 && y < 106600.0) || (x > 30250.0 && y > 106000.0))
    ElseIf n == 124 || n == 126
        Return Math.Abs(x + 39453.0) < 550.0 && Math.Abs(y - 68718.0) < 870.0 && Math.Abs(z + 13810.0) < 300.0 && (n == 124 || c6Previous(124, 8))
    ElseIf n == 127
        Int sky = c6Weather()
        Return c6Rain > clock && Today() == c6Day && (sky == 0 || sky == 1) && ((Math.Abs(x + 34380.0) < 1010.0 && Math.Abs(y + 89590.0) < 760.0) || (Math.Abs(x + 26800.0) < 830.0 && Math.Abs(y + 85600.0) < 1010.0))
    ElseIf n == 128
        Return x > -36200.0 && x < -33250.0 && y > -86300.0 && y < -84400.0 && z > -3700.0 && z < -3210.0 && c6Quiet(0x1A336) && c6Quiet(0x90CF1)
    ElseIf n == 129
        ResourceObjectSawmillScript mill = Game.GetForm(0x5565C) as ResourceObjectSawmillScript
        Return light && mill && c6Object(0x5565C, 1260.0) && mill.GetState() == "busy"
    EndIf
    Return False
EndFunction

Function CitiesTick()
    If !c6Trips || !Together()
        Return
    EndIf
    Cell room = hero.GetParentCell()
    If !room
        Return
    EndIf
    WorldSpace world = hero.GetWorldSpace()
    Float x = hero.GetPositionX()
    Float y = hero.GetPositionY()
    Float z = hero.GetPositionZ()
    Int old = c6Town
    Int town = c6Place(room, world, x, y)
    c6Arrive(town)
    Bool recent = c6Here && clock - c6Seen <= 24 && c6Day == Today()
    Bool inside = hero.IsInInterior()
    Int sky = -1
    If !inside
        sky = c6Weather()
    EndIf
    If recent && old == town && c6Here != room && inside && c6World
        c6Door = clock + 45
        If town == 3 && c6World == Game.GetForm(0x1691D) && c6Sky == 3
            c6SnowDoor = clock + 60
        EndIf
    ElseIf c6Here != room
        c6SnowDoor = 0
        c6Door = 0
    EndIf
    If town == 1 && world == whiterun && !inside && recent
        If c6Here == palace && !c6Exited
            c6Exited = True
            c6View = clock + 28
        EndIf
        If c6World == whiterun && c6Y - y >= 60.0 && c6Y - y < 3300.0 && c6Z - z >= 22.0
            c6Slope = clock + 16
        EndIf
    EndIf
    If sky == 2 && world == Game.GetForm(0x3C) && x > -39100.0 && x < -23200.0 && y > -95000.0 && y < -79600.0
        c6Rain = clock + 80
    ElseIf inside || c6Day != Today() || !recent || world != Game.GetForm(0x3C)
        c6Rain = 0
    EndIf
    c6Here = room
    c6World = world
    c6Y = y
    c6Z = z
    c6Sky = sky
    c6Day = Today()
    c6Seen = clock
    If c6Pod > clock && Eligible(125) && CitiesOK(125)
        Offer(125)
        Return
    EndIf
    If town > 0
        Int first = 100 + town * 3
        If c6Return && Eligible(first + 2) && CitiesOK(first + 2)
            Offer(first + 2)
        ElseIf c6Trips[town] == 1 && Eligible(first) && CitiesOK(first)
            Offer(first)
        ElseIf first != 124 && Eligible(first + 1) && CitiesOK(first + 1)
            Offer(first + 1)
        EndIf
    EndIf
EndFunction

; people
Function PeopleInit()
    PeopleClear()
    p6Who = new Actor[101]
    p6Who[43] = Game.GetForm(0xA2C94) as Actor
    p6Hood = None
    p6Cure = None
    If Game.GetModByName("Dawnguard.esm") < 255
        p6Who[46] = Game.GetFormFromFile(0x2B74, "Dawnguard.esm") as Actor
        p6Cure = Game.GetFormFromFile(0x5044, "Dawnguard.esm") as Quest
        p6Hood = Game.GetFormFromFile(0xE6A0, "Dawnguard.esm")
    EndIf
    p6Who[49] = Game.GetForm(0x1A677) as Actor
    p6Who[52] = far
    p6Who[55] = Game.GetForm(0x1A67F) as Actor
    p6Who[58] = Game.GetForm(0x1A6A4) as Actor
    p6Who[61] = Game.GetForm(0x1A66D) as Actor
    p6Who[64] = Game.GetForm(0x1A697) as Actor
    p6Who[67] = Game.GetForm(0x1B131) as Actor
    p6Who[70] = Game.GetForm(0x198BA) as Actor
    p6Who[73] = Game.GetForm(0x20545) as Actor
    p6Who[76] = Game.GetForm(0x1C1A3) as Actor
    p6Who[79] = Game.GetForm(0x1C1B4) as Actor
    p6Who[82] = Game.GetForm(0x1C1B9) as Actor
    p6Who[85] = Game.GetForm(0x1A69A) as Actor
    p6Who[88] = Game.GetForm(0x198C1) as Actor
    p6Who[91] = Game.GetForm(0xBA0CB) as Actor
    p6Who[94] = Game.GetForm(0x19DF7) as Actor
    p6Who[97] = Game.GetForm(0xD95EA) as Actor
    p6Who[100] = Game.GetForm(0x3C57D) as Actor
    p6Sword = Game.GetForm(0x53379)
    p6Ruling = Game.GetForm(0x3662A) as Faction
    p6Court = Game.GetForm(0xC13D0) as Faction
    p6Exiled = Game.GetForm(0x36629) as Faction
    p6House = Game.GetForm(0xA2C8D) as Faction
    p6College = Game.GetForm(0x76F3A) as Location
    p6City = Game.GetForm(0x18A56) as Location
    p6Tamriel = Game.GetForm(0x3C) as WorldSpace
    p6Rift = Game.GetForm(0x16BB4) as WorldSpace
    p6Blue = Game.GetForm(0x16A04) as Cell
    p6Dour = Game.GetForm(0x213A0) as Cell
    p6Kings = Game.GetForm(0x1677C) as Cell
    p6Shop = Game.GetForm(0x165B6) as Cell
    p6Library = Game.GetForm(0x13810) as Cell
    p6Return = Game.GetForm(0x5331C) as Quest
    p6Tour = Game.GetForm(0x1F251) as Quest
    p6Trial = Game.GetForm(0x958B3) as Quest
    p6Siege = Game.GetForm(0x954E1) as Quest
    p6War = Game.GetForm(0x4F8BF) as Quest
    p6Dragon = Game.GetForm(0x2610C) as Quest
    p6Walk = Game.GetForm(0x2002F) as Scene
    p6Crowd = Game.GetForm(0x20DF4) as Scene
    p6Extend = Game.GetForm(0x20E11) as Scene
    p6Ending = Game.GetForm(0x20E13) as Scene
EndFunction

Function PeopleClear()
    p6Talk = 0
    p6TourLimit = 0
    p6Service = 0
    p6BareDay = 0
    p6Wait = 0
    p6Look = 0
    p6Reply = None
    p6SceneId = 0
    p6Demo = None
    p6First = None
EndFunction

Bool Function p6Alive(Actor a)
    Return a && !a.IsDisabled() && !a.IsDead() && !a.IsInCombat() && !a.IsHostileToActor(hero) && !a.IsHostileToActor(niv)
EndFunction

Bool Function p6Present(Actor a, Float radius)
    Return a && a.Is3DLoaded() && hero.GetDistance(a) <= radius && niv.GetDistance(a) <= radius + 250.0 && p6Alive(a) && niv.HasLOS(a)
EndFunction

Bool Function p6Peace()
    Return !p6Siege.IsRunning() && !p6War.IsRunning()
EndFunction

Bool Function p6Lord()
    Actor lord = p6Who[49]
    Return p6Alive(lord) && lord.GetParentCell() == palace && !lord.GetCurrentScene() && lord.GetFactionRank(p6Ruling) >= 0 && lord.GetFactionRank(p6Exiled) < 0 && !p6Dragon.IsRunning() && p6Peace()
EndFunction

Bool Function p6Role(Int n)
    Actor a = p6Who[n]
    If !p6Alive(a)
        Return False
    ElseIf n == 43
        Return a.GetFactionRank(p6House) >= 0
    ElseIf n == 46
        Return p6Hood && p6Cure && p6Cure.GetStage() < 10 && !p6Cure.IsCompleted() && a.IsEquipped(p6Hood)
    ElseIf n == 49 || n == 55
        Return p6Lord() && a.GetParentCell() == palace && !a.GetCurrentScene()
    ElseIf n == 52
        Return a.GetParentCell() == palace && !a.GetCurrentScene()
    ElseIf n == 67
        Return a.GetParentCell() == p6Kings && a.GetFactionRank(p6Ruling) >= 0 && a.GetFactionRank(p6Exiled) < 0 && p6Peace()
    ElseIf n == 70
        Return a.GetParentCell() == p6Dour && p6Peace() && !a.GetCurrentScene()
    ElseIf n == 76
        Return p6Trial.GetStage() < 20
    ElseIf n == 79
        Return a.GetParentCell() == p6Library
    ElseIf n == 88
        ; Elisif has SolitudeBluePalaceFaction, not GovRuling in Skyrim.esm.
        Return a.GetParentCell() == p6Blue && a.GetFactionRank(p6Court) >= 0 && a.GetFactionRank(p6Exiled) < 0 && p6Peace()
    ElseIf n == 94
        Return p6Return.IsCompleted()
    EndIf
    Return True
EndFunction

Bool Function p6Away(Actor a)
    If !a.GetParentCell() || a.GetCurrentScene() || a.IsInDialogueWithPlayer()
        Return False
    ElseIf a.GetParentCell() != hero.GetParentCell() && (a.GetParentCell() == palace || hero.IsInInterior() || a.IsInInterior() || hero.GetWorldSpace() != a.GetWorldSpace())
        Return True
    EndIf
    Return hero.GetDistance(a) > 900.0 && niv.GetDistance(a) > 900.0
EndFunction

Bool Function p6Market(Float radius)
    Return hero.GetWorldSpace() == whiterun && Math.Abs(hero.GetPositionX() - 24762.0) < radius && Math.Abs(hero.GetPositionY() + 7501.0) < radius
EndFunction

Bool Function PeopleOK(Int opener)
    If !p6Wait || opener != p6Wait || p6Day != Today() || !Together() || !p6Role(opener) || hero.IsInCombat() || niv.IsInCombat()
        Return False
    EndIf
    Actor a = p6Who[opener]
    Cell here = hero.GetParentCell()
    If opener == 97
        Return hero.GetWorldSpace() == p6Tamriel && (Math.Abs(hero.GetPositionX() + 71930.0) > 720.0 || Math.Abs(hero.GetPositionY() - 76074.0) > 720.0)
    ElseIf !p6Away(a)
        Return False
    ElseIf opener == 49 || opener == 52 || opener == 55
        Return here != palace
    ElseIf opener == 58
        Return !p6Market(1050.0)
    ElseIf opener == 61
        Return here != p6Shop
    ElseIf opener == 70
        Return here != p6Dour
    ElseIf opener == 73
        Return !p6Crowd.IsPlaying() && !p6Extend.IsPlaying() && !p6Ending.IsPlaying()
    ElseIf opener == 79
        Return here != p6Library
    ElseIf opener == 82
        Return !p6Walk.IsPlaying() && p6Tour.GetStage() >= 40
    ElseIf opener == 88
        Return here != p6Blue
    ElseIf opener == 100
        Return hero.GetWorldSpace() == p6Tamriel && hero.GetPositionZ() < 35500.0 && niv.GetPositionZ() < 35500.0
    EndIf
    Return True
EndFunction

Function p6Keep(Int n, Int weight)
    If line >= 0 || !Eligible(n) || (p6Wait && (p6Wait == opened || p6Wait == request || weight < p6Weight))
        Return
    EndIf
    If p6Role(n)
        p6Weight = weight
        p6Day = Today()
        p6Wait = n
    EndIf
EndFunction

Bool Function p6Wild()
    Location place = hero.GetCurrentLocation()
    Return hero.GetWorldSpace() == p6Tamriel && (!place || (!place.HasKeyword(Game.GetForm(0x13168) as Keyword) && !place.HasKeyword(Game.GetForm(0x13166) as Keyword)))
EndFunction

Int Function p6Identify(Actor a)
    If !a || a == niv || !Together() || !p6Present(a, 850.0)
        Return 0
    EndIf
    Cell here = hero.GetParentCell()
    If a.GetActorBase() == Game.GetForm(0xA2C8E) && !p6Who[43]
        p6Who[43] = a
    ElseIf a.GetActorBase() == Game.GetForm(0x3C57C) && !p6Who[100]
        p6Who[100] = a
    EndIf
    If a == p6Who[43] && (hero.IsInLocation(p6City) || hero.GetWorldSpace() == whiterun)
        Return 43
    ElseIf a == p6Who[49] && here == palace
        Return 49
    ElseIf a == far && here == palace
        Return 52
    ElseIf a == p6Who[58] && p6Market(850.0)
        Return 58
    ElseIf a == p6Who[61] && here == p6Shop
        Return 61
    ElseIf a == p6Who[64]
        Return 64
    ElseIf a == p6Who[67] && here == p6Kings
        Return 67
    ElseIf a == p6Who[76] && hero.IsInLocation(p6College) && p6Trial.GetStage() < 20
        Return 76
    ElseIf a == p6Who[82] && hero.IsInLocation(p6College) && p6Tour.GetStage() < 40
        Return 82
    ElseIf a == p6Who[85] && p6Market(950.0)
        Return 85
    ElseIf a.GetActorBase() == Game.GetForm(0x954BF) && p6Wild()
        p6Who[91] = a
        Return 91
    ElseIf a == p6Who[94] && !p6Return.IsCompleted() && hero.GetItemCount(p6Sword) > 0
        Return 94
    ElseIf a == p6Who[100] && hero.GetWorldSpace() == p6Tamriel && hero.GetPositionZ() > 36800.0 && hero.IsInLocation(Game.GetForm(0x192BB) as Location)
        Return 100
    EndIf
    Return 0
EndFunction

Function p6Finish(Int n)
    Float seconds = Utility.GetCurrentRealTime() - p6Start
    If n == 61 || n == 64
        ; Only the corresponding service menu, never the conversation, qualifies.
        Return
    ElseIf n == 94
        If p6Return.IsCompleted() && hero.GetItemCount(p6Sword) < p6Before && p6Who[94].GetItemCount(p6Sword) > 0
            p6Keep(94, 4)
        EndIf
    ElseIf n == 82
        If p6Tour.GetStage() == 40 && p6Walk.IsPlaying()
            p6StartScene(82, p6Walk)
        Else
            ; Stage 40 QF can start the tour just after Dialogue Menu closes.
            p6TourLimit = clock + 10
        EndIf
    ElseIf n == 67 || n == 76 || n == 85
        If seconds >= 8.0 && !p6Who[n].GetCurrentScene()
            p6Keep(n, 3)
        EndIf
    ElseIf seconds >= 2.5
        p6Keep(n, 3)
    EndIf
EndFunction

Function PeopleMenu(String menu, Bool opening)
    If menu == "Dialogue Menu" && opening
        p6Talk = 0
        p6Service = 0
        Actor a = Game.GetDialogueTarget() as Actor
        If !a
            a = hero.GetDialogueTarget()
        EndIf
        Int found = p6Identify(a)
        If found && Eligible(found)
            p6TalkDay = Today()
            p6Start = Utility.GetCurrentRealTime()
            If found == 94
                p6Before = hero.GetItemCount(p6Sword)
            EndIf
            p6Talk = found
        EndIf
    ElseIf menu == "Dialogue Menu"
        Int n = p6Talk
        p6Talk = 0
        If n && p6TalkDay == Today() && Together() && p6Present(p6Who[n], 900.0)
            p6Finish(n)
        EndIf
    ElseIf menu == "BarterMenu" || menu == "Training Menu"
        Int trader = 61
        If menu == "Training Menu"
            trader = 64
        EndIf
        If opening
            p6Service = 0
            Actor vendor = Game.GetDialogueTarget() as Actor
            If !vendor
                vendor = hero.GetDialogueTarget()
            EndIf
            If (!vendor && p6Talk != trader) || (vendor && vendor != p6Who[trader]) || p6Identify(p6Who[trader]) != trader
                Return
            EndIf
            p6TalkDay = Today()
            If trader == 61
                p6Before = hero.GetItemCount(Game.GetForm(0xF))
            Else
                p6Skill = hero.GetBaseActorValue("Marksman")
            EndIf
            p6Service = trader
        ElseIf trader == p6Service
            p6Service = 0
            If p6TalkDay == Today() && Together() && p6Present(p6Who[trader], 650.0)
                If trader == 61 && hero.GetParentCell() == p6Shop && hero.GetItemCount(Game.GetForm(0xF)) < p6Before
                    p6Keep(61, 4)
                ElseIf trader == 64 && hero.GetBaseActorValue("Marksman") > p6Skill
                    p6Keep(64, 4)
                EndIf
            EndIf
        EndIf
    EndIf
EndFunction

Function p6StartScene(Int n, Scene s)
    ; Local action numbers from SCEN ANAM/INAM. Require a completed speech
    ; while the party is present, not just the fact that a scene is playing.
    If n == 82
        p6Action = 13
    ElseIf n == 73
        p6Action = 5
    ElseIf n == 58
        ; Nazeem speaks first in both scenes. Action 2 is the shopkeeper's.
        p6Action = 1
    ElseIf s == Game.GetForm(0xA9576)
        p6Action = 1
    ElseIf s == Game.GetForm(0xA9573)
        p6Action = 3
    Else
        ; MS06Start Jarl alias 2. Falk speaks in action 72.
        p6Action = 18
    EndIf
    If s.IsActionComplete(p6Action)
        Return
    EndIf
    p6Speech = False
    p6SceneId = n
    p6SceneDay = Today()
    p6Demo = s
    p6Samples = 1
    p6Last = clock
    p6First = hero.GetParentCell()
    p6Moved = False
EndFunction

Function p6SceneTick(Bool close)
    Int n = p6SceneId
    If !n
        Return
    EndIf
    If p6SceneDay != Today() || !p6Alive(p6Who[n])
        p6SceneId = 0
    ElseIf !p6Demo.IsPlaying()
        p6SceneId = 0
        If n == 82
            If p6Speech && p6Moved && p6Samples >= 6 && p6Tour.GetStage() >= 40 && clock - p6Last <= 12 && close && p6Present(p6Who[82], 1100.0)
                p6Keep(n, 4)
            EndIf
        ElseIf p6Speech && p6Samples >= 3 && clock - p6Last <= 6
            p6Keep(n, 3)
        EndIf
    ElseIf n == 82 && clock - p6Last > 12
        p6SceneId = 0
    ElseIf close && p6Present(p6Who[n], 1100.0)
        If p6Demo.IsActionComplete(p6Action)
            p6Speech = True
        EndIf
        p6Samples += 1
        p6Last = clock
        If hero.GetParentCell() != p6First
            p6Moved = True
        EndIf
    ElseIf n != 82 && (!p6Speech || p6Samples < 3)
        p6SceneId = 0
    EndIf
EndFunction

Function p6StartCrowd(Cell here, WorldSpace world)
    If p6SceneId
        Return
    EndIf
    If here == p6Blue && Eligible(88) && p6Present(p6Who[88], 1000.0)
        Scene court = p6Who[88].GetCurrentScene()
        If court && (court == Game.GetForm(0xA9576) || court == Game.GetForm(0xA9573) || court == Game.GetForm(0x96555)) && court.IsPlaying()
            p6StartScene(88, court)
        EndIf
    ElseIf world == p6Rift && Eligible(73) && p6Crowd.IsPlaying() && p6Present(p6Who[73], 1000.0)
        If Math.Abs(hero.GetPositionX() - 173500.0) < 1500.0 && Math.Abs(hero.GetPositionY() + 97000.0) < 1500.0
            p6StartScene(73, p6Crowd)
        EndIf
    ElseIf world == whiterun && Eligible(58) && p6Market(850.0) && p6Present(p6Who[58], 650.0)
        Scene debate = p6Who[58].GetCurrentScene()
        If debate && (debate == Game.GetForm(0xE0DAA) || debate == Game.GetForm(0xD2ABF)) && debate.IsPlaying()
            p6StartScene(58, debate)
        EndIf
    EndIf
EndFunction

Function p6Sun()
    Actor serana = p6Who[46]
    If !p6Hood || !Eligible(46) || !p6Present(serana, 580.0)
        p6BareDay = 0
        Return
    EndIf
    If !serana.IsEquipped(p6Hood)
        p6BareDay = Today()
        p6Bare = clock
    ElseIf p6BareDay
        If p6BareDay == Today() && clock - p6Bare <= 6 && !hero.IsInInterior() && !serana.IsInInterior() && Hour() >= 8.0 && Hour() < 17.0
            Weather sky = Weather.GetCurrentWeather()
            If sky && sky.GetClassification() == 0 && Weather.GetCurrentWeatherTransition() >= 0.95
                p6Keep(46, 4)
            EndIf
        EndIf
        p6BareDay = 0
    EndIf
EndFunction

Int Function p6QuietLook(Cell here, WorldSpace world)
    If here == palace && (Eligible(49) || Eligible(55)) && p6Present(p6Who[49], 850.0) && p6Lord()
        If Eligible(55) && p6Present(p6Who[55], 540.0) && p6Who[49].GetDistance(p6Who[55]) < 680.0 && !p6Who[55].GetCurrentScene()
            If !Eligible(49) || hero.GetDistance(p6Who[55]) < hero.GetDistance(p6Who[49])
                Return 55
            EndIf
        EndIf
        If Eligible(49) && hero.GetDistance(p6Who[49]) < 540.0
            Return 49
        EndIf
    ElseIf here == p6Dour && Eligible(70) && p6Present(p6Who[70], 660.0) && p6Role(70)
        ObjectReference board = Game.GetForm(0x99D19) as ObjectReference
        If board && board.Is3DLoaded() && hero.GetDistance(board) < 470.0 && p6Who[70].GetDistance(board) < 620.0 && niv.GetDistance(board) < 700.0 && hero.HasLOS(board)
            Return 70
        EndIf
    ElseIf here == p6Library && Eligible(79) && p6Present(p6Who[79], 550.0)
        Return 79
    ElseIf world == p6Tamriel && Eligible(97) && p6Present(p6Who[97], 420.0)
        Actor owner = Game.GetForm(0xDC17A) as Actor
        If owner && owner.Is3DLoaded() && owner.IsDead() && hero.GetDistance(owner) < 350.0 && p6Who[97].GetDistance(owner) < 560.0 && niv.HasLOS(owner) && hero.IsInLocation(Game.GetForm(0xF6F13) as Location)
            Return 97
        EndIf
    EndIf
    Return 0
EndFunction

Function p6Hear(WorldSpace world)
    ; A direct greeting need not open Dialogue Menu.
    Actor speaker = None
    If world == whiterun && Eligible(58) && p6Market(850.0)
        speaker = p6Who[58]
    ElseIf world == p6Tamriel && Eligible(91)
        speaker = p6Who[91]
    EndIf
    If !speaker || !speaker.Is3DLoaded() || speaker.GetDialogueTarget() != hero || !p6Present(speaker, 450.0) || speaker.GetCurrentScene()
        p6Reply = None
    ElseIf p6Reply == speaker && p6LookDay == Today()
        If speaker == p6Who[58]
            p6Keep(58, 3)
        ElseIf p6Wild()
            p6Keep(91, 3)
        EndIf
    Else
        p6Reply = speaker
        p6LookDay = Today()
    EndIf
EndFunction

Function PeopleTick()
    Bool close = Together() && !hero.IsInCombat() && !niv.IsInCombat()
    If p6Wait && (p6Day != Today() || (line < 0 && Heard(p6Wait) && !Eligible(p6Wait) && opened != p6Wait && request != p6Wait) || !p6Role(p6Wait))
        p6Wait = 0
    EndIf
    If p6TourLimit && (clock > p6TourLimit || p6TalkDay != Today() || !close)
        p6TourLimit = 0
    ElseIf p6TourLimit && p6Tour.GetStage() == 40 && p6Walk.IsPlaying() && p6Present(p6Who[82], 1000.0)
        p6StartScene(82, p6Walk)
        p6TourLimit = 0
    EndIf
    p6SceneTick(close)
    If !close
        p6BareDay = 0
        p6Reply = None
        p6Look = 0
        Return
    EndIf
    Cell here = hero.GetParentCell()
    WorldSpace world = hero.GetWorldSpace()
    p6Sun()
    p6StartCrowd(here, world)
    p6Hear(world)
    Int looking = p6QuietLook(here, world)
    If looking && p6Look == looking && p6LookDay == Today()
        p6Keep(looking, 1)
    EndIf
    p6Look = looking
    p6LookDay = Today()
    If p6Wait && Eligible(p6Wait) && PeopleOK(p6Wait) && Safe() && !Music()
        Offer(p6Wait)
    EndIf
EndFunction

; world
Function WorldLoading()
    ; Door transitions must retain the previous room and tomb keywords.
    w6Night = 0
    w6Dawn = 0
    w6Steps = 0
    w6Late = False
    w6Crossing = 0
EndFunction

Function WorldBreak()
    w6Room = None
    w6Inside = False
    w6Tomb = False
    w6HaveSample = False
    w6Sample = 0
    w6Date = 0.0
    w6Entered = 0
    w6Exit = 0
    WorldLoading()
    w6Sky = -1
    w6Snow = 0
    w6Footsteps = 0
    w6Wet = 0
    w6Soaked = 0
    w6Dry = 0
    w6Altar = None
    w6Blessed = 0
    w6Stay = 0
    w6Round = 0
EndFunction

Function WorldClear()
    WorldBreak()
EndFunction

Function WorldInit()
    WorldBreak()
EndFunction

Bool Function w6Live(ObjectReference r)
    Return r && !r.IsDisabled() && !r.IsDeleted() && r.Is3DLoaded()
EndFunction

ObjectReference Function w6Find(Int id, Float radius)
    Form template = Game.GetForm(id)
    If template
        ObjectReference r = Game.FindClosestReferenceOfTypeFromRef(template, hero, radius)
        If w6Live(r) && r.GetBaseObject() == template && hero.GetDistance(r) <= radius
            Return r
        EndIf
    EndIf
    Return None
EndFunction

Bool Function NearbyBase(Int id, Float radius)
    Return w6Find(id, radius) != None
EndFunction

Bool Function w6Loc(Int id)
    Location site = hero.GetCurrentLocation()
    Return site && site.HasKeyword(Game.GetForm(id) as Keyword)
EndFunction

Bool Function WildArea()
    If hero.IsInInterior() || hero.GetWorldSpace() != Game.GetForm(0x3C)
        Return False
    EndIf
    Location site = hero.GetCurrentLocation()
    If !site
        Return True
    EndIf
    ; Town, city, settlement, habitation, fort, military, bandit, giant, Forsworn.
    Return !site.HasKeyword(Game.GetForm(0x13166) as Keyword) && !site.HasKeyword(Game.GetForm(0x13168) as Keyword) && !site.HasKeyword(Game.GetForm(0x13167) as Keyword) && !site.HasKeyword(Game.GetForm(0x39793) as Keyword) && !site.HasKeyword(Game.GetForm(0x130E7) as Keyword) && !site.HasKeyword(Game.GetForm(0x130E8) as Keyword) && !site.HasKeyword(Game.GetForm(0x130DF) as Keyword) && !site.HasKeyword(Game.GetForm(0x130E5) as Keyword) && !site.HasKeyword(Game.GetForm(0x130EE) as Keyword)
EndFunction

Bool Function AtFire()
    If hero.IsInInterior()
        Return NearbyBase(0x35F4A, 330.0) || NearbyBase(0x35F49, 275.0)
    EndIf
    ; Only burning, ordinary fires. Never cold ashes or giant bonfires.
    Return NearbyBase(0x35F49, 305.0) || NearbyBase(0x35F47, 305.0) || NearbyBase(0xCBB2F, 305.0) || NearbyBase(0xDB682, 305.0) || NearbyBase(0xC2BF1, 305.0)
EndFunction

Bool Function AtFork()
    ObjectReference post = w6Find(0x3AF9D, 430.0)
    If !post || !WildArea()
        Return False
    EndIf
    ; Multiple destination boards at each selected Skyrim.esm post.
    Int r = post.GetFormID()
    Return r == 0x54C2C || r == 0xF0B02 || r == 0xF1519 || r == 0xF1511 || r == 0xD99B5 || r == 0xD99AE || r == 0xDB3EA || r == 0xD99A2 || r == 0xDB3BF || r == 0xDB3CD || r == 0xEDC28 || r == 0xEE280 || r == 0xEE272 || r == 0xDB38F || r == 0xD99C7 || r == 0xDB3B8
EndFunction

Bool Function w6Moving(Actor who)
    Return who.IsRunning() || who.IsSprinting() || who.GetAnimationVariableFloat("Speed") > 8.0
EndFunction

Bool Function w6Still()
    Return !w6Moving(hero) && !w6Moving(niv)
EndFunction

Bool Function w6Lashes()
    ; Biped slots 30/31, 42, 44 and 55 cover common head/face gear.
    Return hero.GetDistance(niv) < 185.0 && Math.Abs(hero.GetHeadingAngle(niv)) < 48.0 && Math.Abs(niv.GetHeadingAngle(hero)) < 48.0 && !hero.GetWornForm(1) && !hero.GetWornForm(2) && !hero.GetWornForm(4096) && !hero.GetWornForm(16384) && !hero.GetWornForm(33554432)
EndFunction

Bool Function w6Pair()
    ObjectReference[] people = PO3_SKSEFunctions.FindAllReferencesOfFormType(hero, 62, 1150.0)
    ; Some filters report the NPC base type rather than the placed ACHR type.
    If people.Length == 0
        people = PO3_SKSEFunctions.FindAllReferencesOfFormType(hero, 43, 1150.0)
    EndIf
    Int j = people.Length
    Bool companionSeen = False
    While j > 0
        j -= 1
        If people[j] == niv
            companionSeen = True
        ElseIf people[j] && people[j] != hero && !people[j].IsDisabled()
            Return False
        EndIf
    EndWhile
    Return companionSeen
EndFunction

Bool Function w6SnowMaterial(String material)
    ; Accept both abbreviated material labels and Skyrim.esm MATT EDIDs.
    Return material == "Snow" || material == "SnowStairs" || material == "StairsSnow" || material == "SnowMaterial" || material == "MaterialSnow" || material == "MaterialStairsSnow"
EndFunction

Bool Function w6SnowUnderfoot()
    Float x = hero.GetPositionX()
    Float y = hero.GetPositionY()
    Float z = hero.GetPositionZ()
    String ground = PO3_SKSEFunctions.GetSurfaceMaterialType(x, y, z)
    Return w6SnowMaterial(ground) || ((ground == "" || ground == "None") && w6SnowMaterial(PO3_SKSEFunctions.GetLandMaterialType(x, y, z)))
EndFunction

Bool Function w6Rock()
    Return NearbyBase(0x3F863, 280.0) || NearbyBase(0x398A8, 280.0) || NearbyBase(0x9704B, 320.0) || NearbyBase(0x99248, 320.0)
EndFunction

Bool Function w6Fog(Int id)
    Return id == 0xC821E || id == 0x10A232 || id == 0x10A235 || id == 0x10A239 || id == 0x10A23E || id == 0x10A7A7 || id == 0x10FE7E
EndFunction

Bool Function w6Plains()
    ; Whiterun tundra, away from the city. Direction is checked separately.
    Float x = hero.GetPositionX()
    Float y = hero.GetPositionY()
    Return x > -61000.0 && x < 26000.0 && y > -23000.0 && y < 25000.0 && WildArea()
EndFunction

Bool Function w6WeatherOK(Int n, Weather sky, Int kind, Float h)
    If kind < 0 || !sky
        Return False
    ElseIf n == 142
        Return w6Snow > clock && kind == 3 && sky.GetFormID() == 0x4D7FB && w6Still() && w6Lashes()
    ElseIf n == 143
        Return kind == 3 && w6Footsteps >= 3 && sky.GetFormID() == 0x4D7FB && h >= 7.0 && h < 18.0 && w6Moving(hero) && w6SnowUnderfoot()
    ElseIf n == 144
        Return kind == 3 && sky.GetFormID() == 0xC8221 && hero.GetDistance(niv) <= 350.0
    ElseIf n == 145
        Return kind == 2 && w6Wet >= 3 && w6Moving(hero)
    ElseIf n == 146
        Return kind == 0 && w6Dry > clock
    ElseIf n == 147
        Return w6Fog(sky.GetFormID()) && w6Still() && w6Plains()
    ElseIf n == 152
        Return w6Dawn > clock && h >= 5.0 && h < 7.0
    ElseIf kind != 0
        Return False
    ElseIf n == 148
        Return h >= 5.0 && h < 7.5 && Math.Abs(hero.GetAngleZ() - 90.0) <= 35.0 && w6Plains()
    ElseIf n == 149
        Return h >= 17.0 && h < 19.5 && w6Still() && Math.Abs(hero.GetAngleZ() - 135.0) <= 32.0 && w6Plains()
    ElseIf n == 150
        Return h >= 11.5 && h < 13.0 && w6Still() && w6Stay >= 2 && WildArea()
    ElseIf n == 151
        Return (h >= 21.0 || h < 4.5) && w6Moving(hero) && WildArea() && w6Pair()
    ElseIf n == 153
        Return h >= 9.0 && h < 17.0 && w6Stay >= 2 && w6Still() && w6Rock() && WildArea() && !w6SnowUnderfoot()
    EndIf
    Return False
EndFunction

Bool Function w6Bottle(Int id)
    ObjectReference bottle = w6Find(id, 385.0)
    Return bottle && hero.HasLOS(bottle)
EndFunction

Bool Function w6Shelf()
    ObjectReference shelf = w6Find(0xDC9E7, 215.0)
    If !shelf
        Return False
    EndIf
    ; Either a bound shelf inventory item or a displayed book in the shelf volume.
    Int j = shelf.GetNumItems()
    If j > 0
        Form item = shelf.GetNthForm(0)
        If item && item.GetType() == 27
            Return True
        EndIf
    EndIf
    ObjectReference[] books = PO3_SKSEFunctions.FindAllReferencesOfFormType(shelf, 27, 70.0)
    j = books.Length
    While j > 0
        j -= 1
        If w6Live(books[j])
            Return True
        EndIf
    EndWhile
    Return False
EndFunction

Bool Function w6Gear()
    ObjectReference gear = w6Find(0x98663, 405.0)
    If gear
        ; The vanilla mesh uses an HKX graph. Its script switches to On
        ; after playing fixLoop and back to off on the next activation.
        defaultDweGearScript mechanism = gear as defaultDweGearScript
        If mechanism
            Return mechanism.GetState() == "On"
        EndIf
        String anim = PO3_SKSEFunctions.GetActiveGamebryoAnimation(gear)
        Return anim == "startLooping" || anim == "fixLoop" || anim == "loop" || anim == "looping"
    EndIf
    Return False
EndFunction

Bool Function w6RoomOK(Int n, Float h)
    If n == 157
        Return w6Still() && Lodging() && AtFire()
    ElseIf n == 158
        Return w6Entered > clock && AtInn() && h >= 17.0 && h < 22.0 && (w6Bottle(0x3133C) || w6Bottle(0x3133B) || w6Bottle(0x34C5D))
    ElseIf n == 161
        Return w6Entered > clock && AtHome() && hero.GetParentCell() == Game.GetForm(0x165A8) && NearbyBase(0x24E26, 495.0)
    ElseIf n == 162
        Return AtHome() && w6Still() && w6Shelf()
    ElseIf n == 166
        ; A loose epitaph is gone if the player actually takes it.
        Return hero.GetParentCell() == Game.GetForm(0xA5A71) && w6Loc(0x130F2) && NearbyBase(0xE7A33, 300.0)
    ElseIf n == 167
        Return w6Loc(0x130F0) && w6Gear()
    ElseIf n == 168
        ; Both FX have their own SNAM sound descriptor.
        Return (w6Loc(0x130EF) || w6Loc(0x100819)) && (NearbyBase(0x2C68B, 355.0) || NearbyBase(0x2C68A, 355.0))
    EndIf
    Return False
EndFunction

Bool Function w6Bridge()
    ObjectReference deck = PO3_SKSEFunctions.GetObjectUnderFeet(hero)
    If !w6Live(deck) || deck.GetBaseObject() != Game.GetForm(0x22468)
        Return False
    EndIf
    ; Each selected reference crosses placed rapids or rapids sound emitters.
    Int id = deck.GetFormID()
    Return id == 0x22469 || id == 0xBF555 || id == 0x3AC46 || id == 0xA7ED6 || id == 0x62E48 || id == 0xAE336 || id == 0x95905 || id == 0x958E3
EndFunction

Bool Function w6Pool()
    Float x = hero.GetPositionX()
    Float y = hero.GetPositionY()
    If x < 92000.0 || x > 165000.0 || y < -44500.0 || y > 18000.0
        Return False
    EndIf
    If !NearbyBase(0x7D44F, 975.0) && !NearbyBase(0x713C6, 975.0) && !NearbyBase(0x897CC, 975.0) && !NearbyBase(0xDADE2, 975.0)
        Return False
    EndIf
    Return NearbyBase(0x30B39, 570.0) || NearbyBase(0x16D4B, 570.0) || NearbyBase(0xE4E22, 570.0) || NearbyBase(0xE4E24, 570.0)
EndFunction

Int Function w6Shrine(Int effectID)
    If effectID == 0xFB989
        Return 0xD9883
    ElseIf effectID == 0xFB98A
        Return 0xD9881
    ElseIf effectID == 0xFB98D
        Return 0x71854
    ElseIf effectID == 0xFB98E
        Return 0xD9885
    ElseIf effectID == 0xFB98F
        Return 0xD987F
    ElseIf effectID == 0xFB990
        Return 0xD9887
    ElseIf effectID == 0xFB991
        Return 0xD987D
    ElseIf effectID == 0xFB992
        Return 0x100780
    ElseIf effectID == 0xFB993
        Return 0xD987B
    EndIf
    Return 0
EndFunction

Function WorldBlessing(MagicEffect effect)
    If !effect
        Return
    EndIf
    Int id = w6Shrine(effect.GetFormID())
    If id && Together() && WildArea()
        ObjectReference shrine = w6Find(id, 230.0)
        If shrine && !shrine.IsActivationBlocked()
            Quest[] tasks = PO3_SKSEFunctions.GetActiveAssociatedQuests(shrine, False)
            If tasks.Length == 0
                w6Altar = shrine
                w6Blessed = clock + 45
            EndIf
        EndIf
    EndIf
EndFunction

Bool Function w6RoadOK(Int n, Int kind, Float h)
    If n == 169
        If hero.GetWorldSpace() != Game.GetForm(0x3C)
            Return False
        EndIf
        ; The last word may be spoken on the far bank. Only a line that
        ; actually began on this bridge can use the short finishing grace.
        If line == 169 && w6Crossing > clock
            Float bx = hero.GetPositionX() - w6DeckX
            Float by = hero.GetPositionY() - w6DeckY
            Return bx * bx + by * by <= 7840000.0
        EndIf
        If h >= 7.0 && h < 18.0 && w6Moving(hero) && w6Bridge()
            w6DeckX = hero.GetPositionX()
            w6DeckY = hero.GetPositionY()
            w6Crossing = clock + 12
            Return True
        EndIf
        Return False
    ElseIf n == 170
        Return w6Still() && AtFire() && WildArea()
    ElseIf n == 171
        Return w6Exit > clock && h >= 7.0 && h < 18.0 && kind == 0
    ElseIf n == 172
        Return w6Pool() && WildArea()
    ElseIf n == 173
        Return w6Blessed > clock && w6Live(w6Altar) && WildArea() && hero.GetDistance(w6Altar) > 440.0 && hero.GetDistance(w6Altar) < 2800.0
    ElseIf n == 174
        Return w6Still() && AtFork()
    EndIf
    Return False
EndFunction

Int Function w6Class(Weather sky)
    If sky && Weather.GetCurrentWeatherTransition() >= 0.90
        Return sky.GetClassification()
    EndIf
    Return -1
EndFunction

Bool Function w6Match(Int n, Bool inside, Weather sky, Int kind, Float h)
    If inside
        Return w6RoomOK(n, h)
    ElseIf n >= 142 && n <= 153
        Return w6WeatherOK(n, sky, kind, h)
    ElseIf n >= 169 && n <= 174
        Return w6RoadOK(n, kind, h)
    EndIf
    Return False
EndFunction

Bool Function WorldOK(Int n)
    ; The common controller handles conversation safety and cooldowns.
    If !w6HaveSample || clock - w6Sample > 14 || !Together()
        Return False
    EndIf
    If hero.IsInInterior()
        Return w6Room == hero.GetParentCell() && w6RoomOK(n, Hour())
    EndIf
    Weather sky = Weather.GetCurrentWeather()
    Return w6Match(n, False, sky, w6Class(sky), Hour())
EndFunction

Function w6Consider(Int n, Bool inside, Weather sky, Int kind, Float h)
    If Eligible(n) && w6Match(n, inside, sky, kind, h)
        Offer(n)
    EndIf
EndFunction

Function w6Outside(Int kind, Float h)
    If kind == 3 && w6Sky >= 0 && w6Sky != 3
        w6Snow = clock + 32
    ElseIf kind >= 0 && kind != 3
        w6Snow = 0
    EndIf
    If kind == 3 && w6Moving(hero)
        w6Footsteps += 1
    Else
        w6Footsteps = 0
    EndIf
    If kind == 2
        w6Wet += 1
        w6Dry = 0
        If w6Wet >= 3
            w6Soaked = clock + 135
        EndIf
    Else
        w6Wet = 0
        If kind == 0 && w6Soaked > clock
            w6Dry = clock + 38
            w6Soaked = 0
        ElseIf kind == 3
            w6Soaked = 0
            w6Dry = 0
        EndIf
    EndIf
    If kind >= 0
        w6Sky = kind
    EndIf
    ; Follow across exterior cell seams. Require real movement in both
    ; halves of the night, not merely a player left idle in the wilderness.
    If h >= 23.0 || h < 5.0
        Int expected = Today()
        If h >= 23.0
            expected += 1
        EndIf
        Float x = hero.GetPositionX()
        Float y = hero.GetPositionY()
        If w6Night != expected
            w6Steps = 0
            w6Late = False
            If h >= 23.0 || h < 2.0
                w6Night = expected
            EndIf
        ElseIf w6Moving(hero)
            Float dx = x - w6TravelX
            Float dy = y - w6TravelY
            Float distanceSq = dx * dx + dy * dy
            If distanceSq >= 2500.0 && distanceSq < 16000000.0
                If h >= 2.0 && h < 5.0 && w6Steps > 0
                    w6Late = True
                EndIf
                If w6Steps > 0 || h >= 23.0 || h < 2.0
                    w6Steps += 1
                EndIf
            EndIf
        EndIf
        w6TravelX = x
        w6TravelY = y
    Else
        If h < 7.0 && w6Night == Today() && w6Late && w6Steps >= 12
            w6Dawn = clock + 65
        EndIf
        w6Night = 0
    EndIf
EndFunction

Function WorldTick()
    If !Together()
        WorldBreak()
        Return
    EndIf
    Float date = Utility.GetCurrentGameTime()
    If w6HaveSample && (date < w6Date || date - w6Date > 0.015 || clock - w6Sample > 14)
        WorldBreak()
    EndIf
    Bool inside = hero.IsInInterior()
    Cell room = hero.GetParentCell()
    Float h = Hour()
    If room != w6Room || inside != w6Inside
        w6Stay = 0
        w6Entered = 0
        If w6HaveSample && inside && !w6Inside
            w6Entered = clock + 45
        ElseIf w6HaveSample && !inside && w6Inside && w6Tomb
            w6Exit = clock + 32
        EndIf
        w6Tomb = inside && (w6Loc(0x130E2) || w6Loc(0x130F2))
        w6Room = room
        w6Inside = inside
    EndIf
    w6HaveSample = True
    w6Sample = clock
    w6Date = date
    w6Round = (w6Round + 1) % 3
    If w6Still()
        w6Stay += 1
    Else
        w6Stay = 0
    EndIf
    If w6Blessed <= clock
        w6Altar = None
    EndIf
    If inside
        w6Exit = 0
        WorldLoading()
        w6Sky = -1
        w6Snow = 0
        w6Footsteps = 0
        w6Wet = 0
        w6Soaked = 0
        w6Dry = 0
        w6Altar = None
        w6Blessed = 0
        If Safe()
            If AtHome()
                w6Consider(161, True, None, -1, h)
                w6Consider(162, True, None, -1, h)
                w6Consider(157, True, None, -1, h)
            ElseIf AtInn()
                w6Consider(158, True, None, -1, h)
                w6Consider(157, True, None, -1, h)
            Else
                w6Consider(166, True, None, -1, h)
                w6Consider(167, True, None, -1, h)
                w6Consider(168, True, None, -1, h)
            EndIf
        EndIf
        Return
    EndIf
    Weather sky = Weather.GetCurrentWeather()
    Int kind = w6Class(sky)
    w6Outside(kind, h)
    If !Safe()
        Return
    EndIf
    If w6Blessed > clock
        w6Consider(173, False, sky, kind, h)
    EndIf
    If w6Exit > clock
        w6Consider(171, False, sky, kind, h)
    EndIf
    If w6Dawn > clock
        w6Consider(152, False, sky, kind, h)
    EndIf
    If kind == 3
        w6Consider(142, False, sky, kind, h)
        w6Consider(143, False, sky, kind, h)
        w6Consider(144, False, sky, kind, h)
    ElseIf kind == 2
        w6Consider(145, False, sky, kind, h)
    ElseIf kind == 0
        w6Consider(146, False, sky, kind, h)
        w6Consider(148, False, sky, kind, h)
        w6Consider(149, False, sky, kind, h)
        w6Consider(150, False, sky, kind, h)
        w6Consider(151, False, sky, kind, h)
    EndIf
    If kind >= 0
        w6Consider(147, False, sky, kind, h)
    EndIf
    w6Consider(169, False, sky, kind, h)
    w6Consider(174, False, sky, kind, h)
    ; Spread less time-sensitive base lookups over three samples.
    If w6Round == 1
        w6Consider(170, False, sky, kind, h)
    ElseIf w6Round == 2
        w6Consider(172, False, sky, kind, h)
    ElseIf kind == 0
        w6Consider(153, False, sky, kind, h)
    EndIf
EndFunction

; update
Event OnUpdate()
    If !ready || working
        Return
    EndIf
    working = True
    If !Utility.IsInMenuMode()
        clock += tickStep
    EndIf
    If line >= 0
        If (line < 2000 && !Near()) || (line >= 2000 && line < 3000 && !S8Present()) || (line >= 3000 && !T9WithNiv()) || !Calm(hero) || !Calm(niv) || UI.IsMenuOpen("Book Menu")
            interrupted = True
        EndIf
        If clock >= timeout
            line = -1
            r8Active = 0
            ClearWindow()
        EndIf
    EndIf
    If !Member()
        If wasMember
            d6Away = Today()
            D2Away()
            wasMember = False
            ClearWindow()
            ResetEvidence()
            DailyClear()
            CitiesClear()
            WorldClear()
            PeopleClear()
            BondBreak()
            greeting.SetValue(0.0)
            chat.SetValue(0.0)
        EndIf
    Else
        If !wasMember
            If d6Away > 0 && Today() - d6Away >= 3
                d6Miss = True
            EndIf
            BondSync()
        EndIf
        wasMember = True
        Manual()
        If Near() && niv.GetActorValue("WaitingForPlayer") < 0.5
            seen = clock
            D2NearTick()
            PeopleTick()
            Observe()
            DailyWalk()
            ActivityTick()
            If clock >= d6NextSample
                d6NextSample = clock + 4
                CitiesTick()
                WorldTick()
                DailyRest()
            EndIf
            Refresh()
        Else
            D2Away()
            ClearWindow()
            sneak = 0
            togetherSwimming = False
            If clock - seen > 15 && lastCell
                Int oldWait = waitingSince
                ResetEvidence()
                waitingSince = oldWait
                DailyClear()
                CitiesClear()
                WorldClear()
                PeopleClear()
            EndIf
        EndIf
        BondTick()
        ; LAB_TICK
    EndIf
    R8Tick()
    T9Tick()
    Q30Watch()
    Q30LabTick()
    If r8Idle || clock < nextBark || line >= 0 || request || opened || (wasMember && (!Safe() || Music()))
        quiet.SetValue(1.0)
    Else
        quiet.SetValue(0.0)
    EndIf
    working = False
    If wasMember
        RegisterForSingleUpdate(tickStep as Float)
    Else
        RegisterForSingleUpdate(4.0)
    EndIf
EndEvent

Function Configure()
    tickStep = 2
    tuneCoolMin = 90
    tuneCoolMax = 150
    tuneFriend = 16
    tuneTrust = 55
    tuneFriendTime = 10800
    tuneTrustTime = 54000
    tuneBattle = 3
    tuneBattleGap = 120
    tunePlace = 2
    tunePlaceCap = 4
    tuneTalkGap = 240
    tuneAnswer = 2
    tuneEcho = 2
    tuneStory = 4
    tuneTravelStep = 60
    tuneWindow = 90
    tuneRepeat = 3
EndFunction

Int Function ParentLine(Int n)
    If n > 1000
        Int keyD2 = D2Parent(n - 1000)
        If keyD2
            Return 1000 + keyD2
        EndIf
        Return 0
    EndIf
    If n == 14 || n == 16
        Return 13
    EndIf
    If n == 19 || n == 21
        Return 18
    EndIf
    If n == 24 || n == 26
        Return 23
    EndIf
    If n == 29 || n == 31
        Return 28
    EndIf
    If n == 34 || n == 36
        Return 33
    EndIf
    If n == 39 || n == 41
        Return 38
    EndIf
    If n == 44 || n == 45
        Return 43
    EndIf
    If n == 47 || n == 48
        Return 46
    EndIf
    If n == 50 || n == 51
        Return 49
    EndIf
    If n == 53 || n == 54
        Return 52
    EndIf
    If n == 56 || n == 57
        Return 55
    EndIf
    If n == 59 || n == 60
        Return 58
    EndIf
    If n == 62 || n == 63
        Return 61
    EndIf
    If n == 65 || n == 66
        Return 64
    EndIf
    If n == 68 || n == 69
        Return 67
    EndIf
    If n == 71 || n == 72
        Return 70
    EndIf
    If n == 74 || n == 75
        Return 73
    EndIf
    If n == 77 || n == 78
        Return 76
    EndIf
    If n == 80 || n == 81
        Return 79
    EndIf
    If n == 83 || n == 84
        Return 82
    EndIf
    If n == 86 || n == 87
        Return 85
    EndIf
    If n == 89 || n == 90
        Return 88
    EndIf
    If n == 92 || n == 93
        Return 91
    EndIf
    If n == 95 || n == 96
        Return 94
    EndIf
    If n == 98 || n == 99
        Return 97
    EndIf
    If n == 101 || n == 102
        Return 100
    EndIf
    Return 0
EndFunction


Int Function FollowLine(Int n)
    If n > 1000
        Int keyD2 = D2Follow(n - 1000)
        If keyD2
            Return 1000 + keyD2
        EndIf
        Return 0
    EndIf
    If n == 15
        Return 14
    EndIf
    If n == 17
        Return 16
    EndIf
    If n == 20
        Return 19
    EndIf
    If n == 22
        Return 21
    EndIf
    If n == 25
        Return 24
    EndIf
    If n == 27
        Return 26
    EndIf
    If n == 30
        Return 29
    EndIf
    If n == 32
        Return 31
    EndIf
    If n == 35
        Return 34
    EndIf
    If n == 37
        Return 36
    EndIf
    If n == 40
        Return 39
    EndIf
    If n == 42
        Return 41
    EndIf
    Return 0
EndFunction


Bool Function Answered(Int n)
    If n == 13
        Return Heard(14) > 0 || Heard(16) > 0
    EndIf
    If n == 18
        Return Heard(19) > 0 || Heard(21) > 0
    EndIf
    If n == 23
        Return Heard(24) > 0 || Heard(26) > 0
    EndIf
    If n == 28
        Return Heard(29) > 0 || Heard(31) > 0
    EndIf
    If n == 33
        Return Heard(34) > 0 || Heard(36) > 0
    EndIf
    If n == 38
        Return Heard(39) > 0 || Heard(41) > 0
    EndIf
    If n == 43
        Return Heard(44) > 0 || Heard(45) > 0
    EndIf
    If n == 46
        Return Heard(47) > 0 || Heard(48) > 0
    EndIf
    If n == 49
        Return Heard(50) > 0 || Heard(51) > 0
    EndIf
    If n == 52
        Return Heard(53) > 0 || Heard(54) > 0
    EndIf
    If n == 55
        Return Heard(56) > 0 || Heard(57) > 0
    EndIf
    If n == 58
        Return Heard(59) > 0 || Heard(60) > 0
    EndIf
    If n == 61
        Return Heard(62) > 0 || Heard(63) > 0
    EndIf
    If n == 64
        Return Heard(65) > 0 || Heard(66) > 0
    EndIf
    If n == 67
        Return Heard(68) > 0 || Heard(69) > 0
    EndIf
    If n == 70
        Return Heard(71) > 0 || Heard(72) > 0
    EndIf
    If n == 73
        Return Heard(74) > 0 || Heard(75) > 0
    EndIf
    If n == 76
        Return Heard(77) > 0 || Heard(78) > 0
    EndIf
    If n == 79
        Return Heard(80) > 0 || Heard(81) > 0
    EndIf
    If n == 82
        Return Heard(83) > 0 || Heard(84) > 0
    EndIf
    If n == 85
        Return Heard(86) > 0 || Heard(87) > 0
    EndIf
    If n == 88
        Return Heard(89) > 0 || Heard(90) > 0
    EndIf
    If n == 91
        Return Heard(92) > 0 || Heard(93) > 0
    EndIf
    If n == 94
        Return Heard(95) > 0 || Heard(96) > 0
    EndIf
    If n == 97
        Return Heard(98) > 0 || Heard(99) > 0
    EndIf
    If n == 100
        Return Heard(101) > 0 || Heard(102) > 0
    EndIf
    Return False
EndFunction

Bool Function IsOpener(Int n)
    If n > 1000
        Return D2Opening(n - 1000)
    EndIf
    If n == 13 || n == 18 || n == 23 || n == 28 || n == 33 || n == 38 || n == 43 || n == 46
        Return True
    EndIf
    If n == 49 || n == 52 || n == 55 || n == 58 || n == 61 || n == 64 || n == 67 || n == 70
        Return True
    EndIf
    If n == 73 || n == 76 || n == 79 || n == 82 || n == 85 || n == 88 || n == 91 || n == 94
        Return True
    EndIf
    If n == 97 || n == 100
        Return True
    EndIf
    Return False
EndFunction


Bool Function FriendLine(Int n)
    If n == 9 || n == 10 || n == 11 || n == 12 || n == 33 || n == 34 || n == 35 || n == 36
        Return True
    EndIf
    If n == 37 || n == 38 || n == 39 || n == 40 || n == 41 || n == 42
        Return True
    EndIf
    Return False
EndFunction


Bool Function Rare(Int n)
    If n == 5 || n == 6 || n == 7 || n == 9 || n == 12 || n == 130 || n == 131 || n == 134
        Return True
    EndIf
    If n == 135 || n == 136 || n == 141 || n == 143 || n == 144 || n == 145 || n == 147 || n == 148
        Return True
    EndIf
    If n == 149 || n == 150 || n == 151 || n == 153 || n == 154 || n == 156 || n == 157 || n == 160
        Return True
    EndIf
    If n == 163 || n == 164 || n == 170 || n == 171
        Return True
    EndIf
    Return False
EndFunction


Bool Function ManualLine(Int n)
    If n == 11 || n == 1 || n == 3 || n == 4 || n == 10 || n == 8 || n == 2
        Return True
    EndIf
    Return False
EndFunction


Bool Function SeatBase(Int n)
    If n == 0x10e42f || n == 0x105829 || n == 0x105828 || n == 0x102733 || n == 0xff516 || n == 0xff50e || n == 0xff508 || n == 0xf5b9c
        Return True
    EndIf
    If n == 0xf5b9b || n == 0xf5b9a || n == 0xf5b98 || n == 0xeffda || n == 0xeaa4c || n == 0x42d2f || n == 0x42d2e || n == 0x42be8
        Return True
    EndIf
    If n == 0x42bc3 || n == 0x42bb4 || n == 0x42b8a || n == 0x42b7f || n == 0xdfb39 || n == 0xd4847 || n == 0xc8db9 || n == 0xc84d9
        Return True
    EndIf
    If n == 0xc84d6 || n == 0xc84a4 || n == 0xc674d || n == 0xc674c || n == 0xc2a03 || n == 0xc2a02 || n == 0xc2a01 || n == 0xc2a00
        Return True
    EndIf
    If n == 0xc07f5 || n == 0xc07f4 || n == 0xc07f3 || n == 0xc07f2 || n == 0xb9e04 || n == 0xb9e03 || n == 0xb9e02 || n == 0xb9e01
        Return True
    EndIf
    If n == 0xb9e00 || n == 0xb9dff || n == 0xb9c04 || n == 0xa4ad6 || n == 0xa4abb || n == 0xa4aba || n == 0x6b691 || n == 0x6b57b
        Return True
    EndIf
    If n == 0x74ec6 || n == 0x5e50f || n == 0x4b782 || n == 0x4b781 || n == 0x4b780 || n == 0x4b77f || n == 0x2fcbb || n == 0x2fcb9
        Return True
    EndIf
    If n == 0x2fbc8 || n == 0x27f01 || n == 0x27efb || n == 0x27ef6 || n == 0x27ef4 || n == 0x27ef3 || n == 0x27ef2 || n == 0x27eda
        Return True
    EndIf
    If n == 0x27ed9 || n == 0x27ed8 || n == 0x27ed7 || n == 0x27ec3 || n == 0x27ec2 || n == 0x1ee50 || n == 0x1ee09 || n == 0x1edf7
        Return True
    EndIf
    If n == 0x1edf6 || n == 0xb0105 || n == 0xb0104 || n == 0x3b4b5 || n == 0x3b4b3 || n == 0x3b4b1 || n == 0x3b487 || n == 0x3b46f
        Return True
    EndIf
    If n == 0x3b445 || n == 0x77078 || n == 0x21375 || n == 0x21374 || n == 0x6e7b4 || n == 0x6e7b3 || n == 0x6e7b2 || n == 0x6e7b1
        Return True
    EndIf
    If n == 0x6e7b0 || n == 0x6e7af || n == 0x6e7ae || n == 0x6e7ad || n == 0x6e7ac || n == 0x6e7ab || n == 0x6e7aa || n == 0x6e7a9
        Return True
    EndIf
    If n == 0x6e7a8 || n == 0x6e7a7 || n == 0x6e7a6 || n == 0x6d911 || n == 0x6d90f || n == 0x66024 || n == 0x66015 || n == 0x63df0
        Return True
    EndIf
    If n == 0x36340 || n == 0x3b072 || n == 0x2ec1c || n == 0x2e6cf || n == 0x289d8
        Return True
    EndIf
    Return False
EndFunction

Function D2Init()
    d2Ready = False
    If !d2PageOne
        d2PageOne = new Int[110]
    EndIf
    If !d2PageTwo
        d2PageTwo = new Int[110]
    EndIf
    d2WasNear = False
    D2Filter(False)
    D2ResetTalk()
    d2CriticalUntil = 0
    d2Cry = 0
    Q7Init()
    S7Init()
    PO3_Events_Form.RegisterForDragonSoulGained(Self)
    PO3_Events_Form.RegisterForShoutAttack(Self)
    d2Ready = True
EndFunction

Int Function D2Heard(Int n)
    If n < 1 || n > 220 || !d2PageOne || !d2PageTwo
        Return 0
    ElseIf n <= 110
        Return d2PageOne[n - 1]
    EndIf
    Return d2PageTwo[n - 111]
EndFunction

Function D2Stamp(Int n, Int day)
    If n >= 1 && n <= 110
        d2PageOne[n - 1] = day
    ElseIf n >= 111 && n <= 220
        d2PageTwo[n - 111] = day
    EndIf
EndFunction

Bool Function D2Eligible(Int n)
    If !d2Ready || n < 1 || n > 220 || b6Level < D2Bond(n)
        Return False
    EndIf
    If n == 193 && !Heard(19)
        Return False
    ElseIf n == 217 && (!Heard(40) || Heard(42) || Today() <= Heard(40))
        Return False
    ElseIf n == 218 && (!Heard(42) || Heard(40) || Today() <= Heard(42))
        Return False
    EndIf
    Int doneDay = D2Heard(n)
    If doneDay
        Return D2Rare(n) && Today() - doneDay >= tuneRepeat && lastAuto != n + 1000
    EndIf
    Int origin = D2Parent(n)
    If origin
        Return D2Heard(origin) > 0 && !D2Heard(origin + 1) && !D2Heard(origin + 2)
    EndIf
    Int back = D2Follow(n)
    If back
        Int firstChoice = D2Parent(back) + 1
        Return D2Heard(back) > 0 && !(D2Heard(firstChoice) && D2Heard(firstChoice + 1))
    EndIf
    Return True
EndFunction

Int Function D2Rank(Int n)
    If D2Follow(n) || n == 217 || n == 218 || n == 193
        Return 7
    ElseIf n == 2 || n == 15 || n == 46 || n == 70 || n == 206
        Return 6
    ElseIf D2Rare(n)
        Return 2
    ElseIf n <= 140
        Return 5
    ElseIf n <= 170 || D2Opening(n)
        Return 4
    EndIf
    Return 3
EndFunction

Bool Function D2Scene(Int n)
    If n <= 110
        Return Q7Valid(n)
    EndIf
    Return S7Valid(n)
EndFunction

Bool Function D2Context(Int n)
    If !d2Ready || !context || !Near() || niv.GetActorValue("WaitingForPlayer") >= 0.5
        Return False
    EndIf
    If context != hero.GetParentCell() && (hero.IsInInterior() || context.IsInterior())
        Return False
    EndIf
    ; A short reply belongs to the conversation, not to the transient event that opened it.
    If D2Parent(n) || opened == n + 1000 || line == n + 1000
        Return True
    EndIf
    Return D2Scene(n)
EndFunction

Function D2ResetTalk()
    If d2TalkSlot && chat && chat.GetValue() == (1000 + d2TalkSlot)
        chat.SetValue(0.0)
    EndIf
    d2TalkSlot = 0
    d2TalkCell = None
    d2TalkUntil = 0
EndFunction

Bool Function D2TalkOK()
    Return d2TalkSlot && !opened && clock < d2TalkUntil && d2TalkCell == hero.GetParentCell() && Together() && Calm(hero) && Calm(niv) && !Music() && D2Eligible(d2TalkSlot) && D2Scene(d2TalkSlot)
EndFunction

Function D2Offer(Int n)
    If t9Ready && (q30Busy || t9Focus || T9SitesHold(1000 + n))
        Return
    EndIf
    If !d2Ready || line >= 0 || opened || !D2Eligible(n) || D2Parent(n)
        Return
    EndIf
    If D2Manual(n)
        If d2TalkSlot && d2TalkSlot != n && !D2TalkOK()
            D2ResetTalk()
        EndIf
        If !UI.IsMenuOpen("Dialogue Menu") && Together() && (!d2TalkSlot || n == d2TalkSlot || D2Rank(n) > D2Rank(d2TalkSlot))
            d2TalkSlot = n
            d2TalkCell = hero.GetParentCell()
            d2TalkUntil = clock + tuneWindow
        EndIf
    ElseIf D2Scene(n)
        Offer(1000 + n)
    EndIf
EndFunction

Function D2Confirm(Int n)
    If (n == 212 || n == 213) && r8D2Session == r8Session && UI.IsMenuOpen("Dialogue Menu") && (Game.GetDialogueTarget() == niv || hero.GetDialogueTarget() == niv || niv.IsInDialogueWithPlayer())
        r8Recent = n
    EndIf
    D2ResetTalk()
    If n == 97
        nextBark = clock + 300
    EndIf
    If n <= 110
        Q7Confirm(n)
    Else
        S7Confirm(n)
    EndIf
EndFunction

Function D2NearTick()
    If !d2Ready
        Return
    EndIf
    If !d2WasNear
        D2Filter(True)
    EndIf
    d2WasNear = True
    If hero.IsInCombat() && niv.IsInCombat() && hero.GetActorValuePercentage("Health") <= 0.25 && niv.HasLOS(hero)
        d2CriticalUntil = clock + 60
    EndIf
    ; Drop an expired high priority scene before collecting the next set of offers.
    If request > 1000 && !opened && line < 0 && (clock >= expires || !D2Context(request - 1000))
        ClearWindow()
    EndIf
    Q7Tick()
    S7Tick()
    If !UI.IsMenuOpen("Dialogue Menu")
        If line < 0 && D2TalkOK()
            chat.SetValue((1000 + d2TalkSlot) as Float)
        Else
            D2ResetTalk()
        EndIf
    EndIf
EndFunction

Function D2Away()
    If d2WasNear || !Member()
        d2WasNear = False
        D2Filter(False)
        d2CriticalUntil = 0
        d2Cry = 0
        D2ResetTalk()
        Q7Away()
        S7Away()
    EndIf
EndFunction

Function D2Break()
    If d2Ready
        D2ResetTalk()
        d2CriticalUntil = 0
        d2Cry = 0
        Q7Break()
        S7Break()
    EndIf
EndFunction

Function D2CombatBegin(Int n, ObjectReference who)
    If !d2Ready || who != niv || !Near()
        Return
    EndIf
    If hero.IsInCombat() && hero.GetActorValuePercentage("Health") <= 0.25 && niv.HasLOS(hero)
        d2CriticalUntil = clock + 60
    EndIf
    d2Cry = 0
    If d2CriticalUntil > clock && b6Level >= 3
        d2Cry = n
        d2CryAt = Utility.GetCurrentRealTime()
    EndIf
EndFunction

Function D2CombatEnd(Int n, ObjectReference who, Float audioSeconds)
    If d2Ready && d2Cry == n && who == niv
        d2Cry = 0
        Float delta = Utility.GetCurrentRealTime() - d2CryAt
        If delta >= audioSeconds - 0.2 && delta < audioSeconds + 3.0 && Near() && d2CriticalUntil > clock
            S7Worry()
            d2CriticalUntil = 0
        EndIf
    EndIf
EndFunction

Event OnDragonSoulGained(Float amount)
    If d2Ready && Near()
        Q7Soul(amount)
    EndIf
EndEvent

Event OnPlayerShoutAttack(Shout used)
    If d2Ready && Near()
        Q7Shout(used)
    EndIf
EndEvent

Event OnQuestStageChange(Quest source, Int stageNumber)
    If r8Ready && source
        N8Stage(source, stageNumber)
    EndIf
    If d2Ready && source
        Q7Stage(source, stageNumber)
        S7Stage(source, stageNumber)
    EndIf
EndEvent

Function D2Loot(Form item, Int count, ObjectReference ref, ObjectReference source)
    If d2Ready && item && count > 0 && Near() && niv.GetActorValue("WaitingForPlayer") < 0.5
        Q7Loot(item, count, ref, source)
        S7Loot(item, count, ref, source)
    EndIf
EndFunction

Function D2Give(Form item, Int count, ObjectReference ref, ObjectReference dest)
    If d2Ready && item && count > 0 && Near() && niv.GetActorValue("WaitingForPlayer") < 0.5
        Q7Give(item, count, ref, dest)
        S7Give(item, count, ref, dest)
    EndIf
EndFunction

Function D2Spell(Form power)
    If d2Ready && power && Near()
        Q7Spell(power)
        S7Spell(power)
    EndIf
EndFunction

Function D2Ward(ObjectReference source, Spell incoming)
    If d2Ready && Near() && source && incoming
        Q7Ward(source, incoming)
    EndIf
EndFunction

Function D2Filter(Bool wide)
    NivD1Player aliasD2 = GetAlias(0) as NivD1Player
    If aliasD2
        aliasD2.D2Watch(wide)
    EndIf
EndFunction

Quest Function Q7Quest(Int id)
    Return Game.GetForm(id) as Quest
EndFunction

Int Function Q7Step(Int id)
    Quest task = Q7Quest(id)
    If task
        Return task.GetStage()
    EndIf
    Return -1
EndFunction

Bool Function Q7Running(Int id)
    Quest task = Q7Quest(id)
    Return task && task.IsRunning()
EndFunction

Bool Function Q7Scene(Int id)
    Scene play = Game.GetForm(id) as Scene
    Return play && play.IsPlaying()
EndFunction

ObjectReference Function Q7Ref(Int id)
    Return Game.GetForm(id) as ObjectReference
EndFunction

Actor Function Q7Who(Int id)
    Return Game.GetForm(id) as Actor
EndFunction

Actor Function Q7Alias(Int task, Int slot)
    Quest job = Q7Quest(task)
    If job && job.IsRunning()
        ReferenceAlias person = job.GetAliasById(slot) as ReferenceAlias
        If person
            Return person.GetActorReference()
        EndIf
    EndIf
    Return None
EndFunction

Bool Function Q7Here(Int id)
    Return hero.GetParentCell() == Game.GetForm(id)
EndFunction

Bool Function Q7Site(Int id)
    Location site = Game.GetForm(id) as Location
    Return site && hero.IsInLocation(site) && niv.IsInLocation(site)
EndFunction

Bool Function Q7At(Int id, Float radius)
    ObjectReference anchor = Q7Ref(id)
    Return anchor && hero.GetDistance(anchor) < radius && niv.GetDistance(anchor) < radius + 350.0
EndFunction

Bool Function Q7See(ObjectReference thing, Float radius)
    Return w6Live(thing) && hero.GetDistance(thing) <= radius && niv.GetDistance(thing) < radius + 300.0 && niv.HasLOS(thing)
EndFunction

Bool Function Q7Have(Int id)
    Return hero.GetItemCount(Game.GetForm(id)) > 0
EndFunction

Bool Function Q7Watch()
    Return q7Due && Together() && !niv.IsHostileToActor(hero) && niv.GetSleepState() == 0
EndFunction

Int Function Q7Army()
    GlobalVariable side = Game.GetForm(0x23A43) as GlobalVariable
    If side
        Return side.GetValue() as Int
    EndIf
    Return 0
EndFunction

Bool Function Q7End()
    Return Q7Step(0x29940) == 255 || Q7Step(0xD1444) >= 340
EndFunction

Function Q7Track(Int id)
    Quest task = Q7Quest(id)
    If task
        PO3_Events_Form.RegisterForQuestStage(Self, task)
    EndIf
EndFunction

Function Q7Clear()
    q7Talker = None
    q7Contact = 0
    q7Trade = 0
    q7Sold = 0
    q7Song = 0
    q7Duel = 0
    q7PathCount = 0
    q7Tablet = None
    q7Fog = None
    q7UrnState = -1
    q7HiveCount = -1
    q7Room = None
    q7Map = None
    q7Next = 0
    q7Pending = new Int[12]
    q7Due = new Int[111]
    q7Mark = new Int[111]
    q7Slot = 0
    q7Escort = None
    q7Captive = None
    q7Client = None
    q7Victim = None
    q7Corpse = None
    q7Fight = 0
    q7Patrol = 0
EndFunction

Function Q7Init()
    Q7Clear()
    Q7Track(0x2610C)
    Q7Track(0x242BA)
    Q7Track(0x32926)
    Q7Track(0x36192)
    Q7Track(0x2D515)
    Q7Track(0x36193)
    Q7Track(0x44C56)
    Q7Track(0x46EF0)
    Q7Track(0xD517A)
    Q7Track(0xE2D29)
    Q7Track(0xD661C)
    Q7Track(0xD1444)
    Q7Track(0x96E71)
    Q7Track(0x1F251)
    Q7Track(0x53511)
    Q7Track(0x4B2D9)
    Q7Track(0x934FB)
    Q7Track(0x266F1)
    Q7Track(0x1EA4F)
    Q7Track(0x1EA5A)
    Q7Track(0xD9431)
EndFunction

Function Q7Away()
    ; Short cell transitions may separate the pair. Never survey scenes while apart.
    q7Talker = None
    q7Trade = 0
    q7Song = 0
    q7Duel = 0
    q7UrnState = -1
    q7HiveCount = -1
    If !Member() || niv.GetActorValue("WaitingForPlayer") >= 0.5
        Q7Clear()
    EndIf
EndFunction

Function Q7Break()
    Q7Clear()
EndFunction

Function Q7Push(Int n, Int span)
    If !D2Eligible(n)
        Return
    EndIf
    If q7Pending.Find(n) < 0
        q7Pending[q7Slot] = n
        q7Slot = (q7Slot + 1) % 12
    EndIf
    q7Due[n] = clock + span
EndFunction

Function Q7Confirm(Int n)
    q7Due[n] = 0
    If n == 3
        q7SeenSoul = 1
    EndIf
    If n == 2 || n == 3 || n == 6 || n == 7 || n == 35 || n == 36
        q7SpokenLoot = clock + 155
        q7Due[2] = 0
        q7Due[3] = 0
        q7Due[6] = 0
        q7Due[7] = 0
        q7Due[35] = 0
        q7Due[36] = 0
    ElseIf n == 41 || n == 68
        q7Due[41] = 0
        q7Due[68] = 0
    ElseIf n == 28
        q7Mark[30] = clock + 60
    ElseIf n == 47 || n == 48
        q7Room = hero.GetParentCell()
    ElseIf n == 72
        q7Mark[74] = clock + 15
    EndIf
EndFunction

Function Q7Loot(Form item, Int count, ObjectReference ref, ObjectReference source)
    If !item || count < 1
        Return
    EndIf
    Int id = item.GetFormID()
    If id == 0x3ADA3 || id == 0x3ADA4
        Actor remains = source as Actor
        If remains && remains.IsDead() && remains.HasKeyword(Game.GetForm(0x35D59) as Keyword) && Q7Watch() && Q7See(remains, 610.0) && q7SpokenLoot <= clock
            If id == 0x3ADA3
                Q7Push(36, 145)
            Else
                Q7Push(35, 145)
            EndIf
        EndIf
    ElseIf id == 0xDF202 && Q7Here(0x371DD) && Q7Watch() && source && Q7See(source, 530.0)
        Q7Push(1, 170)
    ElseIf id == 0x2D513 && Q7Here(0x2D4E3) && Q7Watch() && !source
        q7StartX = hero.GetPositionX()
        q7StartY = hero.GetPositionY()
        Q7Push(24, 210)
    ElseIf id == 0xDA750 && Q7Here(0x2954C) && Q7Watch() && source == Q7Ref(0xE8CAE) && Q7See(source, 500.0)
        q7CrownSide = Q7Army()
        Q7Push(60, 480)
    ElseIf id == 0x26C31 && !source && Q7Watch() && Q7Step(0x266F1) >= 10 && Q7Step(0x266F1) <= 20 && Q7Site(0x76F3A)
        q7Mark[100] = clock + 1800
    ElseIf id == 0x13983 && Q7Here(0x165A3) && q7Mark[65] > clock && Q7Watch() && p6Present(Q7Who(0x1A677), 750.0)
        q7Mark[62] = clock + 240
    EndIf
EndFunction

Function Q7Give(Form item, Int count, ObjectReference ref, ObjectReference dest)
    If !item || count < 1
        Return
    EndIf
    If q7Trade == 2 && item.HasKeyword(Game.GetForm(0x10CD09) as Keyword) && dest && Q7Watch()
        q7Sold = 1
    EndIf
    Int id = item.GetFormID()
    If id == 0x13983 && Q7Here(0x165A3) && Q7Army() == 2 && Q7Running(0xD661C) && Q7Step(0xD661C) <= 20 && Q7Watch() && p6Present(Q7Who(0x1A677), 750.0)
        q7Mark[65] = clock + 500
        q7Mark[62] = 0
    ElseIf id == 0xDA750 && q7CrownSide && q7CrownSide == q7Pledge && Q7Watch()
        If (q7CrownSide == 1 && Q7Here(0x1677C) && p6Present(Q7Who(0x1B131), 700.0)) || (q7CrownSide == 2 && Q7Here(0x213A0) && p6Present(Q7Who(0x198BA), 700.0))
            Q7Push(70, 260)
        EndIf
    ElseIf q7Contact > 0 && q7Talker && p6Present(q7Talker, 590.0) && Q7Watch()
        If (id == 0x9F25C && q7Contact == 84) || (id == 0x13955 && q7Contact == 102) || (id == 0x26C31 && q7Contact == 100) || (id == 0xDABA7 && q7Contact == 110) || (id == 0x19958 && q7Contact == 105)
            q7Mark[98] = q7Contact
        EndIf
    EndIf
EndFunction

Function Q7Read(Book item)
    If !Q7Watch() || !item
        Return
    EndIf
    If item == Game.GetForm(0x3031F) && Q7Here(0x152AA) && Q7At(0xC65AC, 690.0) && !Q7Have(0x3292F) && Q7Step(0x242BA) >= 160 && Q7Step(0x242BA) < 200
        Q7Push(12, 170)
    ElseIf item == Game.GetForm(0x2D513) && Q7At(0x430A3, 950.0) && Q7Step(0x36193) == 10
        q7Mark[25] = clock + 1500
    EndIf
EndFunction

Function Q7Ward(ObjectReference caster, Spell incoming)
    If !Q7Watch() || !caster || !incoming || !Q7See(caster, 1700.0)
        Return
    EndIf
    If caster == Q7Who(0x1C1A1) && Q7Here(0x1380E) && incoming == Game.GetForm(0x9152C) && Q7Step(0x1F251) == 50
        Q7Push(71, 245)
    ElseIf D2Heard(72) && clock >= q7Mark[74] && hero.IsInCombat() && niv.IsInCombat()
        Actor rival = caster as Actor
        If rival && rival.IsHostileToActor(hero)
            Q7Push(74, 280)
        EndIf
    EndIf
EndFunction

Function Q7Spell(Form power)
    If !power || !Q7Watch()
        Return
    EndIf
    q7Mark[75] = clock + 10
    Int stage = Q7Step(0x1F251)
    Int id = power.GetFormID()
    If stage >= 20 && stage <= 24 && !hero.IsInInterior() && p6Present(Q7Who(0x1C1A5), 790.0)
        If (stage == 20 && id == 0x43323) || (stage == 21 && id == 0x204C3) || (stage == 22 && id == 0x12FD0) || (stage == 23 && id == 0x4DEEA) || (stage == 24 && id == 0x4D3F2)
            q7Mark[99] = clock + 30
        EndIf
    EndIf
EndFunction

Function Q7Soul(Float amount)
    If amount <= 0.0 || !Q7Watch()
        Return
    EndIf
    ObjectReference[] corpses = PO3_SKSEFunctions.FindAllReferencesWithKeyword(hero, Game.GetForm(0x35D59), 2800.0, False)
    Int i = corpses.Length
    While i > 0
        i -= 1
        Actor dragon = corpses[i] as Actor
        If dragon && dragon != q7Dragon && dragon.IsDead() && Q7See(dragon, 2800.0)
            q7Dragon = dragon
            ; A distinct witnessed absorption starts its own collision group.
            q7SpokenLoot = 0
            q7Due[35] = 0
            q7Due[36] = 0
            If D2Heard(4)
                Q7Push(6, 180)
            ElseIf D2Heard(5)
                Q7Push(7, 180)
            ElseIf !q7SeenSoul
                Q7Push(3, 180)
            EndIf
            Return
        EndIf
    EndWhile
EndFunction

Function Q7Shout(Shout used)
    If !used || !Q7Watch() || hero.IsInCombat()
        Return
    EndIf
    If used == Game.GetForm(0x2F7BA) || used == Game.GetForm(0x7A4C8)
        If Q7Step(0x242BA) >= 120 && Q7Step(0x242BA) < 140 && Q7Scene(0x2F7B7)
            q7Mark[11] = clock + 16
        ElseIf !hero.IsInInterior() && !Q7Scene(0x2F7B7) && !hero.GetCurrentScene() && Game.IsMovementControlsEnabled()
            q7StartX = hero.GetPositionX()
            q7StartY = hero.GetPositionY()
            Q7Push(39, 65)
        EndIf
    ElseIf used == Game.GetForm(0x3CD34) && !hero.IsInInterior()
        q7Fog = w6Find(0x9700F, 1900.0)
        If q7Fog && Q7See(q7Fog, 1900.0)
            q7Mark[20] = clock + 30
        ElseIf !Q7Site(0x18E34) && !Q7Site(0x192BB) && Weather.GetCurrentWeather() && Weather.GetCurrentWeather().GetClassification() == 2 && wet >= 6
            q7Mark[40] = clock + 50
        EndIf
    EndIf
EndFunction

Function Q7Stage(Quest source, Int stage)
    If !source || !Q7Watch()
        Return
    EndIf
    Int id = source.GetFormID()
    If id == 0x2610C && stage == 90 && q7Mark[2] > clock && Q7At(0xD907D, 3400.0)
        q7Mark[1] = clock + 245
    ElseIf id == 0x242BA && stage == 140 && q7Mark[11] > clock
        Q7Push(11, 180)
    ElseIf id == 0x32926 && stage == 160 && q7Mark[15] > clock && Q7At(0xCAF88, 3800.0)
        Q7Push(15, 230)
    ElseIf id == 0x36192
        If (stage == 180 || stage == 185) && hero.GetWorldSpace() == Game.GetForm(0x35699) && Q7See(Q7Ref(0x6D35A), 890.0)
            q7Mark[18] = clock + 35
        ElseIf stage == 200 && q7Mark[18] > clock && Q7At(0x108B44, 1150.0)
            Q7Push(18, 145)
        ElseIf stage == 230 && Q7Here(0x161EB) && p6Present(Q7Who(0x19DFD), 1400.0)
            q7Mark[19] = clock + 300
        ElseIf (stage == 260 || stage == 280 || stage == 290) && Q7Here(0x161EB) && q7Mark[19] > clock && q7Mark[17] > clock && p6Present(Q7Who(0x19DFD), 1400.0)
            Q7Push(19, 145)
        EndIf
    ElseIf id == 0x2D515 && stage == 90 && q7Mark[20] > clock
        Q7Push(20, 90)
    ElseIf id == 0x36193
        If stage == 20 && Q7At(0x430A3, 1100.0)
            ; Stage 20 is the scroll's successful time-wound activation, not mere possession.
            q7Mark[25] = clock + 1350
        ElseIf stage == 220 && q7Mark[25] > clock && q7Mark[23] > clock && Q7Site(0x192BB)
            Q7Push(25, 210)
        EndIf
    ElseIf id == 0x44C56 && stage == 200 && Q7See(Q7Who(0x45921), 2050.0) && hero.GetWorldSpace() == Game.GetForm(0x46033)
        Q7Push(26, 490)
    ElseIf id == 0x46EF0 && stage == 55 && Q7See(Q7Who(0x45921), 1500.0) && hero.GetWorldSpace() == Game.GetForm(0x46033)
        q7Departure = 1
    ElseIf id == 0xD517A || id == 0xE2D29
        If stage == 100 && id == 0xD517A && q7Mark[63] > clock
            Q7Push(63, 210)
        ElseIf stage == 100 && id == 0xE2D29 && q7Mark[64] > clock && Q7See(Q7Alias(id, 1), 1450.0)
            Q7Push(64, 165)
        ElseIf stage == 200 && id == 0xD517A && Q7Here(0x213A0) && q7Contact == 51
            q7Pledge = 1
            Q7Push(51, 260)
        ElseIf stage == 200 && id == 0xE2D29 && Q7Here(0x1677C) && q7Contact == 54
            q7Pledge = 2
            Q7Push(54, 260)
        EndIf
    ElseIf id == 0xD661C && Q7Army() == 2 && Q7Here(0x165A3) && p6Present(Q7Who(0x1A677), 800.0)
        If stage == 15 || stage == 20
            q7Mark[61] = clock + 500
        ElseIf stage == 50 && q7Mark[65] > clock && q7Mark[61] > clock
            Q7Push(65, 235)
        EndIf
    ElseIf id == 0x96E71 && stage == 9000 && Q7Army() == 1 && q7Mark[66] > clock
        Q7Push(66, 550)
    ElseIf id == 0xD1444 && stage == 340 && q7Mark[46] > clock && q7Side == Q7Army()
        Q7Push(46, 630)
    ElseIf id == 0x1F251 && stage == 30 && q7Mark[99] > clock && p6Present(Q7Who(0x1C1A5), 950.0)
        Q7Push(99, 115)
    ElseIf id == 0x53511
        If stage == 135 && q7Contact == 76
            Q7Push(76, 190)
        ElseIf stage == 150 && Q7Here(0x16A04) && p6Present(Q7Who(0x198CB), 1500.0)
            q7Song = 1
        ElseIf stage == 175 && q7Song >= 3 && Q7Here(0x16A04) && p6Present(Q7Who(0x198CB), 1500.0)
            Q7Push(79, 380)
            Q7Push(80, 900)
            q7Song = 0
        EndIf
    ElseIf id == 0x4B2D9 && ((q7Contact == 84 && stage == 40) || (q7Contact == 102 && stage == 50))
        q7Mark[97] = q7Contact
    ElseIf (id == 0x934FB && stage == 200 && q7Contact == 96) || (id == 0x266F1 && stage == 200 && q7Contact == 100) || (id == 0x1EA4F && stage == 50 && q7Contact == 107) || (id == 0x1EA5A && stage == 30 && q7Contact == 108) || (id == 0xD9431 && stage == 200 && q7Contact == 110)
        q7Mark[97] = q7Contact
    EndIf
EndFunction

Actor Function Q7Contract(Actor speaker)
    If !speaker || Q7Step(0x1EA5A) != 20
        Return None
    EndIf
    Int i = 0
    While i < 10
        Int client = 3
        Int target = 2
        If i == 1
            client = 5
            target = 6
        ElseIf i == 2
            client = 7
            target = 8
        ElseIf i == 3
            client = 10
            target = 9
        ElseIf i == 4
            client = 11
            target = 12
        ElseIf i == 5
            client = 13
            target = 14
        ElseIf i > 5
            client = i + 13
            target = i + 9
        EndIf
        If speaker == Q7Alias(0x1EA5A, client)
            Return Q7Alias(0x1EA5A, target)
        EndIf
        i += 1
    EndWhile
    Return None
EndFunction

Int Function Q7Speaker(Actor a)
    Int id = a.GetFormID()
    If id == 0x3C57D && Q7Site(0x192BB)
        Return 21
    ElseIf id == 0x198BA && Q7Here(0x213A0) && Q7Running(0xD517A)
        Return 51
    ElseIf (id == 0x1B133 || id == 0x1B131) && Q7Here(0x1677C) && Q7Running(0xE2D29)
        Return 54
    ElseIf id == 0x198CB && Q7Step(0x53511) >= 90 && Q7Step(0x53511) < 135
        Return 76
    ElseIf id == 0x1A683 && Q7Step(0x4B2D9) == 30 && Q7Have(0x9F25C)
        Return 84
    ElseIf id == 0x4BCC5 && Q7Step(0x934FB) == 40
        Return 96
    ElseIf id == 0x1C1A1 && q7Mark[100] > clock && Q7Have(0x26C31)
        Return 100
    ElseIf id == 0x1A697 && Q7Step(0x4B2D9) == 40 && Q7Have(0x13955)
        Return 102
    ElseIf id == 0x1DA41 && Q7Here(0x16BCF) && Q7Have(0x19958)
        Return 105
    ElseIf id == 0xB882A && Q7Here(0x16BCF)
        Return 106
    ElseIf id == 0x1A6B2 && Q7Step(0x1EA4F) < 40
        Return 107
    ElseIf id == 0x198CC && Q7Have(0xDABA7)
        Return 110
    ElseIf Q7Step(0x1EA5A) == 20
        q7Victim = Q7Contract(a)
        If q7Victim
            q7Client = a
            Return 108
        EndIf
    EndIf
    Return 0
EndFunction

Function Q7Menu(String menu, Bool opening)
    If !q7Due
        Return
    EndIf
    If menu == "Loading Menu" && opening
        q7Song = 0
        q7Duel = 0
    ElseIf menu == "BarterMenu"
        If opening
            q7Sold = 0
            If q7Trade == 1 && Q7Watch() && p6Present(Q7Who(0xB882A), 610.0)
                q7Trade = 2
            EndIf
        Else
            If q7Trade == 2 && q7Sold && Q7Watch() && p6Present(Q7Who(0xB882A), 610.0)
                Q7Push(106, 230)
            EndIf
            q7Trade = 0
        EndIf
    ElseIf menu == "Dialogue Menu"
        If opening
            q7Contact = 0
            q7Trade = 0
            q7Mark[97] = 0
            q7Mark[98] = 0
            q7Talker = Game.GetDialogueTarget() as Actor
            If !q7Talker
                q7Talker = hero.GetDialogueTarget()
            EndIf
            If q7Talker && q7Talker != niv && Q7Watch() && p6Present(q7Talker, 1550.0)
                q7Contact = Q7Speaker(q7Talker)
                q7Begin = Utility.GetCurrentRealTime()
                q7Before = hero.GetItemCount(Game.GetForm(15))
                If q7Contact == 106
                    q7Trade = 1
                EndIf
            EndIf
        Else
            Int n = q7Contact
            Float elapsed = Utility.GetCurrentRealTime() - q7Begin
            If n && elapsed >= 2.0 && Q7Watch() && p6Present(q7Talker, 1550.0)
                Bool paid = hero.GetItemCount(Game.GetForm(15)) > q7Before
                If n == 21 && elapsed >= 7.0
                    Q7Push(21, 480)
                ElseIf n == 96 && paid && (q7Mark[97] == n || Q7Step(0x934FB) == 200)
                    Q7Push(96, 250)
                ElseIf n == 105 && paid && q7Mark[98] == n && !Q7Have(0x19958)
                    Q7Push(105, 190)
                ElseIf n == 108 && paid && q7Mark[97] == n
                    Q7Push(108, 240)
                ElseIf n == 107 && q7Mark[97] == n
                    Q7Push(107, 220)
                ElseIf (n == 84 || n == 102 || n == 100 || n == 110) && q7Mark[97] == n && q7Mark[98] == n
                    Q7Push(n, 330)
                EndIf
            EndIf
            q7Contact = 0
            q7Talker = None
        EndIf
    EndIf
EndFunction

Bool Function Q7Soldiers(Actor a, Actor b)
    Return p6Present(a, 1250.0) && p6Present(b, 1500.0) && !a.IsGuard() && !b.IsGuard() && w6Moving(a) && w6Moving(b)
EndFunction

Function Q7March()
    If q7Escort
        If q7Patrol <= clock || !p6Alive(q7Escort) || hero.IsInCombat() || niv.IsInCombat()
            q7Escort = None
            q7Captive = None
        ElseIf hero.GetDistance(q7Escort) > 1350.0 && niv.GetDistance(q7Escort) > 950.0
            If q7Captive
                If p6Alive(q7Captive) && q7Captive.GetDistance(q7Escort) < 1050.0 && !q7Captive.IsInFaction(Game.GetForm(0xB80F9) as Faction)
                    Q7Push(57, 150)
                EndIf
            ElseIf D2Heard(41)
                Q7Push(68, 135)
            Else
                Q7Push(41, 155)
            EndIf
            q7LastPatrol = q7Escort
            q7Escort = None
        EndIf
        Return
    EndIf
    If Q7Running(0x9D5A0)
        Actor guard = Q7Alias(0x9D5A0, 16)
        Actor prisoner = Q7Alias(0x9D5A0, 17)
        If guard && guard != q7LastPatrol && Q7Soldiers(guard, prisoner) && !prisoner.IsInFaction(Game.GetForm(0xB80F9) as Faction)
            q7Escort = guard
            q7Captive = prisoner
            q7Patrol = clock + 90
        EndIf
    ElseIf !Q7End()
        Actor vanguard = None
        Actor second = None
        If Q7Running(0x105173)
            vanguard = Q7Alias(0x105173, 16)
            second = Q7Alias(0x105173, 34)
        ElseIf Q7Running(0x105172)
            vanguard = Q7Alias(0x105172, 17)
            second = Q7Alias(0x105172, 36)
        EndIf
        If vanguard && vanguard != q7LastPatrol && Q7Soldiers(vanguard, second)
            q7Escort = vanguard
            q7Captive = None
            q7Patrol = clock + 90
        EndIf
    EndIf
EndFunction

Function Q7Battlefield(Int id)
    Actor imperial = Q7Alias(id, 16)
    Actor rebel = Q7Alias(id, 17)
    If !imperial || !rebel
        Return
    EndIf
    If imperial.IsInCombat() && rebel.IsInCombat() && imperial.IsHostileToActor(rebel) && Q7See(imperial, 2000.0) && Q7See(rebel, 2000.0)
        q7Fight = id
        q7Mark[69] = clock + 280
    ElseIf q7Fight == id && q7Mark[69] > clock && (imperial.IsDead() || rebel.IsDead())
        If imperial.IsDead()
            q7Corpse = imperial
        Else
            q7Corpse = rebel
        EndIf
        q7Fight = 0
        Q7Push(69, 160)
    EndIf
EndFunction

Function Q7Combat()
    If Q7Step(0x2610C) >= 65 && Q7Step(0x2610C) < 80 && Q7See(Q7Who(0x5A6CA), 3500.0)
        q7Mark[2] = clock + 380
    EndIf
    If Q7Step(0x36193) >= 100 && q7Mark[25] > clock && Q7Site(0x192BB)
        q7Mark[23] = clock + 400
    EndIf
    If Q7Running(0xD517A) && Q7Step(0xD517A) == 1 && Q7Site(0x19181)
        q7Mark[63] = clock + 320
    ElseIf Q7Running(0xE2D29) && Q7Step(0xE2D29) == 1 && Q7See(Q7Alias(0xE2D29, 1), 1600.0)
        q7Mark[64] = clock + 140
    EndIf
    If Q7Running(0x96E71)
        Int army = Q7Army()
        If army == 1 && (Q7At(0xE732C, 4400.0) || Q7At(0x1B1F1, 3500.0)) && Q7Running(0x954E1)
            q7Mark[66] = clock + 510
        ElseIf (army == 1 && (Q7Site(0x18A57) || Q7Here(0x1677C))) || (army == 2 && (Q7Site(0x18A5A) || Q7Here(0x213A0)))
            q7Side = army
            q7Mark[46] = clock + 850
        EndIf
    EndIf
EndFunction

Function Q7QuestTick(Cell room, WorldSpace space)
    If hero.IsInCombat() && niv.IsInCombat()
        Q7Combat()
    EndIf
    If q7Mark[1] > clock && !Q7Scene(0x5A6BD) && !Q7Scene(0x5A6BE)
        Actor survivor = Q7Alias(0x2610C, 39)
        If !p6Present(survivor, 2300.0)
            survivor = Q7Alias(0x2610C, 25)
        EndIf
        If p6Present(survivor, 2300.0) && !survivor.GetCurrentScene()
            q7Mark[1] = 0
            Q7Push(2, 160)
        EndIf
    EndIf
    If space == Game.GetForm(0x3C)
        If Q7Scene(0x32DA3) && Q7At(0xCAF88, 3300.0) && Q7See(Q7Who(0x32D9F), 3500.0)
            If q7Mark[14] > clock
                q7Mark[15] = clock + 740
            EndIf
            q7Mark[14] = clock + 8
        EndIf
        If q7Mark[20] > clock && q7Fog && q7Fog.IsDisabled() && Q7At(0x3C1B7, 11000.0)
            q7Mark[20] = 0
            Q7Push(20, 85)
        EndIf
        If q7Mark[40] > clock && Weather.GetCurrentWeather() && Weather.GetCurrentWeather().GetClassification() == 0 && Weather.GetCurrentWeatherTransition() >= 0.90
            q7Mark[40] = 0
            Q7Push(40, 120)
        EndIf
        If Q7Running(0xBA0B4)
            Q7Battlefield(0xBA0B4)
        ElseIf Q7Running(0x5E93E)
            Q7Battlefield(0x5E93E)
        EndIf
        If Q7Site(0x18E32) || Q7At(0x25D92, 2400.0)
            If Q7Step(0x2154E) >= 40 && Q7Step(0x2154E) < 200
                Int hives = (Game.GetForm(0x5247C) as GlobalVariable).GetValue() as Int
                If q7HiveCount >= 0 && hives > q7HiveCount && Q7Watch() && Q7At(0x25D92, 1900.0)
                    Q7Push(104, 480)
                EndIf
                q7HiveCount = hives
            EndIf
        Else
            q7HiveCount = -1
        EndIf
    ElseIf space == Game.GetForm(0x37EDF)
        If Q7Scene(0x6C0EB) && Q7At(0x1037D4, 1500.0)
            If Q7Ref(0x1037D4).IsDisabled()
                q7Mark[109] = clock + 110
            ElseIf q7Mark[109] > clock && Q7See(Q7Ref(0x1037D4), 1500.0)
                q7Mark[109] = 0
                Q7Push(109, 210)
            EndIf
        EndIf
    EndIf
    If room == Game.GetForm(0x161EB) && Q7Scene(0x16FA7) && p6Present(Q7Who(0x19DFD), 1400.0)
        If Q7Step(0x36192) == 230 && q7Mark[19] <= clock
            q7Mark[19] = clock + 340
        EndIf
        If q7Mark[19] > clock
            q7Mark[17] = clock + 60
        EndIf
    ElseIf room == Game.GetForm(0x16A04) && q7Song > 0 && Q7Scene(0x5351E)
        If p6Present(Q7Who(0x198CB), 1500.0)
            q7Song += 1
        Else
            q7Song = 0
        EndIf
    ElseIf room == Game.GetForm(0x165A3) && Q7Scene(0x20FA1) && Q7Army() == 2 && p6Present(Q7Who(0x1A677), 1250.0)
        Q7Push(67, 285)
    ElseIf room == Game.GetForm(0x165B5)
        Actor a = Q7Who(0x1A6D6)
        Actor b = Q7Who(0x1A6DA)
        If Q7Running(0xBC0BD) && Q7Scene(0xBC0BE) && a.IsInCombat() && b.IsInCombat() && Q7See(a, 1000.0) && Q7See(b, 1000.0) && !a.GetEquippedWeapon(False) && !b.GetEquippedWeapon(False) && !hero.IsInCombat()
            q7Duel = 1
        ElseIf q7Duel && !Q7Scene(0xBC0BE) && p6Alive(a) && p6Alive(b)
            q7Duel = 0
            Q7Push(103, 180)
        EndIf
    ElseIf room == Game.GetForm(0x16BD9) && Q7Running(0x1F326)
        ObjectReference pot = Q7Ref(0xA0306)
        If Q7See(pot, 680.0) && !hero.IsInCombat()
            Int damage = pot.GetCurrentDestructionStage()
            If Q7Scene(0x4D110) && q7UrnState >= 0 && q7UrnState < 3
                q7Mark[90] = clock + 15
            EndIf
            If damage == 3 && q7UrnState >= 0 && q7UrnState < 3 && q7Mark[90] > clock
                Q7Push(90, 300)
            EndIf
            q7UrnState = damage
        EndIf
    EndIf
EndFunction

ObjectReference Function Q7Wall()
    ObjectReference wall = w6Find(0x3171C, 950.0)
    If !wall
        wall = w6Find(0x5F985, 950.0)
    EndIf
    If !wall
        wall = w6Find(0x5F986, 950.0)
    EndIf
    Return wall
EndFunction

Bool Function Q7Hall()
    If !Q7Here(0x165B5) || !Q7At(0x1F896, 900.0) || !hero.IsInFaction(Game.GetForm(0x1070DD) as Faction) || Q7Step(0x1CEF6) < 200
        Return False
    EndIf
    ObjectReference[] group = PO3_SKSEFunctions.FindAllReferencesOfFormType(hero, 62, 1300.0)
    If !group.Length
        group = PO3_SKSEFunctions.FindAllReferencesOfFormType(hero, 43, 1300.0)
    EndIf
    Int i = group.Length
    Int count = 0
    While i
        i -= 1
        Actor a = group[i] as Actor
        If a && a != hero && a != niv && a.IsInFaction(Game.GetForm(0x48362) as Faction) && p6Present(a, 1300.0) && Calm(a)
            count += 1
        EndIf
    EndWhile
    Return count >= 2 && !Q7Scene(0xBC0BE) && !Q7Scene(0x582F9)
EndFunction

Function Q7Visits(Cell room, WorldSpace space)
    If q7Room && q7Room != room && hero.IsInInterior()
        If AtInn()
            If D2Heard(42) && D2Heard(42) < Today() && !q7Mark[44]
                q7Mark[44] = 1
                Q7Push(44, 155)
            EndIf
            If D2Heard(48)
                Q7Push(50, 175)
            EndIf
        ElseIf AtHome() && D2Heard(47) && !q7Mark[49]
            q7Mark[49] = 1
            Q7Push(49, 175)
        EndIf
        If Lodging() && D2Heard(73) && D2Heard(73) < Today()
            Q7Push(75, 185)
        EndIf
    EndIf
    If q7Map == Game.GetForm(0x1A26F) && space == Game.GetForm(0x3C) && D2Heard(29) && Today() > D2Heard(29) && Q7At(0xE732C, 1950.0)
        Q7Push(31, 105)
    EndIf
    q7Map = space
    q7Room = room
    If q7Departure == 1 && Q7Step(0x46EF0) >= 100 && Q7Step(0x46EF3) >= 5 && Q7Step(0x46EF2) >= 200 && space == Game.GetForm(0x3C) && Q7Watch() && Calm(hero) && Calm(niv)
        q7Departure = 2
        Q7Push(27, 230)
    EndIf
EndFunction

Function Q7Local(WorldSpace space)
    If space == Game.GetForm(0x3C)
        Q7March()
        If D2Eligible(8) && !hero.IsInCombat()
            ObjectReference marker = w6Find(0x23DD0, 820.0)
            If marker && marker != q7Tablet && Q7See(marker, 820.0)
                If !q7Tablet && marker.GetPositionZ() < 13000.0
                    q7PathCount = 1
                ElseIf q7Tablet && marker.GetPositionZ() > q7Height + 120.0
                    q7PathCount += 1
                Else
                    q7PathCount = 0
                EndIf
                q7Tablet = marker
                q7Height = marker.GetPositionZ()
                If q7PathCount >= 3
                    Q7Push(8, 165)
                EndIf
            EndIf
        EndIf
        If D2Eligible(45) && D2Heard(43) < Today() && NearbyBase(0x3AF9D, 1100.0) && w6Moving(hero)
            Q7Push(45, 65)
        EndIf
    ElseIf space == Game.GetForm(0x1A26F) && Q7At(0x41248, 1700.0)
        Q7Push(101, 14)
    EndIf
    If D2Eligible(32)
        ObjectReference wall = Q7Wall()
        If Q7See(wall, 950.0) && hero.HasLOS(wall) && w6Still()
            If q7Mark[32] > clock
                Q7Push(32, 18)
            EndIf
            q7Mark[32] = clock + 17
        Else
            q7Mark[32] = 0
        EndIf
    EndIf
    If hero.IsInInterior()
        If D2Eligible(30) && q7Mark[30] <= clock && Lodging()
            Q7Push(30, 20)
        EndIf
        If Q7Here(0x165B5) && D2Eligible(87)
            Q7Push(87, 12)
        EndIf
    EndIf
    If hero.IsEquipped(Game.GetForm(0xD2844))
        Q7Push(93, 15)
    EndIf
    If hero.IsEquipped(Game.GetForm(0x7C932)) || hero.IsEquipped(Game.GetForm(0x10F570))
        Q7Push(81, 15)
    EndIf
EndFunction

Function Q7Tick()
    If !q7Due
        Return
    EndIf
    Cell room = hero.GetParentCell()
    WorldSpace space = hero.GetWorldSpace()
    Q7Visits(room, space)
    Q7QuestTick(room, space)
    If clock >= q7Next
        q7Next = clock + 6
        Q7Local(space)
    EndIf
    Int i = 0
    While i < q7Pending.Length
        Int n = q7Pending[i]
        If n
            If q7Due[n] <= clock || !D2Eligible(n)
                q7Pending[i] = 0
            ElseIf n != 30 || Q7Valid(30)
                D2Offer(n)
            EndIf
        EndIf
        i += 1
    EndWhile
EndFunction

Bool Function Q7Moved()
    Float dx = hero.GetPositionX() - q7StartX
    Float dy = hero.GetPositionY() - q7StartY
    Return dx * dx + dy * dy >= 40000.0
EndFunction

Bool Function Q7Table()
    Return NearbyBase(0x2F239, 380.0) || NearbyBase(0x2EC1F, 380.0) || NearbyBase(0xE2604, 380.0) || NearbyBase(0x7724B, 380.0) || NearbyBase(0x2136C, 380.0) || NearbyBase(0xCE783, 380.0)
EndFunction

Bool Function Q7Valid(Int n)
    If n < 1 || n > 110 || !Q7Watch() || q7Due[n] <= clock || !Calm(hero) || !Calm(niv)
        Return False
    EndIf
    If n == 1
        Return Q7Here(0x371DD) && Q7Have(0xDF202)
    ElseIf n == 2
        Return Q7Step(0x2610C) >= 90 && Q7Step(0x2610C) < 160 && !Q7Scene(0x5A6BD) && !Q7Scene(0x5A6BE) && Q7At(0xD907D, 4300.0) && !Q7At(0xD907D, 590.0) && q7SpokenLoot <= clock
    ElseIf n == 3 || n == 6 || n == 7
        Return q7Dragon && q7Dragon.IsDead() && hero.GetDistance(q7Dragon) < 4000.0 && q7Due[2] <= clock && q7Mark[1] <= clock && q7SpokenLoot <= clock
    ElseIf n == 8
        Return q7PathCount >= 3 && q7Tablet && hero.GetDistance(q7Tablet) <= 1900.0 && w6Still()
    ElseIf n == 11
        Return !Q7Scene(0x2F7B7) && !hero.IsInInterior() && !Q7Scene(0xC4381)
    ElseIf n == 12
        Return Q7Here(0x152AA) && !Q7Have(0x3292F) && Q7At(0xC65AC, 1500.0)
    ElseIf n == 15
        Return !Q7Scene(0x35D54) && Q7At(0xCAF88, 4650.0) && Q7Who(0x32D9F).IsDead()
    ElseIf n == 18
        Return Q7At(0x108B44, 1450.0) && Q7Step(0x36192) >= 200 && !Q7Scene(0x71C2E) && !Q7Ref(0x108B44).IsDisabled() && Game.IsMovementControlsEnabled()
    ElseIf n == 19
        Return Q7Here(0x161EB) && Q7At(0x16FD1, 1350.0) && !Q7Scene(0x16FA7) && !Q7Who(0x19DFD).GetCurrentScene()
    ElseIf n == 20
        Return !hero.IsInInterior() && !hero.HasMagicEffect(Game.GetForm(0x10387B) as MagicEffect) && !hero.HasMagicEffect(Game.GetForm(0x103B04) as MagicEffect)
    ElseIf n == 21
        Return !Q7Site(0x192BB) && p6Alive(Q7Who(0x3C57D)) && !Q7Running(0x3FA16) && w6Pair()
    ElseIf n == 24
        Return Q7Have(0x2D513) && (Q7Here(0x2D4E3) && Q7Moved() || !hero.IsInInterior())
    ElseIf n == 25
        Return Q7Site(0x192BB) && !hero.HasMagicEffect(Game.GetForm(0x52FF3) as MagicEffect) && !Q7Scene(0x4496D) && !Q7Scene(0x44241)
    ElseIf n == 26
        Return Q7Step(0x46EF0) >= 10 && Q7Step(0x46EF0) < 30 && Q7See(Q7Who(0x45921), 2300.0) && !Q7Scene(0xE89C0) && !Q7Scene(0xE89A7)
    ElseIf n == 27
        Return q7Departure == 2 && !Q7Scene(0x9E094) && !Q7Scene(0x9E0A0) && !Q7Scene(0x9C221)
    ElseIf n == 30
        Return Lodging() && (Hour() >= 18.0 || Hour() < 4.0) && hero.GetSitState() == 3 && niv.GetSitState() == 3
    ElseIf n == 31
        Return hero.GetWorldSpace() == Game.GetForm(0x3C) && p6Peace() && Q7At(0xE732C, 3800.0)
    ElseIf n == 32
        ObjectReference wall = Q7Wall()
        Return Q7See(wall, 950.0) && hero.HasLOS(wall) && w6Still() && Game.IsMovementControlsEnabled()
    ElseIf n == 35 || n == 36
        If q7SpokenLoot > clock || q7Mark[1] > clock || q7Due[2] > clock || q7Due[3] > clock || q7Due[6] > clock || q7Due[7] > clock || UI.IsMenuOpen("ContainerMenu")
            Return False
        EndIf
        If n == 35
            Return Q7Have(0x3ADA4) && hero.GetActorValue("InventoryWeight") < hero.GetActorValue("CarryWeight") && (!Q7Have(0x3ADA3) || q7Due[36] <= clock)
        EndIf
        Return Q7Have(0x3ADA3)
    ElseIf n == 39
        Return Q7Moved() && !hero.IsInInterior() && !Q7Scene(0x2F7B7) && niv.HasLOS(hero)
    ElseIf n == 40
        Return Weather.GetCurrentWeather() && Weather.GetCurrentWeather().GetClassification() == 0 && !hero.IsInInterior() && Heard(146) != Today()
    ElseIf n == 41 || n == 68
        Return !Q7End() && !hero.IsInInterior() && p6Alive(q7LastPatrol) && hero.GetDistance(q7LastPatrol) > 1200.0
    ElseIf n == 44
        Return AtInn() && NearbyBase(0x33761, 425.0) && NearbyBase(0x4C3C8, 425.0) && Q7Table()
    ElseIf n == 45
        Return !hero.IsInInterior() && NearbyBase(0x3AF9D, 1300.0) && !w6Loc(0x13168) && !w6Loc(0x13166)
    ElseIf n == 46
        Return Q7End() && Q7Step(0x29940) == 255 && q7Side == Q7Army() && !Q7Site(0x18A57) && !Q7Site(0x18A5A) && !Q7Scene(0x659EC) && !Q7Scene(0x35EFF) && !hero.IsInInterior()
    ElseIf n == 49
        Return AtHome() && w6Still()
    ElseIf n == 50
        Return AtInn() && w6Still() && Q7Table() && (NearbyBase(0x31941, 430.0) || NearbyBase(0x319E3, 430.0) || NearbyBase(0xB9BD0, 430.0) || NearbyBase(0xE2617, 430.0))
    ElseIf n == 51 || n == 54
        If Q7Have(0xDA750) || Q7Step(0x2D75C) >= 180 || Q7Step(0x2610B) >= 180
            Return False
        EndIf
        Return (n == 51 && Q7Army() == 1 && !Q7Here(0x213A0)) || (n == 54 && Q7Army() == 2 && !Q7Here(0x1677C))
    ElseIf n == 57
        Return p6Alive(q7Captive) && p6Alive(q7LastPatrol) && q7Captive.GetDistance(q7LastPatrol) < 1300.0 && !q7Captive.IsInFaction(Game.GetForm(0xB80F9) as Faction) && hero.GetDistance(q7Captive) > 1050.0 && w6Pair()
    ElseIf n == 60
        Return Q7Have(0xDA750) && !hero.IsInInterior() && !Q7Here(0x2954C) && !Q7Here(0x2954D) && !Q7Here(0x152A1)
    ElseIf n == 63
        Return Q7Step(0xD517A) == 100 && Q7Site(0x19181)
    ElseIf n == 64
        Return Q7Step(0xE2D29) == 100 && Q7At(0xE0F69, 2450.0)
    ElseIf n == 65
        Return Q7Step(0xD661C) == 50 && q7Mark[62] > clock && Q7Army() == 2 && !Q7Here(0x165A3) && Q7Have(0x13983)
    ElseIf n == 66
        Return Q7Army() == 1 && hero.GetWorldSpace() == Game.GetForm(0x1A26F) && Q7At(0x847A9, 1100.0) && !Q7Scene(0xCD1A0) && p6Peace()
    ElseIf n == 67
        Return Q7Army() == 2 && hero.GetWorldSpace() == Game.GetForm(0x1A26F) && !Q7Scene(0x20FA1) && p6Peace()
    ElseIf n == 69
        Return q7Corpse && q7Corpse.IsDead() && Q7See(q7Corpse, 1600.0)
    ElseIf n == 70
        Return q7Pledge == q7CrownSide && Q7Army() == 3 - q7CrownSide && !Q7Have(0xDA750) && !Q7Here(0x213A0) && !Q7Here(0x1677C)
    ElseIf n == 71
        Return Q7Here(0x1380E) && Q7Step(0x1F251) >= 200 && !Q7Scene(0x9152B) && !Q7Scene(0x9152F) && !Q7Scene(0x206C5)
    ElseIf n == 74
        Return !hero.IsWeaponDrawn() && !niv.IsWeaponDrawn()
    ElseIf n == 75
        Return q7Mark[75] <= clock && Lodging() && w6Still() && (NearbyBase(0x1F24A, 440.0) || NearbyBase(0x2D847, 440.0) || NearbyBase(0x86017, 440.0))
    ElseIf n == 76
        Return Q7Step(0x53511) == 135 && !Q7Scene(0x5351E)
    ElseIf n == 79 || n == 80
        Return hero.GetWorldSpace() == Game.GetForm(0x37EDF) && !Q7Scene(0x5351E) && !Q7Scene(0x6C0EB) && w6Still() && (n == 79 || Q7At(0x73F9F, 1550.0))
    ElseIf n == 81
        Return Q7Step(0x1F258) >= 200 && Q7Site(0x76F3A) && hero.IsInFaction(Game.GetForm(0x103372) as Faction) && (hero.IsEquipped(Game.GetForm(0x7C932)) || hero.IsEquipped(Game.GetForm(0x10F570)))
    ElseIf n == 84
        Return !Q7Scene(0xBD699) && Q7Step(0x4B2D9) >= 40 && !Q7Have(0x9F25C)
    ElseIf n == 87
        Return Q7Hall()
    ElseIf n == 90
        Return !Q7Here(0x16BD9) && w6Pair() && !Q7Scene(0x4D110)
    ElseIf n == 93
        Return !Q7Step(0x934FB) && Q7Step(0x1EA51) == 200 && hero.IsInFaction(Game.GetForm(0x1BDB3) as Faction) && hero.IsEquipped(Game.GetForm(0xD2844)) && w6Still() && w6Pair()
    ElseIf n == 96
        Return Q7Step(0x934FB) == 200 && !hero.IsInFaction(Game.GetForm(0x1BDB3) as Faction) && !Q7At(0x4BCC5, 900.0)
    ElseIf n == 99
        Return Q7Step(0x1F251) == 30 && !Q7Scene(0x2002F)
    ElseIf n == 100
        Return !Q7Have(0x26C31)
    ElseIf n == 101
        Return hero.GetWorldSpace() == Game.GetForm(0x1A26F) && Q7See(Q7Ref(0x41248), 1700.0) && hero.HasLOS(Q7Ref(0x41248)) && w6Still() && Hour() >= 7.0 && Hour() < 19.0 && p6Peace() && !Q7Scene(0x582F9)
    ElseIf n == 102
        Return Q7Step(0x4B2D9) >= 100 && !Q7Scene(0xA3ED3) && !Q7Scene(0xA3ECD) && !Q7At(0x1A697, 530.0)
    ElseIf n == 103
        Return Q7Here(0x165B5) && !Q7Scene(0xBC0BE) && p6Alive(Q7Who(0x1A6D6)) && p6Alive(Q7Who(0x1A6DA))
    ElseIf n == 104
        Return !Q7Site(0x18E32) && !Q7At(0x25D92, 2150.0)
    ElseIf n == 105
        Return Q7Here(0x16BCF) && !Q7Have(0x19958)
    ElseIf n == 106
        Return !UI.IsMenuOpen("BarterMenu") && !Q7At(0xB882A, 550.0)
    ElseIf n == 107
        Return Q7Step(0x1EA4F) >= 50 && !Q7Quest(0x1EA4F).IsStageDone(40) && !hero.IsInFaction(Game.GetForm(0x1BDB3) as Faction) && !Q7At(0x1A6B2, 750.0)
    ElseIf n == 108
        Return Q7Step(0x1EA5A) == 30 && q7Victim && !q7Victim.IsDead() && !q7Victim.IsDisabled() && q7Client && !Q7At(q7Client.GetFormID(), 850.0) && hero.IsInFaction(Game.GetForm(0x1BDB3) as Faction) && !Q7Step(0x934FB) && w6Pair()
    ElseIf n == 109
        Return !Q7Scene(0x6C0EB) && Q7See(Q7Ref(0x1037D4), 1750.0)
    ElseIf n == 110
        Return !Q7Have(0xDABA7)
    EndIf
    Return False
EndFunction

Function S7Init()
    s7Lydia = p6Who[43]
    s7Serana = p6Who[46]
    s7Meeko = p6Who[97]
    s7Aela = p6Who[64]
    s7Mjoll = p6Who[94]
    s7Mage = p6Who[76]
    s7Elf = Game.GetForm(0x1348C) as Actor
    s7Sven = Game.GetForm(0x13491) as Actor
    s7Erik = Game.GetForm(0x656E2) as Actor
    s7Merc = Game.GetForm(0xB9986) as Actor
    s7Cat = Game.GetForm(0xCD92D) as Actor
    s7Lucan = Game.GetForm(0x13487) as Actor
    s7Camilla = Game.GetForm(0x13488) as Actor
    s7Danica = Game.GetForm(0x1A69F) as Actor
    s7Maurice = Game.GetForm(0x1C606) as Actor
    s7Saadia = Game.GetForm(0xD7505) as Actor
    s7Kematu = Game.GetForm(0x41856) as Actor
    s7Ruki = Game.GetForm(0x3828A) as Actor
    s7Fenrig = Game.GetForm(0x38288) as Actor
    s7Mralki = Game.GetForm(0x1A6A8) as Actor
    s7Carlotta = Game.GetForm(0x1A675) as Actor
    s7Tree = S7Watch(0x1C48E)
    s7Letter = S7Watch(0x74A83)
    s7Love = S7Watch(0x211D5)
    s7Claw = S7Watch(0x39645)
    s7Stable = S7Watch(0x1CF25)
    s7Father = S7Watch(0x4EC52)
    s7Thief = S7Watch(0xB8169)
    s7House = Game.GetForm(0x165A8) as Cell
    s7Door = Game.GetForm(0x1A6F9) as ObjectReference
    s7Castle = Game.GetForm(0x1A704) as ObjectReference
    s7Toy = None
    s7Family = None
    If Game.GetModByName("HearthFires.esm") < 255
        s7Toy = Game.GetFormFromFile(0xD824, "HearthFires.esm") as Keyword
        s7Family = Game.GetFormFromFile(0x42B0, "HearthFires.esm") as Faction
    EndIf
    If !s7Entered
        s7Entered = new Bool[3]
    EndIf
    S7Break()
EndFunction

Quest Function S7Watch(Int id)
    Quest q = Game.GetForm(id) as Quest
    If q
        PO3_Events_Form.RegisterForQuestStage(Self, q)
    EndIf
    Return q
EndFunction

Function S7Break()
    s7Expiry = new Int[110]
    s7Queue = new Int[16]
    s7Index = 0
    s7Here = None
    s7LastNear = 0
    s7FirstMeet = 0
    s7Minute = 0
    s7Arrival = 0
    s7DropUntil = 0
    s7BookCell = None
    s7Target = None
    s7Stock = None
    s7Kid = None
    s7Drop = None
    s7Bandit = None
    s7Patient = None
    s7CoatReset()
    s7LastTalk = 0
    s7Morning = 0
    s7Join = 0
    s7Reunion = 0
    s7Singer = 0
    s7SongKnown = False
    s7Encore = 0
    s7Lovers = 0
    s7Sap = 0
    s7Trap = 0
    s7SawKematu = 0
    s7KematuRoom = None
    s7Panic = 0
    s7Fight = 0
    s7Run = 0
    s7Incoming = False
    s7Arrow = False
    s7Hit = False
    s7Creep = 0
    s7Sneak = 0
    s7Trading = False
    s7Bag = False
    s7Fed = False
    s7Stop = 0
    s7Next = 0
    s7Walked = False
    s7Walk = 0
    s7Behind = 0
    s7Approach = 0
EndFunction

Function S7CoatReset()
    s7Snow = 0
    s7RiftRain = 0
    s7MeekoRain = 0
    s7DogBack = 0
    s7DogFar = 0
EndFunction

Function S7Away()
    If !Member()
        If !s7LeaveDay
            s7LeaveDay = Today()
        EndIf
        S7Break()
    Else
        ; Briefly losing the follower through a door must not fabricate a dismissal.
        s7Target = None
        s7SawKematu = 0
        s7BookCell = None
        s7Stock = None
        s7Walk = 0
        s7SongKnown = False
        s7Singer = 0
    EndIf
EndFunction

Function S7Mark(Int n, Int span)
    If !s7Expiry || D2Heard(n) && !D2Rare(n)
        Return
    EndIf
    If s7Queue.Find(n) < 0
        s7Queue[s7Index] = n
        s7Index = (s7Index + 1) % 16
    EndIf
    s7Expiry[n - 111] = clock + span
EndFunction

Bool Function S7Live(Int n)
    Return s7Expiry && s7Expiry[n - 111] > clock
EndFunction

Function S7Confirm(Int n)
    s7Expiry[n - 111] = 0
    If n == 142 || n == 143
        s7Approach = 0
        s7BreezeAnswer = s7BreezeTrips
    ElseIf n == 147 || n == 148
        s7SeranaAnswer = s7SeranaTrips
    ElseIf n == 197 || n == 198
        s7HomeAnswer = s7Lodged
        s7ReturnTrip = s7HomeTrip
    ElseIf n == 203
        s7Reunion = 0
    ElseIf n == 206 || n == 219
        s7Run = 0
    EndIf
EndFunction

Bool Function S7SightOf(Actor who, Float radius)
    Return who && w6Live(who) && !who.IsDead() && hero.GetDistance(who) < radius && niv.GetDistance(who) < radius && niv.HasLOS(who)
EndFunction

Bool Function S7Speak(Actor who)
    Return S7SightOf(who, 365.0) && Calm(who) && !who.IsHostileToActor(hero) && !who.IsHostileToActor(niv) && !who.GetDialogueTarget() && !who.IsInDialogueWithPlayer() && !who.IsBleedingOut() && Math.Abs(niv.GetHeadingAngle(who)) < 88.0
EndFunction

Bool Function S7Far(Actor who)
    Return who && !who.IsDead() && !who.IsHostileToActor(hero) && !who.IsInCombat() && ((!who.Is3DLoaded() && who.GetParentCell() != hero.GetParentCell()) || (niv.GetDistance(who) > 860.0 && hero.GetDistance(who) > 860.0))
EndFunction

Bool Function S7Team(Actor who)
    Return who && who.IsPlayerTeammate() && who.GetActorValue("WaitingForPlayer") < 0.5
EndFunction

Bool Function S7Hearing(Actor who)
    Return who && (who == s7Target || Game.GetDialogueTarget() == who || hero.GetDialogueTarget() == who) && S7SightOf(who, 650.0)
EndFunction

Bool Function S7Fit(Actor who)
    Return who && who.GetActorValuePercentage("Health") >= 0.9 && !who.IsBleedingOut()
EndFunction

Bool Function S7Hurt(Actor who)
    If who && !who.IsBleedingOut()
        Float health = who.GetActorValuePercentage("Health")
        Return health >= 0.60 && health < 0.99
    EndIf
    Return False
EndFunction

Function S7Stage(Quest q, Int stage)
    If !q || !Together()
        Return
    EndIf
    If q == s7Tree
        If stage == 55 && hero.GetWorldSpace() == Game.GetForm(0x3A9D6) && S7SightOf(s7Maurice, 800.0)
            s7Prayer = True
        ElseIf stage == 105 && s7Prayer && S7Hearing(s7Danica) && hero.GetParentCell() == Game.GetForm(0x165A7)
            S7Mark(111, 120)
        ElseIf stage == 70 && hero.GetWorldSpace() == Game.GetForm(0x3A9D6)
            s7Sap = clock + 80
        EndIf
    ElseIf q == s7Letter && (stage == 220 || stage == 240) && S7Hearing(s7Camilla)
        S7Mark(121, 100)
    ElseIf q == s7Stable
        If stage == 201 && s7Trap > clock && S7Hearing(s7Kematu) && !s7Saadia.IsDead()
            S7Mark(124, 120)
        ElseIf stage == 200 && s7Killed && S7Hearing(s7Saadia) && hero.GetParentCell() == Game.GetForm(0x1605E)
            S7Mark(135, 105)
        EndIf
    ElseIf q == s7Love
        If stage == 90 && S7Hearing(s7Ruki)
            s7Request = True
        ElseIf stage == 100 && s7Request && s7Lovers > clock
            S7Mark(130, 100)
        EndIf
    ElseIf q == s7Claw && stage == 100 && hero.GetParentCell() == Game.GetForm(0x133C9) && S7Hearing(s7Lucan)
        S7Mark(133, 90)
    ElseIf q == s7Father && stage == 20 && s7Brave && S7Hearing(s7Mralki)
        S7Mark(137, 95)
    ElseIf q == s7Thief && stage == 100 && s7Honest && S7Hearing(s7Target) && s7Target.GetActorBase() == Game.GetForm(0xB816E)
        s7Bandit = s7Target
        S7Mark(139, 65)
    EndIf
EndFunction

Function S7QuestTick()
    If hero.GetWorldSpace() == Game.GetForm(0x3A9D6) && s7Sap > clock && s7Tree.GetStageDone(70) && !s7Tree.GetStageDone(75) && hero.IsInCombat()
        ObjectReference[] foes = PO3_SKSEFunctions.FindAllReferencesOfFormType(hero, 62, 1500.0)
        If !foes || !foes.Length
            foes = PO3_SKSEFunctions.FindAllReferencesOfFormType(hero, 43, 1500.0)
        EndIf
        Int j = foes.Length
        While j > 0
            j -= 1
            Actor foe = foes[j] as Actor
            If foe && foe.IsInCombat() && foe.IsHostileToActor(hero) && (foe.GetActorBase() == Game.GetForm(0x2B710) || foe.IsInFaction(Game.GetForm(0x3E094) as Faction)) && niv.HasLOS(foe)
                S7Mark(134, 300)
                s7Sap = 0
                Return
            EndIf
        EndWhile
    ElseIf s7Love && s7Request && !D2Heard(130) && (Game.GetForm(0x38295) as Scene).IsPlaying() && S7SightOf(s7Ruki, 1100.0) && S7SightOf(s7Fenrig, 1100.0)
        s7Lovers = clock + 60
    EndIf
    If !s7Killed && s7Stable && s7Kematu && s7Kematu.Is3DLoaded() && !s7Stable.GetStageDone(201)
        If s7Kematu.IsDead()
            If s7SawKematu > clock && s7KematuRoom == hero.GetParentCell() && s7Kematu.GetKiller() == hero && niv.GetDistance(s7Kematu) < 1200.0 && niv.HasLOS(s7Kematu)
                s7Killed = True
            EndIf
            s7SawKematu = 0
        ElseIf hero.IsInCombat() && s7Kematu.IsInCombat() && s7Kematu.IsHostileToActor(hero) && S7SightOf(s7Kematu, 1150.0)
            s7KematuRoom = hero.GetParentCell()
            s7SawKematu = clock + 8
        EndIf
    EndIf
    If s7Stable && s7Stable.GetStageDone(175) && !s7Stable.GetStageDone(201) && S7SightOf(s7Saadia, 1000.0) && S7SightOf(s7Kematu, 1000.0) && s7Saadia.HasMagicEffect(Game.GetForm(0x9DD4E) as MagicEffect) && hero.IsInLocation(Game.GetForm(0x1F87C) as Location)
        s7Trap = clock + 145
    EndIf
EndFunction

Bool Function S7Key(String phrase, String zh, String en)
    Return StringUtil.Find(phrase, zh, 0) >= 0 || StringUtil.Find(phrase, en, 0) >= 0
EndFunction

Function S7Subtitle()
    If s7Quote || (s7Target != s7Erik && s7Target != s7Merc) || !S7Hearing(s7Target)
        Return
    EndIf
    String phrase = UI.GetString("Dialogue Menu", "_root.DialogueMenu_mc.SubtitleText.text")
    If !phrase
        phrase = UI.GetString("Dialogue Menu", "_root.DialogueMenu_mc.Subtitle.SubtitleText.text")
    EndIf
    If phrase
        If s7Target == s7Erik
            s7Quote = S7Key(phrase, "锄地者", "Hoe-Pusher") || S7Key(phrase, "敌人恐惧的名字", "strike fear") || S7Key(phrase, "园丁", "Greenthumb")
        Else
            s7Quote = S7Key(phrase, "为了这个价钱", "for a modest fee") || S7Key(phrase, "神秘的力量", "considerable skills") || S7Key(phrase, "为了这个价格", "For a small fee")
        EndIf
    EndIf
EndFunction

Function S7Menu(String menu, Bool opening)
    If menu == "Loading Menu" && opening
        s7Stock = None
        s7SawKematu = 0
        s7BookCell = None
        s7Patient = None
        s7Walk = 0
        Return
    EndIf
    If !Together() || !s7Expiry
        Return
    EndIf
    If menu == "Dialogue Menu"
        If opening
            s7Target = Game.GetDialogueTarget() as Actor
            If !s7Target
                s7Target = hero.GetDialogueTarget()
            EndIf
            s7Quote = False
            s7Started = Utility.GetCurrentRealTime()
            s7Brave = s7Target && s7Target == s7Mralki && !s7Target.IsIntimidated() && !s7Target.IsHostileToActor(hero)
            s7Honest = s7Target && !s7Target.IsIntimidated() && !s7Target.IsBribed()
            s7Cash = hero.GetItemCount(Game.GetForm(15))
            s7Trading = False
            If !S7SightOf(s7Target, 620.0) || s7Target.GetCurrentScene()
                s7Target = None
            EndIf
        Else
            If s7Target && s7Target != niv && S7SightOf(s7Target, 620.0) && !s7Target.IsInCombat() && !s7Target.GetCurrentScene() && Utility.GetCurrentRealTime() - s7Started >= 2.0
                S7Conversation(s7Target)
            EndIf
            s7Target = None
        EndIf
    ElseIf menu == "Book Menu" && !opening
        If s7BookCell && s7BookCell == hero.GetParentCell()
            S7Mark(176, 35)
            If D2Heard(177) && D2Heard(177) < Today()
                S7Mark(179, 40)
            EndIf
        EndIf
        s7BookCell = None
    ElseIf menu == "BarterMenu"
        If opening
            s7Trading = True
            s7Pot = False
            s7Cash = hero.GetItemCount(Game.GetForm(15))
        Else
            If s7Pot && s7Cash > hero.GetItemCount(Game.GetForm(15)) && S7SightOf(s7Target, 620.0)
                S7Mark(115, 50)
            EndIf
            s7Trading = False
        EndIf
    ElseIf menu == "ContainerMenu"
        If opening
            s7Bag = False
            s7Fed = False
        Else
            If s7Bag
                If s7Fed && Lodging() && !S7OtherFood()
                    S7Mark(140, 35)
                Else
                    S7Mark(192, 28)
                EndIf
            EndIf
            s7Bag = False
            s7Fed = False
        EndIf
    EndIf
EndFunction

Function S7Conversation(Actor who)
    If who == s7Lydia && hero.GetParentCell() == s7House && AtHome() && !S7Team(who)
        s7LydiaHome = True
        s7LastTalk = clock + 130
    ElseIf who == s7Serana && s7WithSerana && b6Travel > s7SeranaMet + 45 && !hero.IsInCombat()
        S7Mark(146, 100)
    ElseIf who == s7Meeko && S7Team(who) && hero.IsInInterior()
        S7Mark(151, 25)
    ElseIf who == s7Erik && s7Quote
        S7Mark(154, 95)
    ElseIf who == s7Merc && hero.GetParentCell() == Game.GetForm(0x16BDF)
        GlobalVariable fee = Game.GetForm(0xBCC96) as GlobalVariable
        If s7Quote || (fee && fee.GetValue() > 0.0 && s7Cash - hero.GetItemCount(Game.GetForm(15)) == (fee.GetValue() as Int) && who.IsInFaction(Game.GetForm(0xBD738) as Faction))
            S7Mark(157, 95)
        EndIf
    ElseIf who == s7Mage && s7SawMage && hero.IsInLocation(p6College)
        S7Mark(160, 110)
    ElseIf who == s7Cat && !who.IsPlayerTeammate() && who.IsInFaction(Game.GetForm(0x72FE9) as Faction) && (NearbyBase(0x85FE4, 1200.0) || NearbyBase(0xEA068, 1200.0) || NearbyBase(0x800E2, 1200.0) || NearbyBase(0x800DE, 1200.0))
        S7Mark(168, 95)
    EndIf
EndFunction

Function S7Read(Book item)
    If !item || !Together() || !UI.IsMenuOpen("Book Menu") || item.GetSpell() || hero.GetItemCount(item) < 1 || !item.HasKeyword(Game.GetForm(0x937A2) as Keyword)
        Return
    EndIf
    Int id = item.GetFormID()
    If id == 0xF456D || id == 0xEB090 || id == 0xEF53E || id == 0xED607 || id == 0xED605 || id == 0xED604 || id == 0xED030 || id == 0xED02E
        If !S7QuestItem(item)
            s7BookCell = hero.GetParentCell()
        EndIf
    EndIf
EndFunction

Bool Function S7QuestItem(Form item)
    Form[] special = PO3_SKSEFunctions.GetQuestItems(hero, False, False)
    Return special && special.Find(item) >= 0
EndFunction

; A single known shop, owner and unique ordinary loose item. No container inference.
Function S7Inspect()
    If D2Heard(116) || D2Heard(117) || D2Heard(118)
        Return
    EndIf
    If s7Taken
        If !s7Lost && !s7Returned && S7Live(116) && hero.GetItemCount(s7Taken) == 1 && Game.QueryStat("Items Stolen") == s7Stolen
            Return
        EndIf
        ; No committed opening. Expired or ambiguous evidence may never poison a later event.
        s7Expiry[5] = 0
        s7Taken = None
        s7Original = None
        s7Stock = None
        s7Lost = False
        s7Returned = False
        s7Drop = None
        s7DropUntil = 0
    EndIf
    If hero.GetParentCell() != Game.GetForm(0x133C9) || !S7SightOf(s7Lucan, 800.0) || s7Lucan.IsHostileToActor(hero)
        Return
    EndIf
    ObjectReference r = Game.GetCurrentCrosshairRef()
    If !r || r.GetDistance(hero) > 240.0 || !niv.HasLOS(r) || r.IsActivationBlocked() || PO3_SKSEFunctions.IsQuestItem(r)
        Return
    EndIf
    Form stock = r.GetBaseObject()
    If !stock || hero.GetItemCount(stock) != 0
        Return
    EndIf
    Int id = stock.GetFormID()
    If id != 0x3133B && id != 0x3133C && id != 0x39B4A && id != 0x3EADD && id != 0x3EAE0 && id != 0x3EB09 && id != 0x64B33 && id != 0x64B34
        Return
    EndIf
    Faction owner = Game.GetForm(0x35D42) as Faction
    If r.GetActorOwner() == s7Lucan.GetActorBase() || (owner && !r.GetActorOwner() && (r.GetFactionOwner() == owner || (!r.GetFactionOwner() && r.GetParentCell().GetFactionOwner() == owner)))
        s7Stock = r
        s7Sight = clock + 5
        s7Count = Game.QueryStat("Items Stolen")
        s7OX = r.GetPositionX()
        s7OY = r.GetPositionY()
        s7OZ = r.GetPositionZ()
    EndIf
EndFunction

Function S7Loot(Form item, Int count, ObjectReference ref, ObjectReference source)
    If !item || !s7Expiry || (!s7Trading && item != s7Taken && !s7Stock) || !Together()
        Return
    EndIf
    If s7Taken && item == s7Taken
        s7Lost = True
    ElseIf !s7Taken && s7Stock && s7Sight > clock && !source && count == 1 && item == s7Stock.GetBaseObject() && (!ref || ref == s7Stock) && hero.GetItemCount(item) == 1 && !S7QuestItem(item) && hero.GetParentCell() == Game.GetForm(0x133C9) && S7SightOf(s7Lucan, 850.0) && !s7Lucan.IsHostileToActor(hero)
        Int nowStolen = Game.QueryStat("Items Stolen")
        If nowStolen == s7Count + 1
            s7Taken = item
            s7Original = s7Stock
            s7Stock = None
            s7Stolen = nowStolen
            S7Mark(116, 110)
        EndIf
    EndIf
    If s7Trading && UI.IsMenuOpen("BarterMenu") && D2Heard(113) && D2Heard(113) < Today()
        Int code = item.GetFormID()
        If (code >= 0x3EADD && code <= 0x3EADF) || code == 0x3EAE3 || code == 0x39BE4 || code == 0x39BE5
            s7Pot = True
        EndIf
    EndIf
EndFunction

Bool Function S7Cooked(Form item)
    Int id = item.GetFormID()
    Return Soup(item) || id == 0x722C2 || id == 0x722BD || id == 0x721E8 || id == 0x64B3B || id == 0xE8947 || id == 0x64B43 || id == 0x64B3D || id == 0x65C97 || id == 0x65C98
EndFunction

Bool Function S7OtherFood()
    Form[] foods = hero.GetContainerForms()
    Int i = foods.Length
    While i > 0
        i -= 1
        Potion food = foods[i] as Potion
        If food && food.IsFood() && !food.HasKeyword(Game.GetForm(0xA0E56) as Keyword) && hero.GetItemCount(food) > 0
            Return True
        EndIf
    EndWhile
    Return False
EndFunction

Function S7Give(Form item, Int count, ObjectReference ref, ObjectReference dest)
    If !item || !s7Expiry
        Return
    EndIf
    If item == s7Taken && !s7Lost && !s7Returned
        If count == 1 && !s7Trading && !UI.IsMenuOpen("BarterMenu") && !hero.GetItemCount(item) && D2Heard(117) && Together()
            If dest == s7Lucan && s7Lucan.GetItemCount(item) > 0
                s7Returned = True
                S7Mark(119, 105)
            ElseIf !dest && hero.GetParentCell() == Game.GetForm(0x133C9)
                s7Drop = ref
                s7DropUntil = clock + 30
            Else
                s7Lost = True
            EndIf
        Else
            s7Lost = True
        EndIf
    EndIf
    If s7Morning > clock && !dest && (item as Potion) && (item as Potion).IsFood()
        s7Eat = True
    EndIf
    If !dest
        Return
    EndIf
    If dest == niv
        If !UI.IsMenuOpen("ContainerMenu") || item.GetWeight() * count > 5.0 || !Together() || (ref && PO3_SKSEFunctions.IsQuestItem(ref)) || S7QuestItem(item) || niv.GetItemCount(item) < count
            Return
        EndIf
        s7Bag = True
        If count == 1 && S7Cooked(item) && hero.GetItemCount(item) == 0
            s7Fed = True
        EndIf
    ElseIf s7Toy && s7Family && count == 1 && item.HasKeyword(s7Toy) && AtHome()
        Actor child = dest as Actor
        If child && child.IsChild() && child.IsInFaction(s7Family) && Together() && S7SightOf(child, 460.0) && child.GetItemCount(item) > 0 && (!ref || !PO3_SKSEFunctions.IsQuestItem(ref)) && !S7QuestItem(item)
            s7Kid = child
            S7Mark(138, 75)
        EndIf
    EndIf
EndFunction

Function S7ReturnCheck()
    If s7DropUntil > clock && s7Taken && !s7Returned && !s7Lost && !hero.GetItemCount(s7Taken) && hero.GetParentCell() == Game.GetForm(0x133C9)
        ObjectReference r = s7Drop
        If !r && s7Original && w6Live(s7Original)
            r = s7Original
        EndIf
        If w6Live(r) && r.GetBaseObject() == s7Taken && niv.HasLOS(r) && Math.Abs(r.GetPositionX() - s7OX) < 95.0 && Math.Abs(r.GetPositionY() - s7OY) < 95.0 && Math.Abs(r.GetPositionZ() - s7OZ) < 75.0
            s7Returned = True
            S7Mark(119, 100)
        EndIf
    EndIf
EndFunction

Function S7Sleep(Bool aborted)
    If aborted || !sleepAt || hero.GetParentCell() != sleepAt || !Together() || !AtHome() || Utility.GetCurrentGameTime() - sleepStart < 0.25
        Return
    EndIf
    s7Lodged = sleepAt
    If (sleepStart as Int) < (Utility.GetCurrentGameTime() as Int) && Hour() >= 5.0 && Hour() < 10.0
        s7Morning = clock + 125
        s7Eat = False
    EndIf
EndFunction

Function S7Worry()
    s7Panic = clock + 140
    s7Run = 0
    s7Expiry[98] = 0
EndFunction

Function S7Spell(Form power)
    If power != Game.GetForm(0x4D3F2) && power != Game.GetForm(0x12FD2)
        Return
    EndIf
    Actor patient = Game.GetCurrentCrosshairRef() as Actor
    If s7LastWar > clock && S7SightOf(patient, 580.0) && S7Team(patient) && !patient.IsHostileToActor(hero) && S7Hurt(patient) && S7Hurt(hero)
        s7Patient = patient
        s7HP = patient.GetActorValuePercentage("Health")
        s7HealAt = clock + 6
    EndIf
EndFunction

Bool Function S7Grass()
    String mat = PO3_SKSEFunctions.GetSurfaceMaterialType(s7Elf.GetPositionX(), s7Elf.GetPositionY(), s7Elf.GetPositionZ())
    Return mat == "Grass" || mat == "MaterialGrass"
EndFunction

Event OnAnimationEvent(ObjectReference who, String what)
    If !d2Ready || !Together()
        Return
    EndIf
    If who == s7Elf && what == "arrowRelease" && S7Team(s7Elf) && S7SightOf(s7Elf, 850.0) && s7Elf.IsInCombat() && !hero.IsInInterior() && S7Grass()
        s7Arrow = True
        s7Check = clock + 60
    ElseIf who == s7Mage && (what == "MLh_SpellFire_Event" || what == "MRh_SpellFire_Event") && S7SightOf(s7Mage, 800.0)
        s7SawMage = True
    EndIf
EndEvent

Function S7Combat()
    If hero.IsInCombat() || niv.IsInCombat()
        s7Morning = 0
        s7Expiry[28] = 0
        If S7Live(124)
            s7Expiry[13] = 0
        EndIf
        If !s7Fight
            s7Fight = clock + 1
            s7Hit = False
            s7Incoming = False
        EndIf
        If hero.IsInCombat() && niv.IsInCombat()
            s7Incoming = True
        EndIf
        If S7Team(s7Lydia) && s7Lydia.IsInCombat() && S7SightOf(s7Lydia, 820.0) && S7Hurt(s7Lydia)
            s7Hit = True
        EndIf
    ElseIf s7Fight
        If s7Incoming && clock + 1 - s7Fight >= 4
            If s7LastWar <= clock
                s7Run = 0
            EndIf
            s7Run += 1
            s7LastWar = clock + 240
            If s7Hit
                S7Mark(163, 32)
            EndIf
            If s7Arrow && s7Check > clock
                S7Mark(169, 30)
            EndIf
            If D2Heard(207) && s7Panic <= clock
                S7Mark(209, 65)
            EndIf
        EndIf
        s7Arrow = False
        s7Fight = 0
    EndIf
    If s7Patient && s7HealAt > clock && S7SightOf(s7Patient, 660.0) && S7Team(s7Patient) && !s7Patient.IsHostileToActor(hero) && s7Patient.GetActorValuePercentage("Health") >= s7HP + 0.07 && S7Fit(s7Patient) && S7Hurt(hero)
        s7HealAt = 0
        S7Mark(127, 55)
    EndIf
EndFunction

Bool Function S7Road()
    If hero.IsInInterior() || hero.GetWorldSpace() != p6Tamriel || hero.IsOnMount() || niv.IsOnMount() || hero.IsSneaking() || niv.IsSneaking()
        Return False
    EndIf
    ObjectReference road = PO3_SKSEFunctions.GetObjectUnderFeet(hero)
    If road && road.GetBaseObject()
        Int id = road.GetBaseObject().GetFormID()
        If id == 0x1C42F || id == 0x1C433 || id == 0x1C435 || id == 0x1CD86 || id == 0x1CD87 || id == 0x1DA55 || id == 0x1DA56 || id == 0x1E1B9 || id == 0x1E93C || id == 0x1E93E || id == 0x27007 || id == 0x25D61 || id == 0x355D4 || id == 0x8867C || id == 0x8863F
            Return True
        EndIf
    EndIf
    Return AtFork()
EndFunction

Function S7Travel()
    Bool moving = w6Moving(hero)
    If moving
        s7Stop = 0
        s7Walked = True
        If !hero.IsRunning() && !hero.IsSprinting() && S7Road() && niv.GetDistance(hero) < 450.0
            s7Walk += 2
            If Math.Abs(hero.GetHeadingAngle(niv)) > 120.0 && hero.GetDistance(niv) > 210.0
                s7Behind = clock + 10
            EndIf
        Else
            s7Walk = 0
        EndIf
    Else
        s7Stop += 2
        If s7Stop == 2 && s7Walked
            If s7Walk >= 8 && S7Road()
                S7Mark(171, 12)
            EndIf
            If s7Run >= 3 && s7LastWar > clock && S7Road()
                S7Mark(219, 15)
            EndIf
            s7Walked = False
            s7Walk = 0
        EndIf
    EndIf
    If s7Aela && S7Team(s7Aela) && S7SightOf(s7Aela, 590.0) && hero.IsSneaking() && niv.IsSneaking() && s7Aela.IsSneaking()
        s7Creep += 2
        s7Sneak = clock + 12
    Else
        If s7Creep >= 6 && s7Sneak > clock && !hero.IsSneaking() && !niv.IsSneaking()
            S7Mark(166, 22)
            s7Creep = 0
        ElseIf s7Sneak <= clock
            s7Creep = 0
        EndIf
    EndIf
    If !hero.IsInInterior() && S7Team(s7Meeko) && w6Live(s7Meeko) && s7Meeko.GetWorldSpace() == hero.GetWorldSpace()
        Float distance = hero.GetDistance(s7Meeko)
        If moving && distance > 560.0 && distance < 1600.0
            s7DogFar = clock + 18
            s7DogBack = 0
        ElseIf !moving && Game.IsMovementControlsEnabled() && s7DogFar > clock
            If s7DogRange - distance > 560.0
                s7DogFar = 0
            ElseIf distance > 225.0 && distance < s7DogRange - 20.0 && w6Moving(s7Meeko)
                s7DogBack = clock + 10
            ElseIf distance <= 225.0 && s7DogBack > clock && s7Stop >= 4
                S7Mark(136, 12)
                s7DogFar = 0
            EndIf
        EndIf
        s7DogRange = distance
    EndIf
EndFunction

Function S7Song()
    If !AtInn()
        s7Singer = 0
        s7SongKnown = False
        Return
    EndIf
    Int i = 0
    While i < 8 && !songs[i].IsPlaying()
        i += 1
    EndWhile
    If i == 8
        If s7Singer && clock - s7Tune >= 24 && !Music()
            s7Encore = clock + 85
            s7SongDay = Heard(155)
            If s7SingerHere
                S7Mark(170, 30)
            EndIf
            If s7SeraHere
                S7Mark(164, 32)
            EndIf
        EndIf
        s7Singer = 0
        s7SongKnown = True
    ElseIf s7SongKnown && !s7Singer
        s7Singer = i + 1
        s7Tune = clock
        s7SingerHere = hero.GetParentCell() == Game.GetForm(0x133C6) && S7SightOf(s7Sven, 700.0) && s7Sven.GetCurrentScene() == songs[i]
        s7SeraHere = S7SightOf(s7Serana, 650.0)
    ElseIf s7Singer == i + 1
        s7SingerHere = s7SingerHere && S7SightOf(s7Sven, 700.0)
        s7SeraHere = s7SeraHere && S7SightOf(s7Serana, 650.0)
    Else
        s7Singer = 0
        s7SongKnown = False
    EndIf
EndFunction

Function S7Transition(Cell here, Bool inside)
    If s7Here && !s7Inside && inside
        s7Arrival = clock + 35
        If s7MeekoRain > clock
            S7Mark(165, 18)
        EndIf
        If s7Snow > clock && AtInn()
            S7Mark(193, 40)
        EndIf
        If AtHome()
            s7HomeTrip += 1
            If s7Lodged == here && b6Travel - s7Depart >= 300
                S7Mark(211, 240)
            EndIf
            If s7HomeAnswer == here && s7HomeTrip > s7ReturnTrip + 1
                S7Mark(199, 42)
            EndIf
            If here == s7House
                s7BreezeTrips += 1
                If s7BreezeTrips > s7BreezeAnswer && D2Heard(143)
                    S7Mark(145, 38)
                EndIf
            EndIf
        ElseIf here == palace
            s7PalaceVisits += 1
        EndIf
        s7MeekoRain = 0
        s7Snow = 0
    ElseIf s7Here && s7Inside && !inside
        s7Morning = 0
        If s7Here == s7House
            If s7LastTalk > clock && s7LydiaHome
                S7Mark(141, 40)
            EndIf
            s7LastTalk = 0
        ElseIf s7Here == palace && w6Live(s7Castle) && hero.GetDistance(s7Castle) < 380.0 && D2Heard(183)
            S7Mark(185, 35)
        EndIf
        If s7Here == s7Lodged
            s7Depart = b6Travel
            s7Approach = 0
        EndIf
        If s7Encore > clock && s7SongDay != Today() && Heard(155) == s7SongDay
            S7Mark(189, 28)
            s7Encore = 0
        EndIf
    EndIf
    If here == Game.GetForm(0x371DE)
        s7Entered[0] = True
    ElseIf here == Game.GetForm(0x270AB)
        s7Entered[1] = True
    ElseIf here == Game.GetForm(0x1528C)
        s7Entered[2] = True
    EndIf
    If inside || s7Inside
        s7SongKnown = False
        s7Singer = 0
        s7Stop = 0
    EndIf
    s7Inside = inside
    s7Here = here
EndFunction

Function S7Weather()
    Int kind = w6Class(Weather.GetCurrentWeather())
    If kind == 3
        s7Snow = clock + 14
    ElseIf kind == 2
        If S7Team(s7Meeko) && S7SightOf(s7Meeko, 430.0)
            s7MeekoRain = clock + 12
        EndIf
        If hero.GetWorldSpace() == p6Rift
            s7RiftRain = clock + 70
        EndIf
    EndIf
EndFunction

Function S7Party()
    Bool serana = S7SightOf(s7Serana, 750.0)
    If serana && !s7SeranaNear
        s7SeranaTrips += 1
    EndIf
    s7SeranaNear = serana
    If serana && S7Team(s7Serana) && !s7WithSerana
        s7WithSerana = True
        s7SeranaMet = b6Travel
    EndIf
    If s7Elf && s7Elf.Is3DLoaded() && S7Team(s7Elf)
        If s7FirstMeet != 1
            If RegisterForAnimationEvent(s7Elf, "arrowRelease")
                s7FirstMeet = 1
            EndIf
        EndIf
    Else
        s7FirstMeet = 0
    EndIf
    If !s7SawMage && s7Mage && s7Mage.Is3DLoaded()
        If !s7Minute
            RegisterForAnimationEvent(s7Mage, "MLh_SpellFire_Event")
            RegisterForAnimationEvent(s7Mage, "MRh_SpellFire_Event")
            s7Minute = 1
        EndIf
        Spell leftHand = s7Mage.GetEquippedSpell(0)
        Spell rightHand = s7Mage.GetEquippedSpell(1)
        If ((leftHand && PO3_SKSEFunctions.IsCasting(s7Mage, leftHand)) || (rightHand && PO3_SKSEFunctions.IsCasting(s7Mage, rightHand))) && S7SightOf(s7Mage, 800.0)
            s7SawMage = True
        EndIf
    Else
        s7Minute = 0
    EndIf
EndFunction

Bool Function S7Beds()
    If hero.GetParentCell() != s7House || !AtHome()
        Return False
    EndIf
    ObjectReference first = w6Find(0x3B6E8, 1050.0)
    ObjectReference other = w6Find(0x3B420, 1050.0)
    ObjectReference window = w6Find(0xB9522, 1050.0)
    Return first && other && window && (first.GetDistance(window) < 430.0 || other.GetDistance(window) < 430.0) && !first.IsFurnitureInUse(False) && !other.IsFurnitureInUse(False) && !first.IsActivationBlocked() && !other.IsActivationBlocked() && !first.GetActorOwner() && !other.GetActorOwner()
EndFunction

Bool Function S7Dessert()
    ObjectReference cake = w6Find(0x64B3D, 300.0)
    If !cake
        cake = w6Find(0x64B43, 300.0)
    EndIf
    If !cake || !niv.HasLOS(cake)
        Return False
    EndIf
    ObjectReference[] tables = PO3_SKSEFunctions.FindAllReferencesOfFormType(cake, 34, 165.0)
    Int j = tables.Length
    While j > 0
        j -= 1
        ObjectReference obj = tables[j]
        If w6Live(obj) && obj.GetBaseObject()
            Int id = obj.GetBaseObject().GetFormID()
            Float dz = cake.GetPositionZ() - obj.GetPositionZ()
            If dz >= 24.0 && dz <= 120.0 && (id == 0x24CB9 || id == 0x2F239 || id == 0x2EC1F || id == 0x8C4B1 || id == 0xC1113 || id == 0xC1114 || id == 0xC29DE || id == 0xD4A2C || id == 0xE2604 || id == 0xDEE3C || id == 0xE29F4)
                Return True
            EndIf
        EndIf
    EndWhile
    Return False
EndFunction

Bool Function S7Goat()
    ObjectReference[] animals = PO3_SKSEFunctions.FindAllReferencesOfFormType(hero, 62, 540.0)
    If !animals || !animals.Length
        animals = PO3_SKSEFunctions.FindAllReferencesOfFormType(hero, 43, 540.0)
    EndIf
    Int j = animals.Length
    While j > 0
        j -= 1
        Actor a = animals[j] as Actor
        If a && a.GetActorBase() == Game.GetForm(0x2EBE2) && p6Present(a, 540.0) && hero.HasLOS(a) && !PO3_SKSEFunctions.GetActiveAssociatedQuests(a, False).Length
            Return True
        EndIf
    EndWhile
    Return False
EndFunction

Bool Function S7Ruin(Int i, Int refID, Int locID)
    Location site = Game.GetForm(locID) as Location
    ObjectReference door = Game.GetForm(refID) as ObjectReference
    Return !s7Entered[i] && site && !site.IsCleared() && w6Live(door) && door.GetDistance(hero) < 720.0 && !door.IsLocked() && niv.HasLOS(door) && Math.Abs(hero.GetHeadingAngle(door)) < 80.0
EndFunction

Bool Function S7GroundWet()
    If hero.GetWorldSpace() != p6Rift || s7RiftRain <= clock || w6Class(Weather.GetCurrentWeather()) != 0
        Return False
    EndIf
    String mat = PO3_SKSEFunctions.GetSurfaceMaterialType(hero.GetPositionX(), hero.GetPositionY(), hero.GetPositionZ())
    Return mat == "MaterialWaterPuddle" || mat == "WaterPuddle" || NearbyBase(0x9727E, 145.0) || NearbyBase(0xFD0D7, 145.0) || NearbyBase(0xFE091, 145.0)
EndFunction

Bool Function S7Choices(Int n)
    If n == 111
        Return S7Live(n) && S7Far(s7Danica) && s7Tree.GetStageDone(105) && !s7Tree.GetStageDone(100) && hero.GetParentCell() != Game.GetForm(0x165A7)
    ElseIf n == 114
        If Today() > D2Heard(112) && hero.GetWorldSpace() == whiterun && s7Tree.GetStageDone(105) && !s7Tree.GetStageDone(100)
            ObjectReference sapling = w6Find(0x461D7, 690.0)
            Return sapling && niv.HasLOS(sapling) && hero.HasLOS(sapling)
        EndIf
    ElseIf n == 115
        Return S7Live(n) && Today() > D2Heard(113) && !UI.IsMenuOpen("BarterMenu")
    ElseIf n == 116 || n == 119 || n == 120
        If !s7Taken || s7Lost || !S7Far(s7Lucan) || hero.GetParentCell() == Game.GetForm(0x133C9) || hero.IsArrested()
            Return False
        EndIf
        If n == 119
            Return S7Live(n) && s7Returned && !hero.GetItemCount(s7Taken)
        EndIf
        If s7Returned || hero.GetItemCount(s7Taken) != 1 || Game.QueryStat("Items Stolen") != s7Stolen || S7QuestItem(s7Taken)
            Return False
        EndIf
        Return (n == 116 && S7Live(n)) || (n == 120 && Today() == D2Heard(118) + 1 && !hero.IsAlerted())
    ElseIf n == 121
        Return S7Live(n) && S7Far(s7Camilla) && S7Far(s7Sven) && S7Far(s7Elf) && !s7Letter.GetStageDone(210) && !s7Letter.GetStageDone(230)
    ElseIf n == 124
        Return S7Live(n) && S7Far(s7Kematu) && !s7Saadia.IsDead() && !s7Stable.GetStageDone(200) && !hero.IsInLocation(Game.GetForm(0x1F87C) as Location)
    ElseIf n == 127
        Return S7Live(n) && S7Fit(s7Patient) && S7Team(s7Patient) && !s7Patient.IsHostileToActor(hero) && S7Hurt(hero)
    ElseIf n == 130
        Return S7Live(n) && !(Game.GetForm(0x38295) as Scene).IsPlaying() && hero.GetDistance(s7Ruki) > 700.0
    ElseIf n == 133
        Return S7Live(n) && S7Far(s7Lucan) && hero.GetParentCell() != Game.GetForm(0x133C9) && !hero.GetItemCount(Game.GetForm(0x39647))
    ElseIf n == 134
        Return S7Live(n) && hero.GetWorldSpace() == p6Tamriel && !s7Tree.GetStageDone(75) && !s7Tree.GetStageDone(105)
    ElseIf n == 135
        Return S7Live(n) && S7Far(s7Saadia) && !s7Stable.GetStageDone(201) && !AtInn()
    ElseIf n == 136
        Return S7Live(n) && S7Team(s7Meeko) && p6Present(s7Meeko, 240.0) && !w6Moving(hero) && !hero.IsInInterior()
    ElseIf n == 137
        Return S7Live(n) && S7Far(s7Mralki) && s7Mralki.IsIntimidated() && !s7Mralki.IsBribed()
    ElseIf n == 138
        Return S7Live(n) && s7Kid && !s7Kid.IsDead() && !s7Kid.GetCurrentScene() && !s7Kid.GetDialogueTarget() && !s7Kid.IsInDialogueWithPlayer() && (hero.GetParentCell() != s7Kid.GetParentCell() || hero.GetDistance(s7Kid) > 300.0)
    ElseIf n == 139
        Return S7Live(n) && S7Far(s7Bandit) && !s7Bandit.IsIntimidated() && !s7Bandit.IsBribed()
    ElseIf n == 140
        Return S7Live(n) && Lodging() && !UI.IsMenuOpen("ContainerMenu") && hero.GetDistance(niv) < 340.0
    EndIf
    Return False
EndFunction

Bool Function S7Companions(Int n)
    If n == 141 || n == 144
        If !s7LydiaHome || !p6Alive(s7Lydia) || S7Team(s7Lydia) || s7Lydia.GetParentCell() != s7House || hero.GetWorldSpace() != whiterun
            Return False
        EndIf
        If n == 141
            Return S7Live(n)
        EndIf
        Return s7BreezeTrips >= s7BreezeAnswer && s7Approach == 1 && s7Stop >= 2 && w6Live(s7Door) && hero.GetDistance(s7Door) < 200.0 && s7Door.GetOpenState() == 3
    ElseIf n == 145
        Return S7Live(n) && hero.GetParentCell() == s7House && S7Speak(s7Lydia)
    ElseIf n == 146
        Return S7Live(n) && S7Far(s7Serana)
    ElseIf n == 149 || n == 150
        If !s7Serana || s7SeranaTrips <= s7SeranaAnswer || !hero.IsInInterior() || !w6Still()
            Return False
        EndIf
        If n == 149
            Return AtInn() && S7Speak(s7Serana)
        EndIf
        Return p6Present(s7Serana, 740.0) && niv.GetDistance(s7Serana) > 440.0 && hero.GetDistance(niv) < 180.0 && Calm(s7Serana) && !s7Serana.GetDialogueTarget()
    ElseIf n == 151
        Return S7Live(n) && S7Team(s7Meeko) && p6Present(s7Meeko, 270.0) && hero.IsInInterior() && w6Still()
    ElseIf n == 154
        Return S7Live(n) && S7Far(s7Erik)
    ElseIf n == 157
        Return S7Live(n) && S7Far(s7Merc)
    ElseIf n == 160
        Return S7Live(n) && S7Far(s7Mage)
    ElseIf n == 163
        Return S7Live(n) && S7Team(s7Lydia) && S7Speak(s7Lydia) && S7Hurt(s7Lydia)
    ElseIf n == 164
        Return S7Live(n) && AtInn() && S7Speak(s7Serana) && !Music()
    ElseIf n == 165
        Return S7Live(n) && hero.IsInInterior() && S7Team(s7Meeko) && S7Speak(s7Meeko)
    ElseIf n == 166
        Return S7Live(n) && S7Team(s7Aela) && S7Speak(s7Aela)
    ElseIf n == 167
        Return S7Speak(s7Mjoll) && S7GroundWet()
    ElseIf n == 168
        Return S7Live(n) && S7Far(s7Cat)
    ElseIf n == 169
        Return S7Live(n) && !hero.IsInInterior() && S7Team(s7Elf) && S7Speak(s7Elf) && S7Grass()
    ElseIf n == 170
        Return S7Live(n) && hero.GetParentCell() == Game.GetForm(0x133C6) && S7Speak(s7Sven) && !Music()
    EndIf
    Return False
EndFunction

Bool Function S7TwoTowns()
    Int i = 1
    Int towns = 0
    While i <= 9 && towns < 2
        If c6Trips[i] > 0
            towns += 1
        EndIf
        i += 1
    EndWhile
    Return towns >= 2
EndFunction

Bool Function S7Bond(Int n)
    Float h = Hour()
    Bool night = h >= 19.0 || h < 5.0
    If n == 171
        Return S7Live(n) && night && !w6Moving(hero) && S7Road() && w6Pair()
    ElseIf n == 174
        Return Today() > D2Heard(172) && s7Walk >= 4 && w6Moving(niv) && Math.Abs(hero.GetHeadingAngle(niv)) > 48.0 && Math.Abs(hero.GetHeadingAngle(niv)) < 127.0 && hero.GetDistance(niv) < 280.0 && S7Road() && w6Pair()
    ElseIf n == 175
        Return Today() > D2Heard(173) && night && s7Walk >= 4 && s7Behind > clock && hero.GetDistance(niv) < 190.0 && S7Road() && w6Pair()
    ElseIf n == 176 || n == 179
        Return S7Live(n) && (n == 179 || Lodging()) && !UI.IsMenuOpen("Book Menu") && opened != 13 && request != 13 && request != 15 && Heard(13) != Today() && Heard(15) != Today()
    ElseIf n == 180
        Return Today() > D2Heard(178) && hero.IsInInterior() && s7Stop >= 2 && w6Shelf()
    ElseIf n == 181
        Return Lodging() && RestingPair() && S7TwoTowns() && w6Pair()
    ElseIf n == 184
        Return Today() > D2Heard(182) && hero.IsInInterior() && h >= 8.0 && h < 17.0 && hero.GetLightLevel() >= 30.0 && w6Lashes()
    ElseIf n == 185
        Return S7Live(n) && hero.GetWorldSpace() == whiterun
    ElseIf n == 186
        Return Lodging() && !BreadNear() && request != 17 && request != 35 && request != 37 && Heard(17) != Today() && !S7Live(140) && S7Dessert()
    ElseIf n == 189
        Return S7Live(n) && !hero.IsInInterior() && c6Town && !Music() && Heard(155) == s7SongDay
    ElseIf n == 192
        Return S7Live(n) && !UI.IsMenuOpen("ContainerMenu") && !S7Live(140)
    ElseIf n == 193
        Return S7Live(n) && AtInn() && s7Stop >= 2 && AtFire() && request != 20 && Heard(19) < Today()
    ElseIf n == 194
        Return h >= 8.0 && h < 18.0 && s7Stop >= 2 && s7Stop < 20 && hero.GetWorldSpace() == whiterun && p6Present(s7Carlotta, 360.0) && PO3_SKSEFunctions.GetOffersServices(s7Carlotta) && !s7Carlotta.GetCurrentScene() && !s7Carlotta.GetDialogueTarget() && (NearbyBase(0x5B2A7, 420.0) || NearbyBase(0x5B2E2, 420.0)) && !p6Siege.IsRunning()
    ElseIf n == 195
        Return s7Arrival > clock && h >= 17.0 && h < 22.0 && S7Beds()
    ElseIf n == 196
        Return h >= 17.0 && h < 22.0 && s7Lodged == s7House && s7Approach == 1 && b6Travel - s7Depart >= 300 && hero.GetWorldSpace() == whiterun && w6Live(s7Door) && s7Door.GetDistance(hero) < 420.0 && !s7Door.IsLocked()
    ElseIf n == 199
        Return S7Live(n) && AtHome() && s7HomeAnswer == hero.GetParentCell()
    ElseIf n == 200
        Return night && Today() > D2Heard(198) && AtHome() && hero.GetSitState() == 3 && EmptySeat()
    ElseIf n == 201 || n == 205
        Return s7Reunion > clock && clock >= s7Join + 12 && b6Travel >= 60 && (n == 205 || s7Trip >= 2) && Heard(11) != Today() && !d6Miss && w6Pair()
    ElseIf n == 204
        Return Today() > D2Heard(202) && !hero.IsInInterior() && S7Goat()
    ElseIf n == 206
        Return s7Panic > clock && S7Fit(hero) && S7Fit(niv) && w6Pair()
    ElseIf n == 209
        Return S7Live(n) && S7Fit(hero) && S7Fit(niv) && s7Panic <= clock
    ElseIf n == 210
        Return Today() > D2Heard(208) && hero.GetWorldSpace() == p6Tamriel && w6Moving(hero) && (S7Ruin(0, 0x15DA5, 0x18EE9) || S7Ruin(1, 0x15D7B, 0x192BF) || S7Ruin(2, 0xF5B80, 0x19173))
    ElseIf n == 211
        Return S7Live(n) && AtHome() && night && hero.GetSitState() == 3 && niv.GetSitState() == 3 && hero.GetDistance(niv) < 245.0 && w6Pair()
    ElseIf n == 214
        Return s7Morning > clock && !s7Eat && s7Lodged == hero.GetParentCell() && AtHome() && h >= 5.0 && h < 10.0 && !s7Fight
    ElseIf n == 217
        Return (AtHome() || AtFire()) && hero.GetSitState() == 3 && niv.GetSitState() == 3 && hero.GetDistance(niv) < 245.0 && w6Pair()
    ElseIf n == 218
        Return night && (AtHome() || AtFire()) && w6Pair()
    ElseIf n == 219
        Return S7Live(n) && !w6Moving(hero) && S7Fit(hero) && S7Fit(niv) && s7Panic <= clock && S7Road() && w6Pair()
    ElseIf n == 220
        Return s7PalaceVisits >= 2 && hero.GetParentCell() == palace && s7Stop >= 4 && Math.Abs(hero.GetPositionX() + 153.0) < 300.0 && Math.Abs(hero.GetPositionY() - 52.0) < 300.0 && Math.Abs(hero.GetPositionZ() + 316.0) < 160.0 && p6Peace() && !p6Who[49].GetCurrentScene()
    EndIf
    Return False
EndFunction

Bool Function S7Valid(Int n)
    If n < 111 || n > 220 || !Together() || hero.IsInCombat() || niv.IsInCombat()
        Return False
    EndIf
    If n <= 140
        Return S7Choices(n)
    ElseIf n <= 170
        Return S7Companions(n)
    EndIf
    Return S7Bond(n)
EndFunction

Function S7Try(Int n)
    If D2Eligible(n) && S7Valid(n)
        D2Offer(n)
    EndIf
EndFunction

Function S7Tick()
    If !s7Queue
        Return
    EndIf
    If s7Stock && s7Sight <= clock
        s7Stock = None
    EndIf
    If s7LeaveDay
        s7Trip = Today() - s7LeaveDay
        s7LeaveDay = 0
        If s7Trip >= 1
            s7Join = clock
            s7Reunion = clock + 230
        EndIf
    EndIf
    If s7LastNear > 0 && clock - s7LastNear > 15
        S7Break()
    EndIf
    s7LastNear = clock
    If UI.IsMenuOpen("Dialogue Menu")
        If s7Target
            S7Subtitle()
        EndIf
        Return
    EndIf
    If Utility.IsInMenuMode()
        Return
    EndIf
    Cell here = hero.GetParentCell()
    Bool inside = hero.IsInInterior()
    If here != s7Here
        S7Transition(here, inside)
    EndIf
    If hero.GetWorldSpace() == whiterun && w6Live(s7Door) && hero.GetDistance(s7Door) > 800.0
        s7Approach = 1
    EndIf
    S7QuestTick()
    S7Combat()
    S7Song()
    S7Party()
    If !inside
        S7Weather()
    EndIf
    If hero.IsInCombat() || niv.IsInCombat()
        Return
    EndIf
    S7Travel()
    S7Inspect()
    S7ReturnCheck()
    If !Together() || opened || line >= 0
        Return
    EndIf
    Int j = 0
    While j < 16
        Int n = s7Queue[j]
        If n
            If S7Live(n)
                S7Try(n)
            Else
                s7Queue[j] = 0
            EndIf
        EndIf
        j += 1
    EndWhile
    If s7Panic > clock
        S7Try(206)
    EndIf
    If s7Walk
        S7Try(174)
        S7Try(175)
    EndIf
    If s7Next > clock
        Return
    EndIf
    s7Next = clock + 4
    If s7Taken && D2Heard(118)
        S7Try(120)
    EndIf
    If s7Reunion > clock
        S7Try(205)
        S7Try(201)
    EndIf
    If inside
        If s7SeranaNear
            S7Try(149)
            S7Try(150)
        EndIf
        S7Try(180)
        S7Try(184)
        If Lodging()
            S7Try(181)
            S7Try(186)
            S7Try(195)
            S7Try(200)
            S7Try(214)
        ElseIf here == palace
            S7Try(220)
        EndIf
    Else
        If hero.GetWorldSpace() == whiterun
            S7Try(114)
            S7Try(144)
            S7Try(194)
            S7Try(196)
        ElseIf hero.GetWorldSpace() == p6Rift
            S7Try(167)
        Else
            S7Try(204)
            S7Try(210)
        EndIf
    EndIf
    S7Try(217)
    S7Try(218)
EndFunction

Bool Function D2Manual(Int n)
    If n == 30 || n == 120 || n == 201 || n == 211 || n == 214 || n == 217 || n == 218 || n == 220
        Return True
    EndIf
    Return False
EndFunction


Bool Function D2Rare(Int n)
    If n == 35 || n == 39 || n == 40 || n == 68 || n == 101 || n == 136 || n == 163 || n == 165
        Return True
    EndIf
    If n == 169 || n == 192 || n == 194 || n == 195 || n == 219
        Return True
    EndIf
    Return False
EndFunction


Bool Function D2Opening(Int n)
    If n == 3 || n == 8 || n == 12 || n == 15 || n == 21 || n == 27 || n == 32 || n == 36
        Return True
    EndIf
    If n == 41 || n == 46 || n == 51 || n == 54 || n == 57 || n == 60 || n == 71 || n == 76
        Return True
    EndIf
    If n == 81 || n == 84 || n == 87 || n == 90 || n == 93 || n == 96 || n == 111 || n == 116
        Return True
    EndIf
    If n == 121 || n == 124 || n == 127 || n == 130 || n == 141 || n == 146 || n == 151 || n == 154
        Return True
    EndIf
    If n == 157 || n == 160 || n == 171 || n == 176 || n == 181 || n == 186 || n == 189 || n == 196
        Return True
    EndIf
    If n == 201 || n == 206 || n == 211 || n == 214
        Return True
    EndIf
    Return False
EndFunction


Int Function D2Parent(Int n)
    If n == 4 || n == 5
        Return 3
    EndIf
    If n == 9 || n == 10
        Return 8
    EndIf
    If n == 13 || n == 14
        Return 12
    EndIf
    If n == 16 || n == 17
        Return 15
    EndIf
    If n == 22 || n == 23
        Return 21
    EndIf
    If n == 28 || n == 29
        Return 27
    EndIf
    If n == 33 || n == 34
        Return 32
    EndIf
    If n == 37 || n == 38
        Return 36
    EndIf
    If n == 42 || n == 43
        Return 41
    EndIf
    If n == 47 || n == 48
        Return 46
    EndIf
    If n == 52 || n == 53
        Return 51
    EndIf
    If n == 55 || n == 56
        Return 54
    EndIf
    If n == 58 || n == 59
        Return 57
    EndIf
    If n == 61 || n == 62
        Return 60
    EndIf
    If n == 72 || n == 73
        Return 71
    EndIf
    If n == 77 || n == 78
        Return 76
    EndIf
    If n == 82 || n == 83
        Return 81
    EndIf
    If n == 85 || n == 86
        Return 84
    EndIf
    If n == 88 || n == 89
        Return 87
    EndIf
    If n == 91 || n == 92
        Return 90
    EndIf
    If n == 94 || n == 95
        Return 93
    EndIf
    If n == 97 || n == 98
        Return 96
    EndIf
    If n == 112 || n == 113
        Return 111
    EndIf
    If n == 117 || n == 118
        Return 116
    EndIf
    If n == 122 || n == 123
        Return 121
    EndIf
    If n == 125 || n == 126
        Return 124
    EndIf
    If n == 128 || n == 129
        Return 127
    EndIf
    If n == 131 || n == 132
        Return 130
    EndIf
    If n == 142 || n == 143
        Return 141
    EndIf
    If n == 147 || n == 148
        Return 146
    EndIf
    If n == 152 || n == 153
        Return 151
    EndIf
    If n == 155 || n == 156
        Return 154
    EndIf
    If n == 158 || n == 159
        Return 157
    EndIf
    If n == 161 || n == 162
        Return 160
    EndIf
    If n == 172 || n == 173
        Return 171
    EndIf
    If n == 177 || n == 178
        Return 176
    EndIf
    If n == 182 || n == 183
        Return 181
    EndIf
    If n == 187 || n == 188
        Return 186
    EndIf
    If n == 190 || n == 191
        Return 189
    EndIf
    If n == 197 || n == 198
        Return 196
    EndIf
    If n == 202 || n == 203
        Return 201
    EndIf
    If n == 207 || n == 208
        Return 206
    EndIf
    If n == 212 || n == 213
        Return 211
    EndIf
    If n == 215 || n == 216
        Return 214
    EndIf
    Return 0
EndFunction


Int Function D2Follow(Int n)
    If n == 6
        Return 4
    EndIf
    If n == 7
        Return 5
    EndIf
    If n == 30
        Return 28
    EndIf
    If n == 31
        Return 29
    EndIf
    If n == 44
        Return 42
    EndIf
    If n == 45
        Return 43
    EndIf
    If n == 49
        Return 47
    EndIf
    If n == 50
        Return 48
    EndIf
    If n == 74
        Return 72
    EndIf
    If n == 75
        Return 73
    EndIf
    If n == 79
        Return 77
    EndIf
    If n == 80
        Return 78
    EndIf
    If n == 114
        Return 112
    EndIf
    If n == 115
        Return 113
    EndIf
    If n == 119
        Return 117
    EndIf
    If n == 120
        Return 118
    EndIf
    If n == 144
        Return 142
    EndIf
    If n == 145
        Return 143
    EndIf
    If n == 149
        Return 147
    EndIf
    If n == 150
        Return 148
    EndIf
    If n == 174
        Return 172
    EndIf
    If n == 175
        Return 173
    EndIf
    If n == 179
        Return 177
    EndIf
    If n == 180
        Return 178
    EndIf
    If n == 184
        Return 182
    EndIf
    If n == 185
        Return 183
    EndIf
    If n == 199
        Return 197
    EndIf
    If n == 200
        Return 198
    EndIf
    If n == 204
        Return 202
    EndIf
    If n == 205
        Return 203
    EndIf
    If n == 209
        Return 207
    EndIf
    If n == 210
        Return 208
    EndIf
    Return 0
EndFunction


Int Function D2Bond(Int n)
    If d2At3(n)
        Return 3
    EndIf
    If d2At2(n)
        Return 2
    EndIf
    Return 1
EndFunction

Bool Function d2At2(Int n)
    If n == 27 || n == 28 || n == 29 || n == 30 || n == 31 || n == 46 || n == 47 || n == 48
        Return True
    EndIf
    If n == 49 || n == 50 || n == 70 || n == 87 || n == 88 || n == 89 || n == 108 || n == 116
        Return True
    EndIf
    If n == 117 || n == 118 || n == 119 || n == 120 || n == 124 || n == 125 || n == 126 || n == 127
        Return True
    EndIf
    If n == 128 || n == 129 || n == 138 || n == 139 || n == 141 || n == 142 || n == 143 || n == 144
        Return True
    EndIf
    If n == 145 || n == 146 || n == 147 || n == 148 || n == 149 || n == 150 || n == 160 || n == 161
        Return True
    EndIf
    If n == 162 || n == 163 || n == 167 || n == 171 || n == 172 || n == 173 || n == 174 || n == 175
        Return True
    EndIf
    If n == 176 || n == 177 || n == 178 || n == 179 || n == 180 || n == 181 || n == 182 || n == 183
        Return True
    EndIf
    If n == 184 || n == 185 || n == 186 || n == 187 || n == 188 || n == 189 || n == 190 || n == 191
        Return True
    EndIf
    If n == 192 || n == 193 || n == 194 || n == 195
        Return True
    EndIf
    Return False
EndFunction


Bool Function d2At3(Int n)
    If n == 196 || n == 197 || n == 198 || n == 199 || n == 200 || n == 201 || n == 202 || n == 203
        Return True
    EndIf
    If n == 204 || n == 205 || n == 206 || n == 207 || n == 208 || n == 209 || n == 210 || n == 211
        Return True
    EndIf
    If n == 212 || n == 213 || n == 214 || n == 215 || n == 216 || n == 217 || n == 218 || n == 219
        Return True
    EndIf
    If n == 220
        Return True
    EndIf
    Return False
EndFunction




Function R8Init()
    r8Ready = False
    r8Busy = False
    r8Version = 1
    If !r8Heard
        r8Heard = new Int[101]
        r8Edges = new Int[118]
    EndIf
    If !r8Gates
        r8Gates = new GlobalVariable[114]
        r8Live = new Int[32]
    EndIf
    r8Active = 0
    r8FreeSince = 0
    r8Recent = 0
    r8D2Session = -1
    r8Session += 1
    r8Epoch += 1
    R8Hide()
    R8ClearSide()
    N8Init()
    R8SceneInit()
    r8Ready = True
    R8Sync()
EndFunction

Bool Function R8WeddingVisit()
    If R8Spouse() && !r8Legacy && (r8Node == 29 || (r8Node >= 32 && r8Node <= 35))
        Return True
    EndIf
    Return r8Accepted && !r8Wedding && ((r8Node == 28 && r8Authority == 2) || ((r8Node == 30 || r8Node == 31 || r8Node == 26) && (r8Authority == 4 || r8Authority == 1)))
EndFunction

Bool Function R8Spouse()
    Return r8Authority == 3 && r8Wedding > 0
EndFunction

Bool Function R8Pair()
    Return R8Spouse() || (r8Accepted && !r8Friends && !r8Wedding && r8Authority != 0 && r8Authority != 5)
EndFunction

Bool Function R8Engaged()
    Return !r8Friends && r8Accepted && !r8Wedding && (r8Node == 24 || r8Node == 26 || r8Node == 27 || r8Node == 28)
EndFunction

Bool Function R8Planning()
    Return r8Node == 26 && R8Engaged()
EndFunction

Function R8ClearSide()
    r8Side = 0
    r8SideCell = None
    r8SideUntil = 0
EndFunction

Function R8Sync()
    If !r8Ready
        Return
    EndIf
    N8Sync()
    Int result = N8Status()
    If r8Authority != result
        r8Epoch += 1
        r8Authority = result
        R8ClearSide()
        R8Hide()
    EndIf
    If result == 1 && r8Node == 28 && !r8Wedding
        ; A cancelled booking may have been released without a witnessed failure.
        ; Only a stable, positively free status can unfreeze it. Do not invent a reason.
        If r8FreeSince == 0
            r8FreeSince = clock + 1
        ElseIf clock >= r8FreeSince + 45
            r8FreeSince = 0
            r8Epoch += 1
            If r8Accepted
                r8Node = 25
                r8NoPrompt = True
            ElseIf r8Friends
                r8Node = 8
            Else
                r8Node = 0
            EndIf
        EndIf
    Else
        r8FreeSince = 0
    EndIf
    If result == 3 && !r8Wedding
        r8Wedding = Today()
        r8Legacy = !r8Origin || !r8Accepted || r8Friends || !r8Booking
        If r8Legacy
            ; A pre-existing spouse gets current daily life only.
            r8Node = 36
        Else
            r8Node = 29
        EndIf
        R8Engine(59)
    ElseIf result == 2 && !r8Wedding && r8Node != 28
        r8Booking += 1
        r8Node = 28
        r8Failure = 0
        R8Engine(58)
    ElseIf result == 4 && r8Node == 28 && !r8Wedding
        r8Node = 30
        If N8MissKnown()
            r8Failure = 60
        Else
            r8Failure = 61
        EndIf
        R8Engine(r8Failure)
    EndIf
EndFunction

Function R8Engine(Int n)
    r8Edges[n] = Today()
    r8Epoch += 1
    R8ClearSide()
    R8SceneCommit(n)
EndFunction

Int Function R8Entry()
    If opened || d2TalkSlot == 211 || line == 1211
        Return 0
    EndIf
    Int a = D2Heard(212)
    Int b = D2Heard(213)
    If !D2Heard(211) || (a && b) || (!a && !b)
        Return 8
    ElseIf a
        If r8Recent == 212
            Return 3
        EndIf
        Return 1
    ElseIf r8Recent == 213
        Return 5
    ElseIf Today() > b
        Return 2
    EndIf
    Return 0
EndFunction

Bool Function R8Common()
    If !r8Ready || !d2Ready || opened || r8Authority == 0 || r8Authority == 5 || (r8Wedding && !R8Spouse())
        Return False
    EndIf
    If R8Spouse()
        Return !N8Settling()
    EndIf
    If r8Friends || b6Level < 3 || (!Together() && !R8WeddingVisit()) || (r8Node == 28 && r8Authority != 2)
        Return False
    EndIf
    Return r8Authority == 1 || (r8Authority == 2 && r8Node == 28) || (r8Authority == 4 && r8Accepted)
EndFunction

Bool Function R8Guard(Int n)
    If R8Start(n)
        Return r8Authority == 1 && R8Entry() == n
    ElseIf n == 21
        Return r8Nick != 2
    ElseIf n == 64
        Return N8CanRetry()
    ElseIf n == 62 || n == 63
        Return r8Failure == n - 2
    ElseIf (n >= 45 && n <= 47) || n == 50 || (n >= 52 && n <= 57) || n == 65
        Return r8Authority == 1 && (n != 45 || !r8NoPrompt)
    ElseIf n >= 66 && n <= 74
        Return R8Spouse() && !r8Legacy && (n < 72 || r8Origin == n - 71)
    ElseIf n == 75
        Return r8Authority == 2 && r8Whispered != r8Booking
    ElseIf n >= 76
        If !R8Pair() || (n >= 96 && !R8Spouse())
            Return False
        EndIf
        If n == 76
            Return r8Nick == 0
        ElseIf n == 79
            Return r8Nick == 2
        ElseIf n == 80 || n == 111 || n == 113
            Return r8Nick == 1
        ElseIf n == 91
            Return r8Date == 34
        ElseIf n == 92
            Return r8Date == 37
        ElseIf n == 93
            Return r8Date == 41
        ElseIf n == 94
            Return D2Heard(193) > 0
        ElseIf n == 95
            Return D2Heard(174) > 0
        ElseIf n == 109
            Return r8Promise == 2
        ElseIf n == 110
            Return r8Promise == 1
        ElseIf n == 112
            Return N8Ring()
        EndIf
    EndIf
    Return True
EndFunction

Bool Function R8SideValid()
    Return r8Side && clock < r8SideUntil && r8SideCell == hero.GetParentCell() && R8Guard(r8Side) && R8Scene(r8Side)
EndFunction

Bool Function R8Allowed(Int n)
    If n < 1 || n > 113 || (n >= 58 && n <= 61)
        Return False
    EndIf
    If n > 75 && !Together() && (!R8Spouse() || !N8Home())
        Return False
    EndIf
    Int sourceEdge = R8Parent(n)
    If sourceEdge
        If !r8Side
            ; Reoffer only the two uncommitted answers in a renewed matching scene.
            ; Do not replay the one-shot opener or reuse an expired event token.
            Return r8Edges[sourceEdge] > 0 && !r8Edges[sourceEdge + 1] && !r8Edges[sourceEdge + 2] && R8Guard(sourceEdge) && R8Scene(sourceEdge)
        EndIf
        Return r8Side == sourceEdge && R8SideValid() && R8Scene(n)
    ElseIf r8Side || (n <= 74 && r8Node != R8From(n))
        Return False
    EndIf
    If n > 74 && n != 75 && !R8Pair()
        Return False
    EndIf
    If n > 74 && R8Once(n) && r8Edges[n] > 0
        Return False
    EndIf
    If n == 113 && r8Edges[n] && (Today() - r8Edges[n] < tuneRepeat || lastAuto == n + 2000)
        Return False
    EndIf
    If n >= 33 && n <= 41 && r8Plan != 24 + (n - 33) / 3
        Return False
    EndIf
    If n == 81 && r8LastCall == n && r8LastSession == r8Session
        Return False
    EndIf
    Return R8Guard(n) && R8Scene(n)
EndFunction

Function R8Mark(Int n)
    If t9Ready
        T9SitesHeard(2000 + n)
    EndIf
    r8Edges[n] = Today()
    r8Heard[R8Ordinal(n)] = Today()
    r8LastCall = n
    r8LastSession = r8Session
    If n <= 74
        If r8Node == 0
            If n == 1 || n == 3
                r8Origin = 1
            ElseIf n == 2 || n == 5
                r8Origin = 2
            Else
                r8Origin = 3
            EndIf
        EndIf
        r8Node = R8To(n)
        If r8Node == 6
            r8Accepted = True
        ElseIf r8Node == 8
            r8Friends = True
            r8Accepted = False
        ElseIf n >= 24 && n <= 26
            r8Plan = n
            r8PlanVersion += 1
        ElseIf n >= 27 && n <= 32
            r8Plan = 0
            r8PlanVersion += 1
        ElseIf r8Node == 19
            r8Date = n
            r8Plan = 0
        ElseIf r8Node == 25
            r8NoPrompt = True
        ElseIf n == 70 || n == 71
            r8Promise = n - 69
        EndIf
    ElseIf R8Opener(n)
        r8Side = n
        r8SideCell = hero.GetParentCell()
        r8SideUntil = clock + 90
    Else
        R8ClearSide()
    EndIf
    If n == 75
        r8Whispered = r8Booking
    ElseIf n == 77 || n == 79
        r8Nick = 1
    ElseIf n == 78 || n == 80
        r8Nick = 2
    EndIf
    r8Epoch += 1
    R8SceneCommit(n)
    N8Sync()
EndFunction

Function R8Hide()
    While r8Count > 0
        r8Count -= 1
        Int n = r8Live[r8Count]
        If r8Gates[n]
            r8Gates[n].SetValue(0.0)
        EndIf
    EndWhile
    r8Idle = 0
EndFunction

Function R8Show(Int n)
    If t9Ready && (q30Busy || t9Focus || T9SitesHold(2000 + n))
        Return
    EndIf
    If R8Opener(n) && r8Edges[n]
        If !r8Edges[n + 1] && !r8Edges[n + 2]
            R8Show(n + 1)
            R8Show(n + 2)
        EndIf
        Return
    EndIf
    Bool idle = R8Automatic(n)
    If idle && (r8Idle || clock < nextBark || request || d2TalkSlot || UI.IsMenuOpen("Dialogue Menu") || Utility.IsInMenuMode() || Game.GetDialogueTarget())
        Return
    EndIf
    If !R8Allowed(n)
        Return
    EndIf
    If !r8Gates[n]
        r8Gates[n] = Game.GetFormFromFile(0x3300 + n, "NiveaFollower.esp") as GlobalVariable
    EndIf
    If r8Gates[n] && r8Count < r8Live.Length
        r8Live[r8Count] = n
        r8Count += 1
        If idle
            r8Idle = n
            quiet.SetValue(1.0)
        EndIf
        r8Gates[n].SetValue(1.0)
    EndIf
EndFunction

Function R8Publish()
    If r8Busy || !r8Ready || t9Focus || q30Busy
        Return
    EndIf
    r8Busy = True
    Int before = r8Epoch
    R8Hide()
    If line < 0 && R8Common() && R8Private()
        If r8Side && !R8SideValid()
            R8ClearSide()
        EndIf
        R8Candidates()
    EndIf
    If before != r8Epoch || line >= 0
        R8Hide()
    EndIf
    r8Busy = False
EndFunction

Function R8Tick()
    If !r8Ready
        Return
    EndIf
    If b6Level < 3 && !r8Wedding && !r8Accepted && !niv.Is3DLoaded()
        Return
    EndIf
    R8Sync()
    If !S8Present()
        R8Hide()
        R8ClearSide()
        R8SceneAway()
        Return
    EndIf
    If R8Spouse() || b6Level >= 3
        R8SceneTick()
        If !UI.IsMenuOpen("Dialogue Menu")
            R8Publish()
        EndIf
    EndIf
EndFunction

Function R8Menu(String menu, Bool begin)
    If !r8Ready
        Return
    EndIf
    R8SceneMenu(menu, begin)
    If menu == "Dialogue Menu"
        If !begin
            r8Recent = 0
            r8Session += 1
            If r8Active
                interrupted = True
            EndIf
        EndIf
        R8Sync()
        R8Publish()
    ElseIf begin
        R8Hide()
    EndIf
EndFunction

Function R8Begin(Int n, ObjectReference who)
    If t9Focus || q30Busy
        Return
    EndIf
    If !r8Ready || who != niv || line >= 0 || !r8Gates[n] || !r8Gates[n].GetValue()
        Return
    EndIf
    Float began = Utility.GetCurrentRealTime()
    R8Sync()
    If !R8Common() || !R8Private() || !R8Allowed(n) || (R8Automatic(n) && (r8Idle != n || clock < nextBark || request))
        R8Hide()
        Return
    EndIf
    If line >= 0
        Return
    EndIf
    r8Active = n
    r8Token = r8Epoch
    r8Turn = r8Session
    line = 2000 + n
    Q30Hide()
    If t9Ready
        T9Hide()
    EndIf
    startTime = began
    timeout = clock + 25
    interrupted = False
    R8Hide()
    ClearWindow()
    nextBark = clock + Utility.RandomInt(tuneCoolMin, tuneCoolMax)
    quiet.SetValue(1.0)
    lastSpoken = hero.GetParentCell()
    d6LastPlaceTime = clock
EndFunction

Function R8End(Int n, ObjectReference who, Float seconds)
    If !r8Ready || who != niv || r8Active != n || line != 2000 + n
        Return
    EndIf
    Float elapsed = Utility.GetCurrentRealTime() - startTime
    R8Sync()
    If elapsed >= seconds - 0.20 && elapsed < seconds + 3.0 && r8Turn == r8Session && !interrupted && R8Common() && R8Private() && R8Allowed(n)
        If r8Token == r8Epoch && !interrupted && line == 2000 + n
            r8Active = 0
            If R8Automatic(n)
                lastAuto = 2000 + n
            EndIf
            R8Mark(n)
            Debug.Trace("[NivR8] R" + n + " node " + r8Node, 0)
        EndIf
    EndIf
    r8Active = 0
    line = -1
    R8Publish()
    T9Publish()
EndFunction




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



Function N8Init()
    n8Court = Game.GetForm(0x74793) as Quest
    n8Wedding = Game.GetForm(0x7404E) as Quest
    n8Fin = Game.GetForm(0x21382) as Quest
    n8BreakUp = Game.GetForm(0x7431B) as Quest
    n8Purchase = Game.GetForm(0xA7B33) as Quest
    n8Married = Game.GetForm(0xC6472) as Faction
    n8Candidate = Game.GetForm(0x19809) as Faction
    n8Excluded = Game.GetForm(0x47A01) as Faction
    n8Courting = Game.GetForm(0x7431A) as Faction
    n8Temple = Game.GetForm(0x2264E) as Location
    n8Parent = Game.GetFormFromFile(0x42B0, "HearthFires.esm") as Faction
    n8CourtGate = Game.GetFormFromFile(0x3800, "NiveaFollower.esp") as GlobalVariable
    n8RetryGate = Game.GetFormFromFile(0x3801, "NiveaFollower.esp") as GlobalVariable
    n8HouseGate = Game.GetFormFromFile(0x3802, "NiveaFollower.esp") as GlobalVariable
    If n8Wedding
        PO3_Events_Form.RegisterForQuestStage(Self, n8Wedding)
    EndIf
EndFunction

Actor Function N8Alias(Quest owner, Int slot = 0)
    If owner && owner.IsRunning()
        ReferenceAlias a = owner.GetAlias(slot) as ReferenceAlias
        If a
            Return a.GetActorReference()
        EndIf
    EndIf
    Return None
EndFunction

; The native post-wedding stage 500 occurs after both outcomes.
; Never interpret the numeric ordering of these stages as a result.
Int Function N8Status()
    If !hero || !niv || !n8Court || !n8Wedding || !n8Fin || !n8BreakUp || !n8Married || !n8Candidate || !n8Excluded || !n8Courting
        Return 0
    EndIf
    If niv.IsDead() || hero.IsDead() || niv.IsDisabled()
        Return 0
    EndIf
    Actor spouse = N8Alias(n8Fin)
    Actor partner = N8Alias(n8Court)
    Actor bride = N8Alias(n8Wedding)
    Actor previous = N8Alias(n8BreakUp)
    If (spouse && spouse != niv) || (partner && partner != niv) || (bride && bride != niv) || (previous && previous != niv)
        Return 5
    EndIf
    Bool married = hero.IsInFaction(n8Married)
    If n8Fin.IsRunning()
        If n8BreakUp.IsRunning() || (n8Wedding.IsRunning() && (bride != niv || !n8Wedding.GetStageDone(100) || n8Wedding.GetStageDone(200)))
            Return 0
        EndIf
        If spouse == niv && married && niv.IsInFaction(n8Married) && !n8Fin.GetStageDone(200)
            Return 3
        EndIf
        Return 0
    EndIf
    If married || niv.IsInFaction(n8Married) || !n8Court.IsRunning()
        Return 0
    EndIf
    If niv.IsInFaction(n8Excluded)
        Return 5
    EndIf
    If n8Wedding.IsRunning()
        If bride != niv || n8Wedding.GetStageDone(100)
            Return 0
        EndIf
        If n8Wedding.GetStageDone(200)
            Return 4
        EndIf
        If n8Wedding.GetStageDone(150) || n8Wedding.GetStageDone(500) || n8Wedding.GetStageDone(1000) || n8BreakUp.IsRunning() || partner != niv || !n8Court.GetStageDone(30)
            Return 0
        EndIf
        Return 2
    EndIf
    If n8BreakUp.IsRunning()
        If previous == niv && partner == niv && n8Failed && n8BreakUp.GetStage() == 0
            Return 4
        EndIf
        Return 0
    EndIf
    If partner || n8Court.GetStageDone(20) || n8Court.GetStageDone(30) || n8Court.GetStageDone(100) || n8Court.GetStageDone(250) || niv.IsInFaction(n8Courting)
        ; Includes stage 20 after accepting the amulet, before Maramal books.
        Return 0
    EndIf
    If niv.GetRelationshipRank(hero) < 1 || niv.IsHostileToActor(hero)
        Return 0
    EndIf
    Return 1
EndFunction

Function N8Observe()
    If !n8Witness
        n8Witness = True
        n8Failed = False
        n8Absent = False
        n8TimedOut = False
        n8VisitDay = 0
        n8Attended = False
    EndIf
    If n8Wedding.GetStageDone(20) || (n8Wedding.GetStage() == 10 && n8Temple && hero.GetCurrentLocation() == n8Temple)
        n8Attended = True
        n8Absent = False
    ElseIf !n8Attended && !n8VisitDay && n8Temple && n8Wedding.GetStage() == 10 && niv.GetCurrentLocation() == n8Temple && hero.GetCurrentLocation()
        n8VisitDay = Today()
        n8Absent = True
    EndIf
EndFunction

Function N8Stage(Quest q, Int stage)
    If !n8Wedding || q != n8Wedding || !niv || !hero || N8Alias(q) != niv
        Return
    EndIf
    If stage == 0
        n8Witness = False
        N8Observe()
    ElseIf stage == 10
        N8Observe()
    ElseIf stage == 20
        n8Attended = True
        n8Absent = False
        n8TimedOut = False
    ElseIf stage == 100
        n8Witness = False
        n8Failed = False
        n8TimedOut = False
    ElseIf stage == 150 || stage == 200
        If n8Absent && n8VisitDay && Today() > n8VisitDay && n8Temple && !q.GetStageDone(20) && q.GetStageDone(150)
            n8TimedOut = niv.GetCurrentLocation() == n8Temple && hero.GetCurrentLocation() && hero.GetCurrentLocation() != n8Temple
        EndIf
        If stage == 200 && q.GetStageDone(200) && !q.GetStageDone(100)
            n8Failed = True
            n8Witness = False
        EndIf
    EndIf
EndFunction

Bool Function N8MissKnown()
    Return n8Failed && n8TimedOut && N8Status() == 4
EndFunction

Bool Function N8CanRetry()
    Return N8Status() == 4 && N8Alias(n8BreakUp) == niv && n8BreakUp.GetStage() == 0 && !n8BreakUp.GetStageDone(100) && !n8BreakUp.GetStageDone(200)
EndFunction

Bool Function N8HouseReady()
    Return n8Parent && !hero.IsInFaction(n8Parent) && n8Purchase && n8Purchase.GetStageDone(10) && n8Wedding.GetStageDone(100) && !n8Wedding.GetStageDone(200) && !n8Fin.GetStageDone(10)
EndFunction

Bool Function N8Settling()
    Return n8Temple && hero.GetCurrentLocation() == n8Temple && niv.GetCurrentLocation() == n8Temple && N8Status() == 3 && N8HouseReady()
EndFunction

Bool Function N8Home()
    If N8Status() != 3 || !n8Fin.GetStageDone(10)
        Return False
    EndIf
    Location here = hero.GetCurrentLocation()
    If !here || here != niv.GetCurrentLocation() || hero.GetParentCell() != niv.GetParentCell()
        Return False
    EndIf
    ; MoveSpouse fills the chosen house ReferenceAlias with the spouse.
    If here == Game.GetForm(0x1F86F)
        Return N8Alias(n8Fin, 4) == niv
    ElseIf here == Game.GetForm(0x1F313)
        Return N8Alias(n8Fin, 5) == niv
    ElseIf here == Game.GetForm(0x20555)
        Return N8Alias(n8Fin, 6) == niv
    ElseIf here == Game.GetForm(0x20098)
        Return N8Alias(n8Fin, 7) == niv
    ElseIf here == Game.GetForm(0x5E0FD)
        Return N8Alias(n8Fin, 8) == niv
    EndIf
    LocationAlias homeAlias = n8Fin.GetAlias(10) as LocationAlias
    Return homeAlias && homeAlias.GetLocation() == here && hero.IsInInterior()
EndFunction

Bool Function N8Ring()
    Form ring = Game.GetForm(0xC5809)
    Return ring && N8Status() == 3 && niv.GetItemCount(ring) > 0
EndFunction

Function N8Gate(GlobalVariable gate, Bool enabled)
    If gate && gate.GetValue() != (enabled as Float)
        gate.SetValue(enabled as Float)
    EndIf
EndFunction

Function N8Sync()
    Int result = N8Status()
    Bool n8Requested = R8Planning()
    If result == 2
        N8Observe()
    ElseIf result == 4
        If n8Witness
            N8Stage(n8Wedding, 200)
        EndIf
        n8Failed = True
        n8Witness = False
    ElseIf result == 3 || result == 5 || result == 1
        n8Failed = False
        n8Witness = False
        n8TimedOut = False
    EndIf
    ; Never edit a native quest, spouse flag, relationship rank, or team state.
    ; An existing nomination by another mod belongs to that mod.
    If n8Requested && (result == 1 || (result == 4 && N8CanRetry()))
        If !niv.IsInFaction(n8Candidate)
            niv.AddToFaction(n8Candidate)
            n8OwnCandidate = True
        EndIf
    ElseIf n8OwnCandidate && (result == 1 || result == 5) && N8Alias(n8Court) != niv && N8Alias(n8Wedding) != niv && N8Alias(n8Fin) != niv && N8Alias(n8BreakUp) != niv
        If niv.IsInFaction(n8Candidate)
            niv.RemoveFromFaction(n8Candidate)
        EndIf
        n8OwnCandidate = False
    EndIf
    N8Gate(n8CourtGate, n8Requested && result == 1 && niv.IsInFaction(n8Candidate))
    N8Gate(n8RetryGate, n8Requested && result == 4 && N8CanRetry())
    N8Gate(n8HouseGate, result == 3 && N8HouseReady())
EndFunction


Bool Function R8Start(Int n)
    If n == 1 || n == 2 || n == 3 || n == 5 || n == 8
        Return True
    EndIf
    Return False
EndFunction


Bool Function R8Opener(Int n)
    If n == 76 || n == 82 || n == 85 || n == 88 || n == 96 || n == 99 || n == 102 || n == 105
        Return True
    EndIf
    Return False
EndFunction


Bool Function R8Automatic(Int n)
    If n == 75 || n == 82 || n == 85 || n == 91 || n == 92 || n == 93 || n == 94 || n == 95
        Return True
    EndIf
    If n == 96 || n == 99 || n == 105 || n == 108 || n == 109 || n == 111 || n == 113
        Return True
    EndIf
    Return False
EndFunction


Bool Function R8Once(Int n)
    If n == 76 || n == 77 || n == 78 || n == 82 || n == 83 || n == 84 || n == 85 || n == 86
        Return True
    EndIf
    If n == 87 || n == 88 || n == 89 || n == 90 || n == 91 || n == 92 || n == 93 || n == 94
        Return True
    EndIf
    If n == 95 || n == 96 || n == 97 || n == 98 || n == 99 || n == 100 || n == 101 || n == 102
        Return True
    EndIf
    If n == 103 || n == 104 || n == 105 || n == 106 || n == 107 || n == 108 || n == 109 || n == 110
        Return True
    EndIf
    If n == 111 || n == 112
        Return True
    EndIf
    Return False
EndFunction


Int Function R8Parent(Int n)
    If n == 77 || n == 78
        Return 76
    EndIf
    If n == 83 || n == 84
        Return 82
    EndIf
    If n == 86 || n == 87
        Return 85
    EndIf
    If n == 89 || n == 90
        Return 88
    EndIf
    If n == 97 || n == 98
        Return 96
    EndIf
    If n == 100 || n == 101
        Return 99
    EndIf
    If n == 103 || n == 104
        Return 102
    EndIf
    If n == 106 || n == 107
        Return 105
    EndIf
    Return 0
EndFunction


Int Function R8Ordinal(Int n)
    If n == 1
        Return 1
    EndIf
    If n == 2
        Return 2
    EndIf
    If n == 3 || n == 4 || n == 5 || n == 6
        Return 3
    EndIf
    If n == 7
        Return 4
    EndIf
    If n == 8
        Return 5
    EndIf
    If n == 9
        Return 6
    EndIf
    If n == 10
        Return 7
    EndIf
    If n == 11
        Return 8
    EndIf
    If n == 12
        Return 9
    EndIf
    If n == 13 || n == 16
        Return 11
    EndIf
    If n == 14 || n == 17
        Return 12
    EndIf
    If n == 15
        Return 13
    EndIf
    If n == 18
        Return 10
    EndIf
    If n == 19
        Return 14
    EndIf
    If n == 20
        Return 15
    EndIf
    If n == 21
        Return 16
    EndIf
    If n == 22
        Return 17
    EndIf
    If n == 23
        Return 18
    EndIf
    If n == 24
        Return 19
    EndIf
    If n == 25
        Return 20
    EndIf
    If n == 26
        Return 21
    EndIf
    If n == 27 || n == 28 || n == 29 || n == 30 || n == 31 || n == 32
        Return 22
    EndIf
    If n == 33
        Return 23
    EndIf
    If n == 34
        Return 24
    EndIf
    If n == 35
        Return 25
    EndIf
    If n == 36
        Return 26
    EndIf
    If n == 37
        Return 27
    EndIf
    If n == 38
        Return 28
    EndIf
    If n == 39
        Return 29
    EndIf
    If n == 40
        Return 30
    EndIf
    If n == 41
        Return 31
    EndIf
    If n == 42
        Return 32
    EndIf
    If n == 43
        Return 33
    EndIf
    If n == 44
        Return 34
    EndIf
    If n == 45
        Return 35
    EndIf
    If n == 46
        Return 37
    EndIf
    If n == 47
        Return 36
    EndIf
    If n == 48 || n == 51
        Return 39
    EndIf
    If n == 49
        Return 40
    EndIf
    If n == 50
        Return 38
    EndIf
    If n == 52
        Return 41
    EndIf
    If n == 53
        Return 42
    EndIf
    If n == 54
        Return 47
    EndIf
    If n == 55 || n == 65
        Return 43
    EndIf
    If n == 56 || n == 57
        Return 48
    EndIf
    If n == 62
        Return 44
    EndIf
    If n == 63
        Return 45
    EndIf
    If n == 64
        Return 46
    EndIf
    If n == 66
        Return 49
    EndIf
    If n == 67
        Return 50
    EndIf
    If n == 68
        Return 51
    EndIf
    If n == 69
        Return 52
    EndIf
    If n == 70
        Return 53
    EndIf
    If n == 71
        Return 54
    EndIf
    If n == 72
        Return 56
    EndIf
    If n == 73
        Return 55
    EndIf
    If n == 74
        Return 57
    EndIf
    If n == 75
        Return 58
    EndIf
    If n == 76
        Return 59
    EndIf
    If n == 77
        Return 60
    EndIf
    If n == 78
        Return 61
    EndIf
    If n == 79
        Return 62
    EndIf
    If n == 80
        Return 63
    EndIf
    If n == 81
        Return 64
    EndIf
    If n == 82
        Return 65
    EndIf
    If n == 83
        Return 66
    EndIf
    If n == 84
        Return 67
    EndIf
    If n == 85
        Return 68
    EndIf
    If n == 86
        Return 69
    EndIf
    If n == 87
        Return 70
    EndIf
    If n == 88
        Return 71
    EndIf
    If n == 89
        Return 72
    EndIf
    If n == 90
        Return 73
    EndIf
    If n == 91
        Return 74
    EndIf
    If n == 92
        Return 75
    EndIf
    If n == 93
        Return 76
    EndIf
    If n == 94
        Return 77
    EndIf
    If n == 95
        Return 78
    EndIf
    If n == 96
        Return 79
    EndIf
    If n == 97
        Return 80
    EndIf
    If n == 98
        Return 81
    EndIf
    If n == 99
        Return 82
    EndIf
    If n == 100
        Return 83
    EndIf
    If n == 101
        Return 84
    EndIf
    If n == 102
        Return 85
    EndIf
    If n == 103
        Return 86
    EndIf
    If n == 104
        Return 87
    EndIf
    If n == 105
        Return 88
    EndIf
    If n == 106
        Return 89
    EndIf
    If n == 107
        Return 90
    EndIf
    If n == 108
        Return 91
    EndIf
    If n == 109
        Return 92
    EndIf
    If n == 110
        Return 93
    EndIf
    If n == 111
        Return 94
    EndIf
    If n == 112
        Return 95
    EndIf
    If n == 113
        Return 96
    EndIf
    Return 0
EndFunction


Int Function R8From(Int n)
    If n == 1 || n == 2 || n == 3 || n == 5 || n == 8
        Return 0
    EndIf
    If n == 4
        Return 1
    EndIf
    If n == 6
        Return 2
    EndIf
    If n == 7
        Return 3
    EndIf
    If n == 9
        Return 5
    EndIf
    If n == 10 || n == 11 || n == 12 || n == 13 || n == 14
        Return 4
    EndIf
    If n == 15 || n == 16 || n == 17
        Return 9
    EndIf
    If n == 18
        Return 7
    EndIf
    If n == 19 || n == 22
        Return 6
    EndIf
    If n == 20 || n == 21
        Return 10
    EndIf
    If n == 23
        Return 11
    EndIf
    If n == 24 || n == 25 || n == 26
        Return 12
    EndIf
    If n == 27 || n == 33
        Return 13
    EndIf
    If n == 28 || n == 36
        Return 14
    EndIf
    If n == 29 || n == 39
        Return 15
    EndIf
    If n == 30 || n == 34 || n == 35
        Return 16
    EndIf
    If n == 31 || n == 37 || n == 38
        Return 17
    EndIf
    If n == 32 || n == 40 || n == 41
        Return 18
    EndIf
    If n == 42
        Return 19
    EndIf
    If n == 43 || n == 44
        Return 20
    EndIf
    If n == 45 || n == 46
        Return 21
    EndIf
    If n == 47 || n == 48 || n == 49
        Return 22
    EndIf
    If n == 50 || n == 51
        Return 23
    EndIf
    If n == 52
        Return 25
    EndIf
    If n == 53 || n == 54
        Return 24
    EndIf
    If n == 55 || n == 56
        Return 27
    EndIf
    If n == 57
        Return 26
    EndIf
    If n == 62 || n == 63
        Return 30
    EndIf
    If n == 64 || n == 65
        Return 31
    EndIf
    If n == 66
        Return 29
    EndIf
    If n == 67 || n == 68
        Return 32
    EndIf
    If n == 69
        Return 33
    EndIf
    If n == 70 || n == 71
        Return 34
    EndIf
    If n == 72 || n == 73 || n == 74
        Return 35
    EndIf
    Return 0
EndFunction


Int Function R8To(Int n)
    If n == 1
        Return 1
    EndIf
    If n == 2
        Return 2
    EndIf
    If n == 3 || n == 4 || n == 5 || n == 6
        Return 3
    EndIf
    If n == 7 || n == 9
        Return 4
    EndIf
    If n == 8
        Return 5
    EndIf
    If n == 10 || n == 11 || n == 15
        Return 6
    EndIf
    If n == 12
        Return 7
    EndIf
    If n == 13 || n == 14 || n == 16 || n == 17
        Return 8
    EndIf
    If n == 18
        Return 9
    EndIf
    If n == 19
        Return 10
    EndIf
    If n == 20 || n == 21 || n == 22
        Return 11
    EndIf
    If n == 23 || n == 27 || n == 28 || n == 29 || n == 30 || n == 31 || n == 32
        Return 12
    EndIf
    If n == 24
        Return 13
    EndIf
    If n == 25
        Return 14
    EndIf
    If n == 26
        Return 15
    EndIf
    If n == 33
        Return 16
    EndIf
    If n == 34 || n == 35 || n == 37 || n == 38 || n == 40 || n == 41
        Return 19
    EndIf
    If n == 36
        Return 17
    EndIf
    If n == 39
        Return 18
    EndIf
    If n == 42
        Return 20
    EndIf
    If n == 43 || n == 44
        Return 21
    EndIf
    If n == 45
        Return 22
    EndIf
    If n == 46
        Return 23
    EndIf
    If n == 47 || n == 50 || n == 52 || n == 56 || n == 57
        Return 24
    EndIf
    If n == 48 || n == 49 || n == 51 || n == 55 || n == 65
        Return 25
    EndIf
    If n == 53 || n == 64
        Return 26
    EndIf
    If n == 54
        Return 27
    EndIf
    If n == 62 || n == 63
        Return 31
    EndIf
    If n == 66
        Return 32
    EndIf
    If n == 67 || n == 68
        Return 33
    EndIf
    If n == 69
        Return 34
    EndIf
    If n == 70 || n == 71
        Return 35
    EndIf
    If n == 72 || n == 73 || n == 74
        Return 36
    EndIf
    Return 0
EndFunction


Function R8Candidates()
    If r8Side
        If r8Side == 76
            R8Show(77)
            R8Show(78)
        ElseIf r8Side == 82
            R8Show(83)
            R8Show(84)
        ElseIf r8Side == 85
            R8Show(86)
            R8Show(87)
        ElseIf r8Side == 88
            R8Show(89)
            R8Show(90)
        ElseIf r8Side == 96
            R8Show(97)
            R8Show(98)
        ElseIf r8Side == 99
            R8Show(100)
            R8Show(101)
        ElseIf r8Side == 102
            R8Show(103)
            R8Show(104)
        ElseIf r8Side == 105
            R8Show(106)
            R8Show(107)
        EndIf
        Return
    EndIf
    If r8Node != 28
        If r8Node == 0
            R8Show(1)
            R8Show(2)
            R8Show(3)
            R8Show(5)
            R8Show(8)
        ElseIf r8Node == 1
            R8Show(4)
        ElseIf r8Node == 2
            R8Show(6)
        ElseIf r8Node == 3
            R8Show(7)
        ElseIf r8Node == 5
            R8Show(9)
        ElseIf r8Node == 4
            R8Show(10)
            R8Show(11)
            R8Show(12)
            R8Show(13)
            R8Show(14)
        ElseIf r8Node == 9
            R8Show(15)
            R8Show(16)
            R8Show(17)
        ElseIf r8Node == 7
            R8Show(18)
        ElseIf r8Node == 6
            R8Show(19)
            R8Show(22)
        ElseIf r8Node == 10
            R8Show(20)
            R8Show(21)
        ElseIf r8Node == 11
            R8Show(23)
        ElseIf r8Node == 12
            R8Show(24)
            R8Show(25)
            R8Show(26)
        ElseIf r8Node == 13
            R8Show(27)
            R8Show(33)
        ElseIf r8Node == 14
            R8Show(28)
            R8Show(36)
        ElseIf r8Node == 15
            R8Show(29)
            R8Show(39)
        ElseIf r8Node == 16
            R8Show(30)
            R8Show(34)
            R8Show(35)
        ElseIf r8Node == 17
            R8Show(31)
            R8Show(37)
            R8Show(38)
        ElseIf r8Node == 18
            R8Show(32)
            R8Show(40)
            R8Show(41)
        ElseIf r8Node == 19
            R8Show(42)
        ElseIf r8Node == 20
            R8Show(43)
            R8Show(44)
        ElseIf r8Node == 21
            R8Show(45)
            R8Show(46)
        ElseIf r8Node == 22
            R8Show(47)
            R8Show(48)
            R8Show(49)
        ElseIf r8Node == 23
            R8Show(50)
            R8Show(51)
        ElseIf r8Node == 25
            R8Show(52)
        ElseIf r8Node == 24
            R8Show(53)
            R8Show(54)
        ElseIf r8Node == 27
            R8Show(55)
            R8Show(56)
        ElseIf r8Node == 26
            R8Show(57)
        ElseIf r8Node == 30
            R8Show(62)
            R8Show(63)
        ElseIf r8Node == 31
            R8Show(64)
            R8Show(65)
        ElseIf r8Node == 29
            R8Show(66)
        ElseIf r8Node == 32
            R8Show(67)
            R8Show(68)
        ElseIf r8Node == 33
            R8Show(69)
        ElseIf r8Node == 34
            R8Show(70)
            R8Show(71)
        ElseIf r8Node == 35
            R8Show(72)
            R8Show(73)
            R8Show(74)
        EndIf
    Else
        R8Show(75)
    EndIf
    If R8Pair()
        R8Show(76)
        R8Show(79)
        R8Show(80)
        R8Show(81)
        R8Show(91)
        R8Show(92)
        R8Show(93)
        R8Show(94)
        R8Show(95)
        R8Show(82)
        R8Show(85)
        R8Show(88)
        If R8Spouse()
            R8Show(96)
            R8Show(99)
            R8Show(102)
            R8Show(105)
            R8Show(108)
            R8Show(109)
            R8Show(110)
            R8Show(111)
            R8Show(112)
            R8Show(113)
        EndIf
    EndIf
EndFunction



Function T9Init()
    t9Ready = False
    t9Updating = False
    If !t9Cursor
        t9Cursor = new Int[13]
        t9Played = new Int[56]
        t9Taken = new Int[66]
        t9Done = new Int[13]
        t9Version = 1
    EndIf
    If !t9Gates
        t9Gates = new GlobalVariable[13]
    EndIf
    Int t = 1
    While t <= 12
        If !t9Gates[t]
            t9Gates[t] = Game.GetFormFromFile(0x4100 + t, "NiveaFollower.esp") as GlobalVariable
        EndIf
        t += 1
    EndWhile
    T9Cancel()
    T9SitesInit()
    t9Ready = t9Version == 1
EndFunction

Function T9Gate(Int t, Int code)
    If code
        t9Last = 1
    EndIf
    If t9Gates[t] && t9Gates[t].GetValue() != code
        t9Gates[t].SetValue(code as Float)
    EndIf
EndFunction

Function T9Hide()
    t9Last = 0
    Int t = 1
    While t <= 12
        T9Gate(t, 0)
        t += 1
    EndWhile
EndFunction

Function T9Cancel()
    t9Visit += 1
    If t9Playing && line == 3000 + t9Playing
        interrupted = True
        line = -1
    EndIf
    t9Focus = 0
    t9Playing = 0
    t9Room = None
    T9Hide()
EndFunction

Bool Function T9WithNiv()
    Return UI.IsMenuOpen("Dialogue Menu") && (Game.GetDialogueTarget() == niv || hero.GetDialogueTarget() == niv || niv.IsInDialogueWithPlayer())
EndFunction

Bool Function T9Priority()
    If opened || reply.GetValue() || r8Active || r8Busy
        Return False
    EndIf
    ; A greeting leads into this same menu. A stale End must not lock the save.
    If (d6Manual == 2 || d6Manual == 8 || d6Manual == 10) && Utility.GetCurrentRealTime() - d6ManualAt < 25.0
        Return False
    EndIf
    If r8Side && clock < r8SideUntil && hero.GetParentCell() == r8SideCell
        Return False
    EndIf
    If r8Authority == 2 || N8Settling()
        Return False
    EndIf
    ; Actual date starts, post-wedding scene and restored side answers get first use.
    Int i = r8Count
    While i > 0
        i -= 1
        Int candidate = r8Live[i]
        If candidate == 33 || candidate == 36 || candidate == 39 || candidate == 66 || R8Parent(candidate)
            Return False
        EndIf
    EndWhile
    ; Reserve the personal question, pending date answers, vows and wedding conversation.
    If (r8Node >= 1 && r8Node <= 5) || r8Node == 9 || r8Node == 10 || r8Node == 12 || (r8Node >= 16 && r8Node <= 18)
        Return False
    EndIf
    If r8Node == 20 || r8Node == 22 || r8Node == 23 || r8Node == 27 || (r8Node >= 32 && r8Node <= 34)
        Return False
    EndIf
    If (r8Node == 26 && r8Authority == 0) || r8Node == 28 || r8Node == 30 || r8Node == 31
        Return False
    EndIf
    Return True
EndFunction

Bool Function T9Bond(Int t)
    If t <= 9
        Return b6Level >= 2 || R8Pair()
    ElseIf t == 10
        Return R8Spouse() || (R8Pair() && r8Accepted && !r8Friends && !r8Wedding)
    ElseIf !R8Spouse()
        Return False
    ElseIf t == 11
        Return t9Done[5] > 0 && t9Played[20] == t9Done[5] && Today() > t9Done[5]
    EndIf
    Return t == 12
EndFunction

Bool Function T9Can(Int t)
    If q30Busy || !t9Ready || !ready || t < 1 || t > 12 || t9Done[t] || (t9Focus && t9Focus != t)
        Return False
    EndIf
    Return T9Bond(t) && T9Private(t) && T9Site(t)
EndFunction

Int Function T9Code(Int t)
    Int n = t9Cursor[t]
    If n < 0
        Return 200 - n
    ElseIf n > 0 && n != T9First(t)
        Return 100 + n
    EndIf
    Return 1
EndFunction

Function T9Publish()
    If !t9Ready || t9Updating
        Return
    EndIf
    t9Updating = True
    t9Checking = False
    Int session = t9Visit
    If !q30Busy && !t9Playing && line < 0 && !t9Focus && T9Priority()
        Int t = 1
        While t <= 12 && session == t9Visit
            If T9Can(t)
                T9Gate(t, T9Code(t))
            Else
                T9Gate(t, 0)
            EndIf
            t += 1
        EndWhile
    Else
        T9Hide()
    EndIf
    If session != t9Visit || t9Playing || line >= 0
        T9Hide()
    EndIf
    Q30Publish()
    t9Updating = False
EndFunction

Function T9Tick()
    If !t9Ready
        Return
    EndIf
    T9SitesTick()
    If t9Focus && (!T9WithNiv() || (t9Playing && line != 3000 + t9Playing) || hero.GetParentCell() != t9Room)
        T9Cancel()
    EndIf
    If !UI.IsMenuOpen("Dialogue Menu")
        If (b6Level >= 2 || R8Spouse()) && niv.Is3DLoaded() && niv.GetDistance(hero) < 620.0
            T9Publish()
        ElseIf t9Last
            T9Hide()
        EndIf
    EndIf
EndFunction

Function T9Menu(String menu, Bool begin)
    If !t9Ready
        Return
    EndIf
    T9SitesMenu(menu, begin)
    If menu == "Dialogue Menu"
        If !begin
            T9Cancel()
        ElseIf T9WithNiv()
            T9Publish()
        Else
            T9Hide()
        EndIf
    ElseIf begin
        T9Cancel()
    EndIf
EndFunction

Function T9Break()
    If t9Ready
        T9Cancel()
        T9SitesBreak()
    EndIf
EndFunction

Function T9Write(Int route)
    t9Taken[route] = Today()
    If route == 56
        t9Time = 1
    EndIf
    If route == 57
        t9Time = 2
    EndIf
    If route == 58
        t9Time = 3
    EndIf
    If route == 59
        t9Wish = 1
    EndIf
    If route == 60
        t9Wish = 2
    EndIf
    If route == 62
        t9Map = 1
    EndIf
    If route == 63
        t9Map = 2
    EndIf
    If route == 64
        t9Map = 3
    EndIf
EndFunction

Bool Function T9Expected(Int t, Int n)
    If t9Done[t] || t9Played[n]
        Return False
    EndIf
    Int at = t9Cursor[t]
    If at == 0
        Return n == T9First(t)
    ElseIf at > 0
        Return n == at
    EndIf
    Return T9Option(0 - at, n)
EndFunction

Function T9Finish(Int t)
    t9Done[t] = Today()
    t9Cursor[t] = 0
    t9Focus = 0
    t9Room = None
    T9SitesCommit(t)
EndFunction

Function T9Quiet()
    Int minimum = clock + Utility.RandomInt(tuneCoolMin, tuneCoolMax)
    If nextBark < minimum
        nextBark = minimum
    EndIf
    quiet.SetValue(1.0)
    bark.SetValue(0.0)
    lastSpoken = hero.GetParentCell()
    d6LastPlaceTime = clock
EndFunction

Function T9Begin(Int n, ObjectReference who, Float audioSeconds)
    If !t9Ready || who != niv || n < 1 || n > 55 || !T9WithNiv()
        Return
    EndIf
    Float began = Utility.GetCurrentRealTime()
    Int session = t9Visit
    If t9Playing
        ; The next native topic may start before Papyrus dispatches the previous end.
        If T9Next(t9Playing) != n && !T9Option(t9Playing, n)
            Return
        EndIf
        T9End(t9Playing, who)
    EndIf
    If line >= 0 || t9Playing || session != t9Visit
        Return
    EndIf
    R8Sync()
    Int t = T9Owner(n)
    If !T9Priority() || !T9Can(t) || !T9Expected(t,n) || session != t9Visit || line >= 0
        Return
    EndIf
    If !t9Focus && (!t9Gates[t] || t9Gates[t].GetValue() != T9Code(t))
        Return
    EndIf
    Int selected = T9Incoming(n)
    If t9Cursor[t] < 0
        If !selected || t9Taken[selected]
            Return
        EndIf
        T9Write(selected)
    EndIf
    t9Cursor[t] = n
    t9Token = session
    t9Playing = n
    Q30Hide()
    t9Focus = t
    t9Room = hero.GetParentCell()
    t9Duration = audioSeconds
    startTime = began
    timeout = clock + 30
    interrupted = False
    line = 3000 + n
    T9Quiet()
    T9Hide()
    R8Hide()
EndFunction

Function T9End(Int n, ObjectReference who)
    If !t9Ready || who != niv || n <= 0 || t9Playing != n || line != 3000 + n
        Return
    EndIf
    Float elapsed = Utility.GetCurrentRealTime() - startTime
    Int t = t9Focus
    Int lease = t9Token
    R8Sync()
    Bool ok = elapsed >= t9Duration - 0.20 && elapsed < t9Duration + 3.0 && T9WithNiv() && hero.GetParentCell() == t9Room && T9Priority() && T9Can(t)
    If t9Visit != lease || t9Playing != n || line != 3000 + n
        Return
    EndIf
    t9Playing = 0
    line = -1
    If !ok || interrupted || t9Cursor[t] != n
        T9Cancel()
        Return
    EndIf
    t9Played[n] = Today()
    Int edge = T9Automatic(n)
    If edge
        T9Write(edge)
    EndIf
    If T9Final(n)
        T9Finish(t)
    ElseIf T9Next(n)
        t9Cursor[t] = T9Next(n)
    Else
        t9Cursor[t] = 0 - n
    EndIf
    If !t9Focus
        T9Publish()
    EndIf
EndFunction

Function T9Action(Int n, ObjectReference who)
    If !t9Ready || who != niv || (n != 56 && n != 57) || !T9WithNiv()
        Return
    EndIf
    Int session = t9Visit
    If t9Playing && T9Option(t9Playing, n)
        T9End(t9Playing, who)
    EndIf
    R8Sync()
    If line >= 0 || !T9Priority() || !T9Can(12) || t9Cursor[12] >= 0 || !T9Option(0 - t9Cursor[12],n)
        Return
    EndIf
    Int route = T9Incoming(n)
    If session != t9Visit || t9Taken[route] || !T9WithNiv()
        Return
    EndIf
    If !t9Focus && (!t9Gates[12] || t9Gates[12].GetValue() != T9Code(12))
        Return
    EndIf
    T9Write(route)
    T9Quiet()
    T9Finish(12)
    T9Publish()
EndFunction



Function T9SitesInit()
    If !t9OldUntil
        t9OldUntil = new Int[13]
    EndIf
    If !t9NewUntil
        t9NewUntil = new Int[13]
    EndIf
    T9SitesBreak()
    s8AudienceUntil = 0.0
EndFunction

Function T9SitesBreak()
    t9WalkWorld = None
    t9Walking = False
    t9WalkUntil = 0
EndFunction

Function T9SitesMenu(String menu, Bool opening)
    If menu == "Dialogue Menu"
        s8AudienceUntil = 0.0
    ElseIf menu == "BarterMenu" && opening && hero
        WorldSpace here = hero.GetWorldSpace()
        If here == Game.GetForm(0x1691D) || here == Game.GetForm(0x16D71)
            t9Traded = here
        EndIf
    EndIf
EndFunction

Function T9SitesTick()
    If !ready || !hero || !niv || Utility.IsInMenuMode() || UI.IsMenuOpen("Loading Menu")
        Return
    EndIf
    WorldSpace here = hero.GetWorldSpace()
    Bool paired = Near() && niv.GetActorValue("WaitingForPlayer") < 0.5
    If !t9Returned
        ; Recruitment follows meeting in Dragonsreach. Do not infer a return from town visits or Heard().
        ; Only an actual joint outing and subsequent shared arrival on the city streets count.
        If !Member() || niv.GetActorValue("WaitingForPlayer") >= 0.5
            t9LeftCity = False
            t9SoloAtGate = 0
        ElseIf here == p6Tamriel && !hero.IsInInterior() && paired && !hero.IsInLocation(p6City) && !niv.IsInLocation(p6City)
            t9LeftCity = True
            t9SoloAtGate = 0
        ElseIf t9LeftCity && here == whiterun && !hero.IsInInterior()
            If paired && niv.GetWorldSpace() == whiterun
                t9Returned = True
                t9LeftCity = False
                t9SoloAtGate = 0
            ElseIf !t9SoloAtGate
                t9SoloAtGate = clock + 12
            ElseIf clock >= t9SoloAtGate
                t9LeftCity = False
                t9SoloAtGate = 0
            EndIf
        EndIf
    EndIf
    If R8Spouse()
        If !UI.IsMenuOpen("Dialogue Menu") && !Game.GetDialogueTarget() && !N8Settling() && !hero.GetCurrentScene() && !niv.GetCurrentScene()
            t9LaterVisit = t9MarriedSeen
            t9MarriedSeen = True
        EndIf
    Else
        t9MarriedSeen = False
        t9LaterVisit = False
    EndIf
    If t9Traded && (here != t9Traded || !T9AtMarket(here, 1300.0))
        t9Traded = None
    EndIf
    If !paired || !here || hero.IsInInterior() || niv.IsInInterior() || !Calm(hero) || !Calm(niv) || hero.IsOnMount() || niv.IsOnMount() || hero.IsRunning() || hero.IsSprinting() || niv.IsSprinting()
        T9SitesBreak()
        Return
    EndIf
    If UI.IsMenuOpen("Dialogue Menu") || Game.GetDialogueTarget()
        Return
    EndIf
    If w6Moving(hero) && w6Moving(niv)
        If t9Walking && here == t9WalkWorld
            t9WalkUntil = clock + 18
            t9WalkX = hero.GetPositionX()
            t9WalkY = hero.GetPositionY()
        EndIf
        t9Walking = True
        t9WalkWorld = here
    Else
        t9Walking = False
    EndIf
EndFunction

Bool Function T9Private(Int t)
    If t < 1 || t > 12
        Return False
    EndIf
    ; Share the safety result only inside this one publication pass.
    ; Manual entry and each completed part independently revalidate it.
    If t9Updating
        If !t9Checking
            t9Safe = T9Common()
            t9Checking = True
        EndIf
        If !t9Safe
            Return False
        EndIf
    ElseIf !T9Common()
        Return False
    EndIf
    ; The existing audience test shares a quarter-second, same-cell cache.
    ; Even food merchants must be out of earshot for these questions.
    If t == 4 || t == 6 || t >= 9
        Return S8NoListeners() && !s8Public
    EndIf
    Return True
EndFunction

Bool Function T9Common()
    If !S8Present() || (Member() && niv.GetActorValue("WaitingForPlayer") >= 0.5) || (!Member() && !(R8Spouse() && N8Home()))
        Return False
    EndIf
    If !Calm(hero) || !Calm(niv) || hero.IsTrespassing() || hero.IsOnMount() || niv.IsOnMount() || hero.IsBleedingOut() || niv.IsBleedingOut() || !niv.HasLOS(hero) || !hero.HasLOS(niv)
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
    Return !UI.IsMenuOpen("Book Menu") && !UI.IsMenuOpen("BarterMenu") && !UI.IsMenuOpen("Crafting Menu") && !UI.IsMenuOpen("ContainerMenu") && !UI.IsMenuOpen("InventoryMenu") && !UI.IsMenuOpen("Sleep/Wait Menu") && !UI.IsMenuOpen("MapMenu") && !UI.IsMenuOpen("Loading Menu") && !UI.IsMenuOpen("Training Menu") && !UI.IsMenuOpen("Lockpicking Menu") && !Music()
EndFunction

Bool Function T9AtMarket(WorldSpace here, Float radius)
    ObjectReference marker
    If here == Game.GetForm(0x1691D)
        marker = Game.GetForm(0x3A974) as ObjectReference
    ElseIf here == Game.GetForm(0x16D71)
        marker = Game.GetForm(0x18B50) as ObjectReference
    EndIf
    Return marker && !marker.IsDisabled() && hero.GetDistance(marker) < radius
EndFunction

Bool Function T9Cheese()
    WorldSpace here = hero.GetWorldSpace()
    If !here || t9Traded == here || hero.IsInInterior() || UI.IsMenuOpen("BarterMenu") || !T9AtMarket(here, 810.0)
        Return False
    EndIf
    Actor seller
    Faction shop
    ObjectReference marker
    ObjectReference stock
    Float h = Hour()
    If here == Game.GetForm(0x1691D)
        seller = Game.GetForm(0x1B12E) as Actor
        shop = Game.GetForm(0xA3F0E) as Faction
        marker = Game.GetForm(0x3A974) as ObjectReference
        stock = Game.GetForm(0xA3F0D) as ObjectReference
    ElseIf here == Game.GetForm(0x16D71)
        ; MS01IntroWorldScene sets MS01.MarkarthMarket at 100 and clears it at 500.
        Quest intro = Game.GetForm(0xAF75F) as Quest
        If !intro || intro.IsRunning() || (intro.GetStageDone(100) && !intro.GetStageDone(500))
            Return False
        EndIf
        seller = Game.GetForm(0x284AD) as Actor
        shop = Game.GetForm(0x9437F) as Faction
        marker = Game.GetForm(0x18B50) as ObjectReference
        stock = Game.GetForm(0x9437D) as ObjectReference
    Else
        Return False
    EndIf
    If !shop || !marker || !stock || stock.IsDisabled() || !p6Present(seller, 860.0) || seller.GetWorldSpace() != here
        Return False
    EndIf
    If !shop.IsVendor() || shop.IsNotSellBuy() || h < shop.GetVendorStartHour() || h >= shop.GetVendorEndHour() || seller.GetDistance(marker) > shop.GetVendorRadius()
        Return False
    EndIf
    If seller.GetDistance(hero) < 365.0 || seller.GetDistance(niv) < 365.0 || seller.GetCurrentScene() || seller.GetDialogueTarget() || seller.IsPlayerTeammate() || !PO3_SKSEFunctions.GetOffersServices(seller)
        Return False
    EndIf
    If PO3_SKSEFunctions.GetVendorFaction(seller) != shop || PO3_SKSEFunctions.GetVendorFactionContainer(shop) != stock || shop.GetBuySellList() != Game.GetForm(0x914F0)
        Return False
    EndIf
    ; Only actual merchant stock. Nearby decorations, a food keyword or the player's bag cannot qualify.
    Int cheese = 0x64B31
    While cheese <= 0x64B36
        If stock.GetItemCount(Game.GetForm(cheese)) > 0
            Return True
        EndIf
        cheese += 1
    EndWhile
    Return False
EndFunction

Bool Function T9Similar(Int t, Int id)
    If t == 1
        Return id == 129
    ElseIf t == 2
        Return id == 124 || (id >= 82 && id <= 84)
    ElseIf t == 3
        Return id == 108
    ElseIf t == 4
        Return id == 1220 || id == 1183 || id == 1185 || id == 104
    ElseIf t == 5 || t == 11
        Return id >= 67 && id <= 69
    ElseIf t == 9
        Return id == 2092 || (id >= 2036 && id <= 2038)
    ElseIf t == 10
        Return (id >= 1181 && id <= 1185) || (id >= 2102 && id <= 2104)
    EndIf
    Return False
EndFunction

Function T9SitesHeard(Int id)
    If !t9OldUntil
        Return
    EndIf
    Int t = 1
    While t <= 11
        If T9Similar(t, id)
            t9OldUntil[t] = clock + 150
        EndIf
        t += 1
    EndWhile
EndFunction

Bool Function T9SitesHold(Int id)
    If !t9NewUntil || (id >= 2000 && id != 2092 && id != 2102)
        Return False
    EndIf
    ; Never take away an existing follow-up or a scheduled date.
    If id == 2102 && r8Edges && r8Edges[102]
        Return False
    EndIf
    If id != 129 && id != 124 && id != 82 && id != 108 && id != 1220 && id != 1185 && id != 104 && id != 67 && id != 1181 && id != 1184 && id != 2092 && id != 2102
        Return False
    EndIf
    Int t = 1
    While t <= 11
        If (clock < t9NewUntil[t] || t9Focus == t) && T9Similar(t, id)
            Return True
        EndIf
        t += 1
    EndWhile
    Return False
EndFunction

Function T9SitesCommit(Int t)
    If t9NewUntil && t > 0 && t <= 12
        t9NewUntil[t] = clock + 150
    EndIf
EndFunction

Bool Function T9Site(Int t)
    If !t9OldUntil || t < 1 || t > 12 || clock < t9OldUntil[t]
        Return False
    EndIf
    If (request && T9Similar(t, request)) || (d2TalkSlot && T9Similar(t, 1000 + d2TalkSlot)) || (r8Idle && T9Similar(t, 2000 + r8Idle)) || (r8Side && T9Similar(t, 2000 + r8Side))
        Return False
    EndIf
    If t == 1
        Return AtHome() || (R8Spouse() && N8Home()) || (!hero.IsInInterior() && NearbyBase(0x71C47, 950.0))
    ElseIf t == 2
        Return w6Still() && (S8Rest() || (hero.GetSitState() == 3 && niv.GetSitState() == 3))
    ElseIf t == 3
        Return AtHome() || (R8Spouse() && N8Home()) || (!hero.IsInInterior() && hero.GetWorldSpace() == Game.GetForm(0x37EDF) && c6Object(0xF0A19, 570.0))
    ElseIf t == 4
        Return t9Returned && p6Peace()
    ElseIf t == 5
        Return S8Night() && w6Still() && (Lodging() || (R8Spouse() && N8Home()))
    ElseIf t == 6 || t == 10 || t == 11
        Return True
    ElseIf t == 7
        Return w6Still() && (AtInn() || S7Road())
    ElseIf t == 8
        Return !hero.IsInInterior() && !hero.IsRunning() && !hero.IsSprinting() && !niv.IsSprinting() && t9WalkWorld && hero.GetWorldSpace() == t9WalkWorld && (clock < t9WalkUntil || (t9Focus == 8 && UI.IsMenuOpen("Dialogue Menu"))) && Math.Abs(hero.GetPositionX() - t9WalkX) < 1000.0 && Math.Abs(hero.GetPositionY() - t9WalkY) < 1000.0
    ElseIf t == 9
        Return r8Node != 14 && r8Node != 17 && r8Plan != 25 && (r8Active < 36 || r8Active > 38) && T9Cheese()
    ElseIf t == 12
        Return t9LaterVisit && w6Still() && AtFire()
    EndIf
    Return False
EndFunction


Int Function T9First(Int n)
    If n == 1
        Return 1
    EndIf
    If n == 2
        Return 5
    EndIf
    If n == 3
        Return 9
    EndIf
    If n == 4
        Return 13
    EndIf
    If n == 5
        Return 17
    EndIf
    If n == 6
        Return 29
    EndIf
    If n == 7
        Return 33
    EndIf
    If n == 8
        Return 37
    EndIf
    If n == 9
        Return 41
    EndIf
    If n == 10
        Return 21
    EndIf
    If n == 11
        Return 25
    EndIf
    If n == 12
        Return 45
    EndIf
    Return 0
EndFunction


Int Function T9Owner(Int n)
    If n == 1 || n == 2 || n == 4 || n == 3
        Return 1
    EndIf
    If n == 5 || n == 6 || n == 8 || n == 7
        Return 2
    EndIf
    If n == 9 || n == 10 || n == 12 || n == 11
        Return 3
    EndIf
    If n == 13 || n == 14 || n == 16 || n == 15
        Return 4
    EndIf
    If n == 17 || n == 18 || n == 20 || n == 19
        Return 5
    EndIf
    If n == 29 || n == 30 || n == 32 || n == 31
        Return 6
    EndIf
    If n == 33 || n == 34 || n == 36 || n == 35
        Return 7
    EndIf
    If n == 37 || n == 38 || n == 40 || n == 39
        Return 8
    EndIf
    If n == 41 || n == 42 || n == 44 || n == 43
        Return 9
    EndIf
    If n == 21 || n == 22 || n == 24 || n == 23
        Return 10
    EndIf
    If n == 25 || n == 26 || n == 28 || n == 27
        Return 11
    EndIf
    If n == 45 || n == 46 || n == 47 || n == 48 || n == 49 || n == 50 || n == 51 || n == 56 || n == 52 || n == 53 || n == 54 || n == 55 || n == 57
        Return 12
    EndIf
    Return 0
EndFunction


Int Function T9Next(Int n)
    If n == 2 || n == 3
        Return 4
    EndIf
    If n == 6 || n == 7
        Return 8
    EndIf
    If n == 10 || n == 11
        Return 12
    EndIf
    If n == 14 || n == 15
        Return 16
    EndIf
    If n == 18 || n == 19
        Return 20
    EndIf
    If n == 30 || n == 31
        Return 32
    EndIf
    If n == 34 || n == 35
        Return 36
    EndIf
    If n == 38 || n == 39
        Return 40
    EndIf
    If n == 42 || n == 43
        Return 44
    EndIf
    If n == 22 || n == 23
        Return 24
    EndIf
    If n == 26 || n == 27
        Return 28
    EndIf
    If n == 47 || n == 48
        Return 49
    EndIf
    If n == 50
        Return 51
    EndIf
    Return 0
EndFunction


Int Function T9Incoming(Int n)
    If n == 2
        Return 1
    EndIf
    If n == 3
        Return 3
    EndIf
    If n == 6
        Return 6
    EndIf
    If n == 7
        Return 8
    EndIf
    If n == 10
        Return 11
    EndIf
    If n == 11
        Return 13
    EndIf
    If n == 14
        Return 16
    EndIf
    If n == 15
        Return 18
    EndIf
    If n == 18
        Return 21
    EndIf
    If n == 19
        Return 23
    EndIf
    If n == 30
        Return 36
    EndIf
    If n == 31
        Return 38
    EndIf
    If n == 34
        Return 41
    EndIf
    If n == 35
        Return 43
    EndIf
    If n == 38
        Return 46
    EndIf
    If n == 39
        Return 48
    EndIf
    If n == 42
        Return 51
    EndIf
    If n == 43
        Return 53
    EndIf
    If n == 22
        Return 26
    EndIf
    If n == 23
        Return 28
    EndIf
    If n == 26
        Return 31
    EndIf
    If n == 27
        Return 33
    EndIf
    If n == 56
        Return 62
    EndIf
    If n == 50
        Return 61
    EndIf
    If n == 47
        Return 59
    EndIf
    If n == 48
        Return 60
    EndIf
    If n == 46
        Return 56
    EndIf
    If n == 57
        Return 65
    EndIf
    If n == 54
        Return 63
    EndIf
    If n == 55
        Return 64
    EndIf
    If n == 52
        Return 57
    EndIf
    If n == 53
        Return 58
    EndIf
    Return 0
EndFunction


Int Function T9Automatic(Int n)
    If n == 2
        Return 2
    EndIf
    If n == 3
        Return 4
    EndIf
    If n == 6
        Return 7
    EndIf
    If n == 7
        Return 9
    EndIf
    If n == 10
        Return 12
    EndIf
    If n == 11
        Return 14
    EndIf
    If n == 14
        Return 17
    EndIf
    If n == 15
        Return 19
    EndIf
    If n == 18
        Return 22
    EndIf
    If n == 19
        Return 24
    EndIf
    If n == 30
        Return 37
    EndIf
    If n == 31
        Return 39
    EndIf
    If n == 34
        Return 42
    EndIf
    If n == 35
        Return 44
    EndIf
    If n == 38
        Return 47
    EndIf
    If n == 39
        Return 49
    EndIf
    If n == 42
        Return 52
    EndIf
    If n == 43
        Return 54
    EndIf
    If n == 22
        Return 27
    EndIf
    If n == 23
        Return 29
    EndIf
    If n == 26
        Return 32
    EndIf
    If n == 27
        Return 34
    EndIf
    If n == 4
        Return 5
    EndIf
    If n == 8
        Return 10
    EndIf
    If n == 12
        Return 15
    EndIf
    If n == 16
        Return 20
    EndIf
    If n == 20
        Return 25
    EndIf
    If n == 32
        Return 40
    EndIf
    If n == 36
        Return 45
    EndIf
    If n == 40
        Return 50
    EndIf
    If n == 44
        Return 55
    EndIf
    If n == 24
        Return 30
    EndIf
    If n == 28
        Return 35
    EndIf
    Return 0
EndFunction


Bool Function T9Final(Int n)
    If n == 4 || n == 8 || n == 12 || n == 16 || n == 20 || n == 32 || n == 36 || n == 40
        Return True
    EndIf
    If n == 44 || n == 24 || n == 28
        Return True
    EndIf
    Return False
EndFunction


Bool Function T9Option(Int prev, Int n)
    If prev == 1
        Return n == 2 || n == 3
    EndIf
    If prev == 5
        Return n == 6 || n == 7
    EndIf
    If prev == 9
        Return n == 10 || n == 11
    EndIf
    If prev == 13
        Return n == 14 || n == 15
    EndIf
    If prev == 17
        Return n == 18 || n == 19
    EndIf
    If prev == 21
        Return n == 22 || n == 23
    EndIf
    If prev == 25
        Return n == 26 || n == 27
    EndIf
    If prev == 29
        Return n == 30 || n == 31
    EndIf
    If prev == 33
        Return n == 34 || n == 35
    EndIf
    If prev == 37
        Return n == 38 || n == 39
    EndIf
    If prev == 41
        Return n == 42 || n == 43
    EndIf
    If prev == 45
        Return n == 46 || n == 52 || n == 53
    EndIf
    If prev == 46
        Return n == 47 || n == 48
    EndIf
    If prev == 49
        Return n == 50
    EndIf
    If prev == 51
        Return n == 56
    EndIf
    If prev == 52
        Return n == 54 || n == 55
    EndIf
    If prev == 53
        Return n == 54 || n == 55
    EndIf
    If prev == 54
        Return n == 57
    EndIf
    If prev == 55
        Return n == 57
    EndIf
    Return False
EndFunction



Function Q30Init()
    q30Ready = False
    q30Writing = False
    If !q30Version
        q30Values = new Int[43]
        q30Taken = new Int[52]
        q30Memory = new Int[4]
        q30Played = new Bool[126]
        q30Read = new Bool[19]
        q30Captions = new Bool[12]
        q30Cues = new Bool[14]
        q30Once = new Bool[12]
        q30Version = 1
    EndIf
    q30Quest = Game.GetFormFromFile(0x6000, "NiveaFollower.esp") as Quest
    q30Book = Game.GetFormFromFile(0x6001, "NiveaFollower.esp")
    q30Gate = Game.GetFormFromFile(0x6801, "NiveaFollower.esp") as GlobalVariable
    q30Archive = Game.GetFormFromFile(0x6802, "NiveaFollower.esp") as GlobalVariable
    Q30Release()
    q30Ready = q30Version == 1 && q30Quest && q30Book && q30Gate && q30Archive && q30Values && q30Taken
    If q30Ready && q30Node
        ; Never issue a book or open a menu on load. Reconcile the journal only.
        Q30Normalize()
        Q30Journal()
    EndIf
EndFunction

Function Q30Hide()
    q30Published = False
    If q30Gate && q30Gate.GetValue()
        q30Gate.SetValue(0.0)
    EndIf
    If q30Archive && q30Archive.GetValue()
        q30Archive.SetValue(0.0)
    EndIf
EndFunction

Function Q30Release()
    q30Epoch += 1
    q30Linked = 0
    If q30Playing && line == 4000 + q30Playing
        line = -1
        interrupted = True
    EndIf
    q30Playing = 0
    q30Busy = False
    q30Room = None
    Q30Hide()
EndFunction

Function Q30Watch()
    If !q30Ready
        Return
    EndIf
    If q30Busy && (!T9WithNiv() || hero.GetParentCell() != q30Room || (q30Playing && line != 4000 + q30Playing))
        Q30Release()
    ElseIf !q30Busy && q30Published && (!Member() || !Near() || niv.GetActorValue("WaitingForPlayer") >= 0.5)
        Q30Hide()
    EndIf
EndFunction

Function Q30Menu(String menu, Bool begin)
    If !q30Ready
        Return
    EndIf
    If menu == "Dialogue Menu"
        If !begin || !T9WithNiv()
            Q30Release()
        ElseIf !q30Busy && !q30Published
            Q30Publish()
        EndIf
    ElseIf begin
        Q30Release()
    EndIf
EndFunction

Bool Function Q30Free()
    If !q30Ready || !ready || t9Focus || !T9Priority() || hero.IsSwimming() || niv.IsSwimming()
        Return False
    EndIf
    ; Only use the old observation within its own publication pass, never at commit.
    If t9Updating && t9Checking && !q30Busy && !UI.IsMenuOpen("Dialogue Menu")
        If !t9Safe
            Return False
        EndIf
    ElseIf !T9Common()
        Return False
    EndIf
    Return (q30TestMode || b6Level >= 2) && Together()
EndFunction

Bool Function Q30Here(Int wanted)
    Return q30TestMode || Q30Site(wanted)
EndFunction

Int Function Q30Wanted()
    If !q30Node
        Return 1
    ElseIf q30Node == 52
        Return 3
    ElseIf q30Current
        Return Q30BodySite(q30Node)
    EndIf
    Return Q30ExitSite(q30Node)
EndFunction

Int Function Q30Code()
    If !q30Node
        Return 1
    ElseIf q30Node == 52
        If !q30DoneNotice
            Return 603
        EndIf
        Return 0
    ElseIf q30Current
        Return q30Current
    ElseIf q30Node == 14 && (!q30Once[1] || Utility.GetCurrentGameTime() < q30Post1 + 2.0)
        Return 601
    ElseIf q30Node == 46 && (!q30Once[8] || Utility.GetCurrentGameTime() < q30Post2 + 2.0)
        Return 602
    EndIf
    Return 500 + q30Node
EndFunction

Function Q30Publish()
    If !q30Ready || q30Busy || q30Writing
        Return
    EndIf
    Int session = q30Epoch
    Int code = 0
    Int archive = 0
    Bool here = line < 0 && Q30Here(Q30Wanted())
    If line < 0 && (q30HasPages || here) && Q30Free()
        If here
            code = Q30Code()
        EndIf
        If q30HasPages
            archive = 1
        EndIf
    EndIf
    If q30Busy || q30Writing || session != q30Epoch
        Return
    EndIf
    q30Published = code || archive
    If q30Gate.GetValue() != code
        q30Gate.SetValue(code as Float)
    EndIf
    If q30Archive.GetValue() != archive
        q30Archive.SetValue(archive as Float)
    EndIf
EndFunction

Bool Function Q30Match(Int session)
    Return q30Busy && q30Epoch == session && hero.GetParentCell() == q30Room && T9WithNiv() && Q30Free()
EndFunction

Bool Function Q30Take(Int code, ObjectReference who)
    If !q30Ready || who != niv || line >= 0 || q30Busy || q30Writing || !T9WithNiv()
        Return False
    EndIf
    Int session = q30Epoch
    If code == 604
        If !q30HasPages || !q30Archive.GetValue()
            Return False
        EndIf
    ElseIf !code || (q30Gate.GetValue() != code && q30Linked != code) || code != Q30Code() || !Q30Here(Q30Wanted())
        Return False
    EndIf
    If !Q30Free() || q30Busy || session != q30Epoch || line >= 0 || !T9WithNiv()
        Return False
    EndIf
    q30Busy = True
    q30Linked = 0
    q30Room = hero.GetParentCell()
    q30Session = session
    Q30Hide()
    T9Hide()
    R8Hide()
    If code <= 125
        T9Quiet()
    EndIf
    Return True
EndFunction

Function Q30Leave(Int session)
    If q30Epoch != session
        Return
    EndIf
    q30Busy = False
    q30Room = None
    If T9WithNiv()
        Q30Publish()
    EndIf
EndFunction

Function Q30Snapshot(Int node)
    If q30TestMemory
        If node == 6 && !q30Memory[1]
            q30Memory[1] = q30TestMemory
        ElseIf node == 24 && !q30Memory[2]
            q30Memory[2] = q30TestMemory
        ElseIf node == 51 && !q30Memory[3]
            q30Memory[3] = q30TestMemory
        EndIf
    EndIf
    If node == 6 && !q30Memory[1]
        q30Memory[1] = 1
        If t9Played && t9Played.Length > 20 && t9Played[20] > 0
            q30Memory[1] = 2
        EndIf
    ElseIf node == 24 && !q30Memory[2]
        q30Memory[2] = 1
        If t9Played && t9Played.Length > 8 && t9Played[6] > 0 && t9Played[8] > 0
            q30Memory[2] = 2
        EndIf
    ElseIf node == 51 && !q30Memory[3]
        q30Memory[3] = 1
        If q30Values[41] == 1 && t9Played && t9Played.Length > 44 && t9Played[44] > 0
            q30Memory[3] = 2
        EndIf
    EndIf
EndFunction

Function Q30Normalize()
    q30Current = 0
    If q30Node < 1 || q30Node > 51
        Return
    EndIf
    Q30Snapshot(q30Node)
    If q30Seq < 1
        q30Seq = 1
    EndIf
    Int part = Q30Lookup(q30Node,q30Seq)
    While part < 0 && q30Seq < 12
        q30Seq += 1
        part = Q30Lookup(q30Node,q30Seq)
    EndWhile
    If !part && q30Node == 13
        ; The sole automatic edge, after the final complete line of A26.
        q30Taken[13] = 21
        q30Values[12] = 1
        q30Node = 14
        q30Seq = 1
    Else
        q30Current = part
    EndIf
EndFunction

Function Q30Journal()
    If !q30Ready || !q30Node || !q30Quest || q30Writing
        Return
    EndIf
    q30Writing = True
    If q30Beacon && q30Node > 33
        Q30RetireBeacon()
    EndIf
    If q30Node == 52
        If q30Objective
            q30Quest.SetObjectiveDisplayed(q30Objective,False,False)
            q30Objective = 0
        EndIf
        If !q30Quest.IsCompleted()
            q30Quest.SetStage(210)
        EndIf
    ElseIf q30Quest.IsRunning()
        Int stageNo = Q30Stage(q30Node)
        If q30Quest.GetStage() < stageNo
            q30Quest.SetStage(stageNo)
        EndIf
        Int goal = q30Node
        If !q30Current && Q30Travel(q30Node)
            goal = Q30Travel(q30Node)
        EndIf
        If q30Objective && q30Objective != goal
            q30Quest.SetObjectiveDisplayed(q30Objective,False,False)
        EndIf
        Q30Guide(goal)
        q30Objective = goal
        If !q30Quest.IsObjectiveDisplayed(goal)
            q30Quest.SetObjectiveDisplayed(goal,True,False)
        EndIf
    EndIf
    q30Writing = False
EndFunction

Function Q30Step()
    q30Seq += 1
    Q30Normalize()
    If !q30Current
        Q30Journal()
    EndIf
EndFunction

Function Q30Begin(Int n, ObjectReference who, Float audioSeconds)
    If !q30Ready || who != niv || n < 1 || n > 125 || q30Played[n]
        Return
    EndIf
    Float began = Utility.GetCurrentRealTime()
    If q30Playing && Q30Next(q30Playing) == n
        Q30End(q30Playing, who)
    EndIf
    ; A native continuation can beat a preceding latent journal call.
    ; Bounded hand-off only during this same active response, never a registered update.
    Int epoch = q30Epoch
    Int turns = 0
    While q30Busy && !q30Playing && q30Linked == n && epoch == q30Epoch && turns < 8
        Utility.WaitMenuMode(0.05)
        turns += 1
    EndWhile
    If epoch != q30Epoch || !Q30Take(n,who)
        Return
    EndIf
    Int session = q30Session
    If !q30Node
        If n != 1 || q30Quest.IsCompleted()
            Q30Leave(session)
            Return
        EndIf
        If !q30Quest.IsRunning()
            q30Quest.Start()
        EndIf
        If !q30Quest.IsRunning()
            Q30Leave(session)
            Return
        EndIf
        q30Node = 1
        q30Seq = 1
        Q30Normalize()
        Q30Journal()
    EndIf
    If q30Current != n || !Q30Match(session)
        Q30Leave(session)
        Return
    EndIf
    q30Playing = n
    q30Duration = audioSeconds
    line = 4000 + n
    interrupted = False
    startTime = began
    timeout = clock + 30
EndFunction

Function Q30End(Int n, ObjectReference who)
    If who != niv || n < 1 || n != q30Playing || line != 4000 + n
        Return
    EndIf
    Int session = q30Session
    Float elapsed = Utility.GetCurrentRealTime() - startTime
    Bool valid = elapsed >= q30Duration - 0.20 && elapsed < q30Duration + 3.0 && Q30Match(session) && Q30Here(Q30BodySite(q30Node))
    If q30Epoch != session || n != q30Playing || line != 4000 + n
        Return
    EndIf
    q30Playing = 0
    line = -1
    If valid && !interrupted && q30Current == n && !q30Played[n]
        q30Linked = Q30Next(n)
        q30Played[n] = True
        Q30Step()
        If q30Current > 300 && q30Current < 400
            Q30Display(session)
        EndIf
    EndIf
    Q30Leave(session)
EndFunction

Int Function Q30Show(Int formId)
    Message note = Game.GetFormFromFile(formId, "NiveaFollower.esp") as Message
    If !note
        Return -1
    EndIf
    Return note.Show(0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0)
EndFunction

Function Q30Display(Int session)
    ; Each click confirms just one page, named caption or cue. Closing preserves the cursor.
    While q30Current > 200 && q30Current < 500 && Q30Match(session) && Q30Here(Q30BodySite(q30Node))
        Int before = q30Current
        Int result = Q30Show(Q30Message(before))
        If result != 0 || !Q30Match(session) || before != q30Current || !Q30Here(Q30BodySite(q30Node))
            Return
        EndIf
        If before < 300
            q30Read[before - 200] = True
            q30HasPages = True
        ElseIf before < 400
            q30Captions[before - 300] = True
        Else
            q30Cues[before - 400] = True
        EndIf
        Q30Step()
    EndWhile
EndFunction

Function Q30Browse(Int session)
    Int itemNo = 0
    Int direction = 1
    While q30HasPages && Q30Match(session)
        Int count = 0
        Bool found = False
        While count < 18 && !found
            itemNo += direction
            If itemNo > 18
                itemNo = 1
            ElseIf itemNo < 1
                itemNo = 18
            EndIf
            found = q30Read[itemNo]
            count += 1
        EndWhile
        If !found
            Return
        EndIf
        Int button = Q30Show(0x6400 + itemNo)
        If button == 0
            direction = 1
        ElseIf button == 1
            direction = -1
        Else
            Return
        EndIf
    EndWhile
EndFunction

Function Q30Done(Int session)
    If q30Node == 52 && !q30DoneNotice && Q30Match(session)
        q30DoneNotice = True
        Q30Show(0x630D)
    EndIf
EndFunction

Function Q30Commit(Int route, Int session)
    Int node = q30Node
    If node < 1 || node > 51 || route == 21 || Q30Source(route) != node || q30Current || q30Taken[node] || Q30Code() != 500 + node
        Return
    EndIf
    Int stampNo = Q30Stamp(route)
    If stampNo && q30Once[stampNo]
        Return
    EndIf
    Int dest = Q30Dest(route)
    Int fieldNo = Q30Field(route)
    Int valueNo = Q30Value(route)
    Float postedAt = Utility.GetCurrentGameTime()
    If !dest || !Q30Match(session) || !Q30Here(Q30ExitSite(node)) || q30Node != node || q30Taken[node] || session != q30Epoch
        Return
    EndIf
    q30Linked = Q30AutoLead(route)
    If route == 71
        If !q30Read[18] || !q30Once[10]
            Return
        EndIf
        ; A pending grant can be recovered without producing a duplicate.
        If !q30BookPhase
            q30BookPhase = 1
        EndIf
        If q30BookPhase == 1
            If hero.GetItemCount(q30Book) == 0
                hero.AddItem(q30Book,1,True)
            EndIf
            If hero.GetItemCount(q30Book) < 1
                Return
            EndIf
            q30BookPhase = 2
        EndIf
    EndIf
    ; No latent calls between decision, postmark, receipt and destination.
    If route == 16
        q30Post1 = postedAt
    ElseIf route == 64
        q30Post2 = postedAt
    EndIf
    If stampNo
        q30Once[stampNo] = True
    EndIf
    If fieldNo
        q30Values[fieldNo] = valueNo
    EndIf
    q30Taken[node] = route
    q30Node = dest
    q30Seq = 1
    Q30Normalize()
    Q30Journal()
    If dest == 52
        Q30Done(session)
    ElseIf q30Current > 400
        Q30Display(session)
    EndIf
EndFunction

Function Q30Select(Int act, ObjectReference who)
    If !q30Ready || who != niv || act <= 0
        Return
    EndIf
    Int gateNo = act
    If act <= 71
        If act == 21 || Q30Source(act) != q30Node
            Return
        EndIf
        gateNo = 500 + q30Node
    EndIf
    If !Q30Take(gateNo,who)
        Return
    EndIf
    Int session = q30Session
    If act <= 71
        Q30Commit(act,session)
    ElseIf act == 604
        Q30Browse(session)
    ElseIf act == 603
        Q30Done(session)
    ElseIf act == 601 || act == 602
        Q30Show(0x6308 + act - 601)
    ElseIf act == q30Current && act > 200 && act < 500
        Q30Display(session)
    EndIf
    Q30Leave(session)
EndFunction



Bool Function Q30Within(Float anchorX, Float anchorY, Float radius)
    Float dx = hero.GetPositionX() - anchorX
    Float dy = hero.GetPositionY() - anchorY
    Return dx * dx + dy * dy <= radius * radius
EndFunction

Bool Function Q30Dry(Actor visitor)
    Cell ground = visitor.GetParentCell()
    If !ground || visitor.IsSwimming()
        Return False
    EndIf
    ; Winning Tamriel DNAM has water at -14000. A cell can raise the local shore.
    Float surface = ground.GetActualWaterLevel()
    If surface < -14000.0 || surface > -13000.0
        surface = -14000.0
    EndIf
    Return visitor.GetPositionZ() > surface + 12.0
EndFunction

Bool Function Q30Site(Int siteId)
    If siteId < 1 || siteId > 7 || !hero || !niv
        Return False
    EndIf
    If siteId == 3
        Return True
    EndIf
    Cell room = hero.GetParentCell()
    If !room || hero.IsInInterior() != niv.IsInInterior()
        Return False
    EndIf
    If hero.IsInInterior()
        If room != niv.GetParentCell()
            Return False
        EndIf
        If siteId == 1
            Return room == Game.GetForm(0x165A3)
        ElseIf siteId == 2
            Return room == Game.GetForm(0x1605E)
        ElseIf siteId == 4
            Return room == Game.GetForm(0x13A7F)
        EndIf
        Return False
    EndIf
    WorldSpace worldHere = hero.GetWorldSpace()
    If !worldHere || worldHere != niv.GetWorldSpace()
        Return False
    EndIf
    Float z = hero.GetPositionZ()
    If siteId == 1
        Return worldHere == Game.GetForm(0x1A26F)
    ElseIf siteId == 2
        Return worldHere == Game.GetForm(0x1A26F) && Math.Abs(z + 3238.0) <= 340.0 && Q30Within(25725.0, -7631.0, 760.0)
    ElseIf worldHere != Game.GetForm(0x3C)
        Return False
    EndIf
    If siteId == 4
        Return Math.Abs(z + 13208.0) <= 350.0 && Q30Within(29358.0, 102030.0, 750.0)
    ElseIf siteId == 6
        ; Landward SW / west arc. The existing map marker and quest pedestal lie outside both.
        Return Math.Abs(z + 11900.0) <= 480.0 && (Q30Within(18219.0, 91471.0, 820.0) || Q30Within(17685.0, 92416.0, 830.0))
    ElseIf siteId == 5 || siteId == 7
        ; Two connected patches of the same dry shore NW of Dawnstar, not the harbour.
        If z > -13420.0 || !Q30Dry(hero) || !Q30Dry(niv)
            Return False
        EndIf
        Return Q30Within(24683.0, 109547.0, 880.0) || Q30Within(23595.0, 110123.0, 840.0)
    EndIf
    Return False
EndFunction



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


Int Function Q30Stage(Int n)
    If n == 1 || n == 2
        Return 10
    EndIf
    If n == 3
        Return 15
    EndIf
    If n == 4 || n == 5 || n == 6
        Return 20
    EndIf
    If n == 7
        Return 30
    EndIf
    If n == 8 || n == 9
        Return 35
    EndIf
    If n == 10
        Return 40
    EndIf
    If n == 11
        Return 42
    EndIf
    If n == 12
        Return 43
    EndIf
    If n == 13
        Return 44
    EndIf
    If n == 14
        Return 50
    EndIf
    If n == 15
        Return 60
    EndIf
    If n == 16
        Return 65
    EndIf
    If n == 17 || n == 18
        Return 70
    EndIf
    If n == 19
        Return 75
    EndIf
    If n == 20
        Return 80
    EndIf
    If n == 21
        Return 85
    EndIf
    If n == 22
        Return 90
    EndIf
    If n == 23
        Return 100
    EndIf
    If n == 24
        Return 105
    EndIf
    If n == 25 || n == 26 || n == 27 || n == 28
        Return 110
    EndIf
    If n == 29 || n == 30
        Return 115
    EndIf
    If n == 31
        Return 120
    EndIf
    If n == 32
        Return 125
    EndIf
    If n == 33
        Return 130
    EndIf
    If n == 34
        Return 135
    EndIf
    If n == 35
        Return 140
    EndIf
    If n == 36
        Return 145
    EndIf
    If n == 37
        Return 150
    EndIf
    If n == 38
        Return 155
    EndIf
    If n == 39
        Return 160
    EndIf
    If n == 40
        Return 170
    EndIf
    If n == 41
        Return 172
    EndIf
    If n == 42
        Return 175
    EndIf
    If n == 43 || n == 44
        Return 180
    EndIf
    If n == 45
        Return 185
    EndIf
    If n == 46
        Return 190
    EndIf
    If n == 47
        Return 195
    EndIf
    If n == 48
        Return 198
    EndIf
    If n == 49
        Return 199
    EndIf
    If n == 50
        Return 200
    EndIf
    If n == 51
        Return 205
    EndIf
    Return 0
EndFunction


Int Function Q30BodySite(Int n)
    If n == 1 || n == 2 || n == 3 || n == 4 || n == 5 || n == 6
        Return 1
    EndIf
    If n == 7 || n == 8 || n == 9 || n == 10 || n == 47 || n == 48 || n == 49 || n == 50 || n == 51
        Return 2
    EndIf
    If n == 11 || n == 12 || n == 13 || n == 14 || n == 46
        Return 3
    EndIf
    If n == 15 || n == 20 || n == 21 || n == 22 || n == 40 || n == 41 || n == 42 || n == 43 || n == 44 || n == 45
        Return 4
    EndIf
    If n == 16 || n == 17 || n == 18 || n == 19
        Return 5
    EndIf
    If n == 23 || n == 24 || n == 25 || n == 26 || n == 27 || n == 28 || n == 29 || n == 30 || n == 31 || n == 32
        Return 6
    EndIf
    If n == 33 || n == 34 || n == 35 || n == 36 || n == 37 || n == 38 || n == 39
        Return 7
    EndIf
    Return 0
EndFunction


Int Function Q30ExitSite(Int n)
    If n == 1 || n == 2 || n == 3 || n == 4 || n == 5
        Return 1
    EndIf
    If n == 6 || n == 7 || n == 8 || n == 9 || n == 10 || n == 46 || n == 47 || n == 48 || n == 49 || n == 50
        Return 2
    EndIf
    If n == 51
        Return 2
    EndIf
    If n == 11 || n == 12 || n == 13
        Return 3
    EndIf
    If n == 14 || n == 19 || n == 20 || n == 21 || n == 22 || n == 39 || n == 40 || n == 41 || n == 42 || n == 43
        Return 4
    EndIf
    If n == 44 || n == 45
        Return 4
    EndIf
    If n == 15 || n == 16 || n == 17 || n == 18
        Return 5
    EndIf
    If n == 23 || n == 24 || n == 25 || n == 26 || n == 27 || n == 28 || n == 29 || n == 30 || n == 31 || n == 32
        Return 6
    EndIf
    If n == 33 || n == 34 || n == 35 || n == 36 || n == 37 || n == 38
        Return 7
    EndIf
    Return 0
EndFunction


Int Function Q30Travel(Int n)
    If n == 6
        Return 109
    EndIf
    If n == 15
        Return 123
    EndIf
    If n == 19
        Return 128
    EndIf
    If n == 39
        Return 156
    EndIf
    Return 0
EndFunction


Int Function Q30Source(Int n)
    If n == 1 || n == 2
        Return 1
    EndIf
    If n == 3 || n == 4
        Return 2
    EndIf
    If n == 5
        Return 3
    EndIf
    If n == 6 || n == 7
        Return 4
    EndIf
    If n == 8
        Return 5
    EndIf
    If n == 9
        Return 6
    EndIf
    If n == 10
        Return 7
    EndIf
    If n == 11 || n == 12 || n == 13
        Return 8
    EndIf
    If n == 14 || n == 15
        Return 9
    EndIf
    If n == 16
        Return 10
    EndIf
    If n == 17 || n == 18
        Return 11
    EndIf
    If n == 19 || n == 20
        Return 12
    EndIf
    If n == 21
        Return 13
    EndIf
    If n == 22
        Return 14
    EndIf
    If n == 23
        Return 15
    EndIf
    If n == 24 || n == 25
        Return 16
    EndIf
    If n == 26
        Return 17
    EndIf
    If n == 27
        Return 18
    EndIf
    If n == 28
        Return 19
    EndIf
    If n == 29
        Return 20
    EndIf
    If n == 30
        Return 21
    EndIf
    If n == 31
        Return 22
    EndIf
    If n == 32
        Return 23
    EndIf
    If n == 33 || n == 34
        Return 24
    EndIf
    If n == 35 || n == 36
        Return 25
    EndIf
    If n == 37
        Return 26
    EndIf
    If n == 38 || n == 39
        Return 27
    EndIf
    If n == 40
        Return 28
    EndIf
    If n == 41 || n == 42
        Return 29
    EndIf
    If n == 43
        Return 30
    EndIf
    If n == 44 || n == 45
        Return 31
    EndIf
    If n == 46
        Return 32
    EndIf
    If n == 47
        Return 33
    EndIf
    If n == 48 || n == 49
        Return 34
    EndIf
    If n == 50
        Return 35
    EndIf
    If n == 51 || n == 52
        Return 36
    EndIf
    If n == 53 || n == 54
        Return 37
    EndIf
    If n == 55
        Return 38
    EndIf
    If n == 56
        Return 39
    EndIf
    If n == 57 || n == 58
        Return 40
    EndIf
    If n == 59
        Return 41
    EndIf
    If n == 60 || n == 61
        Return 42
    EndIf
    If n == 62
        Return 43
    EndIf
    If n == 63
        Return 44
    EndIf
    If n == 64
        Return 45
    EndIf
    If n == 65
        Return 46
    EndIf
    If n == 66
        Return 47
    EndIf
    If n == 67
        Return 48
    EndIf
    If n == 68
        Return 49
    EndIf
    If n == 69 || n == 70
        Return 50
    EndIf
    If n == 71
        Return 51
    EndIf
    Return 0
EndFunction


Int Function Q30Dest(Int n)
    If n == 1 || n == 2
        Return 2
    EndIf
    If n == 3 || n == 4
        Return 3
    EndIf
    If n == 5
        Return 4
    EndIf
    If n == 6 || n == 7
        Return 5
    EndIf
    If n == 8
        Return 6
    EndIf
    If n == 9
        Return 7
    EndIf
    If n == 10
        Return 8
    EndIf
    If n == 11 || n == 12 || n == 14 || n == 15
        Return 10
    EndIf
    If n == 13
        Return 9
    EndIf
    If n == 16
        Return 11
    EndIf
    If n == 17
        Return 12
    EndIf
    If n == 18 || n == 21
        Return 14
    EndIf
    If n == 19 || n == 20
        Return 13
    EndIf
    If n == 22
        Return 15
    EndIf
    If n == 23
        Return 16
    EndIf
    If n == 24
        Return 17
    EndIf
    If n == 25
        Return 18
    EndIf
    If n == 26 || n == 27
        Return 19
    EndIf
    If n == 28
        Return 20
    EndIf
    If n == 29
        Return 21
    EndIf
    If n == 30
        Return 22
    EndIf
    If n == 31
        Return 23
    EndIf
    If n == 32
        Return 24
    EndIf
    If n == 33
        Return 25
    EndIf
    If n == 34
        Return 27
    EndIf
    If n == 35 || n == 37 || n == 38 || n == 40
        Return 29
    EndIf
    If n == 36
        Return 26
    EndIf
    If n == 39
        Return 28
    EndIf
    If n == 41 || n == 43
        Return 31
    EndIf
    If n == 42
        Return 30
    EndIf
    If n == 44 || n == 45
        Return 32
    EndIf
    If n == 46
        Return 33
    EndIf
    If n == 47
        Return 34
    EndIf
    If n == 48 || n == 49
        Return 35
    EndIf
    If n == 50
        Return 36
    EndIf
    If n == 51 || n == 52
        Return 37
    EndIf
    If n == 53 || n == 54
        Return 38
    EndIf
    If n == 55
        Return 39
    EndIf
    If n == 56
        Return 40
    EndIf
    If n == 57 || n == 59
        Return 42
    EndIf
    If n == 58
        Return 41
    EndIf
    If n == 60
        Return 43
    EndIf
    If n == 61
        Return 44
    EndIf
    If n == 62 || n == 63
        Return 45
    EndIf
    If n == 64
        Return 46
    EndIf
    If n == 65
        Return 47
    EndIf
    If n == 66
        Return 48
    EndIf
    If n == 67
        Return 49
    EndIf
    If n == 68
        Return 50
    EndIf
    If n == 69 || n == 70
        Return 51
    EndIf
    If n == 71
        Return 52
    EndIf
    Return 0
EndFunction


Int Function Q30Stamp(Int n)
    If n == 16
        Return 1
    EndIf
    If n == 22
        Return 2
    EndIf
    If n == 26 || n == 27
        Return 3
    EndIf
    If n == 28
        Return 4
    EndIf
    If n == 29
        Return 5
    EndIf
    If n == 55
        Return 6
    EndIf
    If n == 62 || n == 63
        Return 7
    EndIf
    If n == 64
        Return 8
    EndIf
    If n == 65
        Return 9
    EndIf
    If n == 67
        Return 10
    EndIf
    If n == 71
        Return 11
    EndIf
    Return 0
EndFunction


Int Function Q30Field(Int n)
    If n == 1 || n == 2
        Return 1
    EndIf
    If n == 3 || n == 4
        Return 2
    EndIf
    If n == 5
        Return 3
    EndIf
    If n == 6 || n == 7
        Return 4
    EndIf
    If n == 9
        Return 5
    EndIf
    If n == 10
        Return 6
    EndIf
    If n == 11 || n == 12 || n == 14 || n == 15
        Return 7
    EndIf
    If n == 13
        Return 8
    EndIf
    If n == 16
        Return 9
    EndIf
    If n == 17 || n == 18
        Return 10
    EndIf
    If n == 19 || n == 20
        Return 11
    EndIf
    If n == 21
        Return 12
    EndIf
    If n == 22
        Return 13
    EndIf
    If n == 23
        Return 14
    EndIf
    If n == 24 || n == 25
        Return 15
    EndIf
    If n == 26 || n == 27
        Return 16
    EndIf
    If n == 28
        Return 17
    EndIf
    If n == 29
        Return 18
    EndIf
    If n == 31
        Return 19
    EndIf
    If n == 32
        Return 20
    EndIf
    If n == 33 || n == 34
        Return 21
    EndIf
    If n == 35 || n == 37 || n == 38 || n == 40
        Return 22
    EndIf
    If n == 41 || n == 43
        Return 23
    EndIf
    If n == 44 || n == 45
        Return 24
    EndIf
    If n == 46
        Return 25
    EndIf
    If n == 47
        Return 26
    EndIf
    If n == 48 || n == 49
        Return 27
    EndIf
    If n == 50
        Return 28
    EndIf
    If n == 51 || n == 52
        Return 29
    EndIf
    If n == 53 || n == 54
        Return 30
    EndIf
    If n == 55
        Return 31
    EndIf
    If n == 56
        Return 32
    EndIf
    If n == 58
        Return 33
    EndIf
    If n == 59
        Return 34
    EndIf
    If n == 60 || n == 61
        Return 35
    EndIf
    If n == 62 || n == 63
        Return 36
    EndIf
    If n == 64
        Return 37
    EndIf
    If n == 65
        Return 38
    EndIf
    If n == 66
        Return 39
    EndIf
    If n == 67
        Return 40
    EndIf
    If n == 69 || n == 70
        Return 41
    EndIf
    If n == 71
        Return 42
    EndIf
    Return 0
EndFunction


Int Function Q30Value(Int n)
    If n == 1 || n == 3 || n == 5 || n == 6 || n == 9 || n == 10 || n == 11 || n == 13 || n == 14 || n == 16
        Return 1
    EndIf
    If n == 17 || n == 19 || n == 21 || n == 22 || n == 23 || n == 24 || n == 26 || n == 27 || n == 28 || n == 29
        Return 1
    EndIf
    If n == 31 || n == 32 || n == 33 || n == 35 || n == 37 || n == 38 || n == 40 || n == 41 || n == 43 || n == 44
        Return 1
    EndIf
    If n == 46 || n == 47 || n == 48 || n == 50 || n == 51 || n == 53 || n == 55 || n == 56 || n == 58 || n == 59
        Return 1
    EndIf
    If n == 60 || n == 62 || n == 63 || n == 64 || n == 65 || n == 66 || n == 67 || n == 69 || n == 71
        Return 1
    EndIf
    If n == 2 || n == 4 || n == 7 || n == 12 || n == 15 || n == 18 || n == 20 || n == 25 || n == 34 || n == 45
        Return 2
    EndIf
    If n == 49 || n == 52 || n == 54 || n == 61 || n == 70
        Return 2
    EndIf
    Return 0
EndFunction


Int Function Q30Next(Int n)
    If n == 1
        Return 2
    EndIf
    If n == 3 || n == 4
        Return 5
    EndIf
    If n == 6 || n == 7
        Return 8
    EndIf
    If n == 8
        Return 9
    EndIf
    If n == 10 || n == 11
        Return 12
    EndIf
    If n == 12
        Return 13
    EndIf
    If n == 15 || n == 16
        Return 17
    EndIf
    If n == 17
        Return 18
    EndIf
    If n == 18
        Return 19
    EndIf
    If n == 19
        Return 20
    EndIf
    If n == 22
        Return 23
    EndIf
    If n == 23
        Return 24
    EndIf
    If n == 25
        Return 26
    EndIf
    If n == 26
        Return 27
    EndIf
    If n == 32
        Return 33
    EndIf
    If n == 33
        Return 34
    EndIf
    If n == 35 || n == 36
        Return 37
    EndIf
    If n == 37
        Return 38
    EndIf
    If n == 39
        Return 40
    EndIf
    If n == 40
        Return 41
    EndIf
    If n == 43
        Return 44
    EndIf
    If n == 45
        Return 46
    EndIf
    If n == 54
        Return 55
    EndIf
    If n == 55
        Return 56
    EndIf
    If n == 56
        Return 57
    EndIf
    If n == 57
        Return 58
    EndIf
    If n == 69
        Return 70
    EndIf
    If n == 70
        Return 71
    EndIf
    If n == 72 || n == 73
        Return 74
    EndIf
    If n == 74
        Return 75
    EndIf
    If n == 75
        Return 76
    EndIf
    If n == 79 || n == 80
        Return 81
    EndIf
    If n == 84
        Return 85
    EndIf
    If n == 93 || n == 94
        Return 95
    EndIf
    If n == 95
        Return 96
    EndIf
    If n == 98 || n == 99
        Return 100
    EndIf
    If n == 100
        Return 101
    EndIf
    If n == 104
        Return 105
    EndIf
    If n == 108
        Return 109
    EndIf
    If n == 110 || n == 111
        Return 112
    EndIf
    If n == 112
        Return 113
    EndIf
    If n == 116
        Return 117
    EndIf
    If n == 120
        Return 121
    EndIf
    If n == 121
        Return 122
    EndIf
    Return 0
EndFunction


Int Function Q30AutoLead(Int n)
    If n == 1
        Return 3
    EndIf
    If n == 2
        Return 4
    EndIf
    If n == 3
        Return 6
    EndIf
    If n == 4
        Return 7
    EndIf
    If n == 6
        Return 10
    EndIf
    If n == 7
        Return 11
    EndIf
    If n == 8
        Return 14
    EndIf
    If n == 9
        Return 21
    EndIf
    If n == 11 || n == 14
        Return 28
    EndIf
    If n == 12 || n == 15
        Return 29
    EndIf
    If n == 13
        Return 25
    EndIf
    If n == 16
        Return 31
    EndIf
    If n == 17
        Return 32
    EndIf
    If n == 19
        Return 35
    EndIf
    If n == 20
        Return 36
    EndIf
    If n == 23
        Return 42
    EndIf
    If n == 24
        Return 43
    EndIf
    If n == 25
        Return 45
    EndIf
    If n == 26 || n == 27
        Return 47
    EndIf
    If n == 30
        Return 54
    EndIf
    If n == 33
        Return 62
    EndIf
    If n == 34
        Return 64
    EndIf
    If n == 36
        Return 63
    EndIf
    If n == 39
        Return 65
    EndIf
    If n == 42
        Return 68
    EndIf
    If n == 44
        Return 72
    EndIf
    If n == 45
        Return 73
    EndIf
    If n == 48
        Return 79
    EndIf
    If n == 49
        Return 80
    EndIf
    If n == 50
        Return 83
    EndIf
    If n == 51
        Return 86
    EndIf
    If n == 52
        Return 87
    EndIf
    If n == 53
        Return 89
    EndIf
    If n == 54
        Return 90
    EndIf
    If n == 56
        Return 97
    EndIf
    If n == 57 || n == 59
        Return 104
    EndIf
    If n == 58
        Return 102
    EndIf
    If n == 60
        Return 106
    EndIf
    If n == 61
        Return 107
    EndIf
    If n == 62 || n == 63
        Return 108
    EndIf
    If n == 68
        Return 120
    EndIf
    If n == 70
        Return 125
    EndIf
    Return 0
EndFunction


Int Function Q30Message(Int n)
    If n == 201
        Return 24833
    EndIf
    If n == 202
        Return 24834
    EndIf
    If n == 203
        Return 24835
    EndIf
    If n == 204
        Return 24836
    EndIf
    If n == 205
        Return 24837
    EndIf
    If n == 206
        Return 24838
    EndIf
    If n == 207
        Return 24839
    EndIf
    If n == 208
        Return 24840
    EndIf
    If n == 209
        Return 24841
    EndIf
    If n == 210
        Return 24842
    EndIf
    If n == 211
        Return 24843
    EndIf
    If n == 212
        Return 24844
    EndIf
    If n == 213
        Return 24845
    EndIf
    If n == 214
        Return 24846
    EndIf
    If n == 215
        Return 24847
    EndIf
    If n == 216
        Return 24848
    EndIf
    If n == 217
        Return 24849
    EndIf
    If n == 218
        Return 24850
    EndIf
    If n == 301
        Return 25089
    EndIf
    If n == 302
        Return 25090
    EndIf
    If n == 303
        Return 25091
    EndIf
    If n == 304
        Return 25092
    EndIf
    If n == 305
        Return 25093
    EndIf
    If n == 306
        Return 25094
    EndIf
    If n == 307
        Return 25095
    EndIf
    If n == 308
        Return 25096
    EndIf
    If n == 309
        Return 25097
    EndIf
    If n == 310
        Return 25098
    EndIf
    If n == 311
        Return 25099
    EndIf
    If n == 410
        Return 25354
    EndIf
    If n == 411
        Return 25355
    EndIf
    If n == 412
        Return 25356
    EndIf
    Return 0
EndFunction


Int Function Q30Page0(Int node, Int pos)
    If node == 1
        If pos == 1
            Return 1
        EndIf
        If pos == 2
            Return 2
        EndIf
    EndIf
    If node == 2
        If pos == 1
            If q30Values[1] != 1
                Return -1
            EndIf
            Return 3
        EndIf
        If pos == 2
            If q30Values[1] != 2
                Return -1
            EndIf
            Return 4
        EndIf
        If pos == 3
            Return 5
        EndIf
    EndIf
    If node == 3
        If pos == 1
            If q30Values[2] != 1
                Return -1
            EndIf
            Return 6
        EndIf
        If pos == 2
            If q30Values[2] != 2
                Return -1
            EndIf
            Return 7
        EndIf
        If pos == 3
            Return 8
        EndIf
        If pos == 4
            Return 9
        EndIf
        If pos == 5
            Return 201
        EndIf
    EndIf
    If node == 5
        If pos == 1
            If q30Values[4] != 1
                Return -1
            EndIf
            Return 10
        EndIf
        If pos == 2
            If q30Values[4] != 2
                Return -1
            EndIf
            Return 11
        EndIf
        If pos == 3
            Return 12
        EndIf
        If pos == 4
            Return 13
        EndIf
    EndIf
    If node == 6
        If pos == 1
            Return 14
        EndIf
        If pos == 2
            If q30Memory[1] == 2
                Return 16
            EndIf
            Return 15
        EndIf
        If pos == 3
            Return 17
        EndIf
        If pos == 4
            Return 18
        EndIf
        If pos == 5
            Return 19
        EndIf
        If pos == 6
            Return 20
        EndIf
    EndIf
    If node == 7
        If pos == 1
            Return 21
        EndIf
    EndIf
    If node == 8
        If pos == 1
            Return 202
        EndIf
        If pos == 2
            Return 22
        EndIf
        If pos == 3
            Return 23
        EndIf
        If pos == 4
            Return 24
        EndIf
    EndIf
    If node == 9
        If pos == 1
            Return 25
        EndIf
        If pos == 2
            Return 26
        EndIf
        If pos == 3
            Return 27
        EndIf
    EndIf
    If node == 10
        If pos == 1
            If q30Values[7] != 1
                Return -1
            EndIf
            Return 28
        EndIf
        If pos == 2
            If q30Values[7] != 2
                Return -1
            EndIf
            Return 29
        EndIf
        If pos == 3
            If q30Values[7] != 1
                Return -1
            EndIf
            Return 203
        EndIf
        If pos == 4
            If q30Values[7] != 2
                Return -1
            EndIf
            Return 204
        EndIf
        If pos == 5
            Return 30
        EndIf
    EndIf
    Return 0
EndFunction

Int Function Q30Page1(Int node, Int pos)
    If node == 11
        If pos == 1
            Return 31
        EndIf
    EndIf
    If node == 12
        If pos == 1
            Return 32
        EndIf
        If pos == 2
            Return 33
        EndIf
        If pos == 3
            Return 34
        EndIf
    EndIf
    If node == 13
        If pos == 1
            If q30Values[11] != 1
                Return -1
            EndIf
            Return 35
        EndIf
        If pos == 2
            If q30Values[11] != 2
                Return -1
            EndIf
            Return 36
        EndIf
        If pos == 3
            Return 37
        EndIf
        If pos == 4
            Return 38
        EndIf
    EndIf
    If node == 15
        If pos == 1
            Return 205
        EndIf
        If pos == 2
            Return 39
        EndIf
        If pos == 3
            Return 40
        EndIf
        If pos == 4
            Return 41
        EndIf
    EndIf
    If node == 16
        If pos == 1
            Return 42
        EndIf
    EndIf
    If node == 17
        If pos == 1
            Return 43
        EndIf
        If pos == 2
            Return 44
        EndIf
    EndIf
    If node == 18
        If pos == 1
            Return 45
        EndIf
        If pos == 2
            Return 46
        EndIf
    EndIf
    If node == 19
        If pos == 1
            Return 47
        EndIf
    EndIf
    If node == 20
        If pos == 1
            Return 206
        EndIf
        If pos == 2
            If q30Values[15] != 1
                Return -1
            EndIf
            Return 48
        EndIf
        If pos == 3
            If q30Values[15] != 2
                Return -1
            EndIf
            Return 49
        EndIf
        If pos == 4
            Return 207
        EndIf
        If pos == 5
            If q30Values[7] != 1
                Return -1
            EndIf
            Return 50
        EndIf
        If pos == 6
            If q30Values[7] != 2
                Return -1
            EndIf
            Return 51
        EndIf
    EndIf
    Return 0
EndFunction

Int Function Q30Page2(Int node, Int pos)
    If node == 21
        If pos == 1
            Return 208
        EndIf
        If pos == 2
            Return 52
        EndIf
        If pos == 3
            Return 209
        EndIf
        If pos == 4
            Return 53
        EndIf
    EndIf
    If node == 22
        If pos == 1
            Return 54
        EndIf
        If pos == 2
            Return 55
        EndIf
        If pos == 3
            Return 56
        EndIf
        If pos == 4
            Return 57
        EndIf
        If pos == 5
            Return 58
        EndIf
    EndIf
    If node == 23
        If pos == 1
            Return 59
        EndIf
    EndIf
    If node == 24
        If pos == 1
            If q30Memory[2] == 2
                Return 61
            EndIf
            Return 60
        EndIf
    EndIf
    If node == 25
        If pos == 1
            Return 62
        EndIf
    EndIf
    If node == 26
        If pos == 1
            Return 63
        EndIf
    EndIf
    If node == 27
        If pos == 1
            Return 64
        EndIf
    EndIf
    If node == 28
        If pos == 1
            Return 65
        EndIf
    EndIf
    If node == 29
        If pos == 1
            If q30Values[21] != 1
                Return -1
            EndIf
            Return 66
        EndIf
        If pos == 2
            If q30Values[21] != 2
                Return -1
            EndIf
            Return 67
        EndIf
        If pos == 3
            Return 210
        EndIf
    EndIf
    If node == 30
        If pos == 1
            Return 68
        EndIf
    EndIf
    Return 0
EndFunction

Int Function Q30Page3(Int node, Int pos)
    If node == 31
        If pos == 1
            Return 211
        EndIf
        If pos == 2
            Return 69
        EndIf
        If pos == 3
            Return 70
        EndIf
        If pos == 4
            Return 71
        EndIf
    EndIf
    If node == 32
        If pos == 1
            If q30Values[24] != 1
                Return -1
            EndIf
            Return 72
        EndIf
        If pos == 2
            If q30Values[24] != 2
                Return -1
            EndIf
            Return 73
        EndIf
        If pos == 3
            Return 74
        EndIf
        If pos == 4
            Return 75
        EndIf
        If pos == 5
            Return 76
        EndIf
    EndIf
    If node == 33
        If pos == 1
            Return 77
        EndIf
    EndIf
    If node == 34
        If pos == 1
            Return 410
        EndIf
        If pos == 2
            Return 78
        EndIf
    EndIf
    If node == 35
        If pos == 1
            If q30Values[27] != 1
                Return -1
            EndIf
            Return 79
        EndIf
        If pos == 2
            If q30Values[27] != 2
                Return -1
            EndIf
            Return 80
        EndIf
        If pos == 3
            Return 81
        EndIf
        If pos == 4
            Return 301
        EndIf
        If pos == 5
            Return 82
        EndIf
    EndIf
    If node == 36
        If pos == 1
            Return 83
        EndIf
        If pos == 2
            Return 302
        EndIf
        If pos == 3
            Return 84
        EndIf
        If pos == 4
            Return 85
        EndIf
        If pos == 5
            Return 303
        EndIf
        If pos == 6
            Return 304
        EndIf
    EndIf
    If node == 37
        If pos == 1
            If q30Values[29] != 1
                Return -1
            EndIf
            Return 86
        EndIf
        If pos == 2
            If q30Values[29] != 2
                Return -1
            EndIf
            Return 87
        EndIf
        If pos == 3
            Return 305
        EndIf
        If pos == 4
            Return 306
        EndIf
        If pos == 5
            Return 307
        EndIf
        If pos == 6
            Return 308
        EndIf
        If pos == 7
            Return 88
        EndIf
        If pos == 8
            Return 309
        EndIf
    EndIf
    If node == 38
        If pos == 1
            If q30Values[30] != 1
                Return -1
            EndIf
            Return 89
        EndIf
        If pos == 2
            If q30Values[30] != 2
                Return -1
            EndIf
            Return 90
        EndIf
        If pos == 3
            Return 310
        EndIf
        If pos == 4
            Return 91
        EndIf
        If pos == 5
            Return 311
        EndIf
        If pos == 6
            Return 92
        EndIf
    EndIf
    If node == 39
        If pos == 1
            Return 411
        EndIf
        If pos == 2
            If q30Values[24] != 1
                Return -1
            EndIf
            Return 93
        EndIf
        If pos == 3
            If q30Values[24] != 2
                Return -1
            EndIf
            Return 94
        EndIf
        If pos == 4
            Return 95
        EndIf
        If pos == 5
            Return 96
        EndIf
    EndIf
    If node == 40
        If pos == 1
            Return 97
        EndIf
        If pos == 2
            If q30Values[10] != 1
                Return -1
            EndIf
            Return 98
        EndIf
        If pos == 3
            If q30Values[10] != 2
                Return -1
            EndIf
            Return 99
        EndIf
        If pos == 4
            Return 100
        EndIf
        If pos == 5
            Return 101
        EndIf
    EndIf
    Return 0
EndFunction

Int Function Q30Page4(Int node, Int pos)
    If node == 41
        If pos == 1
            Return 102
        EndIf
        If pos == 2
            Return 212
        EndIf
        If pos == 3
            Return 103
        EndIf
    EndIf
    If node == 42
        If pos == 1
            Return 104
        EndIf
        If pos == 2
            Return 105
        EndIf
    EndIf
    If node == 43
        If pos == 1
            Return 106
        EndIf
        If pos == 2
            Return 213
        EndIf
        If pos == 3
            Return 208
        EndIf
    EndIf
    If node == 44
        If pos == 1
            Return 107
        EndIf
        If pos == 2
            Return 214
        EndIf
        If pos == 3
            Return 208
        EndIf
    EndIf
    If node == 45
        If pos == 1
            Return 108
        EndIf
        If pos == 2
            Return 109
        EndIf
        If pos == 3
            If q30Values[21] != 1
                Return -1
            EndIf
            Return 110
        EndIf
        If pos == 4
            If q30Values[21] != 2
                Return -1
            EndIf
            Return 111
        EndIf
        If pos == 5
            Return 112
        EndIf
        If pos == 6
            Return 113
        EndIf
    EndIf
    If node == 47
        If pos == 1
            If q30Values[35] != 1
                Return -1
            EndIf
            Return 215
        EndIf
        If pos == 2
            If q30Values[35] != 2
                Return -1
            EndIf
            Return 216
        EndIf
        If pos == 3
            If q30Values[35] != 1
                Return -1
            EndIf
            Return 114
        EndIf
        If pos == 4
            If q30Values[35] != 2
                Return -1
            EndIf
            Return 115
        EndIf
        If pos == 5
            Return 217
        EndIf
        If pos == 6
            Return 116
        EndIf
        If pos == 7
            Return 117
        EndIf
    EndIf
    If node == 48
        If pos == 1
            If q30Values[35] != 1
                Return -1
            EndIf
            Return 118
        EndIf
        If pos == 2
            If q30Values[35] != 2
                Return -1
            EndIf
            Return 119
        EndIf
    EndIf
    If node == 49
        If pos == 1
            Return 412
        EndIf
    EndIf
    If node == 50
        If pos == 1
            Return 120
        EndIf
        If pos == 2
            Return 121
        EndIf
        If pos == 3
            Return 122
        EndIf
    EndIf
    Return 0
EndFunction

Int Function Q30Page5(Int node, Int pos)
    If node == 51
        If pos == 1
            If q30Values[41] != 1
                Return -1
            EndIf
            If q30Memory[3] == 2
                Return 124
            EndIf
            Return 123
        EndIf
        If pos == 2
            If q30Values[41] != 2
                Return -1
            EndIf
            Return 125
        EndIf
        If pos == 3
            Return 218
        EndIf
    EndIf
    Return 0
EndFunction

Int Function Q30Lookup(Int node, Int pos)
    If node <= 10
        Return Q30Page0(node,pos)
    EndIf
    If node <= 20
        Return Q30Page1(node,pos)
    EndIf
    If node <= 30
        Return Q30Page2(node,pos)
    EndIf
    If node <= 40
        Return Q30Page3(node,pos)
    EndIf
    If node <= 50
        Return Q30Page4(node,pos)
    EndIf
    If node <= 60
        Return Q30Page5(node,pos)
    EndIf
    Return 0
EndFunction


Function Q30LabTick()
    If !q30Ready || q30Busy || q30Writing || line >= 0 || t9Focus || UI.IsMenuOpen("Dialogue Menu") || Utility.IsInMenuMode()
        Return
    EndIf
    GlobalVariable command = Game.GetFormFromFile(0x800,"NiveaQuestLab.esp") as GlobalVariable
    If !command || !command.GetValue()
        Return
    EndIf
    Int wanted = command.GetValue() as Int
    command.SetValue(0.0)
    If wanted == 99
        q30TestMode = False
        q30TestMemory = 0
    ElseIf wanted == 90
        q30TestMode = True
    ElseIf wanted == 91 || wanted == 92
        q30TestMemory = wanted - 90
    ElseIf wanted == 93 && q30Once[1]
        q30Post1 = Utility.GetCurrentGameTime() - 2.1
    ElseIf wanted == 94 && q30Once[8]
        q30Post2 = Utility.GetCurrentGameTime() - 2.1
    ElseIf wanted >= 1 && wanted <= 51 && !q30Node && !q30Quest.IsCompleted()
        q30Quest.Start()
        If q30Quest.IsRunning()
            q30TestMode = True
            Q30Seed(wanted)
            q30Node = wanted
            q30Seq = 1
            Q30Normalize()
            Q30Journal()
        EndIf
    EndIf
    Q30Publish()
EndFunction

Function Q30Fake(Int route)
    Int fieldNo = Q30Field(route)
    If fieldNo
        q30Values[fieldNo] = Q30Value(route)
    EndIf
    If Q30Stamp(route)
        q30Once[Q30Stamp(route)] = True
    EndIf
    q30Taken[Q30Source(route)] = route
    If route == 16
        q30Post1 = Utility.GetCurrentGameTime() - 2.1
    ElseIf route == 64
        q30Post2 = Utility.GetCurrentGameTime() - 2.1
    EndIf
EndFunction

Function Q30Seed(Int node)
    If node == 2
        Q30Seed(1)
        Q30Fake(1)
        Return
    EndIf
    If node == 3
        Q30Seed(2)
        Q30Fake(3)
        Return
    EndIf
    If node == 4
        Q30Seed(3)
        Q30Fake(5)
        Return
    EndIf
    If node == 5
        Q30Seed(4)
        Q30Fake(6)
        Return
    EndIf
    If node == 6
        Q30Seed(5)
        Q30Fake(8)
        Return
    EndIf
    If node == 7
        Q30Seed(6)
        Q30Fake(9)
        Return
    EndIf
    If node == 8
        Q30Seed(7)
        Q30Fake(10)
        Return
    EndIf
    If node == 9
        Q30Seed(8)
        Q30Fake(13)
        Return
    EndIf
    If node == 10
        Q30Seed(8)
        Q30Fake(11)
        Return
    EndIf
    If node == 11
        Q30Seed(10)
        Q30Fake(16)
        Return
    EndIf
    If node == 12
        Q30Seed(11)
        Q30Fake(17)
        Return
    EndIf
    If node == 13
        Q30Seed(12)
        Q30Fake(19)
        Return
    EndIf
    If node == 14
        Q30Seed(11)
        Q30Fake(18)
        Return
    EndIf
    If node == 15
        Q30Seed(14)
        Q30Fake(22)
        Return
    EndIf
    If node == 16
        Q30Seed(15)
        Q30Fake(23)
        Return
    EndIf
    If node == 17
        Q30Seed(16)
        Q30Fake(24)
        Return
    EndIf
    If node == 18
        Q30Seed(16)
        Q30Fake(25)
        Return
    EndIf
    If node == 19
        Q30Seed(17)
        Q30Fake(26)
        Return
    EndIf
    If node == 20
        Q30Seed(19)
        Q30Fake(28)
        Return
    EndIf
    If node == 21
        Q30Seed(20)
        Q30Fake(29)
        Return
    EndIf
    If node == 22
        Q30Seed(21)
        Q30Fake(30)
        Return
    EndIf
    If node == 23
        Q30Seed(22)
        Q30Fake(31)
        Return
    EndIf
    If node == 24
        Q30Seed(23)
        Q30Fake(32)
        Return
    EndIf
    If node == 25
        Q30Seed(24)
        Q30Fake(33)
        Return
    EndIf
    If node == 26
        Q30Seed(25)
        Q30Fake(36)
        Return
    EndIf
    If node == 27
        Q30Seed(24)
        Q30Fake(34)
        Return
    EndIf
    If node == 28
        Q30Seed(27)
        Q30Fake(39)
        Return
    EndIf
    If node == 29
        Q30Seed(25)
        Q30Fake(35)
        Return
    EndIf
    If node == 30
        Q30Seed(29)
        Q30Fake(42)
        Return
    EndIf
    If node == 31
        Q30Seed(29)
        Q30Fake(41)
        Return
    EndIf
    If node == 32
        Q30Seed(31)
        Q30Fake(44)
        Return
    EndIf
    If node == 33
        Q30Seed(32)
        Q30Fake(46)
        Return
    EndIf
    If node == 34
        Q30Seed(33)
        Q30Fake(47)
        Return
    EndIf
    If node == 35
        Q30Seed(34)
        Q30Fake(48)
        Return
    EndIf
    If node == 36
        Q30Seed(35)
        Q30Fake(50)
        Return
    EndIf
    If node == 37
        Q30Seed(36)
        Q30Fake(51)
        Return
    EndIf
    If node == 38
        Q30Seed(37)
        Q30Fake(53)
        Return
    EndIf
    If node == 39
        Q30Seed(38)
        Q30Fake(55)
        Return
    EndIf
    If node == 40
        Q30Seed(39)
        Q30Fake(56)
        Return
    EndIf
    If node == 41
        Q30Seed(40)
        Q30Fake(58)
        Return
    EndIf
    If node == 42
        Q30Seed(40)
        Q30Fake(57)
        Return
    EndIf
    If node == 43
        Q30Seed(42)
        Q30Fake(60)
        Return
    EndIf
    If node == 44
        Q30Seed(42)
        Q30Fake(61)
        Return
    EndIf
    If node == 45
        Q30Seed(43)
        Q30Fake(62)
        Return
    EndIf
    If node == 46
        Q30Seed(45)
        Q30Fake(64)
        Return
    EndIf
    If node == 47
        Q30Seed(46)
        Q30Fake(65)
        Return
    EndIf
    If node == 48
        Q30Seed(47)
        Q30Fake(66)
        Return
    EndIf
    If node == 49
        Q30Seed(48)
        Q30Fake(67)
        Return
    EndIf
    If node == 50
        Q30Seed(49)
        Q30Fake(68)
        Return
    EndIf
    If node == 51
        Q30Seed(50)
        Q30Fake(69)
        Return
    EndIf
EndFunction

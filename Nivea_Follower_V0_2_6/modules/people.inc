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
; FUNCTIONS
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

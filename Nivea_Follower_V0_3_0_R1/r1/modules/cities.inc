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

; FUNCTIONS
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

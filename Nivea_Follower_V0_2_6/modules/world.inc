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

; FUNCTIONS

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

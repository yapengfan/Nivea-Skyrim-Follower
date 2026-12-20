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
; FUNCTIONS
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

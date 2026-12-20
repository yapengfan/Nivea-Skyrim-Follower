Int a6MadeBefore
Bool a6SeenName
Int a6Result
Int a6ResultUntil
Int a6CraftStart
; FUNCTIONS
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

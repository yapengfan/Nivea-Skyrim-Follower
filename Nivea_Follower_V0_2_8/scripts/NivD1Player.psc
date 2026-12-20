Scriptname NivD1Player extends ReferenceAlias

Bool d6Firewood
Bool d2Listening
Function WoodFilter()
    If !d6Firewood
        AddInventoryEventFilter(Game.GetForm(0x6F993))
        d6Firewood = True
    EndIf
EndFunction

Event OnInit()
    WoodFilter()
    AddInventoryEventFilter(Game.GetForm(0x64B43))
    AddInventoryEventFilter(Game.GetForm(0x77E1C))
EndEvent

Event OnPlayerLoadGame()
    WoodFilter()
    NivD1Controller ctrl = GetOwningQuest() as NivD1Controller
    If ctrl
        ctrl.Restore()
    EndIf
EndEvent

Event OnObjectEquipped(Form item, ObjectReference ref)
    If item == Game.GetForm(0x64B43)
        (GetOwningQuest() as NivD1Controller).Witness(1)
    EndIf
EndEvent

Event OnItemRemoved(Form item, Int count, ObjectReference ref, ObjectReference dest)
    If d2Listening && item && count > 0
        (GetOwningQuest() as NivD1Controller).D2Give(item, count, ref, dest)
    EndIf
    If item == Game.GetForm(0x64B43) && !dest && !ref && count == 1
        (GetOwningQuest() as NivD1Controller).Witness(2)
    EndIf
EndEvent

Event OnItemAdded(Form item, Int count, ObjectReference ref, ObjectReference source)
    If d2Listening && item && count > 0
        (GetOwningQuest() as NivD1Controller).D2Loot(item, count, ref, source)
    EndIf
    If item == Game.GetForm(0x6F993) && !source && count > 0
        (GetOwningQuest() as NivD1Controller).WoodGained(count)
    EndIf
    If item == Game.GetForm(0x77E1C) && count > 0 && !source
        (GetOwningQuest() as NivD1Controller).Witness(3)
    EndIf
EndEvent

Event OnSit(ObjectReference bench)
    If bench
        (GetOwningQuest() as NivD1Controller).WorkStart(bench)
    EndIf
EndEvent

Event OnMagicEffectApply(ObjectReference akCaster, MagicEffect akEffect)
    If akCaster == Game.GetPlayer() && akEffect
        (GetOwningQuest() as NivD1Controller).WorldBlessing(akEffect)
    EndIf
EndEvent

Function D2Watch(Bool wide)
    If d2Listening == wide
        Return
    EndIf
    d2Listening = wide
    RemoveAllInventoryEventFilters()
    If !wide
        AddInventoryEventFilter(Game.GetForm(0x64B43))
        AddInventoryEventFilter(Game.GetForm(0x77E1C))
        AddInventoryEventFilter(Game.GetForm(0x6F993))
    EndIf
EndFunction

Event OnSpellCast(Form power)
    If d2Listening
        (GetOwningQuest() as NivD1Controller).D2Spell(power)
    EndIf
EndEvent

Event OnWardHit(ObjectReference caster, Spell incoming, Int status)
    If d2Listening && status == 1
        (GetOwningQuest() as NivD1Controller).D2Ward(caster, incoming)
    EndIf
EndEvent

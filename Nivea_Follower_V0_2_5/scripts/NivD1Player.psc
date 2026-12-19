Scriptname NivD1Player extends ReferenceAlias

Event OnInit()
    AddInventoryEventFilter(Game.GetForm(0x64B43))
    AddInventoryEventFilter(Game.GetForm(0x77E1C))
EndEvent

Event OnPlayerLoadGame()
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
    If item == Game.GetForm(0x64B43) && !dest && !ref && count == 1
        (GetOwningQuest() as NivD1Controller).Witness(2)
    EndIf
EndEvent

Event OnItemAdded(Form item, Int count, ObjectReference ref, ObjectReference source)
    If item == Game.GetForm(0x77E1C) && count > 0 && !source
        (GetOwningQuest() as NivD1Controller).Witness(3)
    EndIf
EndEvent

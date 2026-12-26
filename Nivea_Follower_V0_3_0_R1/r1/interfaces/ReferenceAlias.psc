Scriptname ReferenceAlias extends Alias
Event OnMagicEffectApply(ObjectReference arg0, MagicEffect arg1)
EndEvent
Event OnObjectEquipped(Form arg0, ObjectReference arg1)
EndEvent
Event OnSit(ObjectReference arg0)
EndEvent
Event OnPlayerLoadGame()
EndEvent
Event OnPlayerFastTravelEnd(Float arg0)
EndEvent
Event OnItemRemoved(Form arg0, Int arg1, ObjectReference arg2, ObjectReference arg3)
EndEvent
Function AddInventoryEventFilter(Form arg0) native
Event OnItemAdded(Form arg0, Int arg1, ObjectReference arg2, ObjectReference arg3)
EndEvent

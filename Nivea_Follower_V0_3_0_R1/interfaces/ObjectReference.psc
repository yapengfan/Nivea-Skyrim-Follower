Scriptname ObjectReference extends Form
Event OnItemAdded(Form arg0, Int arg1, ObjectReference arg2, ObjectReference arg3)
EndEvent
Scene Function GetCurrentScene() native
Event OnMagicEffectApply(ObjectReference arg0, MagicEffect arg1)
EndEvent
Function RemoveAllInventoryEventFilters() native
Float Function GetHeadingAngle(ObjectReference arg0) native
Function MoveTo(ObjectReference arg0, Float arg1, Float arg2, Float arg3, Bool arg4) native
Int Function GetItemCount(Form arg0) native
Float Function GetAngleZ() native
Float Function GetPositionY() native
ActorBase Function GetActorOwner() native
Int Function GetCurrentDestructionStage() native
Bool Function IsInLocation(location arg0) native
cell Function GetParentCell() native
Form[] Function GetContainerForms() native
Float Function GetAnimationVariableFloat(String arg0) native
Bool Function Is3DLoaded() native
ObjectReference Function PlaceAtMe(Form arg0, Int arg1, Bool arg2, Bool arg3) native
Int Function GetNumItems() native
Float Function getDistance(ObjectReference arg0) native
Float Function GetPositionZ() native
Bool Function IsActivationBlocked() native
Bool Function IsFurnitureInUse(Bool arg0) native
Function AddItem(Form arg0, Int arg1, Bool arg2) native
location Function GetCurrentLocation() native
Function Delete() native
Form Function GetNthForm(Int arg0) native
Event OnSpellCast(Form arg0)
EndEvent
Faction Function GetFactionOwner() native
Event OnItemRemoved(Form arg0, Int arg1, ObjectReference arg2, ObjectReference arg3)
EndEvent
Bool Function IsInInterior() native
Float Function GetPositionX() native
Event OnWardHit(ObjectReference arg0, Spell arg1, Int arg2)
EndEvent
Function DisableNoWait(Bool arg0) native
WorldSpace Function GetWorldSpace() native
Function AddInventoryEventFilter(Form arg0) native
Int Function GetOpenState() native
Bool Function IsDisabled() native
Bool Function IsInDialogueWithPlayer() native
Bool Function IsLocked() native
Bool Function IsDeleted() native
Form Function GetBaseObject() native

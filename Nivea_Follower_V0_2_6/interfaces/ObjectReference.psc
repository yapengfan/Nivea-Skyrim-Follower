Scriptname ObjectReference extends Form
Event OnItemAdded(Form arg0, Int arg1, ObjectReference arg2, ObjectReference arg3)
EndEvent
Scene Function GetCurrentScene() native
Event OnMagicEffectApply(ObjectReference arg0, MagicEffect arg1)
EndEvent
Float Function GetHeadingAngle(ObjectReference arg0) native
Int Function GetItemCount(Form arg0) native
Float Function GetAngleZ() native
Float Function GetPositionY() native
ActorBase Function GetActorOwner() native
Bool Function IsInLocation(location arg0) native
cell Function GetParentCell() native
Float Function GetAnimationVariableFloat(String arg0) native
Bool Function Is3DLoaded() native
Int Function GetNumItems() native
Float Function getDistance(ObjectReference arg0) native
Float Function GetPositionZ() native
Bool Function IsActivationBlocked() native
Bool Function IsFurnitureInUse(Bool arg0) native
location Function GetCurrentLocation() native
Form Function GetNthForm(Int arg0) native
Faction Function GetFactionOwner() native
Event OnItemRemoved(Form arg0, Int arg1, ObjectReference arg2, ObjectReference arg3)
EndEvent
Bool Function IsInInterior() native
Float Function GetPositionX() native
WorldSpace Function GetWorldSpace() native
Function AddInventoryEventFilter(Form arg0) native
Bool Function IsDisabled() native
Bool Function IsInDialogueWithPlayer() native
Bool Function IsLocked() native
Bool Function IsDeleted() native
Form Function GetBaseObject() native

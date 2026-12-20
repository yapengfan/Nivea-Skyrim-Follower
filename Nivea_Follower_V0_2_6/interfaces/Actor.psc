Scriptname Actor extends ObjectReference
Float Function GetActorValue(String arg0) native
ObjectReference Function GetFurnitureReference() native
Bool Function IsSwimming() native
Bool Function IsTrespassing() native
Int Function GetSitState() native
Bool Function IsSprinting() native
Bool Function IsArrested() native
Event OnPlayerLoadGame()
EndEvent
Bool Function IsInFaction(Faction arg0) native
Int Function GetFactionRank(Faction arg0) native
Event OnPlayerFastTravelEnd(Float arg0)
EndEvent
Form Function GetWornForm(Int arg0) native
Event OnObjectEquipped(Form arg0, ObjectReference arg1)
EndEvent
Bool Function HasLOS(ObjectReference arg0) native
Bool Function IsInCombat() native
Event OnSit(ObjectReference arg0)
EndEvent
Bool Function IsHostileToActor(Actor arg0) native
Int Function GetCombatState() native
Bool Function IsEquipped(Form arg0) native
Bool Function IsAlerted() native
Bool Function IsSneaking() native
Bool Function IsRunning() native
Bool Function HasSpell(Form arg0) native
Actor Function GetDialogueTarget() native
Bool Function IsPlayerTeammate() native
Int Function GetSleepState() native
Float Function GetBaseActorValue(String arg0) native
Bool Function IsWeaponDrawn() native
Bool Function IsDead() native
actorbase Function GetActorBase() native

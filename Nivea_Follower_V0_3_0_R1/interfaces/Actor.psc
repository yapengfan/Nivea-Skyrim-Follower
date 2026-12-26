Scriptname Actor extends ObjectReference
Bool Function IsIntimidated() native
Float Function GetActorValue(String arg0) native
Function RemoveFromFaction(Faction arg0) native
ObjectReference Function GetFurnitureReference() native
Bool Function IsSwimming() native
Bool Function IsTrespassing() native
Int Function GetSitState() native
Bool Function IsSprinting() native
Bool Function IsArrested() native
Event OnPlayerLoadGame()
EndEvent
Float Function GetActorValuePercentage(String arg0) native
Bool Function IsInFaction(Faction arg0) native
Int Function GetFactionRank(Faction arg0) native
Event OnPlayerFastTravelEnd(Float arg0)
EndEvent
Form Function GetWornForm(Int arg0) native
Event OnObjectEquipped(Form arg0, ObjectReference arg1)
EndEvent
Bool Function IsOnMount() native
Bool Function HasLOS(ObjectReference arg0) native
Float Function GetLightLevel() native
Bool Function IsInCombat() native
Bool Function IsChild() native
Bool Function IsGuard() native
Event OnSit(ObjectReference arg0)
EndEvent
Bool Function IsHostileToActor(Actor arg0) native
Int Function GetCombatState() native
Bool Function IsEquipped(Form arg0) native
Bool Function IsBleedingOut() native
Actor Function GetKiller() native
Weapon Function GetEquippedWeapon(Bool arg0) native
Bool Function HasMagicEffect(MagicEffect arg0) native
Bool Function IsAlerted() native
Bool Function IsSneaking() native
Bool Function IsRunning() native
Bool Function HasSpell(Form arg0) native
Spell Function GetEquippedSpell(Int arg0) native
Int Function GetRelationshipRank(Actor arg0) native
Actor Function GetDialogueTarget() native
Bool Function IsPlayerTeammate() native
Int Function GetSleepState() native
Float Function GetBaseActorValue(String arg0) native
Bool Function IsWeaponDrawn() native
Bool Function IsDead() native
Bool Function IsBribed() native
Function AddToFaction(Faction arg0) native
actorbase Function GetActorBase() native

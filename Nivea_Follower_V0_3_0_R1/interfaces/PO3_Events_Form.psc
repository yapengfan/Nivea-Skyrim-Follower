Scriptname PO3_Events_Form
Function RegisterForDragonSoulGained(Form arg0) global native
Function RegisterForShoutAttack(Form arg0) global native
Function RegisterForOnPlayerFastTravelEnd(Form arg0) global native
Function RegisterForBookRead(Form arg0) global native
Function RegisterForItemCrafted(Form arg0) global native
Function RegisterForItemHarvested(Form arg0) global native
Function RegisterForQuestStage(Form arg0, Quest arg1) global native
Event OnPlayerShoutAttack(Shout arg0)
EndEvent
Event OnDragonSoulGained(Float arg0)
EndEvent
Event OnBookRead(Book arg0)
EndEvent
Event OnQuestStageChange(Quest arg0, Int arg1)
EndEvent
Event OnPlayerFastTravelEnd(Float arg0)
EndEvent
Event OnItemCrafted(ObjectReference arg0, Location arg1, Form arg2)
EndEvent
Event OnItemHarvested(Form arg0)
EndEvent

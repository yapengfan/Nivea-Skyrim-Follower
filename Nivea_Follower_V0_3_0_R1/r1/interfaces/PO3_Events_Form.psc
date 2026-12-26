Scriptname PO3_Events_Form
Function RegisterForOnPlayerFastTravelEnd(Form arg0) global native
Function RegisterForBookRead(Form arg0) global native
Function RegisterForItemCrafted(Form arg0) global native
Function RegisterForItemHarvested(Form arg0) global native
Event OnBookRead(Book arg0)
EndEvent
Event OnPlayerFastTravelEnd(Float arg0)
EndEvent
Event OnItemCrafted(ObjectReference arg0, Location arg1, Form arg2)
EndEvent
Event OnItemHarvested(Form arg0)
EndEvent

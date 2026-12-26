Scriptname NivT9I021 Extends TopicInfo

Function Fragment_0(ObjectReference who)
    NivD1Controller ctrl = Game.GetFormFromFile(0xC00, "NiveaFollower.esp") As NivD1Controller
    If ctrl
        ctrl.T9Begin(21, who, 5.99075)
    EndIf
EndFunction

Function Fragment_1(ObjectReference who)
    NivD1Controller ctrl = Game.GetFormFromFile(0xC00, "NiveaFollower.esp") As NivD1Controller
    If ctrl
        ctrl.T9End(21, who)
    EndIf
EndFunction

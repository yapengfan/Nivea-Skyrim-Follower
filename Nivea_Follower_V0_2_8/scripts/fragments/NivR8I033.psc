Scriptname NivR8I033 Extends TopicInfo

Function Fragment_0(ObjectReference who)
    NivD1Controller ctrl = Game.GetFormFromFile(0xC00, "NiveaFollower.esp") As NivD1Controller
    If ctrl
        ctrl.R8Begin(33, who)
    EndIf
EndFunction

Function Fragment_1(ObjectReference who)
    NivD1Controller ctrl = Game.GetFormFromFile(0xC00, "NiveaFollower.esp") As NivD1Controller
    If ctrl
        ctrl.R8End(33, who, 5.15483)
    EndIf
EndFunction

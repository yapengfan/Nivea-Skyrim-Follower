Scriptname NivR8I002 Extends TopicInfo

Function Fragment_0(ObjectReference who)
    NivD1Controller ctrl = Game.GetFormFromFile(0xC00, "NiveaFollower.esp") As NivD1Controller
    If ctrl
        ctrl.R8Begin(2, who)
    EndIf
EndFunction

Function Fragment_1(ObjectReference who)
    NivD1Controller ctrl = Game.GetFormFromFile(0xC00, "NiveaFollower.esp") As NivD1Controller
    If ctrl
        ctrl.R8End(2, who, 5.75855)
    EndIf
EndFunction

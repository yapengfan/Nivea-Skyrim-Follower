Scriptname NivR8I009 Extends TopicInfo

Function Fragment_0(ObjectReference who)
    NivD1Controller ctrl = Game.GetFormFromFile(0xC00, "NiveaFollower.esp") As NivD1Controller
    If ctrl
        ctrl.R8Begin(9, who)
    EndIf
EndFunction

Function Fragment_1(ObjectReference who)
    NivD1Controller ctrl = Game.GetFormFromFile(0xC00, "NiveaFollower.esp") As NivD1Controller
    If ctrl
        ctrl.R8End(9, who, 7.01243)
    EndIf
EndFunction

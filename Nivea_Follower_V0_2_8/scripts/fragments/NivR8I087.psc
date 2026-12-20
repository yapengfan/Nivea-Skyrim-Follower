Scriptname NivR8I087 Extends TopicInfo

Function Fragment_0(ObjectReference who)
    NivD1Controller ctrl = Game.GetFormFromFile(0xC00, "NiveaFollower.esp") As NivD1Controller
    If ctrl
        ctrl.R8Begin(87, who)
    EndIf
EndFunction

Function Fragment_1(ObjectReference who)
    NivD1Controller ctrl = Game.GetFormFromFile(0xC00, "NiveaFollower.esp") As NivD1Controller
    If ctrl
        ctrl.R8End(87, who, 5.89787)
    EndIf
EndFunction

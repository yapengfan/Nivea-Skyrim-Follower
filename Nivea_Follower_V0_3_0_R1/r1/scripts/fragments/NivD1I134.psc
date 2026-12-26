Scriptname NivD1I134 Extends TopicInfo

Function Fragment_0(ObjectReference who)
  NivD1Controller ctrl = Game.GetFormFromFile(0xC00, "NiveaFollower.esp") As NivD1Controller
  If ctrl
    ctrl.BeginLine(134, who)
  EndIf
EndFunction

Function Fragment_1(ObjectReference who)
  NivD1Controller ctrl = Game.GetFormFromFile(0xC00, "NiveaFollower.esp") As NivD1Controller
  If ctrl
    ctrl.EndLine(134, who, 4.8297)
  EndIf
EndFunction

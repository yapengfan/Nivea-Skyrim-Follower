Scriptname NivD1I002 Extends TopicInfo

Function Fragment_0(ObjectReference who)
  NivD1Controller ctrl = Game.GetFormFromFile(0xC00, "NiveaFollower.esp") As NivD1Controller
  If ctrl
    ctrl.BeginLine(2, who)
  EndIf
EndFunction

Function Fragment_1(ObjectReference who)
  NivD1Controller ctrl = Game.GetFormFromFile(0xC00, "NiveaFollower.esp") As NivD1Controller
  If ctrl
    ctrl.EndLine(2, who, 3.2508)
  EndIf
EndFunction

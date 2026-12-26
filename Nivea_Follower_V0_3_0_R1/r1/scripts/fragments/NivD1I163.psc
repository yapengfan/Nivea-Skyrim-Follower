Scriptname NivD1I163 Extends TopicInfo

Function Fragment_0(ObjectReference who)
  NivD1Controller ctrl = Game.GetFormFromFile(0xC00, "NiveaFollower.esp") As NivD1Controller
  If ctrl
    ctrl.BeginLine(163, who)
  EndIf
EndFunction

Function Fragment_1(ObjectReference who)
  NivD1Controller ctrl = Game.GetFormFromFile(0xC00, "NiveaFollower.esp") As NivD1Controller
  If ctrl
    ctrl.EndLine(163, who, 4.4582)
  EndIf
EndFunction

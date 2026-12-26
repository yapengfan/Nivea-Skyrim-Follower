Scriptname NivD1I096 Extends TopicInfo

Function Fragment_0(ObjectReference who)
  NivD1Controller ctrl = Game.GetFormFromFile(0xC00, "NiveaFollower.esp") As NivD1Controller
  If ctrl
    ctrl.BeginLine(96, who)
  EndIf
EndFunction

Function Fragment_1(ObjectReference who)
  NivD1Controller ctrl = Game.GetFormFromFile(0xC00, "NiveaFollower.esp") As NivD1Controller
  If ctrl
    ctrl.EndLine(96, who, 6.2229)
  EndIf
EndFunction

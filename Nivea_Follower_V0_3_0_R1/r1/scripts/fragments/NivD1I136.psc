Scriptname NivD1I136 Extends TopicInfo

Function Fragment_0(ObjectReference who)
  NivD1Controller ctrl = Game.GetFormFromFile(0xC00, "NiveaFollower.esp") As NivD1Controller
  If ctrl
    ctrl.BeginLine(136, who)
  EndIf
EndFunction

Function Fragment_1(ObjectReference who)
  NivD1Controller ctrl = Game.GetFormFromFile(0xC00, "NiveaFollower.esp") As NivD1Controller
  If ctrl
    ctrl.EndLine(136, who, 3.5759)
  EndIf
EndFunction

Int labTarget
Int labThrough
; FUNCTIONS
; Disposable QA saves only. Never emitted in the main package.
Bool Function LabMatch(Int n)
    Return labTarget > 0 && clock < labThrough && (n == labTarget || ParentLine(n) == labTarget || ParentLine(labTarget) == n)
EndFunction

Function LabTick()
    GlobalVariable stageMode = Game.GetFormFromFile(0x800, "NiveaD1Lab.esp") as GlobalVariable
    GlobalVariable selection = Game.GetFormFromFile(0x801, "NiveaD1Lab.esp") as GlobalVariable
    If !stageMode || !selection || line >= 0 || UI.IsMenuOpen("Dialogue Menu")
        Return
    EndIf
    Int mode = stageMode.GetValue() as Int
    If mode >= 1 && mode <= 3
        b6Level = mode
        b6StageDisplay.SetValue(mode as Float)
    EndIf
    Int choose = selection.GetValue() as Int
    If choose != 0
        selection.SetValue(0.0)
        ClearWindow()
        labTarget = 0
        If choose >= 1 && choose <= 174
            labTarget = choose
            labThrough = clock + 180
        EndIf
    EndIf
    If !labTarget || clock >= labThrough
        labTarget = 0
        Return
    EndIf
    Int rootSlot = ParentLine(labTarget)
    If FriendLine(labTarget) && b6Level < 2
        Return
    EndIf
    If ManualLine(labTarget)
        If Near() && Calm(hero) && Calm(niv)
            If labTarget == 2 || labTarget == 8 || labTarget == 10
                chat.SetValue(labTarget as Float)
            Else
                greeting.SetValue(labTarget as Float)
            EndIf
        EndIf
    ElseIf Safe() && !Music()
        context = hero.GetParentCell()
        request = 0
        bark.SetValue(0.0)
        If rootSlot
            Stamp(rootSlot, Today())
            opened = rootSlot
            until = labThrough
        ElseIf opened != labTarget
            opened = 0
            reply.SetValue(0.0)
            request = labTarget
            nextBark = 0
            expires = labThrough
        EndIf
        Refresh()
    EndIf
EndFunction

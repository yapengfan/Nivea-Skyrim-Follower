 ; FUNCTIONS
Event OnUpdate()
    If !ready || working
        Return
    EndIf
    working = True
    If !Utility.IsInMenuMode()
        clock += tickStep
    EndIf
    If line >= 0
        If !Near() || !Calm(hero) || !Calm(niv) || UI.IsMenuOpen("Book Menu")
            interrupted = True
        EndIf
        If clock >= timeout
            line = -1
            ClearWindow()
        EndIf
    EndIf
    If !Member()
        If wasMember
            d6Away = Today()
            wasMember = False
            ClearWindow()
            ResetEvidence()
            DailyClear()
            CitiesClear()
            WorldClear()
            PeopleClear()
            BondBreak()
            greeting.SetValue(0.0)
            chat.SetValue(0.0)
        EndIf
    Else
        If !wasMember
            If d6Away > 0 && Today() - d6Away >= 3
                d6Miss = True
            EndIf
            BondSync()
        EndIf
        wasMember = True
        Manual()
        If Near() && niv.GetActorValue("WaitingForPlayer") < 0.5
            seen = clock
            PeopleTick()
            Observe()
            DailyWalk()
            ActivityTick()
            If clock >= d6NextSample
                d6NextSample = clock + 4
                CitiesTick()
                WorldTick()
                DailyRest()
            EndIf
            Refresh()
        Else
            ClearWindow()
            sneak = 0
            togetherSwimming = False
            If clock - seen > 15 && lastCell
                Int oldWait = waitingSince
                ResetEvidence()
                waitingSince = oldWait
                DailyClear()
                CitiesClear()
                WorldClear()
                PeopleClear()
            EndIf
        EndIf
        BondTick()
        ; LAB_TICK
    EndIf
    If clock < nextBark || line >= 0 || request || opened || (wasMember && (!Safe() || Music()))
        quiet.SetValue(1.0)
    Else
        quiet.SetValue(0.0)
    EndIf
    working = False
    If wasMember
        RegisterForSingleUpdate(tickStep as Float)
    Else
        RegisterForSingleUpdate(4.0)
    EndIf
EndEvent

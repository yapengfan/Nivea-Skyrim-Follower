Bool q30TestMode
Int q30TestMemory
; FUNCTIONS
Function Q30LabTick()
    If !q30Ready || q30Busy || q30Writing || line >= 0 || t9Focus || UI.IsMenuOpen("Dialogue Menu") || Utility.IsInMenuMode()
        Return
    EndIf
    GlobalVariable command = Game.GetFormFromFile(0x800,"NiveaQuestLab.esp") as GlobalVariable
    If !command || !command.GetValue()
        Return
    EndIf
    Int wanted = command.GetValue() as Int
    command.SetValue(0.0)
    If wanted == 99
        q30TestMode = False
        q30TestMemory = 0
    ElseIf wanted == 90
        q30TestMode = True
    ElseIf wanted == 91 || wanted == 92
        q30TestMemory = wanted - 90
    ElseIf wanted == 93 && q30Once[1]
        q30Post1 = Utility.GetCurrentGameTime() - 2.1
    ElseIf wanted == 94 && q30Once[8]
        q30Post2 = Utility.GetCurrentGameTime() - 2.1
    ElseIf wanted >= 1 && wanted <= 51 && !q30Node && !q30Quest.IsCompleted()
        q30Quest.Start()
        If q30Quest.IsRunning()
            q30TestMode = True
            Q30Seed(wanted)
            q30Node = wanted
            q30Seq = 1
            Q30Normalize()
            Q30Journal()
        EndIf
    EndIf
    Q30Publish()
EndFunction

Function Q30Fake(Int route)
    Int fieldNo = Q30Field(route)
    If fieldNo
        q30Values[fieldNo] = Q30Value(route)
    EndIf
    If Q30Stamp(route)
        q30Once[Q30Stamp(route)] = True
    EndIf
    q30Taken[Q30Source(route)] = route
    If route == 16
        q30Post1 = Utility.GetCurrentGameTime() - 2.1
    ElseIf route == 64
        q30Post2 = Utility.GetCurrentGameTime() - 2.1
    EndIf
EndFunction

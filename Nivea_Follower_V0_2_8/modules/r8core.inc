Int r8Version
Int r8Node
Int r8Origin
Int r8Date
Int r8Plan
Int r8PlanVersion
Int r8Nick
Int r8Promise
Bool r8Accepted
Bool r8Friends
Bool r8NoPrompt
Bool r8Legacy
Int r8Authority
Int r8Wedding
Int r8Booking
Int r8Whispered
Int r8FreeSince
Int r8Failure
Int r8Epoch
Int r8Session
Int r8Recent
Int r8D2Session
Int r8Side
Int r8SideUntil
Cell r8SideCell
Int[] r8Heard
Int[] r8Edges
GlobalVariable[] r8Gates
Int[] r8Live
Int r8Count
Int r8Turn
Int r8Token
Int r8Active
Bool r8Busy
Bool r8Ready
Int r8Idle
Int r8LastCall
Int r8LastSession
; FUNCTIONS
Function R8Init()
    r8Ready = False
    r8Busy = False
    r8Version = 1
    If !r8Heard
        r8Heard = new Int[101]
        r8Edges = new Int[118]
    EndIf
    If !r8Gates
        r8Gates = new GlobalVariable[114]
        r8Live = new Int[32]
    EndIf
    r8Active = 0
    r8FreeSince = 0
    r8Recent = 0
    r8D2Session = -1
    r8Session += 1
    r8Epoch += 1
    R8Hide()
    R8ClearSide()
    N8Init()
    R8SceneInit()
    r8Ready = True
    R8Sync()
EndFunction

Bool Function R8WeddingVisit()
    If R8Spouse() && !r8Legacy && (r8Node == 29 || (r8Node >= 32 && r8Node <= 35))
        Return True
    EndIf
    Return r8Accepted && !r8Wedding && ((r8Node == 28 && r8Authority == 2) || ((r8Node == 30 || r8Node == 31 || r8Node == 26) && (r8Authority == 4 || r8Authority == 1)))
EndFunction

Bool Function R8Spouse()
    Return r8Authority == 3 && r8Wedding > 0
EndFunction

Bool Function R8Pair()
    Return R8Spouse() || (r8Accepted && !r8Friends && !r8Wedding && r8Authority != 0 && r8Authority != 5)
EndFunction

Bool Function R8Engaged()
    Return !r8Friends && r8Accepted && !r8Wedding && (r8Node == 24 || r8Node == 26 || r8Node == 27 || r8Node == 28)
EndFunction

Bool Function R8Planning()
    Return r8Node == 26 && R8Engaged()
EndFunction

Function R8ClearSide()
    r8Side = 0
    r8SideCell = None
    r8SideUntil = 0
EndFunction

Function R8Sync()
    If !r8Ready
        Return
    EndIf
    N8Sync()
    Int result = N8Status()
    If r8Authority != result
        r8Epoch += 1
        r8Authority = result
        R8ClearSide()
        R8Hide()
    EndIf
    If result == 1 && r8Node == 28 && !r8Wedding
        ; A cancelled booking may have been released without a witnessed failure.
        ; Only a stable, positively free status can unfreeze it. Do not invent a reason.
        If r8FreeSince == 0
            r8FreeSince = clock + 1
        ElseIf clock >= r8FreeSince + 45
            r8FreeSince = 0
            r8Epoch += 1
            If r8Accepted
                r8Node = 25
                r8NoPrompt = True
            ElseIf r8Friends
                r8Node = 8
            Else
                r8Node = 0
            EndIf
        EndIf
    Else
        r8FreeSince = 0
    EndIf
    If result == 3 && !r8Wedding
        r8Wedding = Today()
        r8Legacy = !r8Origin || !r8Accepted || r8Friends || !r8Booking
        If r8Legacy
            ; A pre-existing spouse gets current daily life only.
            r8Node = 36
        Else
            r8Node = 29
        EndIf
        R8Engine(59)
    ElseIf result == 2 && !r8Wedding && r8Node != 28
        r8Booking += 1
        r8Node = 28
        r8Failure = 0
        R8Engine(58)
    ElseIf result == 4 && r8Node == 28 && !r8Wedding
        r8Node = 30
        If N8MissKnown()
            r8Failure = 60
        Else
            r8Failure = 61
        EndIf
        R8Engine(r8Failure)
    EndIf
EndFunction

Function R8Engine(Int n)
    r8Edges[n] = Today()
    r8Epoch += 1
    R8ClearSide()
    R8SceneCommit(n)
EndFunction

Int Function R8Entry()
    If opened || d2TalkSlot == 211 || line == 1211
        Return 0
    EndIf
    Int a = D2Heard(212)
    Int b = D2Heard(213)
    If !D2Heard(211) || (a && b) || (!a && !b)
        Return 8
    ElseIf a
        If r8Recent == 212
            Return 3
        EndIf
        Return 1
    ElseIf r8Recent == 213
        Return 5
    ElseIf Today() > b
        Return 2
    EndIf
    Return 0
EndFunction

Bool Function R8Common()
    If !r8Ready || !d2Ready || opened || r8Authority == 0 || r8Authority == 5 || (r8Wedding && !R8Spouse())
        Return False
    EndIf
    If R8Spouse()
        Return !N8Settling()
    EndIf
    If r8Friends || b6Level < 3 || (!Together() && !R8WeddingVisit()) || (r8Node == 28 && r8Authority != 2)
        Return False
    EndIf
    Return r8Authority == 1 || (r8Authority == 2 && r8Node == 28) || (r8Authority == 4 && r8Accepted)
EndFunction

Bool Function R8Guard(Int n)
    If R8Start(n)
        Return r8Authority == 1 && R8Entry() == n
    ElseIf n == 21
        Return r8Nick != 2
    ElseIf n == 64
        Return N8CanRetry()
    ElseIf n == 62 || n == 63
        Return r8Failure == n - 2
    ElseIf (n >= 45 && n <= 47) || n == 50 || (n >= 52 && n <= 57) || n == 65
        Return r8Authority == 1 && (n != 45 || !r8NoPrompt)
    ElseIf n >= 66 && n <= 74
        Return R8Spouse() && !r8Legacy && (n < 72 || r8Origin == n - 71)
    ElseIf n == 75
        Return r8Authority == 2 && r8Whispered != r8Booking
    ElseIf n >= 76
        If !R8Pair() || (n >= 96 && !R8Spouse())
            Return False
        EndIf
        If n == 76
            Return r8Nick == 0
        ElseIf n == 79
            Return r8Nick == 2
        ElseIf n == 80 || n == 111 || n == 113
            Return r8Nick == 1
        ElseIf n == 91
            Return r8Date == 34
        ElseIf n == 92
            Return r8Date == 37
        ElseIf n == 93
            Return r8Date == 41
        ElseIf n == 94
            Return D2Heard(193) > 0
        ElseIf n == 95
            Return D2Heard(174) > 0
        ElseIf n == 109
            Return r8Promise == 2
        ElseIf n == 110
            Return r8Promise == 1
        ElseIf n == 112
            Return N8Ring()
        EndIf
    EndIf
    Return True
EndFunction

Bool Function R8SideValid()
    Return r8Side && clock < r8SideUntil && r8SideCell == hero.GetParentCell() && R8Guard(r8Side) && R8Scene(r8Side)
EndFunction

Bool Function R8Allowed(Int n)
    If n < 1 || n > 113 || (n >= 58 && n <= 61)
        Return False
    EndIf
    If n > 75 && !Together() && (!R8Spouse() || !N8Home())
        Return False
    EndIf
    Int sourceEdge = R8Parent(n)
    If sourceEdge
        If !r8Side
            ; Reoffer only the two uncommitted answers in a renewed matching scene.
            ; Do not replay the one-shot opener or reuse an expired event token.
            Return r8Edges[sourceEdge] > 0 && !r8Edges[sourceEdge + 1] && !r8Edges[sourceEdge + 2] && R8Guard(sourceEdge) && R8Scene(sourceEdge)
        EndIf
        Return r8Side == sourceEdge && R8SideValid() && R8Scene(n)
    ElseIf r8Side || (n <= 74 && r8Node != R8From(n))
        Return False
    EndIf
    If n > 74 && n != 75 && !R8Pair()
        Return False
    EndIf
    If n > 74 && R8Once(n) && r8Edges[n] > 0
        Return False
    EndIf
    If n == 113 && r8Edges[n] && (Today() - r8Edges[n] < tuneRepeat || lastAuto == n + 2000)
        Return False
    EndIf
    If n >= 33 && n <= 41 && r8Plan != 24 + (n - 33) / 3
        Return False
    EndIf
    If n == 81 && r8LastCall == n && r8LastSession == r8Session
        Return False
    EndIf
    Return R8Guard(n) && R8Scene(n)
EndFunction

Function R8Mark(Int n)
    r8Edges[n] = Today()
    r8Heard[R8Ordinal(n)] = Today()
    r8LastCall = n
    r8LastSession = r8Session
    If n <= 74
        If r8Node == 0
            If n == 1 || n == 3
                r8Origin = 1
            ElseIf n == 2 || n == 5
                r8Origin = 2
            Else
                r8Origin = 3
            EndIf
        EndIf
        r8Node = R8To(n)
        If r8Node == 6
            r8Accepted = True
        ElseIf r8Node == 8
            r8Friends = True
            r8Accepted = False
        ElseIf n >= 24 && n <= 26
            r8Plan = n
            r8PlanVersion += 1
        ElseIf n >= 27 && n <= 32
            r8Plan = 0
            r8PlanVersion += 1
        ElseIf r8Node == 19
            r8Date = n
            r8Plan = 0
        ElseIf r8Node == 25
            r8NoPrompt = True
        ElseIf n == 70 || n == 71
            r8Promise = n - 69
        EndIf
    ElseIf R8Opener(n)
        r8Side = n
        r8SideCell = hero.GetParentCell()
        r8SideUntil = clock + 90
    Else
        R8ClearSide()
    EndIf
    If n == 75
        r8Whispered = r8Booking
    ElseIf n == 77 || n == 79
        r8Nick = 1
    ElseIf n == 78 || n == 80
        r8Nick = 2
    EndIf
    r8Epoch += 1
    R8SceneCommit(n)
    N8Sync()
EndFunction

Function R8Hide()
    While r8Count > 0
        r8Count -= 1
        Int n = r8Live[r8Count]
        If r8Gates[n]
            r8Gates[n].SetValue(0.0)
        EndIf
    EndWhile
    r8Idle = 0
EndFunction

Function R8Show(Int n)
    If R8Opener(n) && r8Edges[n]
        If !r8Edges[n + 1] && !r8Edges[n + 2]
            R8Show(n + 1)
            R8Show(n + 2)
        EndIf
        Return
    EndIf
    Bool idle = R8Automatic(n)
    If idle && (r8Idle || clock < nextBark || request || d2TalkSlot || UI.IsMenuOpen("Dialogue Menu") || Utility.IsInMenuMode() || Game.GetDialogueTarget())
        Return
    EndIf
    If !R8Allowed(n)
        Return
    EndIf
    If !r8Gates[n]
        r8Gates[n] = Game.GetFormFromFile(0x3300 + n, "NiveaFollower.esp") as GlobalVariable
    EndIf
    If r8Gates[n] && r8Count < r8Live.Length
        r8Live[r8Count] = n
        r8Count += 1
        If idle
            r8Idle = n
            quiet.SetValue(1.0)
        EndIf
        r8Gates[n].SetValue(1.0)
    EndIf
EndFunction

Function R8Publish()
    If r8Busy || !r8Ready
        Return
    EndIf
    r8Busy = True
    Int before = r8Epoch
    R8Hide()
    If line < 0 && R8Common() && R8Private()
        If r8Side && !R8SideValid()
            R8ClearSide()
        EndIf
        R8Candidates()
    EndIf
    If before != r8Epoch || line >= 0
        R8Hide()
    EndIf
    r8Busy = False
EndFunction

Function R8Tick()
    If !r8Ready
        Return
    EndIf
    If b6Level < 3 && !r8Wedding && !r8Accepted && !niv.Is3DLoaded()
        Return
    EndIf
    R8Sync()
    If !S8Present()
        R8Hide()
        R8ClearSide()
        R8SceneAway()
        Return
    EndIf
    If R8Spouse() || b6Level >= 3
        R8SceneTick()
        If !UI.IsMenuOpen("Dialogue Menu")
            R8Publish()
        EndIf
    EndIf
EndFunction

Function R8Menu(String menu, Bool begin)
    If !r8Ready
        Return
    EndIf
    R8SceneMenu(menu, begin)
    If menu == "Dialogue Menu"
        If !begin
            r8Recent = 0
            r8Session += 1
            If r8Active
                interrupted = True
            EndIf
        EndIf
        R8Sync()
        R8Publish()
    ElseIf begin
        R8Hide()
    EndIf
EndFunction

Function R8Begin(Int n, ObjectReference who)
    If !r8Ready || who != niv || line >= 0 || !r8Gates[n] || !r8Gates[n].GetValue()
        Return
    EndIf
    Float began = Utility.GetCurrentRealTime()
    R8Sync()
    If !R8Common() || !R8Private() || !R8Allowed(n) || (R8Automatic(n) && (r8Idle != n || clock < nextBark || request))
        R8Hide()
        Return
    EndIf
    If line >= 0
        Return
    EndIf
    r8Active = n
    r8Token = r8Epoch
    r8Turn = r8Session
    line = 2000 + n
    startTime = began
    timeout = clock + 25
    interrupted = False
    R8Hide()
    ClearWindow()
    nextBark = clock + Utility.RandomInt(tuneCoolMin, tuneCoolMax)
    quiet.SetValue(1.0)
    lastSpoken = hero.GetParentCell()
    d6LastPlaceTime = clock
EndFunction

Function R8End(Int n, ObjectReference who, Float seconds)
    If !r8Ready || who != niv || r8Active != n || line != 2000 + n
        Return
    EndIf
    Float elapsed = Utility.GetCurrentRealTime() - startTime
    R8Sync()
    If elapsed >= seconds - 0.20 && elapsed < seconds + 3.0 && r8Turn == r8Session && !interrupted && R8Common() && R8Private() && R8Allowed(n)
        If r8Token == r8Epoch && !interrupted && line == 2000 + n
            r8Active = 0
            If R8Automatic(n)
                lastAuto = 2000 + n
            EndIf
            R8Mark(n)
            Debug.Trace("[NivR8] R" + n + " node " + r8Node, 0)
        EndIf
    EndIf
    r8Active = 0
    line = -1
    R8Publish()
EndFunction


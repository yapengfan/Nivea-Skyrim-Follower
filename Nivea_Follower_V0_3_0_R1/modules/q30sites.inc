; Place checks only. Q30 callers supply quest, companion and safety gates.
; No objects, menus, registrations, redirects, alias edits or per-save state.
; FUNCTIONS
Bool Function Q30Within(Float anchorX, Float anchorY, Float radius)
    Float dx = hero.GetPositionX() - anchorX
    Float dy = hero.GetPositionY() - anchorY
    Return dx * dx + dy * dy <= radius * radius
EndFunction

Bool Function Q30Dry(Actor visitor)
    Cell ground = visitor.GetParentCell()
    If !ground || visitor.IsSwimming()
        Return False
    EndIf
    ; Winning Tamriel DNAM has water at -14000. A cell can raise the local shore.
    Float surface = ground.GetActualWaterLevel()
    If surface < -14000.0 || surface > -13000.0
        surface = -14000.0
    EndIf
    Return visitor.GetPositionZ() > surface + 12.0
EndFunction

Bool Function Q30Site(Int siteId)
    If siteId < 1 || siteId > 7 || !hero || !niv
        Return False
    EndIf
    If siteId == 3
        Return True
    EndIf
    Cell room = hero.GetParentCell()
    If !room || hero.IsInInterior() != niv.IsInInterior()
        Return False
    EndIf
    If hero.IsInInterior()
        If room != niv.GetParentCell()
            Return False
        EndIf
        If siteId == 1
            Return room == Game.GetForm(0x165A3)
        ElseIf siteId == 2
            Return room == Game.GetForm(0x1605E)
        ElseIf siteId == 4
            Return room == Game.GetForm(0x13A7F)
        EndIf
        Return False
    EndIf
    WorldSpace worldHere = hero.GetWorldSpace()
    If !worldHere || worldHere != niv.GetWorldSpace()
        Return False
    EndIf
    Float z = hero.GetPositionZ()
    If siteId == 1
        Return worldHere == Game.GetForm(0x1A26F)
    ElseIf siteId == 2
        Return worldHere == Game.GetForm(0x1A26F) && Math.Abs(z + 3238.0) <= 340.0 && Q30Within(25725.0, -7631.0, 760.0)
    ElseIf worldHere != Game.GetForm(0x3C)
        Return False
    EndIf
    If siteId == 4
        Return Math.Abs(z + 13208.0) <= 350.0 && Q30Within(29358.0, 102030.0, 750.0)
    ElseIf siteId == 6
        ; Landward SW / west arc. The existing map marker and quest pedestal lie outside both.
        Return Math.Abs(z + 11900.0) <= 480.0 && (Q30Within(18219.0, 91471.0, 820.0) || Q30Within(17685.0, 92416.0, 830.0))
    ElseIf siteId == 5 || siteId == 7
        ; Two connected patches of the same dry shore NW of Dawnstar, not the harbour.
        If z > -13420.0 || !Q30Dry(hero) || !Q30Dry(niv)
            Return False
        EndIf
        Return Q30Within(24683.0, 109547.0, 880.0) || Q30Within(23595.0, 110123.0, 840.0)
    EndIf
    Return False
EndFunction

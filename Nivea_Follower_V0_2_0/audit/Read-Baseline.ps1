#requires -Version 7
# Offline Mutagen readback. Never call WriteToBinary on the supplied plugin.
param(
    [string]$AssemblyDirectory = "$env:USERPROFILE\Documents\Codex\2026-11-21\ca\work\follower01\Validate\bin\Debug\net8.0",
    [string]$Plugin = "D:\V6.1\iniRePather-Skyrim\mods\NiveaFollower_SE_0.1_TEST\NiveaFollower.esp"
)
$ErrorActionPreference = "Stop"
$hash = (Get-FileHash -LiteralPath $Plugin -Algorithm SHA256).Hash
if ($hash -ne "0AD0380F261AF5A497FAC6754029697C37956530A357D16313A95027D60C12F0") {
    throw "Pass a V0.1.7 copy of NiveaFollower.esp. The selected file is not the baseline."
}
$assembly = [Reflection.Assembly]::LoadFrom("$AssemblyDirectory/Mutagen.Bethesda.Skyrim.dll")
[void][Reflection.Assembly]::LoadFrom("$AssemblyDirectory/Mutagen.Bethesda.Core.dll")
[void][Reflection.Assembly]::LoadFrom("$AssemblyDirectory/Mutagen.Bethesda.Kernel.dll")
$path = [Mutagen.Bethesda.Plugins.ModPath]::new($Plugin)
$mod = [Mutagen.Bethesda.Skyrim.SkyrimMod]::CreateFromBinary(
    $path,[Mutagen.Bethesda.Skyrim.SkyrimRelease]::SkyrimSE,$null,$null,$null
)
$npc = $mod.Npcs.Records | Select-Object -First 1
$ai = $npc.AIData
$race = $mod.Races.Records | Select-Object -First 1
$armor = $mod.Armors.Records | Select-Object -First 1
$addon = $mod.ArmorAddons.Records | Select-Object -First 1
$cell = $mod.Cells[0].SubBlocks[0].Cells[0]
$ref = $cell.Persistent[0]
$rel = $mod.Relationships.Records | Select-Object -First 1
$result = [ordered]@{
    Mutagen = $assembly.GetName().Version.ToString()
    Assembly = $assembly.Location
    Plugin = $Plugin
    SHA256 = $hash
    Master = $mod.ModHeader.MasterReferences[0].Master.ToString()
    NumRecords = $mod.ModHeader.NumRecords
    NextFormID = '{0:X6}' -f $mod.ModHeader.NextFormID
    VoiceTypes = $mod.VoiceTypes.Count
    Quests = $mod.Quests.Count
    DialogBranches = $mod.DialogBranches.Count
    DialogTopics = $mod.DialogTopics.Count
    RACE = [ordered]@{
        Name = $race.TitleString
        Flags = $race.Flags.ToString()
        Skin = $race.Skin.FormKey.ToString()
        Voices = @($race.Voices | ForEach-Object { $_.FormKey.ToString() })
        FaceFxPhonemes = $null -ne $race.FaceFxPhonemes
        MaleHeadData = $null -ne $race.HeadData.Male
        FemaleHeadData = $null -ne $race.HeadData.Female
        MorphRace = $race.MorphRace.FormKey.ToString()
    }
    ARMO = [ordered]@{
        Name = $armor.TitleString
        Slot = $armor.BodyTemplate.FirstPersonFlags.ToString()
        Flags = $armor.MajorFlags.ToString()
        Armature = $armor.Armature[0].FormKey.ToString()
        Race = $armor.Race.FormKey.ToString()
    }
    ARMA = [ordered]@{
        Name = $addon.TitleString
        Race = $addon.Race.FormKey.ToString()
        Slot = $addon.BodyTemplate.FirstPersonFlags.ToString()
        WorldModelFemale = $addon.WorldModel.Female.File.GivenPath
    }
    NPC = [ordered]@{
        Name = $npc.TitleString
        Flags = $npc.Configuration.Flags.ToString()
        LevelMult = $npc.Configuration.Level.LevelMult
        Min = $npc.Configuration.CalcMinLevel
        Max = $npc.Configuration.CalcMaxLevel
        Factions = @($npc.Factions | ForEach-Object { [ordered]@{ Id=$_.Faction.FormKey.ToString(); Rank=$_.Rank } })
        Voice = $npc.Voice.FormKey.ToString()
        Race = $npc.Race.FormKey.ToString()
        Armor = $npc.WornArmor.FormKey.ToString()
        Effects = @($npc.ActorEffect | ForEach-Object { $_.FormKey.ToString() })
        Class = $npc.Class.FormKey.ToString()
        CombatStyle = $npc.CombatStyle.FormKey.ToString()
        Packages = @($npc.Packages | ForEach-Object { $_.FormKey.ToString() })
        AI = [ordered]@{
            Aggression=$ai.Aggression.ToString()
            Confidence=$ai.Confidence.ToString()
            Energy=$ai.EnergyLevel
            Responsibility=$ai.Responsibility.ToString()
            Mood=$ai.Mood.ToString()
            Assistance=$ai.Assistance.ToString()
        }
        VMAD = $null -ne $npc.VirtualMachineAdapter
        HeadParts = $npc.HeadParts.Count
        FaceParts = $null -ne $npc.FaceParts
        FaceMorph = $null -ne $npc.FaceMorph
        TintLayers = $npc.TintLayers.Count
        HeadTexture = $npc.HeadTexture.FormKey.ToString()
    }
    CELL = $cell.TitleString
    ACHR = [ordered]@{
        Name = $ref.TitleString
        Base = $ref.Base.FormKey.ToString()
        Flags = $ref.MajorFlags.ToString()
        Position = $ref.Placement.Position.ToString()
        Rotation = $ref.Placement.Rotation.ToString()
    }
    RELA = [ordered]@{
        Name = $rel.TitleString
        Parent = $rel.Parent.FormKey.ToString()
        Child = $rel.Child.FormKey.ToString()
        Rank = $rel.Rank.ToString()
        Raw = [int]$rel.Rank
    }
    Links = @($mod.EnumerateFormLinks() | Where-Object { -not $_.FormKey.IsNull } |
        ForEach-Object { $_.FormKey.ToString() } | Sort-Object -Unique)
}
$result | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath "$PSScriptRoot/mutagen.json" -Encoding utf8

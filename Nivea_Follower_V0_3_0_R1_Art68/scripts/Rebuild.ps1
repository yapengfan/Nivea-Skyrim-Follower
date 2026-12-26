# Rebuild this separate SE overlay from the local asset archive. Never deploy to MO2 here.
param([switch]$Previews)
$ErrorActionPreference='Stop'
$env:OUT=Split-Path $PSScriptRoot -Parent
$env:ART="$HOME\Documents\Codex\2026-11-21\ca"
$env:V="$HOME\Desktop\龙人婚礼3d模型\Nivea_V6_8"
$env:MOD="D:\V6.1\iniRePather-Skyrim\mods\NiveaFollower_SE_0.3.0_R1_Lite_NFF_EN_ZH_TEST"
$env:PORT="$env:ART\work\follower01"
$env:S54="$HOME\Documents\ChatGPT\Nivea上古卷轴随从mod\Nivea_Follower_V0_2_1"
$env:PYTHONUTF8='1'
$env:OPENBLAS_NUM_THREADS='1'
$env:PYTHONPATH="$env:PORT\deps;$env:PORT\local17;$env:PORT\lib\io_scene_nifly"
$env:NIF="$env:MOD\meshes\Nivea01\Nivea.nif"
$Blender='D:\SteamLibrary\steamapps\common\Blender\blender.exe'
$Donor="$env:V\Nivea_V6.8.blend"
if((Get-FileHash -LiteralPath $env:NIF).Hash -ne '451040a7b204a7514fdbb8e40b31e925c68598496a663fb2e054da26e07e854d'){throw 'Unexpected NIF baseline'}
if((Get-FileHash -LiteralPath $Donor).Hash -ne '0e73d94204391260455b443f3586fbc9bd8666d45e00520c8d05570d5ec33abc'){throw 'Unexpected Blender donor'}
foreach($folder in 'work','work\decode','work\skin','reports','renders','Data\textures\Nivea01'){
 [void][IO.Directory]::CreateDirectory("$env:OUT\$folder")
}
foreach($step in 'extract','ivory_source','tail68_extract','contact_source'){
 & $Blender -b --factory-startup --disable-autoexec $Donor --python-exit-code 1 -P "$PSScriptRoot\$step.py"
 if($LASTEXITCODE){throw $step}
}
foreach($step in 'hands68','ivory68','tail68','wing68','thigh68','seats68','port68','audit68','contact_check','package68'){
 & py -3.12 -B "$PSScriptRoot\$step.py"
 if($LASTEXITCODE){throw $step}
}
if($Previews){
 $converter="$env:PORT\texconv.exe"
 & $converter -y -l -ft png -o "$env:OUT\work\decode" "$env:MOD\textures\Nivea01\*.dds"
 if($LASTEXITCODE){throw 'decode source'}
 & $converter -y -l -ft png -o "$env:OUT\work\decode" "$env:OUT\Data\textures\Nivea01\*68*.dds"
 if($LASTEXITCODE){throw 'decode patch'}
 & $converter -y -l -ft png -o "$env:OUT\work\skin" "$env:OUT\Data\textures\Nivea01\silk.dds" "$env:OUT\Data\textures\Nivea01\pumps.dds"
 if($LASTEXITCODE){throw 'decode corrected skin'}
 foreach($mode in 'before','save'){
  & $Blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$PSScriptRoot\studio.py" -- $mode portrait face brow tilt mouth relief profile detail braid garter leg wing tail shoe hand flex back full
  if($LASTEXITCODE){throw $mode}
 }
}

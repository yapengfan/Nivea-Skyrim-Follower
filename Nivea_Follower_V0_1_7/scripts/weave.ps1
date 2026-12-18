$ErrorActionPreference='Stop'
$dst='Data/textures/Nivea01'
py needle.py
if($LASTEXITCODE){throw 'swatch'}
py damask.py
if($LASTEXITCODE){throw 'UV'}
& ../texconv.exe -y -l --ignore-srgb -f BC7_UNORM -bc q -o $dst silk.png silk_n.png
if($LASTEXITCODE){throw 'encode'}
py keepblocks.py
if($LASTEXITCODE){throw 'restore'}
& ../texconv.exe -y -l -ft png -o decode "$dst/silk.dds" "$dst/silk_n.dds"
if($LASTEXITCODE){throw 'decode'}


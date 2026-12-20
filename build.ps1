param([string]$GameDir, [switch]$TrainerOnly)
$ErrorActionPreference="Stop"
if ($GameDir) { $GameDir=(Resolve-Path -LiteralPath $GameDir).Path }
Push-Location $PSScriptRoot
try {
function Confirm-BuildStep { if ($LASTEXITCODE -ne 0) { throw "Build failed ($LASTEXITCODE)" } }
if (!$TrainerOnly) {
 if (!$GameDir) { throw "Pass -GameDir or -TrainerOnly" }
 foreach ($file in "prepare","language","fontpatch","shared","money","pack") {
  python -X utf8 "$file.py" "$GameDir"
  Confirm-BuildStep
 }
& "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /codepage:65001 /target:winexe /platform:x64 /r:System.IO.Compression.dll /resource:work\pack.bin,pack /out:dist\RE2-VietHoa.exe Portable.cs

 Confirm-BuildStep
}
python -m PyInstaller --noconfirm --onefile --windowed --noupx --distpath dist --workpath work/pyi --specpath work RE2-Trainer.pyw
Confirm-BuildStep
Copy-Item RobotoCondensed-OFL.txt dist -Force
python -c "import sys,shutil; shutil.copyfile(sys.base_prefix+'/LICENSE.txt','dist/Python-LICENSE.txt')"
Confirm-BuildStep

} finally { Pop-Location }

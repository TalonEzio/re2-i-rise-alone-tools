param([ValidateSet("original","prev3","moneyV3")][string]$Source="original")
$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$dest=(New-Item -ItemType Directory -Path ("work\t"+[guid]::NewGuid().ToString("N").Substring(0,5))).FullName
$g='Thử nghiệm RE2'
$dir=Join-Path $dest ($g+'_Data')
$aa=Join-Path $dir 'StreamingAssets\aa'
$bund=New-Item -ItemType Directory -Path (Join-Path $aa 'StandaloneWindows64') -Force
New-Item -ItemType File -Path (Join-Path $dest ($g+'.exe')) | Out-Null
(Get-Content Portable.cs -Raw -Encoding UTF8).Replace('重生2我独自逆袭',$g) | Set-Content work/TestPortable.cs -Encoding UTF8
& "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /codepage:65001 /target:winexe /platform:x64 /r:System.IO.Compression.dll /resource:work\pack.bin,pack /out:work\TestPortable.exe work\TestPortable.cs
$t=[Reflection.Assembly]::LoadFrom((Resolve-Path work/TestPortable.exe)).GetType('Installer').GetMethod('Run')
$files=@{}
foreach($f in Get-ChildItem work/original){
 $parent=if($f.Extension -eq '.assets'){$dir}elseif($f.Extension -eq '.bundle'){$bund.FullName}else{$aa}
 $files[$f.Name]=Join-Path $parent $f.Name
 $inputFile="work/$Source/$($f.Name)"
 if(!(Test-Path $inputFile)){ $inputFile="work/v3/$($f.Name)" }
 Copy-Item $inputFile $files[$f.Name]
}
foreach($mode in 4,4,0){
 $t.Invoke($null,@($dest,$mode))
 foreach($k in $files.Keys){
  $src=if(!$mode){"work/$Source/$k"}elseif($Source -eq "moneyV3"){"work/updated5/$k"}else{"work/v3/$k"}
  if(!(Test-Path $src)){ $src="work/v3/$k" }
  if((Get-FileHash $src).Hash -ne (Get-FileHash $files[$k]).Hash){throw "bad $k"}
 }
}

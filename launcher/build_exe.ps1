# Build D:\PhoToSop_AI_Studio\PhoToSop_AI_Studio.exe (Native .NET WinExe, 0 black CMD windows)
# Targets Adobe Photoshop 2024 Local + ps_studio PyWebView Overlay via pythonw.exe

param(
    [switch]$CreateDesktopShortcut
)

$ErrorActionPreference = "Stop"

$workspace   = "D:\PhoToSop_AI_Studio"
$launcherDir = Join-Path $workspace "launcher"
$sourceCs    = Join-Path $launcherDir "PhoToSopAIStudioLauncher.cs"
$iconPath    = Join-Path $launcherDir "photosop_ai_studio.ico"
$outputExe   = Join-Path $workspace "PhoToSop_AI_Studio.exe"
$ps2024Exe   = "D:\photoshop\Adobe Photoshop 2024\Photoshop.exe"
$cscExe      = "C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe"

if (-not (Test-Path $cscExe))   { throw "Không tìm thấy csc.exe tại $cscExe" }
if (-not (Test-Path $sourceCs)) { throw "Không tìm thấy mã nguồn C# tại $sourceCs" }

# 1. Extract crisp icon from Adobe Photoshop 2024 (fallback to existing .ico)
if (Test-Path $ps2024Exe) {
    Write-Host "[1/2] Trích xuất icon từ Adobe Photoshop 2024 -> $iconPath ..." -ForegroundColor Cyan
    Add-Type -AssemblyName System.Drawing
    $icon = [System.Drawing.Icon]::ExtractAssociatedIcon($ps2024Exe)
    if ($null -ne $icon) {
        $fs = [System.IO.File]::Create($iconPath)
        try { $icon.Save($fs) } finally { $fs.Close(); $icon.Dispose() }
    }
}

# 2. Compile Native Windows WinExe (/target:winexe -> ZERO black console window)
Write-Host "[2/2] Biên dịch $outputExe bằng csc.exe (/target:winexe) ..." -ForegroundColor Cyan
$cscArgs = @(
    "/nologo",
    "/target:winexe",
    "/platform:anycpu",
    "/optimize+",
    "/codepage:65001",
    "/utf8output",
    "/reference:System.dll",
    "/reference:System.Windows.Forms.dll",
    "/reference:System.Drawing.dll",
    "/out:$outputExe"
)
if (Test-Path $iconPath) {
    $cscArgs += "/win32icon:$iconPath"
}
$cscArgs += $sourceCs

& $cscExe @cscArgs
if ($LASTEXITCODE -ne 0) {
    throw "Biên dịch csc.exe thất bại (ExitCode=$LASTEXITCODE)."
}

if ($CreateDesktopShortcut) {
    $desktopDir   = [Environment]::GetFolderPath("Desktop")
    $shortcutName = "Ph$([char]0x00F3) T$([char]0x1ED1) S$([char]0x1ED1)p AI Studio.lnk"
    $shortcutPath = Join-Path $desktopDir $shortcutName
    $tmpShortcut  = Join-Path $desktopDir "_tmp_photosop_ai_studio.lnk"
    $wsh = New-Object -ComObject WScript.Shell
    $sc = $wsh.CreateShortcut($tmpShortcut)
    $sc.TargetPath = $outputExe
    $sc.WorkingDirectory = $workspace
    $sc.IconLocation = "$outputExe,0"
    $sc.Description = "Pho To Sop AI Studio (Adobe Photoshop 2024 + Ctrl+K)"
    $sc.Save()
    if (Test-Path -LiteralPath $shortcutPath) { Remove-Item -LiteralPath $shortcutPath -Force }
    Move-Item -LiteralPath $tmpShortcut -Destination $shortcutPath -Force
    Write-Host "[OK] Desktop Shortcut updated: $shortcutPath" -ForegroundColor Green
}

$exeInfo = Get-Item $outputExe
Write-Host "[OK] Build thành công: $($exeInfo.FullName) ($([Math]::Round($exeInfo.Length / 1KB, 1)) KB)" -ForegroundColor Green

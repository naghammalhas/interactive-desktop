<#
Interactive Desktop - one script for everything. No admin rights, nothing is downloaded.
  install   [-World ..] [-Look ..] [-Lang ..] [-Time ..] [-Sound on|off] [-Tools clock,tasks,timer,notes,diary,radio|none] [-Icons world|windows] [-Startup on|off]
  set       same options, changes a desktop that is already installed
  start | stop | status
  uninstall [-KeepNotes | -DeleteNotes]   (one of the two is needed when there is a diary, a task or a note)
#>
param(
  [Parameter(Position = 0)][ValidateSet('install', 'set', 'start', 'stop', 'status', 'uninstall')][string]$Action = 'status',
  [ValidateSet('hara', 'roof', 'meadow', 'sea', 'toys', 'desk', 'crayon')][string]$World,
  [ValidateSet('toy', 'pixel', 'flat')][string]$Look,
  [ValidateSet('ar', 'en')][string]$Lang,
  [ValidateSet('real', 'morning', 'noon', 'golden', 'dusk', 'night')][string]$Time,
  [ValidateSet('on', 'off')][string]$Sound,
  [string]$Tools,
  [ValidateSet('world', 'windows')][string]$Icons,
  [ValidateSet('on', 'off')][string]$Startup,
  [ValidateSet('on', 'off')][string]$Daily,
  [switch]$KeepNotes,
  [switch]$DeleteNotes
)
$ErrorActionPreference = 'Stop'
$Repo = Split-Path $PSScriptRoot -Parent
$App = Join-Path $env:USERPROFILE '.interactive-desktop'
$Exe = Join-Path $App 'InteractiveDesktop.exe'
$Data = Join-Path $App 'data'
$SetFile = Join-Path $Data 'settings.json'
$Utf8 = New-Object Text.UTF8Encoding($false)

function Get-Running { Get-Process InteractiveDesktop -ErrorAction SilentlyContinue | Where-Object { $_.Path -eq $Exe } }
function Send-Command([string]$Text) {
  try { $ev = [Threading.EventWaitHandle]::OpenExisting('Local\InteractiveDesktop.Command') } catch { return $false }
  [IO.File]::WriteAllText((Join-Path $Data 'command.txt'), $Text, $Utf8); [void]$ev.Set(); $ev.Dispose(); return $true
}
function Stop-Desktop([string]$How = 'stop') {
  if (-not (Get-Running)) { return }
  [void](Send-Command $How)
  foreach ($i in 1..40) { if (-not (Get-Running)) { return }; Start-Sleep -Milliseconds 250 }
  Get-Running | Stop-Process -Force; Start-Sleep -Milliseconds 600
  if (Test-Path $Exe) { Start-Process $Exe '--restore' -Wait }   # icons back even if it had frozen
}
function Start-Desktop {
  if (-not (Test-Path $Exe)) { throw 'Not installed yet. Run: interactive-desktop.ps1 install' }
  $log = Join-Path $Data 'host.log'; $new = -not (Get-Running)
  if ($new) { if (Test-Path $log) { Remove-Item $log -Force } }   # a fresh log, so an old 'page ready' cannot be mistaken for this start
  if (-not (Get-Running)) {
    try { Start-Process $Exe -WorkingDirectory $App }
    catch { throw "Windows or a security program refused to start it ($($_.Exception.Message.Trim())). Nothing is broken and nothing on the desktop changed. The program was just built on this computer, so it is unsigned and unknown to antivirus software. The decision belongs to the person at the computer: if they trust it, they can answer their security program's question, or open 'Interactive Desktop' from the Start menu or $Exe themselves. Do not work around the block." }
  }
  foreach ($i in 1..60) { Start-Sleep -Milliseconds 500; if ((Get-Running) -and (Test-Path $log) -and ((Get-Content $log) -match 'page ready')) { return $true } }
  return $false
}
function Read-Settings { $h = @{}; if (Test-Path $SetFile) { (([IO.File]::ReadAllText($SetFile, $Utf8)) | ConvertFrom-Json).PSObject.Properties | ForEach-Object { $h[$_.Name] = $_.Value } }; return $h }
function Save-Settings($h) {
  if ($World) { $h.world = $World }; if ($Look) { $h.look = $Look }; if ($Lang) { $h.lang = $Lang }; if ($Time) { $h.time = $Time }
  if ($Sound) { $h.sound = ($Sound -eq 'on') }; if ($Icons) { $h.windowsIcons = ($Icons -eq 'windows') }; if ($Startup) { $h.startWithWindows = ($Startup -eq 'on') }
  if ($Daily) { $h.daily = ($Daily -eq 'on'); $h.dailyOn = '' }   # the next world each new day
  if ($Tools) { $t = $Tools.ToLower() -split '[,\s]+'; $bad = $t | Where-Object { $_ -and $_ -notin 'clock', 'tasks', 'timer', 'notes', 'diary', 'radio', 'none' }; if ($bad) { throw "Unknown tool: $bad" }; $h.tools = @{ clock = ($t -contains 'clock'); tasks = ($t -contains 'tasks'); timer = ($t -contains 'timer'); notes = ($t -contains 'notes'); diary = ($t -contains 'diary'); radio = ($t -contains 'radio') } }
  [void](New-Item -ItemType Directory -Force $Data); [IO.File]::WriteAllText($SetFile, ($h | ConvertTo-Json -Depth 5), $Utf8)
}
function Show-Status {
  $s = Read-Settings; $p = @(Get-Running)
  [ordered]@{ installed = (Test-Path $Exe); running = ($p.Count -gt 0); folder = $App; settings = $s } | ConvertTo-Json -Depth 5
}

switch ($Action) {
  'install' {
    if ($env:OS -ne 'Windows_NT' -or [Environment]::OSVersion.Version.Major -lt 10) { throw 'Interactive Desktop needs Windows 10 or 11.' }
    $csc = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
    if (-not (Test-Path $csc)) { throw 'The C# compiler that ships with Windows (.NET Framework 4, 64-bit) was not found.' }
    $id = '{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}'
    $wv = @("HKLM:\SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\Clients\$id", "HKLM:\SOFTWARE\Microsoft\EdgeUpdate\Clients\$id", "HKCU:\Software\Microsoft\EdgeUpdate\Clients\$id") | ForEach-Object { (Get-ItemProperty $_ -ErrorAction SilentlyContinue).pv } | Where-Object { $_ -and $_ -ne '0.0.0.0' } | Select-Object -First 1
    if (-not $wv) { throw 'Microsoft WebView2 Runtime is missing. It is free from Microsoft: https://developer.microsoft.com/microsoft-edge/webview2/ (Evergreen). Install it, then run this again.' }
    Stop-Desktop
    [void](New-Item -ItemType Directory -Force $App, $Data)
    $lib = Join-Path $Repo 'lib'; Get-ChildItem $lib -Filter *.dll | ForEach-Object { Copy-Item $_.FullName $App -Force; Unblock-File (Join-Path $App $_.Name) }
    $new = Join-Path $App 'worlds.new'; if (Test-Path $new) { Remove-Item $new -Recurse -Force }
    Copy-Item (Join-Path $Repo 'worlds') $new -Recurse
    $old = Join-Path $App 'worlds'; if (Test-Path $old) { Remove-Item $old -Recurse -Force }; Rename-Item $new 'worlds'
    $src = Get-ChildItem (Join-Path $Repo 'host') -Filter *.cs | ForEach-Object { $_.FullName }
    $out = & $csc /nologo /utf8output /target:winexe /platform:x64 /optimize+ "/out:$Exe" "/r:$App\Microsoft.Web.WebView2.Core.dll" "/r:$App\Microsoft.Web.WebView2.WinForms.dll" /r:System.Web.Extensions.dll /r:System.Windows.Forms.dll /r:System.Drawing.dll /r:System.Core.dll $src
    if ($LASTEXITCODE -ne 0) { throw "Building failed:`n$($out -join "`n")" }
    $s = Read-Settings; if (-not $s.lang) { $s.lang = 'en' }; if (-not $s.world) { $s.world = 'hara' }; if (-not $s.ContainsKey('startWithWindows')) { $s.startWithWindows = $false }
    Save-Settings $s
    if (-not (Start-Desktop)) { throw "It was built but did not start. Look in $Data\host.log" }
    Show-Status
  }
  'set' {
    if (-not (Test-Path $Exe)) { throw 'Not installed yet. Run: interactive-desktop.ps1 install' }
    Save-Settings (Read-Settings)
    if (Get-Running) { [void](Send-Command 'reload'); Start-Sleep -Seconds 3 }
    Show-Status
  }
  'start' { if (-not (Start-Desktop)) { throw "It did not start. Look in $Data\host.log" }; Show-Status }
  'stop' { Stop-Desktop; Show-Status }
  'status' { Show-Status }
  'uninstall' {
    if (-not (Test-Path $App)) { 'Not installed.'; return }
    $mine = Join-Path $Data 'mine.json'
    if ((Test-Path $mine) -and -not $KeepNotes -and -not $DeleteNotes) {
      $has = $true; try { $m = [IO.File]::ReadAllText($mine, $Utf8) | ConvertFrom-Json; $has = (@($m.diary.PSObject.Properties).Count -gt 0) -or (@($m.tasks).Count -gt 0) -or [bool]$m.note } catch { }
      if ($has) { throw 'There is a diary, a task or a note on this computer. Nothing was removed. Ask the person: run again with -KeepNotes to save a copy in their user folder, or with -DeleteNotes to delete it for good.' }
    }
    if ((Test-Path $Exe) -and -not (Get-Running)) { try { [void](Start-Desktop) } catch { 'The program could not be started to tidy up: if "Interactive Desktop" is still in the Start menu, delete that shortcut by hand.' } }   # the program itself removes its Start menu shortcut and startup entry
    Stop-Desktop 'uninstall'
    if ($KeepNotes -and (Test-Path (Join-Path $Data 'mine.json'))) { $k = Join-Path $env:USERPROFILE ('interactive-desktop-notes-' + (Get-Date -Format 'yyyy-MM-dd-HHmmss') + '.json'); Copy-Item (Join-Path $Data 'mine.json') $k; "Diary, tasks and note saved to $k" }
    foreach ($i in 1..20) { try { Remove-Item $App -Recurse -Force; break } catch { Start-Sleep -Milliseconds 500 } }
    if (Test-Path $App) { throw "Could not remove everything in $App. Close programs using it and run uninstall again." }
    'Removed. The normal desktop is back.'
  }
}

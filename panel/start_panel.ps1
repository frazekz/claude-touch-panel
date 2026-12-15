# Starts the Claude touch panel:
# 1. the local server (server.py next to this script) if nothing listens on the port yet;
# 2. waits until Windows sees a second screen (up to -WaitScreenSeconds);
# 3. opens the page in Microsoft Edge kiosk mode, full screen on the touch strip (the screen at least 3 times wider
#    than tall, e.g. 2560x720; otherwise the first non-primary screen), unless the window is already open.
#    -X -Y -Width -Height force a position instead.
# Edge runs with its own profile folder, so the kiosk never touches your normal browser profile.
# Autostart: a shortcut in shell:startup to
#   powershell -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "<path>\start_panel.ps1" [-ServerArgs ...]
# Log: %USERPROFILE%\.claude\touch-panel\start.log
param(
  [int]$Port = 8767,
  # pythonw.exe (no console window); default: found on PATH, else through the py launcher
  [string]$Python = '',
  # extra server.py arguments, comma-separated, e.g. -ServerArgs --watchdog,--brightness,--data,C:\path\data.json
  # (powershell -File passes a comma list as one string: it is split here, so paths must not contain commas)
  [string[]]$ServerArgs = @(),
  [int]$X = 0,
  [int]$Y = 0,
  [int]$Width = 0,
  [int]$Height = 0,
  # msedge.exe; default: the usual install folders
  [string]$Browser = '',
  [string]$ProfileDir = (Join-Path $env:LOCALAPPDATA 'claude-touch-panel-edge'),
  # title prefix of the kiosk window (the page <title>); default: read from the running server
  [string]$WindowTitle = '',
  [int]$WaitScreenSeconds = 180,
  [string]$StateDir = (Join-Path $env:USERPROFILE '.claude\touch-panel')
)
$ErrorActionPreference = 'Continue'
$ServerArgs = @($ServerArgs | ForEach-Object { $_ -split ',' } | Where-Object { $_ -ne '' })
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
New-Item -ItemType Directory -Force $StateDir | Out-Null
$log = Join-Path $StateDir 'start.log'
function Write-Log($line) { Add-Content -Path $log -Value ("{0} {1}" -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $line) -Encoding UTF8 }

Add-Type @"
using System;
using System.Text;
using System.Runtime.InteropServices;
public class TouchPanelWin32 {
  public delegate bool EnumProc(IntPtr h, IntPtr p);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc f, IntPtr p);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool SetProcessDpiAwarenessContext(IntPtr v);
  public struct RECT { public int L, T, R, B; }
}
"@
# per-monitor DPI awareness: screen bounds in physical pixels, as Edge expects them
[TouchPanelWin32]::SetProcessDpiAwarenessContext([IntPtr](-4)) | Out-Null
Add-Type -AssemblyName System.Windows.Forms

function Find-PanelWindow {
  $script:found = [IntPtr]::Zero
  $cb = [TouchPanelWin32+EnumProc]{
    param($h, $p)
    if ([TouchPanelWin32]::IsWindowVisible($h)) {
      $sb = New-Object System.Text.StringBuilder 256
      [TouchPanelWin32]::GetWindowText($h, $sb, 256) | Out-Null
      if ($sb.ToString().StartsWith($WindowTitle)) {
        $procId = [uint32]0
        [TouchPanelWin32]::GetWindowThreadProcessId($h, [ref]$procId) | Out-Null
        $proc = Get-Process -Id $procId -ErrorAction SilentlyContinue
        if ($proc -and $proc.ProcessName -eq 'msedge') { $script:found = $h; return $false }
      }
    }
    return $true
  }
  [TouchPanelWin32]::EnumWindows($cb, [IntPtr]::Zero) | Out-Null
  return $script:found
}

# 1. server
$listening = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
if (-not $listening) {
  if (-not $Python) {
    $cmd = Get-Command pythonw.exe -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($cmd) { $Python = $cmd.Source }
  }
  if (-not $Python) {
    $py = Get-Command py.exe -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($py) {
      $exe = & $py.Source -3 -c 'import sys; print(sys.executable)' 2>$null
      if ($exe) { $Python = Join-Path (Split-Path -Parent $exe) 'pythonw.exe' }
    }
  }
  if (-not $Python -or -not (Test-Path -LiteralPath $Python)) { Write-Log 'pythonw.exe not found: pass -Python'; exit 1 }
  $quote = { param($a) if ($a -match '\s') { '"' + $a + '"' } else { $a } }
  $serverArgList = @((& $quote (Join-Path $here 'server.py')), '--port', "$Port") + @($ServerArgs | ForEach-Object { & $quote $_ })
  Start-Process -FilePath $Python -ArgumentList $serverArgList -WorkingDirectory $here -WindowStyle Hidden
  Write-Log 'server started'
} else { Write-Log 'server already running' }

# window title = page <title>, asked to the server (it may need a few seconds to start)
if (-not $WindowTitle) {
  for ($i = 0; $i -lt 15 -and -not $WindowTitle; $i++) {
    try {
      $page = Invoke-WebRequest -UseBasicParsing -Uri "http://127.0.0.1:$Port/" -TimeoutSec 3
      if ($page.Content -match '<title>\s*([^<]+?)\s*</title>') { $WindowTitle = [System.Net.WebUtility]::HtmlDecode($Matches[1]) }
    } catch { Start-Sleep -Seconds 1 }
  }
  if (-not $WindowTitle) { Write-Log 'server not answering: page title unknown, panel not opened'; exit 1 }
}

# 2. screen
if ($Width -gt 0 -and $Height -gt 0) {
  $bx = $X; $by = $Y; $bw = $Width; $bh = $Height
} else {
  $screen = $null
  for ($i = 0; $i -lt [math]::Max(1, [int]($WaitScreenSeconds / 2)); $i++) {
    $all = [System.Windows.Forms.Screen]::AllScreens
    if ($all.Count -ge 2) {
      $screen = $all | Where-Object { $_.Bounds.Height -gt 0 -and $_.Bounds.Width / $_.Bounds.Height -ge 3 } | Select-Object -First 1
      if (-not $screen) { $screen = $all | Where-Object { -not $_.Primary } | Select-Object -First 1 }
      break
    }
    Start-Sleep -Seconds 2
  }
  if (-not $screen) { Write-Log "second screen not found after $WaitScreenSeconds s: panel not opened"; exit 1 }
  $bx = $screen.Bounds.X; $by = $screen.Bounds.Y; $bw = $screen.Bounds.Width; $bh = $screen.Bounds.Height
}

# 3. kiosk window
if ((Find-PanelWindow) -ne [IntPtr]::Zero) { Write-Log 'panel already open'; exit 0 }
if (-not $Browser) {
  $candidates = @(
    (Join-Path ${env:ProgramFiles(x86)} 'Microsoft\Edge\Application\msedge.exe'),
    (Join-Path $env:ProgramFiles 'Microsoft\Edge\Application\msedge.exe')
  )
  $Browser = $candidates | Where-Object { $_ -and (Test-Path -LiteralPath $_) } | Select-Object -First 1
  if (-not $Browser) { $cmd = Get-Command msedge.exe -ErrorAction SilentlyContinue | Select-Object -First 1; if ($cmd) { $Browser = $cmd.Source } }
}
if (-not $Browser) { Write-Log 'msedge.exe not found: pass -Browser'; exit 1 }
Start-Process -FilePath $Browser -ArgumentList @(
  '--kiosk', "http://localhost:$Port/", '--edge-kiosk-type=fullscreen', ('--user-data-dir="{0}"' -f $ProfileDir),
  ('--window-position={0},{1}' -f $bx, $by), ('--window-size={0},{1}' -f $bw, $bh),
  '--no-first-run', '--kiosk-idle-timeout-minutes=0')
$h = [IntPtr]::Zero
for ($i = 0; $i -lt 15; $i++) { Start-Sleep -Seconds 1; $h = Find-PanelWindow; if ($h -ne [IntPtr]::Zero) { break } }
if ($h -eq [IntPtr]::Zero) { Write-Log "panel window did not appear (title '$WindowTitle')"; exit 1 }
$r = New-Object TouchPanelWin32+RECT; [TouchPanelWin32]::GetWindowRect($h, [ref]$r) | Out-Null
Write-Log ("panel open at ({0},{1})-({2},{3}); target screen ({4},{5}) {6}x{7}" -f $r.L, $r.T, $r.R, $r.B, $bx, $by, $bw, $bh)

param([string] $ReleaseDirectory = 'windows-x64', [switch] $Room317Only, [switch] $DisplayOnly)

$ErrorActionPreference = 'Stop'
$project = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$archive = (Resolve-Path -LiteralPath (Join-Path $project "dist/$ReleaseDirectory/THE-UNANSWERED-Windows-x64.zip")).Path
$qa = Join-Path $project ('.dev/release-qa/frozen-' + [Guid]::NewGuid().ToString('N'))
$null = New-Item -ItemType Directory -Path $qa
Add-Type -AssemblyName System.IO.Compression.FileSystem
[IO.Compression.ZipFile]::ExtractToDirectory($archive, $qa)
$exe = Join-Path $qa 'THE UNANSWERED/THE UNANSWERED.exe'
$launchDirectory = (New-Item -ItemType Directory -Path (Join-Path $qa 'different-cwd')).FullName
$local = (New-Item -ItemType Directory -Path (Join-Path $qa 'local-appdata')).FullName
$appData = Join-Path $local 'THE UNANSWERED'
$progress = Join-Path $appData 'progress.json'
$settings = Join-Path $appData 'progress.audio.json'
$endings = Join-Path $appData 'progress.endings.json'

Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
using System.Text;

public static class GameWindow {
    private delegate bool Visit(IntPtr window, IntPtr parameter);
    [DllImport("user32.dll")] private static extern bool EnumWindows(Visit callback, IntPtr parameter);
    [DllImport("user32.dll")] private static extern uint GetWindowThreadProcessId(IntPtr window, out uint process);
    [DllImport("user32.dll", CharSet = CharSet.Unicode)] private static extern int GetWindowText(IntPtr window, StringBuilder title, int size);
    [DllImport("user32.dll", SetLastError = true)] public static extern bool PostMessage(IntPtr window, uint message, IntPtr wparam, IntPtr lparam);
    [DllImport("user32.dll")] private static extern uint MapVirtualKey(uint key, uint map);
    [DllImport("user32.dll")] private static extern int GetWindowLong(IntPtr window, int index);
    [DllImport("user32.dll")] private static extern bool GetClientRect(IntPtr window, out ClientRect rect);
    [DllImport("user32.dll")] public static extern bool IsIconic(IntPtr window);
    [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] private static extern bool SetForegroundWindow(IntPtr window);
    [DllImport("user32.dll")] private static extern bool AttachThreadInput(uint current, uint target, bool attach);
    [DllImport("kernel32.dll")] private static extern uint GetCurrentThreadId();

    [StructLayout(LayoutKind.Sequential)] private struct ClientRect {
        public int Left, Top, Right, Bottom;
    }

    public static bool HasResizeFrame(IntPtr window) {
        return (GetWindowLong(window, -16) & 0x00040000) != 0;
    }

    public static int[] Size(IntPtr window) {
        ClientRect rect;
        if (!GetClientRect(window, out rect)) throw new InvalidOperationException("Could not read the client size.");
        return new int[] { rect.Right, rect.Bottom };
    }

    public static void Activate(IntPtr window) {
        uint current = GetCurrentThreadId();
        uint ignored;
        uint foreground = GetWindowThreadProcessId(GetForegroundWindow(), out ignored);
        bool attached = foreground != 0 && current != foreground && AttachThreadInput(current, foreground, true);
        try { SetForegroundWindow(window); }
        finally { if (attached) AttachThreadInput(current, foreground, false); }
    }

    public static IntPtr Find(int target) {
        IntPtr result = IntPtr.Zero;
        EnumWindows(delegate(IntPtr window, IntPtr unused) {
            uint pid;
            GetWindowThreadProcessId(window, out pid);
            if (pid != target) return true;
            StringBuilder title = new StringBuilder(160);
            GetWindowText(window, title, title.Capacity);
            if (title.ToString() != "THE UNANSWERED") return true;
            result = window;
            return false;
        }, IntPtr.Zero);
        return result;
    }

    public static void Key(IntPtr window, uint key, bool down) {
        uint flags = (MapVirtualKey(key, 0) << 16) | 1;
        if (key >= 0x25 && key <= 0x28) flags |= 1 << 24;
        if (!down) flags |= 0xc0000000;
        if (!PostMessage(window, down ? 0x100u : 0x101u, (IntPtr)key, (IntPtr)(long)flags))
            throw new InvalidOperationException("Could not deliver a key event to the test game.");
    }
}
'@

function Start-Game([string] $AudioDriver) {
    $launch = New-Object System.Diagnostics.ProcessStartInfo
    $launch.FileName = $exe
    $launch.WorkingDirectory = $launchDirectory
    $launch.UseShellExecute = $false
    $launch.WindowStyle = 'Hidden'
    $launch.EnvironmentVariables['PATH'] = "$env:SystemRoot\System32;$env:SystemRoot"
    $launch.EnvironmentVariables['LOCALAPPDATA'] = $local
    $launch.EnvironmentVariables['SDL_VIDEODRIVER'] = 'windows'
    $launch.EnvironmentVariables['SDL_AUDIODRIVER'] = $AudioDriver
    $launch.EnvironmentVariables['PYGAME_HIDE_SUPPORT_PROMPT'] = '1'
    $script:game = [Diagnostics.Process]::Start($launch)
    $deadline = (Get-Date).AddSeconds(15)
    do {
        if ($game.HasExited) { throw "Standalone game exited at startup with $($game.ExitCode)." }
        $script:window = [GameWindow]::Find($game.Id)
        if ($window -ne [IntPtr]::Zero) { break }
        Start-Sleep -Milliseconds 150
    } while ((Get-Date) -lt $deadline)
    if ($window -eq [IntPtr]::Zero) { throw 'Game did not create its native title window.' }
    Start-Sleep -Milliseconds 450
}

function Send-Key([int] $Code) {
    $script:window = [GameWindow]::Find($game.Id)
    if ($window -eq [IntPtr]::Zero) { throw 'The packaged game window is no longer available for keyboard input.' }
    [GameWindow]::Key($window, $Code, $true)
    Start-Sleep -Milliseconds 60
    $script:window = [GameWindow]::Find($game.Id)
    if ($window -eq [IntPtr]::Zero) { throw 'The packaged game window disappeared after a key press.' }
    [GameWindow]::Key($window, $Code, $false)
    Start-Sleep -Milliseconds 125
}

function Click-Game([int] $X, [int] $Y) {
    $script:window = [GameWindow]::Find($game.Id)
    if ($window -eq [IntPtr]::Zero) { throw 'The packaged game window is no longer available for mouse input.' }
    $size = [GameWindow]::Size($window)
    $width = [Math]::Min($size[0], [Math]::Floor($size[1] * 16.0 / 9))
    $height = [Math]::Min($size[1], [Math]::Floor($size[0] * 9.0 / 16))
    $left = [Math]::Floor(($size[0] - $width) / 2)
    $top = [Math]::Floor(($size[1] - $height) / 2)
    $clientX = [int]($left + $X * $width / 1280)
    $clientY = [int]($top + $Y * $height / 720)
    $point = [IntPtr](($clientY -shl 16) -bor $clientX)
    foreach ($message in @(0x200, 0x201, 0x202)) {
        if (-not [GameWindow]::PostMessage($window, $message, [IntPtr]([int]($message -eq 0x201)), $point)) {
            throw 'Could not deliver a mouse event to the test game.'
        }
        Start-Sleep -Milliseconds 80
    }
}

function Stop-Game {
    if ($game -and -not $game.HasExited) {
        if ($window -ne [IntPtr]::Zero) {
            [void][GameWindow]::PostMessage($window, 0x10, [IntPtr]::Zero, [IntPtr]::Zero)
        }
        if (-not $game.WaitForExit(3000)) { $game.Kill() }
    }
}

try {
    if ($DisplayOnly) {
        Start-Game 'dummy'
        if (-not [GameWindow]::HasResizeFrame($window)) { throw 'The original window is not resizable.' }
        $before = [GameWindow]::Size($window)
        Send-Key 0x7a
        Start-Sleep -Milliseconds 500
        $script:window = [GameWindow]::Find($game.Id)
        $full = [GameWindow]::Size($window)
        if ([GameWindow]::HasResizeFrame($window) -or $full[0] -lt $before[0] -or $full[1] -lt $before[1]) {
            throw 'F11 did not enter native fullscreen.'
        }
        Write-Output "Detected native fullscreen ($($before -join 'x') -> $($full -join 'x'))."
        Add-Type -AssemblyName System.Windows.Forms
        $focusProbe = New-Object Windows.Forms.Form
        $focusProbe.Text = 'THE UNANSWERED focus test'
        $focusProbe.TopMost = $true
        try {
            $focusProbe.Show()
            [GameWindow]::Activate($focusProbe.Handle)
            [Windows.Forms.Application]::DoEvents()
            Start-Sleep -Milliseconds 500
            if ([GameWindow]::GetForegroundWindow() -ne $focusProbe.Handle) {
                throw 'Could not verify an actual foreground switch to the test window.'
            }
            if ([GameWindow]::IsIconic($window) -or ([GameWindow]::Size($window) -join 'x') -ne ($full -join 'x')) {
                throw 'The borderless game minimized or changed size when another window took focus.'
            }
        } finally {
            $focusProbe.Close()
            $focusProbe.Dispose()
        }
        [GameWindow]::Activate($window)
        Start-Sleep -Milliseconds 250
        Send-Key 0x7a
        Start-Sleep -Milliseconds 500
        $script:window = [GameWindow]::Find($game.Id)
        $after = [GameWindow]::Size($window)
        if (-not [GameWindow]::HasResizeFrame($window) -or ($after -join 'x') -ne ($before -join 'x')) {
            throw "F11 did not restore the original resizable window ($($before -join 'x') to $($after -join 'x'))."
        }
        Write-Output "Packaged borderless fullscreen, focus switch, and window restore passed ($($before -join 'x') -> $($full -join 'x'))."
        return
    }

    if ($Room317Only) {
        Push-Location -LiteralPath $project
        try {
            @'
import sys
from pathlib import Path
from game.saves import SaveSlot
from tools.revelation_play import legacy_checkpoint

state = legacy_checkpoint()
state.update(position=[165, 160], disappeared=False, fourth_complete=False)
state["evidence"].remove("warning317")
SaveSlot(Path(sys.argv[1])).write(state)
'@ | & .\.venv\Scripts\python.exe -B - $progress
            if ($LASTEXITCODE) { throw 'Could not prepare the isolated Room 317 fixture.' }
        } finally {
            Pop-Location
        }
        Start-Game 'dummy'
        Send-Key 0x0d
        Send-Key 0x45
        Send-Key 0x25
        Send-Key 0x0d
        Start-Sleep -Milliseconds 2400
        1..3 | ForEach-Object { Send-Key 0x0d }
        $finished = Get-Content -Raw -LiteralPath $progress | ConvertFrom-Json
        if (-not $finished.fourth_complete -or 'warning317' -notin $finished.evidence) {
            throw 'The diagnostic warning and blackout did not complete Chapter IV.'
        }
        Send-Key 0x0d
        $deadline = (Get-Date).AddSeconds(9)
        do {
            Start-Sleep -Milliseconds 250
            if ($game.HasExited -or -not $game.Responding) {
                throw 'The packaged game failed while rendering the Chapter V transition.'
            }
            $advanced = Get-Content -Raw -LiteralPath $progress | ConvertFrom-Json
        } until ($advanced.chapter -eq 5 -or (Get-Date) -ge $deadline)
        if ($advanced.chapter -ne 5 -or $advanced.area -ne 'loop317') {
            throw 'The Chapter V checkpoint was not saved.'
        }
        Write-Output 'Extracted package passed Diagnostic Files, blackout, Chapter V title rendering, and Chapter V checkpoint.'
        return
    }

    Start-Game 'missing-release-test-driver'
    Send-Key 0x26
    Send-Key 0x0d
    Send-Key 0x25
    if ((Get-Content -Raw -LiteralPath $settings | ConvertFrom-Json).master -ne 0.95) {
        throw 'The unavailable-audio settings change did not persist.'
    }
    Send-Key 0x1b
    Click-Game 195 451
    Send-Key 0x0d
    Send-Key 0x0d
    Send-Key 0x0d
    Send-Key 0x74
    $first = (Get-Content -Raw -LiteralPath $progress | ConvertFrom-Json)
    if ($first.area -ne 'apartment' -or $first.version -ne 1 -or $first.resume_dialogue) {
        throw 'F5 did not save a completed opening conversation.'
    }
    Stop-Game

    Start-Game 'dummy'
    Click-Game 195 451
    Send-Key 0x1b
    Click-Game 193 552
    Send-Key 0x44
    Stop-Game
    $continued = (Get-Content -Raw -LiteralPath $progress | ConvertFrom-Json)
    if ($continued.position[0] -le $first.position[0]) { throw 'Closing the window did not save the movement after Continue.' }

    Start-Game 'dummy'
    Send-Key 0x0d
    Send-Key 0x74
    $restored = (Get-Content -Raw -LiteralPath $progress | ConvertFrom-Json)
    if (($restored.position -join ',') -ne ($continued.position -join ',')) {
        throw 'Continue did not restore the position saved on window close.'
    }
    Stop-Game

    Push-Location -LiteralPath $project
    try {
        @'
import sys
from pathlib import Path
from game.saves import SaveSlot
from tools.finale_play import prepare

directory = Path(sys.argv[1])
fixture = prepare("final-decision", directory)
SaveSlot(directory / "progress.json").write(fixture.read())
'@ | & .\.venv\Scripts\python.exe -B - $appData
        if ($LASTEXITCODE) { throw 'Could not prepare an isolated ending fixture.' }
    } finally {
        Pop-Location
    }
    Start-Game 'dummy'
    Click-Game 193 552
    Send-Key 0x4d
    Send-Key 0x0d
    Send-Key 0x0d
    if ('truth' -notin (Get-Content -Raw -LiteralPath $endings | ConvertFrom-Json).unlocked) {
        throw 'The packaged ending did not persist its unlock.'
    }
    Send-Key 0x1b
    Send-Key 0x0d
    Send-Key 0x0d
    if ($game.HasExited) { throw 'The packaged game exited while advancing through credits.' }
    Write-Output 'Extracted Windows x64 ZIP passed relocated launch, keyboard/mouse controls, audio fallback, settings, New Game, autosave on window close, Continue, F5, ending unlock and credits smoke.'
} finally {
    Stop-Game
}

param(
    [ValidatePattern('^[a-zA-Z0-9][a-zA-Z0-9_-]*$')]
    [string] $ReleaseDirectory = 'windows-x64'
)

$ErrorActionPreference = 'Stop'
$project = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
Push-Location -LiteralPath $project
try {
    $output = Join-Path $project "dist/$ReleaseDirectory"
    if (Test-Path -LiteralPath $output) {
        throw "The output folder already exists. Choose a new -ReleaseDirectory to keep the existing build."
    }
    & .\.venv\Scripts\python.exe -B -m PyInstaller --distpath $output windows-release.spec
    if ($LASTEXITCODE) { throw 'Windows packaging failed.' }
    $game = Join-Path $output 'THE UNANSWERED'
    Copy-Item -LiteralPath PLAYER_GUIDE.md,THIRD_PARTY_NOTICES.md -Destination $game
    Copy-Item -LiteralPath licenses -Destination $game -Recurse

    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $archive = Join-Path $output 'THE-UNANSWERED-Windows-x64.zip'
    [IO.Compression.ZipFile]::CreateFromDirectory(
        $game, $archive, [IO.Compression.CompressionLevel]::Optimal, $true
    )
    Get-FileHash -LiteralPath $archive -Algorithm SHA256
} finally {
    Pop-Location
}

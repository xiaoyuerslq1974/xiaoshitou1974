[CmdletBinding()]
param(
    [switch]$SelfTest
)

$ErrorActionPreference = 'Stop'
$installed = Join-Path $env:LOCALAPPDATA 'GitHubDirectAssistant\GitHubDirectAssistant.exe'
$bundled = Join-Path (Split-Path -Parent $PSScriptRoot) 'assets\GitHubDirectAssistant.exe'

if (Test-Path -LiteralPath $installed) {
    $exe = $installed
} elseif (Test-Path -LiteralPath $bundled) {
    $exe = $bundled
} else {
    throw 'GitHubDirectAssistant.exe not found in installed path or skill assets.'
}

if ($SelfTest) {
    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = $exe
    $psi.Arguments = '--self-test'
    $psi.UseShellExecute = $false
    $psi.CreateNoWindow = $true
    $psi.RedirectStandardOutput = $true
    $psi.RedirectStandardError = $true
    $proc = [System.Diagnostics.Process]::Start($psi)
    $stdout = $proc.StandardOutput.ReadToEnd()
    $stderr = $proc.StandardError.ReadToEnd()
    $proc.WaitForExit()
    if ($stdout) { Write-Output $stdout.Trim() }
    if ($proc.ExitCode -ne 0) {
        if ($stderr) { Write-Error $stderr.Trim() }
        throw "Self-test failed with exit code $($proc.ExitCode)"
    }
    Write-Output "GitHub Direct Assistant self-test passed ($($proc.ExitCode))"
    exit 0
}

Start-Process -FilePath $exe -WorkingDirectory (Split-Path -Parent $exe)

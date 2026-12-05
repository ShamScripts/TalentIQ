# TalentIQ final laptop checks (Windows, PowerShell). Free: no paid services, nothing uploaded.
#  1. Clean clone of the public repository (reproducibility test on Windows)
#  2. Fresh virtual environment + pinned requirements, then the full pipeline (python run_all.py)
#  3. Sanitized evidence: user name, home folder and computer name replaced with placeholders
#  4. If Ollama is installed and running: live LLM-planner evaluation with a free local model
# Usage (from the folder containing this script):
#   powershell -ExecutionPolicy Bypass -File .\laptop_final_checks.ps1            (default model qwen2.5:3b)
#   powershell -ExecutionPolicy Bypass -File .\laptop_final_checks.ps1 -Model llama3.2:3b
param([string]$Model = "qwen2.5:3b", [string]$Repo = "https://github.com/ShamScripts/TalentIQ.git", [switch]$SkipOllama)
$ErrorActionPreference = "Continue"
$env:PYTHONIOENCODING = "utf-8"; $env:PYTHONUTF8 = "1"
$Here  = Split-Path -Parent $MyInvocation.MyCommand.Path
$Clone = Join-Path $Here "clean_clone"
$Out   = Join-Path $Here "evidence_out"
New-Item -ItemType Directory -Force -Path $Out | Out-Null

function Sanitize([string]$t) {
  foreach ($s in @($env:USERPROFILE, $Here, $Clone)) { if ($s) { $t = $t.Replace($s, "<LOCAL_PATH>") } }
  foreach ($s in @($env:USERNAME, $env:COMPUTERNAME)) { if ($s -and $s.Length -ge 3) { $t = $t -ireplace [regex]::Escape($s), "<REDACTED>" } }
  # keep evidence logs from tripping the repository secrets test when they quote third-party example strings
  $t = [regex]::Replace($t, '(?i)password\s*=\s*[''"][^''"]+', '[example string redacted]')
  return $t
}

Write-Host "== 1. Clean clone"
if (Test-Path $Clone) { Write-Host "Removing previous clean_clone"; Remove-Item -Recurse -Force $Clone }
git clone --depth 1 $Repo $Clone
if ($LASTEXITCODE -ne 0) { Write-Host "git clone failed"; exit 1 }
Set-Location $Clone
$Commit = (git rev-parse --short HEAD)

Write-Host "== 2. Environment"
# The pinned requirements need Python 3.12+ (numpy 2.5); prefer 3.13 through the py launcher.
$venvOk = $false
foreach ($v in @("-3.13", "-3.12")) {
  if (Get-Command py -ErrorAction SilentlyContinue) { & py $v -m venv .venv 2>$null; if ($LASTEXITCODE -eq 0) { $venvOk = $true; break } }
}
if (-not $venvOk) { Write-Host "Python 3.12 or 3.13 not found. Install it: winget install -e --id Python.Python.3.13"; exit 1 }
$VPy = Join-Path $Clone ".venv\Scripts\python.exe"
& $VPy -m pip install --quiet --upgrade pip
& $VPy -m pip install --quiet -r requirements.txt
& $VPy -m pip install --quiet anthropic psutil
$PyVer = (& $VPy --version) 2>&1

Write-Host "== 3. Full pipeline (several minutes)"
$sw = [Diagnostics.Stopwatch]::StartNew()
$log = (& $VPy run_all.py 2>&1 | Out-String)
$sw.Stop()
$os = (Get-CimInstance Win32_OperatingSystem)
$cpu = (Get-CimInstance Win32_Processor | Select-Object -First 1).Name
$ram = [math]::Round($os.TotalVisibleMemorySize / 1MB, 1)
$hdr = @"
TalentIQ independent Windows LAPTOP build (not CI)
Date: $(Get-Date -Format "yyyy-MM-dd HH:mm") local time
Commit: $Commit (fresh clone of $Repo)
OS: $($os.Caption) $($os.Version)
CPU: $cpu | RAM: $ram GB
Python: $PyVer (fresh virtual environment, pinned requirements.txt)
Duration: $([math]::Round($sw.Elapsed.TotalMinutes, 1)) min
Sanitized: user name, home folder and computer name replaced with placeholders.
----------------------------------------------------------------------
"@
Set-Content -Encoding utf8 -Path (Join-Path $Out "windows_laptop_build.txt") -Value (Sanitize ($hdr + $log))
if ($log -match "ALL STEPS OK") { Write-Host "PIPELINE: ALL STEPS OK" } else { Write-Host "PIPELINE: FAILED (see evidence_out\windows_laptop_build.txt)" }

Write-Host "== 4. Ollama (optional, free, local)"
$ollama = $null; if (-not $SkipOllama) { $ollama = Get-Command ollama -ErrorAction SilentlyContinue }
if ($SkipOllama) {
  Write-Host "Ollama step skipped (-SkipOllama); earlier evaluation files in evidence_out are kept."
} elseif (-not $ollama) {
  Write-Host "Ollama not installed: skipping. (Install from https://ollama.com/download, then re-run this script.)"
  Set-Content -Path (Join-Path $Out "ollama_status.txt") -Value "Ollama not installed on this laptop at $(Get-Date -Format yyyy-MM-dd); live LLM evaluation not run."
} else {
  ollama pull $Model
  $elog = (& $VPy tools\ollama_eval.py --model $Model 2>&1 | Out-String)
  Set-Content -Encoding utf8 -Path (Join-Path $Out "ollama_eval_log.txt") -Value (Sanitize $elog)
  foreach ($f in @("ollama_eval_summary.json", "ollama_eval_results.csv")) {
    $p = Join-Path $Clone "08_AI_Insights\ollama_eval\$f"
    if (Test-Path $p) { Set-Content -Encoding utf8 -Path (Join-Path $Out $f) -Value (Sanitize (Get-Content -Raw $p)) }
  }
}
Write-Host "Done. Evidence is in: $Out  (share this folder with the integration owner)"

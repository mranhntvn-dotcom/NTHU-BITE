[CmdletBinding()]
param(
    [switch]$Setup,
    [switch]$CheckOnly,
    [switch]$NoWeb
)

$ErrorActionPreference = 'Stop'
$ProjectRoot = Split-Path -Parent $PSScriptRoot
$BackendDirectory = Join-Path $ProjectRoot 'backend'
$ClientDirectory = Join-Path $ProjectRoot 'apps\client'
$BackendPython = Join-Path $BackendDirectory '.venv\Scripts\python.exe'
$ApiUrl = 'http://127.0.0.1:8000/api/v1'
$BackendProcess = $null
$KeepBackend = $false

# The newest migration file is the schema this checkout needs, so a new migration needs no edit here.
function Get-SchemaHead {
    $Versions = Get-ChildItem -Path (Join-Path $BackendDirectory 'migrations\versions') -Filter 'v*.py' |
        Where-Object { $_.Name -match '^v\d{4}_' } | ForEach-Object { $_.Name.Substring(1, 4) } | Sort-Object
    if (-not $Versions) { throw 'No database migrations found in backend\migrations\versions.' }
    return @($Versions)[-1]
}

function Get-MissingBackendPackages {
    if (-not (Test-Path -LiteralPath $BackendPython)) { return 'virtualenv' }
    $Missing = & $BackendPython -c "import importlib.util; names=['fastapi','uvicorn','sqlalchemy','alembic','argon2','pydantic_settings','email_validator','PIL','qrcode','httpx','numpy','onnxruntime','tzdata']; print(', '.join(n for n in names if importlib.util.find_spec(n) is None))"
    if ($LASTEXITCODE -ne 0) { throw 'Cannot inspect the backend Python environment.' }
    return ($Missing | Out-String).Trim()
}

function Test-BackendReady {
    try {
        $Health = Invoke-RestMethod -Uri "$ApiUrl/health" -TimeoutSec 2
        return ($Health.status -eq 'ok' -and $Health.schema_version -eq $SchemaHead)
    } catch { return $false }
}

function Test-ExpoReady {
    try {
        $Response = Invoke-WebRequest -Uri 'http://127.0.0.1:8081/status' -UseBasicParsing -TimeoutSec 2
        $ExpoStatus = if ($Response.Content -is [byte[]]) {
            [System.Text.Encoding]::UTF8.GetString($Response.Content)
        } else { [string]$Response.Content }
        return ($ExpoStatus.Trim() -eq 'packager-status:running')
    } catch { return $false }
}

function Test-LocalPort([int]$Port) {
    $Client = New-Object System.Net.Sockets.TcpClient
    try {
        $Pending = $Client.BeginConnect('127.0.0.1', $Port, $null, $null)
        if (-not $Pending.AsyncWaitHandle.WaitOne(1500)) { return $false }
        $Client.EndConnect($Pending)
        return $true
    } catch { return $false } finally { $Client.Dispose() }
}

try {
    $SchemaHead = Get-SchemaHead
    $MissingBackend = Get-MissingBackendPackages
    $ClientInstalled = (Test-Path -LiteralPath (Join-Path $ClientDirectory 'node_modules\.bin\expo.cmd'))
    if ($CheckOnly) {
        if ($MissingBackend) { Write-Output "Backend packages missing: $MissingBackend" }
        else { Write-Output 'Backend packages present.' }
        if ($ClientInstalled) { Write-Output 'Expo executable present.' }
        else { Write-Output 'Expo dependencies missing.' }
        if ($MissingBackend -or -not $ClientInstalled) { exit 2 }
        exit 0
    }

    if ($Setup) {
        if ($MissingBackend -eq 'virtualenv') {
            & python -m venv (Join-Path $BackendDirectory '.venv')
            if ($LASTEXITCODE -ne 0) { throw 'Could not create the backend virtualenv.' }
            $MissingBackend = Get-MissingBackendPackages
        }
        if ($MissingBackend) {
            Write-Host 'Installing backend packages once. Internet access is required.'
            & $BackendPython -m pip install --disable-pip-version-check --retries 0 --timeout 20 --cache-dir (Join-Path $ProjectRoot '.cache\pip') -r (Join-Path $BackendDirectory 'requirements.txt')
            if ($LASTEXITCODE -ne 0) {
                throw 'Backend installation failed. No retry performed. See docs/DEPENDENCIES.md.'
            }
        }
        if (-not $ClientInstalled) {
            Push-Location $ClientDirectory
            try {
                & npm.cmd install --cache (Join-Path $ProjectRoot '.cache\npm') --fetch-retries=0 --fetch-timeout=30000
                if ($LASTEXITCODE -ne 0) { throw 'Client installation failed. No retry performed.' }
            } finally { Pop-Location }
        }
    }

    $MissingBackend = Get-MissingBackendPackages
    if ($MissingBackend) {
        throw "Cannot start FastAPI; missing: $MissingBackend. Run this script with -Setup from an internet-enabled PowerShell."
    }
    if (-not (Test-Path -LiteralPath (Join-Path $ClientDirectory 'node_modules\.bin\expo.cmd'))) {
        throw 'Expo is missing. Run this script with -Setup from an internet-enabled PowerShell.'
    }
    foreach ($Directory in @($BackendDirectory, $ClientDirectory)) {
        $ConfigPath = Join-Path $Directory '.env'
        if (-not (Test-Path -LiteralPath $ConfigPath)) {
            Copy-Item -LiteralPath (Join-Path $Directory '.env.example') -Destination $ConfigPath
        }
    }

    if (-not (Test-BackendReady)) {
        if (Test-LocalPort 8000) {
            try { $ExistingBiteHealth = Invoke-RestMethod -Uri "$ApiUrl/health" -TimeoutSec 2 }
            catch { $ExistingBiteHealth = $null }
            if ($ExistingBiteHealth -and $ExistingBiteHealth.status -eq 'ok' -and
                $ExistingBiteHealth.schema_version -match '^\d{4}$') {
                throw "NTHU BITE backend on port 8000 uses schema $($ExistingBiteHealth.schema_version), but this checkout needs $SchemaHead. Stop its terminal/process, then rerun this script. See docs/RUNNING.md."
            }
            throw 'Port 8000 is occupied but the NTHU BITE health check failed. Inspect the existing server before continuing.'
        }
        Push-Location $BackendDirectory
        try {
            & $BackendPython (Join-Path $PSScriptRoot 'migrate_local.py')
            if ($LASTEXITCODE -ne 0) { throw 'Database migration failed. Inspect the database before continuing.' }
            & $BackendPython -m app.modules.food.venues (Join-Path $ProjectRoot 'docs\data\nthu-venues.json')
            if ($LASTEXITCODE -ne 0) { throw 'Campus venue configuration failed; no conflicting catalog rows were overwritten.' }
        } finally { Pop-Location }
        $LogDirectory = Join-Path $ProjectRoot '.cache\run'
        New-Item -ItemType Directory -Path $LogDirectory -Force | Out-Null
        $LogPrefix = Join-Path $LogDirectory ("backend-" + (Get-Date -Format 'yyyyMMdd-HHmmss') + "-$PID")
        $BackendProcess = Start-Process -FilePath $BackendPython -ArgumentList @('-m','uvicorn','app.main:app','--host','127.0.0.1','--port','8000') -WorkingDirectory $BackendDirectory -WindowStyle Hidden -RedirectStandardOutput "$LogPrefix.out.log" -RedirectStandardError "$LogPrefix.err.log" -PassThru
        $Ready = $false
        for ($Attempt = 0; $Attempt -lt 100; $Attempt++) {
            $BackendProcess.Refresh()
            if ($BackendProcess.HasExited) { break }
            if (Test-BackendReady) { $Ready = $true; break }
            Start-Sleep -Milliseconds 300
        }
        if (-not $Ready) { throw "FastAPI did not become ready. Read $LogPrefix.err.log" }
        Write-Host "Backend started, PID $($BackendProcess.Id). Stop it later with: Stop-Process -Id $($BackendProcess.Id)"
    } else { Write-Host 'Existing NTHU BITE backend is healthy.' }

    try {
        $Cors = Invoke-WebRequest -Uri "$ApiUrl/auth/login" -Method Options -UseBasicParsing -TimeoutSec 3 -Headers @{
            Origin = 'http://localhost:8081'
            'Access-Control-Request-Method' = 'POST'
            'Access-Control-Request-Headers' = 'content-type'
        }
        if ($Cors.Headers['Access-Control-Allow-Origin'] -ne 'http://localhost:8081') {
            throw 'Unexpected CORS origin.'
        }
    } catch {
        throw 'Backend does not allow the browser origin http://localhost:8081. Add that exact origin to CORS_ORIGINS in backend/.env and restart the backend.'
    }
    & $BackendPython (Join-Path $PSScriptRoot 'create_test_account.py') --api-url $ApiUrl
    if ($LASTEXITCODE -ne 0) { throw 'Test account setup failed. No existing account was overwritten.' }
    Write-Host "Read test login details with: Get-Content '$ProjectRoot\.local\test-account-username.json'"
    Write-Host 'Web address: http://localhost:8081'
    if ($NoWeb) { $KeepBackend = $true; return }
    if (Test-ExpoReady) {
        Write-Host 'Expo is already running on 8081. Reload the NTHU BITE browser tab.'
        $KeepBackend = $true
        return
    }
    if (Test-LocalPort 8081) {
        throw 'Port 8081 is occupied by another service. Inspect it before starting Expo.'
    }
    $KeepBackend = $true
    Push-Location $ClientDirectory
    try {
        & npm.cmd run web
        if ($LASTEXITCODE -ne 0) { $KeepBackend = $false; throw 'Expo failed to start. Read the error above.' }
    } finally { Pop-Location }
} catch {
    Write-Error $_.Exception.Message -ErrorAction Continue
    exit 1
} finally {
    # Stop only a process created here when startup failed. Preserve existing services.
    if ($BackendProcess -and -not $KeepBackend) {
        $BackendProcess.Refresh()
        if (-not $BackendProcess.HasExited) { Stop-Process -Id $BackendProcess.Id }
    }
}

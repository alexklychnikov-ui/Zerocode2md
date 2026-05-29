param(
    [Parameter(Mandatory = $true, Position = 0)]
    [string]$Url
)

$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Python = Join-Path $Root "venv\Scripts\python.exe"

if (-not (Test-Path $Python)) {
    Write-Error "venv not found. Run: python -m venv venv; .\venv\Scripts\pip install -r requirements.txt"
    exit 1
}

Set-Location $Root
& $Python -m src.main $Url
exit $LASTEXITCODE

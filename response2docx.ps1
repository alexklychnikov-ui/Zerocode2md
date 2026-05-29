param(
    [Parameter(Position = 0)]
    [string]$MdFile = "response.md",
    [Parameter(Position = 1)]
    [string]$DocxFile = "response.docx"
)

$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Python = Join-Path $Root "venv\Scripts\python.exe"

Set-Location $Root
& $Python -m src.response_to_docx -i "$MdFile" -o "$DocxFile"
exit $LASTEXITCODE

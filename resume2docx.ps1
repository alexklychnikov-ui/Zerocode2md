param(
    [Parameter(Position = 0)]
    [string]$MdFile = "resume.md",
    [Parameter(Position = 1)]
    [string]$DocxFile = "resume.docx"
)

$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Python = Join-Path $Root "venv\Scripts\python.exe"

Set-Location $Root
& $Python -m src.resume_to_docx -i "$MdFile" -o "$DocxFile"
exit $LASTEXITCODE

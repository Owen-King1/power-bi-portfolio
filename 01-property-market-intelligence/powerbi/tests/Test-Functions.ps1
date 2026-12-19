# Run under PowerShell 7 on Windows using Microsoft.PowerQuery.SdkTools PQTest.
param(
    [Parameter(Mandatory)][string]$PQTest,
    [string]$DesktopBin = "$env:ProgramFiles\Microsoft Power BI Desktop\bin"
)
$ErrorActionPreference = 'Stop'
$exe = (Resolve-Path $PQTest).Path
$definition = (Resolve-Path "$PSScriptRoot/../project/UKProperty.SemanticModel/definition").Path
[void][Reflection.Assembly]::LoadFrom("$DesktopBin/Microsoft.PowerBI.Tabular.dll")
$db = [Microsoft.AnalysisServices.Tabular.TmdlSerializer]::DeserializeDatabaseFromFolder($definition)
$names = 'pGitHubOwner','pRepository','pGitHubRef','pDataFolder','pStartDate','cfgDataPath',
         'fnGetFile','fnReadCsv','fnReadJson','fnValidateSchema','fnApplyDataTypes'
$parts = foreach ($name in $names) {
    $expression = $db.Model.Expressions[$name]
    if (!$expression) { throw "Missing expression $name" }
    "$name = " + $expression.Expression
}
$body = Get-Content "$PSScriptRoot/functions.pq" -Raw
$temp = New-Item -ItemType Directory -Path (Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString()))
$query = Join-Path $temp.FullName 'functions.pq'
$cache = Join-Path $temp.FullName 'anonymous.bin'
Push-Location $temp.FullName
try {
    ("let " + ($parts -join ",`n") + " in`n" + $body) | Set-Content $query -Encoding utf8NoBOM
    $auth = '{"AuthenticationKind":"Anonymous","AuthenticationProperties":{}}' |
        & $exe set-credential -dsk Web -dsp 'https://raw.githubusercontent.com/' -cfp $cache | ConvertFrom-Json
    if ($auth.Status -ne 'Success') { throw "Anonymous setup failed: $($auth.Message)" }
    $result = & $exe run-test -q $query -cfp $cache | ConvertFrom-Json
    if ($result.Status -ne 'Passed' -or $result.RowCount -ne 18) {
        throw "Power Query checks failed: $($result.Error.Message)"
    }
    $result.Output | Format-Table Name,Value
}
finally {
    Pop-Location
    foreach ($file in $query,$cache) {
        if (Test-Path -LiteralPath $file) { Remove-Item -LiteralPath $file }
    }
    if (!(Get-ChildItem -LiteralPath $temp.FullName -Force)) { Remove-Item -LiteralPath $temp.FullName }
}

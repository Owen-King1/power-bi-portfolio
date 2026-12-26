# Run under PowerShell 7 on Windows using Microsoft.PowerQuery.SdkTools PQTest.
param(
    [Parameter(Mandatory)][string]$PQTest,
    [switch]$Staging,
    [switch]$Transformations,
    [switch]$Dimensions,
    [switch]$Facts,
    [string]$DesktopBin = "$env:ProgramFiles\Microsoft Power BI Desktop\bin"
)
$ErrorActionPreference = 'Stop'
$exe = (Resolve-Path $PQTest).Path
$definition = (Resolve-Path "$PSScriptRoot/../project/UKProperty.SemanticModel/definition").Path
[void][Reflection.Assembly]::LoadFrom("$DesktopBin/Microsoft.PowerBI.Tabular.dll")
$db = [Microsoft.AnalysisServices.Tabular.TmdlSerializer]::DeserializeDatabaseFromFolder($definition)
$names = 'pGitHubOwner','pRepository','pGitHubRef','pDataFolder','pStartDate','cfgDataPath',
         'fnGetFile','fnReadCsv','fnReadJson','fnValidateSchema','fnApplyDataTypes'
$suite = 'functions'
if ($Staging -or $Transformations -or $Dimensions -or $Facts) {
    $suite = 'staging'
    $stages = @($db.Model.Expressions | Where-Object { $_.QueryGroup.Folder -eq '02 Staging' })
    if ($stages.Count -ne 17) { throw "Expected 17 staging queries" }
    $names += $stages.Name
}
$expected = if ($Staging) { 17 } else { 18 }
if ($Transformations -or $Dimensions -or $Facts) {
    $suite = 'transformations'
    $expected = 12
    $derived = @($db.Model.Expressions | Where-Object { $_.QueryGroup.Folder -eq '02a Transformations' })
    $names += 'fnUnpivotSegments','fnReportingPeriod','fnAddAreaKey'
    $names += $derived.Name
}
$parts = foreach ($name in $names) {
    $expression = $db.Model.Expressions[$name]
    if (!$expression) { throw "Missing expression $name" }
    "$name = " + $expression.Expression
}
if ($Dimensions -or $Facts) {
    $suite = 'dimensions'
    $expected = 6
    $derived = @($db.Model.Tables | Where-Object { $_.Name -like 'Dim*' })
    foreach ($table in $derived) {
        $partition = $table.Partitions[0]
        if ($partition.QueryGroup.Folder -ne '03 Dimensions' -or $partition.Mode -ne 'Import') {
            throw "Check partition for $($table.Name)"
        }
        $parts += "$($table.Name) = " + $partition.Source.Expression
    }
}
if ($Facts) {
    $suite = 'facts'
    $expected = 12
    $derived = @($db.Model.Tables | Where-Object { $_.Name -cmatch '^Fact[A-Z]' })
    foreach ($table in $derived) {
        $partition = $table.Partitions[0]
        $cols = ($table.Columns | ForEach-Object { '"' + $_.SourceColumn + '"' }) -join ', '
        $source = 'tr' + $table.Name.Substring(4)
        if ($table.Columns.SourceColumn -contains 'AreaKey') { $source = "fnAddAreaKey($source)" }
        if ($partition.QueryGroup.Folder -ne '04 Facts' -or $partition.Mode -ne 'Import' -or
            $partition.Source.Expression.Trim() -cne "Table.SelectColumns($source, {$cols})") {
            throw "Check partition and field mapping for $($table.Name)"
        }
        $parts += "$($table.Name) = " + $partition.Source.Expression
    }
}
$body = Get-Content "$PSScriptRoot/$suite.pq" -Raw
$temp = New-Item -ItemType Directory -Path (Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString()))
$query = Join-Path $temp.FullName "$suite.pq"
$cache = Join-Path $temp.FullName 'anonymous.bin'
Push-Location $temp.FullName
try {
    ("let " + ($parts -join ",`n") + " in`n" + $body) | Set-Content $query -Encoding utf8NoBOM
    $auth = '{"AuthenticationKind":"Anonymous","AuthenticationProperties":{}}' |
        & $exe set-credential -dsk Web -dsp 'https://raw.githubusercontent.com/' -cfp $cache | ConvertFrom-Json
    if ($auth.Status -ne 'Success') { throw "Anonymous setup failed: $($auth.Message)" }
    $result = & $exe run-test -q $query -cfp $cache | ConvertFrom-Json
    if ($result.Status -ne 'Passed' -or $result.RowCount -ne $expected) {
        throw "Power Query $suite checks failed: $($result.Error.Message)"
    }
    if ($Transformations -or $Dimensions -or $Facts) {
        $result.Output | Format-Table Query,Rows,Verified
        $passed = @($result.Output | Where-Object { $_.Verified -eq $true } | ForEach-Object Query)
        if ($passed.Count -ne $expected -or (Compare-Object $derived.Name $passed)) {
            throw "$suite audit failed"
        }
    } elseif ($Staging) {
        $observed = @($result.Output | Where-Object { $_.Rows -gt 0 -and $_.Columns -gt 0 } | ForEach-Object Query)
        if (Compare-Object $stages.Name $observed) { throw "Incomplete staging results" }
        $result.Output | Format-Table Query,Rows,Columns
    } else { $result.Output | Format-Table Name,Value }
}
finally {
    Pop-Location
    foreach ($file in $query,$cache) {
        if (Test-Path -LiteralPath $file) { Remove-Item -LiteralPath $file }
    }
    if (!(Get-ChildItem -LiteralPath $temp.FullName -Force)) { Remove-Item -LiteralPath $temp.FullName }
}

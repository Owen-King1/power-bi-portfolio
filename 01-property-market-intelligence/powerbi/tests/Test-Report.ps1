# Read-only checks against the local UKProperty Desktop instance.
param(
    [Parameter(Mandatory)][ValidateRange(1,65535)][int]$Port,
    [string]$DesktopBin = "$env:ProgramFiles\Microsoft Power BI Desktop\bin",
    [string[]]$Suite = @('reconciliation','relationships','architecture','market','time-intelligence',
        'economy','screening','integrated','overview','areas','type-coverage','type-selection',
        'trends','annual','annual-types','drill-coverage','drill-year','drill-quarter','drill-month',
        'geography','property-types','affordability','explorer','simulator','opportunities','type-shortlist','factor-values')
)
$ErrorActionPreference = 'Stop'
[void][Reflection.Assembly]::LoadFrom((Join-Path $DesktopBin 'Microsoft.PowerBI.AdomdClient.dll'))
$conn = [Microsoft.AnalysisServices.AdomdClient.AdomdConnection]::new("Data Source=localhost:$Port")
function Get-QueryBatch([string]$name, [string]$query) {
    # Bound memory use for generated scenarios. Each row carries its own filters.
    if ($name -notin @('factor-values','simulator','explorer')) { return $query }
    $start = $query.IndexOf('UNION (')
    if ($start -lt 0) { throw "Missing UNION in $name" }
    $prefix = $query.Substring(0,$start)
    $body = $query.Substring($start+7).Trim()
    $rows = $body.Substring(0,$body.Length-1) -split ',\s*\r?\n\s*(?=(?:ROW|CALCULATETABLE) \()'
    $size = @{ 'factor-values'=5; simulator=6; explorer=3 }[$name]
    if ($rows.Count -ne @{'factor-values'=100; simulator=84; explorer=24}[$name]) { throw "Unexpected row count in $name" }
    for ($i=0; $i -lt $rows.Count; $i+=$size) {
        $prefix + 'UNION (' + ($rows[$i..($i+$size-1)] -join ", ") + ')'
    }
}
$conn.Open()
$failed = @()
try {
    foreach ($name in $Suite) {
        if ($name -notmatch '^[a-z-]+$') { throw 'Invalid suite name' }
        $watch = [Diagnostics.Stopwatch]::StartNew()
        $count = 0
        $errors = 0
        try {
            $query = Get-Content -LiteralPath (Join-Path $PSScriptRoot "$name.dax") -Raw -Encoding utf8
            foreach ($batch in (Get-QueryBatch $name $query)) {
                $cmd = $conn.CreateCommand()
                $cmd.CommandText = $batch
                $cmd.CommandTimeout = 300
                $reader = $cmd.ExecuteReader()
                try {
                    $last = $reader.FieldCount - 1
                    if ($name -ne 'architecture' -and $reader.GetName($last) -notmatch '\[Pass(ed)?\]$') { throw "Missing result column in $name" }
                    $before = $count
                    while ($reader.Read()) {
                        $first = if ($name -eq 'architecture') { 0 } else { $last }
                        foreach ($index in $first..$last) {
                            $count++
                            if ($reader.GetValue($index) -isnot [bool] -or !$reader.GetBoolean($index)) {
                                $errors++
                                Write-Warning "$name $($reader.GetValue(0)) $($reader.GetName($index))"
                            }
                        }
                    }
                    if ($count -eq $before) { throw "No rows in $name" }
                } finally { $reader.Close(); $cmd.Dispose() }
            }
        } catch {
            $errors++
            Write-Warning "$name $($_.Exception.Message)"
        }
        if ($errors) { $failed += $name }
        [pscustomobject]@{Suite=$name; Checks=$count; Errors=$errors; Milliseconds=$watch.ElapsedMilliseconds}
    }
} finally { $conn.Close() }
if ($failed.Count) { throw "Review these suites $($failed -join ', ')" }

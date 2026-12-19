# Power Query functions

[Open the project](README.md) · [Model definitions](project/UKProperty.SemanticModel/definition/expressions.tmdl) · [Test cases](tests/functions.pq)

Phase 6.2 is approved. In Power BI Desktop select **Transform data → 01 Functions**. These five M functions are stored in the semantic model. They run when invoked. No staging or fact tables have been loaded yet.

## Reading the files

Supply a path relative to the configured data folder. For example, the following expression retrieves the inflation series, checks the two expected columns and converts the values to dates and numbers.

~~~powerquery
let
    Source = fnReadCsv("processed/inflation.csv", {"Date", "CPI"}, true),
    Typed = fnApplyDataTypes(Source, {{"Date", type date}, {"CPI", type number}}, "en-GB", "D7BT")
in
    Typed
~~~

| Function | Parameters and behaviour |
|---|---|
| fnGetFile | Required text filePath. Returns buffered binary from the fixed GitHub host with cfgDataPath, RelativePath and a two-minute timeout. Rejects empty paths, traversal segments, query strings and empty responses. |
| fnReadCsv | Required filePath, optional list requiredColumns, optional logical strict. Reads UTF-8 with comma separators and CSV quoting. Promotes unique non-empty headers. Leaves type conversion to the next step. |
| fnReadJson | Required filePath. Returns the decoded JSON value. Records and lists stay nested for selective expansion. |
| fnValidateSchema | Required inputTable and requiredColumns, optional strict and sourceName. Missing columns always fail. Extra columns are accepted unless strict is true. Matching is case-sensitive and independent of column order. |
| fnApplyDataTypes | Required inputTable and typePairs, optional culture and sourceName. Defaults to en-GB. Preserves nulls and checks converted columns for errors. The first failing row identifies the affected columns. This scan has a cost, so apply types once per staging query. |

For JSON, use `fnReadJson("metadata/source_manifest.json")[sources][hpi][period]`. For geography codes use type text. Keep pStartDate out of the readers so later transformations can retain prior observations for opening balances and growth comparisons.

## Failure behaviour

Power Query returns structured errors for invalid paths, download failures, invalid headers or JSON, schema mismatches, malformed type pairs and conversion errors. An invalid schema includes the missing and extra column names. A failing source should stop the affected query. Do not replace failures with empty tables.

## Reproduce the checks

On Windows with Power BI Desktop installed, use PowerShell 7 and [Microsoft.PowerQuery.SdkTools 2.160.2](https://www.nuget.org/packages/Microsoft.PowerQuery.SdkTools/2.160.2). Extract the NuGet package and supply the location of its PQTest executable from the property project directory.

~~~powershell
./powerbi/tests/Test-Functions.ps1 -PQTest 'C:\tools\Microsoft.PowerQuery.SdkTools\tools\PQTest.exe'
~~~

The script reads the M expressions from the project using Desktop's tabular library and runs 18 checks in a temporary query with anonymous GitHub access. It checks the CPI baseline, suppressed ASHE pay, refresh history, the district map, data types, culture and expected failures. The tests require internet access and use the selected repository revision. Run them separately from the Python pipeline tests. They do not change the report, store credentials in Git, or verify Power BI Service refresh.

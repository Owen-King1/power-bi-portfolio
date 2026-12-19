let
    cpi = fnReadCsv("processed/inflation.csv", {"Date", "CPI"}, true),
    typed = fnApplyDataTypes(cpi, {{"Date", type date}, {"CPI", type number}}),
    manifest = fnReadJson("metadata/source_manifest.json"),
    sample = #table({"Code", "Pay"}, {{"001", null}, {"002", "3.50"}}),
    converted = fnApplyDataTypes(sample, {{"Code", type text}, {"Pay", type number}}),
    checks = [
        BinaryDownload = Binary.Length(fnGetFile("processed/inflation.csv")) > 100,
        CsvHeaders = Table.ColumnNames(cpi) = {"Date","CPI"},
        CpiBaseline = Table.RowCount(typed) >= 323 and typed{0}[Date] = #date(2000,1,1) and typed{0}[CPI] = 71.9,
        JsonManifest = Record.HasFields(manifest[files], "processed/inflation.csv"),
        History = Table.RowCount(fnReadCsv("metadata/refresh_history.csv", {"CheckedUTC","RunID"})) >= 1,
        TopoJSON = List.Count(fnReadJson("lookups/boundaries.topojson")[objects][Districts][geometries]) >= 360,
        PayNull = Table.SelectRows(fnApplyDataTypes(fnReadCsv("processed/earnings.csv"), {{"Year",Int64.Type},{"MedianPayGBP",type number}}), each [AreaCode] = "E09000001" and [Year] = 2025){0}[MedianPayGBP] = null,
        CsvStrict = (try fnReadCsv("processed/inflation.csv", {"Date"}, true))[Error][Reason] = "SchemaMismatch",
        PathGuard = (try fnGetFile("../other.csv"))[Error][Reason] = "InvalidPath",
        BadJson = (try fnReadJson("processed/inflation.csv"))[Error][Reason] = "InvalidJson",
        Missing = (try fnValidateSchema(sample, {"Area"}))[Error][Detail][Missing] = {"Area"},
        Extra = (try fnValidateSchema(sample, {"Code"}, true))[Error][Detail][Unexpected] = {"Pay"},
        Flexible = Table.ColumnCount(fnValidateSchema(sample, {"Code"})) = 2,
        PreserveNull = converted{0}[Pay] = null and converted{0}[Code] = "001" and converted{1}[Pay] = 3.5,
        BadValue = (try fnApplyDataTypes(#table({"C"},{{"bad"}}), {{"C", type number}}))[Error][Detail][Columns] = {"C"},
        BadTypePair = (try fnApplyDataTypes(sample, {{"Pay","number"}}))[Error][Reason] = "TypeContract",
        DuplicateContract = (try fnValidateSchema(sample, {"Pay", "Pay"}))[Error][Reason] = "SchemaContract",
        Culture = fnApplyDataTypes(#table({"x"}, {{"3,5"}}), {{"x",type number}}, "de-DE"){0}[x] = 3.5
    ],
    results = Table.Buffer(Record.ToTable(checks)),
    failed = Table.SelectRows(results, each (try [Value] otherwise false) <> true)
in
    if Table.IsEmpty(failed) then results else error Error.Record("TestFailure", Text.Combine(failed[Name], ", "))

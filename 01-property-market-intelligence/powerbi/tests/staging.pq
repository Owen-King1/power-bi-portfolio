let
    Counts = Record.FromList(stgCoverage[Rows], stgCoverage[Table]),
    Audit = (name as text, data as table, expected as nullable number) as record =>
        let
            rows = Table.RowCount(data),
            untyped = Table.SelectRows(Table.Schema(data), each [Kind] = "any")
        in
            if rows = 0 or (expected <> null and rows <> expected) or not Table.IsEmpty(untyped)
            then error Error.Record("Audit", name & " has unexpected rows or untyped fields", [Rows=rows, Expected=expected])
            else [Query=name, Rows=rows, Columns=Table.ColumnCount(data)],
    Results = Table.FromRecords({
        Audit("stgHousePrices", stgHousePrices, Counts[house_prices]),
        Audit("stgSalesVolumes", stgSalesVolumes, Counts[sales_volumes]),
        Audit("stgPropertyPrices", stgPropertyPrices, Counts[property_prices]),
        Audit("stgBuyerTypes", stgBuyerTypes, Counts[buyer_types]),
        Audit("stgPurchaseMethods", stgPurchaseMethods, Counts[purchase_methods]),
        Audit("stgPropertyConditions", stgPropertyConditions, Counts[property_conditions]),
        Audit("stgInterestRates", stgInterestRates, Counts[interest_rates]),
        Audit("stgBankRateChanges", stgBankRateChanges, Counts[bank_rate_changes]),
        Audit("stgInflation", stgInflation, Counts[inflation]),
        Audit("stgEarnings", stgEarnings, Counts[earnings]),
        Audit("stgRentalPrices", stgRentalPrices, Counts[rental_prices]),
        Audit("stgGeography", stgGeography, Counts[geography]),
        Audit("stgPropertyTypes", stgPropertyTypes, Counts[property_types]),
        Audit("stgEvents", stgEvents, Counts[events]),
        Audit("stgDataQuality", stgDataQuality, Counts[data_quality]),
        Audit("stgRefreshHistory", stgRefreshHistory, null),
        Audit("stgCoverage", stgCoverage, 15),
        Audit("stgSourceManifest", stgSourceManifest, null)
    }),
    Checked = Table.Buffer(Results)
in
    if not Table.IsEmpty(Table.SelectRowsWithErrors(Checked)) then error "Staging audit returned cell errors"
    else if Table.RowCount(Checked) = 18 then Checked else error "Missing query"

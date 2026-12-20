let
    Audit = (name as text, input as table, expected as number) as record =>
        let
            Count = Table.RowCount(input),
            Clean = Table.IsEmpty(Table.SelectRowsWithErrors(input)),
            Good = Count = expected and Clean and Table.IsEmpty(Table.SelectRows(Table.Schema(input), each [Kind] = "any"))
        in [Query=name, Rows=Count, Verified=Good],
    LongAudit = (name as text, input as table, raw as table, prefixes as list, category as text, sales as logical) as record =>
        let
            Metrics = if sales then {"Price","Index","SalesVolume"} else {"Price","Index"},
            Expected = List.Sum(List.Transform(prefixes, (prefix) =>
                Table.RowCount(Table.SelectRows(Table.SelectColumns(raw, List.Transform(Metrics, each prefix & _)),
                    each List.NonNullCount(Record.FieldValues(_)) > 0)))),
            Summary = Audit(name, input, Expected),
            // Counts and totals are reconciliation checks only, never business aggregates.
            Stats = (values as list) as list =>
                let kept = List.Buffer(List.RemoveNulls(values))
                in {List.Count(kept), Number.Round(List.Sum(kept), 3)},
            Profile = (t as table, prefix as text) as list =>
                List.Transform(Metrics, (metric) => Stats(Table.Column(t, prefix & metric))),
            Grouped = Table.Group(input, {category}, {{"Profile", each Profile(_, "")}}),
            Actual = Record.FromList(Grouped[Profile], Table.Column(Grouped, category)),
            Match = List.AllTrue(List.Transform(prefixes, (g) => Record.Field(Actual, g) = Profile(raw, g)))
        in [Query=name, Rows=Summary[Rows], Verified=Summary[Verified] and Match],
    Synthetic = #table({"Date","AreaCode","NewPrice","NewIndex","NewSalesVolume","OldPrice","OldIndex","OldSalesVolume"},
        {{#date(2020,3,1), "N01", null, null, 0, 45000, 87.1, null},
         {#date(2020,4,1), "E01", null, null, null, 60000, 90, 5}}),
    Pairs = Table.Buffer(fnUnpivotSegments(Synthetic, [New="New", Old="Old"], "BuildStatus", true)),
    Samples = [
        Sparse = Table.RowCount(Pairs) = 3 and Pairs{0}[SalesVolume] = 0 and Pairs{0}[HasPrice] = false
            and Pairs{1}[Price] = 45000 and Pairs{1}[Index] = 87.1 and Pairs{1}[HasSales] = false
            and Pairs{2}[BuildStatusCode] = "Old" and Pairs{2}[SalesVolume] = 5,
        Period = fnReportingPeriod(Synthetic,true){0}[Frequency] = "Quarterly" and fnReportingPeriod(Synthetic,true){1}[PeriodEnd] = #date(2020,4,30),
        Rates = trInterestRates{0}[BankRate] = 0.0575 and trBankRateChanges{0}[InReportingWindow] = false,
        Growth = trHousePrices{0}[MonthlyGrowth] = stgHousePrices{0}[MonthlyChangePct] / 100,
        Suppression = Table.SelectRows(trEarnings, each [AreaCode]="E09000001" and [Year]=2025){0}[HasPay] = false,
        Labels = trPropertyPrices{0}[PropertyType] = "Detached" and trPropertyPrices{0}[Price] = stgPropertyPrices{0}[DetachedPrice],
        Flags = Table.IsEmpty(Table.SelectRows(trDataQuality, each [MissingPay] and [HasCoreInputs]))
    ],
    Counts = Record.FromList(stgCoverage[Rows], stgCoverage[Table]),
    Results = Table.Buffer(Table.FromRecords({
        LongAudit("trPropertyPrices", trPropertyPrices, stgPropertyPrices, stgPropertyTypes[Prefix], "PropertyTypeCode", false),
        LongAudit("trBuyerTypes", trBuyerTypes, stgBuyerTypes, {"FTB","FOO"}, "BuyerTypeCode", false),
        LongAudit("trPurchaseMethods", trPurchaseMethods, stgPurchaseMethods, {"Cash","Mortgage"}, "PurchaseMethodCode", true),
        LongAudit("trPropertyConditions", trPropertyConditions, stgPropertyConditions, {"New","Old"}, "BuildStatusCode", true),
        Audit("trHousePrices", trHousePrices, Counts[house_prices]),
        Audit("trSalesVolumes", trSalesVolumes, Counts[sales_volumes]),
        Audit("trInterestRates", trInterestRates, Counts[interest_rates]),
        Audit("trBankRateChanges", trBankRateChanges, Counts[bank_rate_changes]),
        Audit("trInflation", trInflation, Counts[inflation]),
        Audit("trEarnings", trEarnings, Counts[earnings]),
        Audit("trRentalPrices", trRentalPrices, Counts[rental_prices]),
        Audit("trDataQuality", trDataQuality, Counts[data_quality]),
        Audit("trEvents", trEvents, Counts[events])
    })),
    Failures = List.Select(Record.FieldNames(Samples), (key) => not Record.Field(Samples,key))
in
    if not List.IsEmpty(Failures) then error Text.Combine(Failures,", ") else Results

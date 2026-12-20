let
    Areas = List.Buffer(DimGeography[AreaKey]),
    Dates = List.Buffer(DimDate[Date]),
    First = List.Min(Dates),
    Last = List.Max(Dates),
    Valid = (field as text, values as list) as logical =>
        if List.Contains({"Date","PeriodEnd","EffectiveDate","SalesThrough"},field)
        then List.Min(values) >= First and List.Max(values) <= Last
        else if field = "Event" then not List.Contains(values,"")
        else List.IsEmpty(List.Difference(List.Distinct(values), Record.Field([
            AreaKey=Areas, PropertyTypeCode=DimPropertyType[PropertyTypeCode],
            BuildStatusCode=DimBuildStatus[BuildStatusCode], BuyerTypeCode=DimBuyerType[BuyerTypeCode],
            PurchaseMethodCode=DimPurchaseMethod[PurchaseMethodCode]],field))),
    Check = (name as text, fact as table, source as table, keys as list) as record =>
        let
            Data = Table.Buffer(fact),
            Count = Table.RowCount(Data),
            Fields = List.Union({keys, List.Intersect({Table.ColumnNames(Data),{"PeriodEnd","EffectiveDate","SalesThrough"}})}),
            Matched = List.AllTrue(List.Transform(Fields, (field) =>
                let Values = List.Buffer(Table.Column(Data,field))
                in List.NonNullCount(Values) = Count and Valid(field,Values))),
            Unique = Table.RowCount(Table.Distinct(Table.SelectColumns(Data, keys))) = Count,
            Clean = Table.IsEmpty(Table.SelectRowsWithErrors(Data)),
            Calendar = if Table.HasColumns(source, {"Date","PeriodEnd"}) then
                Table.IsEmpty(Table.SelectRows(source, each [PeriodEnd] <> Date.EndOfMonth([Date])))
                else true,
            Good = Calendar and Count > 0 and Count = Table.RowCount(source) and Clean and Matched and Unique
        in [Query=name, Rows=Count, Verified=Good],
    AreaDate = {"Date","AreaKey"}
in
    Table.FromRecords({
        Check("FactHousePrices", FactHousePrices, trHousePrices, AreaDate),
        Check("FactSalesVolumes", FactSalesVolumes, trSalesVolumes, AreaDate),
        Check("FactPropertyPrices", FactPropertyPrices, trPropertyPrices, AreaDate & {"PropertyTypeCode"}),
        Check("FactBuyerTypes", FactBuyerTypes, trBuyerTypes, AreaDate & {"BuyerTypeCode"}),
        Check("FactPurchaseMethods", FactPurchaseMethods, trPurchaseMethods, AreaDate & {"PurchaseMethodCode"}),
        Check("FactPropertyConditions", FactPropertyConditions, trPropertyConditions, AreaDate & {"BuildStatusCode"}),
        Check("FactRentalPrices", FactRentalPrices, trRentalPrices, AreaDate),
        Check("FactEarnings", FactEarnings, trEarnings, {"PeriodEnd","AreaKey"}),
        Check("FactInterestRates", FactInterestRates, trInterestRates, {"Date"}),
        Check("FactBankRateChanges", FactBankRateChanges, trBankRateChanges, {"EffectiveDate"}),
        Check("FactInflation", FactInflation, trInflation, {"Date"}),
        Check("FactEvents", FactEvents, trEvents, {"Date","Event"}),
        Check("FactDataQuality", FactDataQuality, trDataQuality, {"AreaKey"})
    })

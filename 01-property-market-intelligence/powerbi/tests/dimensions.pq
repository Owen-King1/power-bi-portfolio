let
    Check = (name as text, t as table, key as text, valid as logical) as record =>
        let
            Keys = List.Buffer(Table.Column(t,key)),
            Count = List.Count(Keys),
            Unique = Count > 0 and List.NonNullCount(Keys) = Count and not List.Contains(Keys,"")
                and List.Count(List.Distinct(Keys)) = Count,
            Clean = Table.IsEmpty(Table.SelectRowsWithErrors(t))
        in [Query=name, Rows=Count, Verified=Unique and Clean and valid],
    Segment = (dim as table, source as table, field as text) as record =>
        let
            Code = field & "Code",
            Fields = {Code, field},
            Pairs = Table.Distinct(Table.SelectColumns(source,Fields)),
            Missing = Table.NestedJoin(Pairs,Fields,dim,Fields,"Match",JoinKind.LeftAnti),
            Ordered = List.Sort(dim[SortOrder]) = {1..Table.RowCount(dim)}
        in Check("Dim" & field, dim, Code, Ordered and Table.IsEmpty(Missing)),
    Calendar = Table.Buffer(DimDate),
    Dates = List.Buffer(Calendar[Date]),
    Earliest = List.Min(Dates),
    Latest = List.Max(Dates),
    Continuous = Earliest = Date.StartOfYear(Earliest) and Latest = Date.EndOfYear(Latest)
        and List.Count(Dates) = Duration.Days(Latest - Earliest) + 1,
    ValidDates = List.AllTrue(List.Transform({trHousePrices[Date],trSalesVolumes[Date],trRentalPrices[Date],
        trBankRateChanges[EffectiveDate],trInterestRates[Date],trEvents[Date],trEarnings[PeriodEnd],trInflation[Date],
        stgPropertyPrices[Date],stgBuyerTypes[Date],stgPurchaseMethods[Date],stgPropertyConditions[Date]},
        (values) => List.Min(values) >= Earliest and List.Max(values) <= Latest)),
    Window = List.Min(Table.SelectRows(Calendar, each [InReportingWindow])[Date]) = pStartDate,
    Geo = Table.Buffer(DimGeography),
    Screen = Table.SelectRows(Geo, each [ScreeningArea])[AreaCode],
    Covered = List.AllTrue(List.Transform({stgHousePrices,stgSalesVolumes,stgRentalPrices,stgEarnings,
        stgPropertyPrices,stgBuyerTypes,stgPurchaseMethods,stgPropertyConditions,trDataQuality},
        (source) => List.IsEmpty(List.Difference(List.Distinct(source[AreaCode]), Geo[AreaCode])))),
    Eligible = List.Sort(Screen) = List.Sort(trDataQuality[AreaCode])
in
    Table.FromRecords({
        Check("DimDate", Calendar, "Date", Continuous and Window and ValidDates),
        Check("DimGeography", Geo, "AreaKey", Covered and Eligible and List.IsDistinct(Geo[AreaCode])),
        Segment(DimPropertyType,trPropertyPrices,"PropertyType"),
        Segment(DimBuyerType,trBuyerTypes,"BuyerType"),
        Segment(DimPurchaseMethod,trPurchaseMethods,"PurchaseMethod"),
        Segment(DimBuildStatus,trPropertyConditions,"BuildStatus")
    })

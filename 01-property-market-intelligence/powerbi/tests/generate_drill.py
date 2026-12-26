"""Generate DAX checks from the published HPI files for each drill level."""
import csv
from pathlib import Path
from datetime import date

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1] / "data/processed"
TYPES = ("Detached", "Flat", "SemiDetached", "Terraced")


def observations():
    values = {}
    for file, kinds in [("house_prices", ("",)), ("property_prices", TYPES)]:
        with (DATA / (file + ".csv")).open(encoding="utf-8-sig") as source:
            for row in csv.DictReader(source):
                if row["AreaCode"] not in {"K02000001", "E08000035"}:
                    continue
                for kind in kinds:
                    raw = row[kind + "Index"]
                    if raw:
                        values[row["AreaCode"], row["Date"], kind] = float(raw)
    return values


def generate(values, months):
    """Use real groupings so ISINSCOPE sees the same axis as the visual."""
    label, periods = {12: ("Year", 5), 3: ("Quarter", 4), 1: ("Month", 3)}[months]
    anchor = 2024 * 12 + 11 if months == 12 else 2022 * 12 + (11 if months == 3 else 5)

    def stamp(index):
        return date(index // 12, index % 12 + 1, 1)

    filters = ['TREATAS ( { "Leeds" }, DimGeography[Area] )', 'TREATAS ( { 2024 }, DimDate[Year] )']
    if months < 12:
        filters.append("TREATAS ( { DATE ( 2022, 12, 1 ) }, 'Comparison Axis'[Year ending] )")
    if months == 1:
        filters.append("TREATAS ( { DATE ( 2022, 6, 1 ) }, 'Comparison Axis'[Quarter ending] )")
    cases = []
    for mask in range(16):
        selected = [k for bit, k in enumerate(TYPES) if mask & (1 << bit)]
        kinds = selected if 0 < len(selected) < 4 else [""]

        def level(code, index):
            return sum(values[code, stamp(index).isoformat(), k] for k in kinds) / len(kinds)

        for step in range(periods):
            at = anchor - step * months
            local, uk = (level(code, at) / level(code, at - months) - 1 for code in ("E08000035", "K02000001"))
            cases.append(f'        {{ {mask}, {stamp(at):%Y%m}, {local:.12f}, {uk:.12f} }}')
    rows = ",\n".join(cases)
    context = ", ".join(filters)
    axis = f"'Comparison Axis'[{label} ending]"
    return f"""-- Generated from the HPI snapshot by generate_drill.py. Mask 0 clears the property filter.
EVALUATE
VAR _Expected = DATATABLE ( "Mask", INTEGER, "Stamp", INTEGER, "LocalRate", DOUBLE, "UKRate", DOUBLE, {{
{rows}
}} )
VAR _Kinds = DATATABLE ( "Kind", STRING, "Bit", INTEGER, {{
    {{ "Detached", 1 }}, {{ "Flat", 2 }}, {{ "SemiDetached", 4 }}, {{ "Terraced", 8 }}
}} )
RETURN GENERATE (
    GENERATESERIES ( 0, 15 ),
    VAR _Mask = [Value]
    VAR _Names = SELECTCOLUMNS ( FILTER ( _Kinds, _Mask = 0 || MOD ( INT ( _Mask / [Bit] ), 2 ) = 1 ), "Name", [Kind] )
    VAR _Pick = TREATAS ( _Names, DimPropertyType[Property type code] )
    VAR _Want = ADDCOLUMNS ( FILTER ( _Expected, [Mask] = _Mask ), "@Spread", ROUND ( 100 * ( [LocalRate] - [UKRate] ), 9 ) )
    VAR _Bars = SUMMARIZECOLUMNS ( {axis}, {context}, _Pick,
        "Local", [Period Local], "National", [Period UK], "Lead", [Period Lead], "Lag", [Period Lag], "UKOnly", [Period National] )
    VAR _Match = FILTER ( _Bars,
        VAR _Key = YEAR ( {axis} ) * 100 + MONTH ( {axis} )
        VAR _Ref = FILTER ( _Want, [Stamp] = _Key )
        VAR _Gap = MAXX ( _Ref, [@Spread] )
        RETURN COUNTROWS ( _Ref ) = 1 && ISBLANK ( [UKOnly] ) &&
            ABS ( [Local] - MAXX ( _Ref, [LocalRate] ) ) < 1E-7 &&
            ABS ( [National] - MAXX ( _Ref, [UKRate] ) ) < 1E-7 &&
            IF ( _Gap >= 0, ISBLANK ( [Lag] ) && NOT ISBLANK ( [Lead] ) && ABS ( [Lead] - _Gap ) < 1E-7,
                ISBLANK ( [Lead] ) && NOT ISBLANK ( [Lag] ) && ABS ( [Lag] - _Gap ) < 1E-7 ) )
    VAR _Text = CALCULATE ( [Comparison Insight], {context}, _Pick )
    VAR _Best = MAXX ( TOPN ( 1, _Want, [@Spread], DESC, [Stamp], DESC ), [Stamp] )
    VAR _Worst = MAXX ( TOPN ( 1, _Want, [@Spread], ASC, [Stamp], DESC ), [Stamp] )
    VAR _Wins = COUNTROWS ( FILTER ( _Want, [@Spread] > 0 ) ) + 0
    RETURN ROW ( "Bars", COUNTROWS ( _Match ), "Pass", COUNTROWS ( _Bars ) = {periods} && COUNTROWS ( _Match ) = {periods} &&
        CONTAINSSTRING ( _Text, _Wins & " of {periods} {label.lower()}s" ) &&
        CONTAINSSTRING ( _Text, "Best  " & FORMAT ( DATE ( INT ( _Best / 100 ), MOD ( _Best, 100 ), 1 ), "MMM yyyy" ) ) &&
        CONTAINSSTRING ( _Text, "Weakest  " & FORMAT ( DATE ( INT ( _Worst / 100 ), MOD ( _Worst, 100 ), 1 ), "MMM yyyy" ) ) )
)
"""


if __name__ == "__main__":
    source = observations()
    for length, name in [(12, "year"), (3, "quarter"), (1, "month")]:
        (HERE / f"drill-{name}.dax").write_text(generate(source, length), encoding="utf-8")

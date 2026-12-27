"""Offline checks for the shared UK Property Desktop project."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "project"
MAIN = [
    "Executive Overview", "Market Trends", "Geographic Intelligence",
    "Property Type Analysis", "Affordability & Economics",
    "Investment Opportunities", "Investment Simulator", "Market Explorer",
]


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def column_names(text):
    """Desktop drops quotes around simple TMDL identifiers when saving."""
    return {name.strip("'") for name in re.findall(r"^\tcolumn (.+)$", text, re.M)}


def check_relationships(model, definition, dimensions):
    facts = {f.stem for f in (definition / "tables").glob("Fact*.tmdl") if f.stem[4].isupper()}
    segments = {"FactPropertyPrices": "DimPropertyType", "FactBuyerTypes": "DimBuyerType",
                "FactPropertyConditions": "DimBuildStatus", "FactPurchaseMethods": "DimPurchaseMethod"}
    national = {"FactInterestRates", "FactInflation", "FactBankRateChanges"}
    expected = set()
    for fact in facts:
        if fact != "FactDataQuality":
            role = {"FactEarnings": "PeriodEnd", "FactBankRateChanges": "EffectiveDate"}
            expected.add((fact, role.get(fact, "Date"), "DimDate", True))
        if fact not in national:
            expected.add((fact, "AreaKey", "DimGeography", True))
    for fact, dim in segments.items():
        expected.add((fact, dimensions[dim], dim, True))
    expected.update({("FactInterestRates", "EffectiveDate", "DimDate", False),
                     ("FactDataQuality", "SalesThrough", "DimDate", False)})
    columns = {}
    for name in facts | set(dimensions):
        text = (definition / "tables" / f"{name}.tmdl").read_text(encoding="utf-8-sig")
        for part in text.split("\n\tcolumn ")[1:]:
            lines = part.splitlines()
            props = dict(s.strip().split(": ", 1) for s in lines[1:] if ": " in s)
            columns[name + "." + lines[0].strip("'")] = (props["sourceColumn"], props["dataType"])
    seen = set()
    ids = set()
    text = (definition / "relationships.tmdl").read_text(encoding="utf-8-sig")
    for block in text.strip().split("\n\n"):
        lines = block.splitlines()
        require(lines[0] not in ids, "Duplicate relationship ID")
        ids.add(lines[0])
        rel = dict(s.strip().split(": ", 1) for s in lines[1:])
        require(rel.get("fromCardinality", "many") == "many"
                and rel.get("toCardinality", "one") == "one"
                and rel.get("crossFilteringBehavior", "oneDirection") == "oneDirection",
                f"Unexpected cardinality or direction in {lines[0]}")
        left, right = rel["fromColumn"], rel["toColumn"]
        fact, dim = left.split(".")[0], right.split(".")[0]
        key, kind = columns[left.replace("'", "")]
        require(columns[right.replace("'", "")] == (dimensions[dim], kind), f"Invalid target for {left}")
        seen.add((fact, key, dim, rel.get("isActive", "true") == "true"))
    require(seen == expected and len(ids) == len(expected), f"Check filter paths {seen ^ expected}")
    views = read(model / "diagramLayout.json")["diagrams"]
    inventory = facts | set(dimensions) | {"Report Measures", "Purchase Budget", "Market Sensitivity"}
    for path in (definition / "tables").glob("*.tmdl"):
        if "= calculated" in path.read_text(encoding="utf-8-sig"):
            inventory.add(path.stem)
            require(f"ref table '{path.stem}'" in (definition / "model.tmdl").read_text(encoding="utf8"),
                    f"Missing calculated table reference {path.stem}")
    for view in views:
        names = [node["nodeIndex"] for node in view["nodes"]]
        require(len(names) == len(set(names)) and set(names) <= inventory,
                f"Check diagram {view['name']}")
    require(set(n["nodeIndex"] for n in views[0]["nodes"]) == inventory,
            "Incomplete model overview")
    print(f"Verified {len(ids)} single-direction relationships and {len(views)} layouts.")


def check_metadata(definition):
    total = hidden = grouped = 0
    for path in (definition / "tables").glob("*.tmdl"):
        text = path.read_text(encoding="utf-8-sig")
        require(text.startswith("/// "), f"Missing table description in {path.name}")
        blocks = re.split(r"(?=^\tcolumn )", text, flags=re.M)
        require(len(blocks) - 1 == len(re.findall(r"^\t/// .+\n\tcolumn ", text, re.M)),
                f"Missing field descriptions in {path.name}")
        for block in blocks[1:]:
            props = dict(s.strip().split(": ", 1) for s in block.splitlines() if ": " in s)
            # DAX calculated columns infer their type and have an expression instead of a source column.
            header = block.splitlines()[0]
            if " = " in header:
                name, expression = header.split(" = ", 1)
                require(expression.strip() and "sourceColumn" not in props,
                        f"Invalid calculated column in {path.name}")
                key = name.strip()
            else:
                key = props["sourceColumn"]
                require("dataType" in props, f"Missing type for {path.stem}.{key}")
            label = f"{path.stem}.{key}"
            total += 1
            hidden += "isHidden" in block
            grouped += "displayFolder" in props
            require(props["summarizeBy"] == "none", f"Unexpected summarisation in {label}")
            if key == "AreaKey":
                require("isHidden" in block and props["dataType"] == "int64", label)
            if key == "AreaCode":
                require(path.stem == "DimGeography" and props["dataType"] == "string"
                        and "isHidden" not in block, label)
            if key == "PeriodEnd":
                require(path.stem == "FactEarnings", f"Redundant period end in {label}")
            if props.get("dataType") == "decimal":
                require("£" in props.get("formatString", ""), label)
            if key in {"MonthlyGrowth", "AnnualGrowth", "CoefficientOfVariation", "BankRate"}:
                require(props.get("formatString") == "0.00%", label)
    print(f"Verified {total} described columns, {hidden} hidden and {grouped} in folders.")


def check(root):
    entry = read(root / "UKProperty.pbip")
    report = root / entry["artifacts"][0]["report"]["path"]
    require(report.resolve() == root / "UKProperty.Report", "Unexpected report path")
    ref = read(report / "definition.pbir")["datasetReference"]["byPath"]["path"]
    model = (report / ref).resolve()
    require(not Path(ref).is_absolute() and model == root / "UKProperty.SemanticModel",
            "The model must be linked by a relative project path")
    read(model / "definition.pbism")
    for file in ("version.json", "report.json"):
        read(report / "definition" / file)
    pages = report / "definition" / "pages"
    index = read(pages / "pages.json")
    order = index["pageOrder"]
    require(len(order) == len(set(order)) and len(order) >= len(MAIN), "Invalid page list")
    require(index["activePageName"] in order, "Invalid active page")
    if (report / ".pbi" / "localSettings.json").exists() and index["activePageName"] != order[0]:
        print("Local session opens on another page. Check Executive Overview before publishing.")
    else:
        require(index["activePageName"] == order[0], "Open on Executive Overview")
    for key, title in zip(order, MAIN):
        page = read(pages / key / "page.json")
        require((page["name"], page["displayName"]) == (key, title), f"Check page {title}")
        require((page["width"], page["height"]) == (1280, 720), f"Check canvas {title}")
    definition = model / "definition"
    require((definition / "database.tmdl").is_file(), "Missing database definition")
    lines = {s.strip() for s in (definition / "model.tmdl").read_text(encoding="utf-8-sig").splitlines()}
    for setting in ("culture: en-GB", "sourceQueryCulture: en-GB",
                    "discourageImplicitMeasures", "annotation __PBI_TimeIntelligenceEnabled = 0"):
        require(setting in lines, f"Check model setting {setting}")
    expressions = (definition / "expressions.tmdl").read_text(encoding="utf-8-sig")
    require("queryGroup '00 Parameters'" in lines, "Missing parameter group")
    for name in ("pGitHubOwner", "pRepository", "pGitHubRef", "pDataFolder", "pStartDate"):
        label = f"expression {name} = "
        require(expressions.count(label) == 1, f"Expected one {name}")
        block = expressions.split(label)[1].split("\nexpression ")[0]
        kind = "Date" if name == "pStartDate" else "Text"
        for token in ("IsParameterQuery=true", "IsParameterQueryRequired=true",
                      f'Type="{kind}"', "queryGroup: '00 Parameters'"):
            require(token in block, f"Check {name} metadata: {token}")
    require("expression cfgDataPath =" in expressions, "Missing GitHub relative path")
    require("queryGroup '01 Functions'" in lines, "Missing function group")
    for name in ("fnGetFile", "fnReadCsv", "fnReadJson", "fnValidateSchema", "fnApplyDataTypes",
                 "fnUnpivotSegments", "fnReportingPeriod", "fnAddAreaKey"):
        label = f"expression {name} ="
        require(expressions.count(label) == 1, f"Expected one {name}")
        block = expressions.split(label)[1].split("\nexpression ")[0]
        for token in ("=>", "queryGroup: '01 Functions'", "PBI_ResultType = Function"):
            require(token in block, f"Check {name} metadata: {token}")
    require("queryGroup '02 Staging'" in lines, "Missing staging group")
    queries = [x for x in expressions.split("\nexpression ") if x.startswith("stg")]
    require(len(queries) == 17, "Expected 17 staging queries")
    paths = set()
    for block in queries:
        name = block.split()[0]
        for token in ("queryGroup: '02 Staging'", "PBI_ResultType = Table", "fnApplyDataTypes("):
            require(token in block, f"Check {name} metadata: {token}")
        file = block.split('File = "', 1)[1].split('"', 1)[0]
        paths.add(file)
        require(("fnReadJson(" if file.endswith(".json") else "fnReadCsv(") in block,
                f"Check {name} reader")
    data = root.parents[1] / "data"
    expected = {file.relative_to(data).as_posix() for file in data.glob("*/*.csv")
                if file.parent.name in {"processed", "lookups", "metadata"}}
    expected.discard("lookups/events.csv")  # Archived source outside the report.
    require(paths == expected | {"metadata/source_manifest.json"}, "Unexpected staging files")
    print("Verified 17 staging queries against the published file list.")
    group = "02a Transformations"
    require(f"queryGroup '{group}'" in lines, "Missing transformation group")
    derived = [block for block in expressions.split("\nexpression ") if block.startswith("tr")]
    require(len(derived) == 12, "Expected 12 transformation queries")
    for block in derived:
        name = block.split()[0]
        require(f"queryGroup: '{group}'" in block and "PBI_ResultType = Table" in block,
                f"Check {name} configuration")
        require("stg" + name[2:] in block and "Web.Contents(" not in block,
                f"Reference the corresponding staging query in {name}")
    dimensions = {
        "DimDate": "Date", "DimGeography": "AreaKey",
        "DimPropertyType": "PropertyTypeCode", "DimBuyerType": "BuyerTypeCode",
        "DimPurchaseMethod": "PurchaseMethodCode", "DimBuildStatus": "BuildStatusCode",
    }
    require("queryGroup '03 Dimensions'" in lines, "Missing dimension group")
    for name, key in dimensions.items():
        require(f"ref table {name}" in lines, f"Missing table reference for {name}")
        table = (definition / "tables" / f"{name}.tmdl").read_text(encoding="utf-8-sig")
        for token in (f"table {name}", f"partition {name} = m", "mode: import",
                      "queryGroup: '03 Dimensions'"):
            require(token in table, f"Check {name} import configuration")
        columns = table.split("\n\tcolumn ")[1:]
        keys = [c for c in columns if "isKey" in c]
        require(len(keys) == 1 and f"sourceColumn: {key}" in keys[0]
                and "isNullable: false" in keys[0], f"Check {name} key")
        if name == "DimDate":
            require("dataCategory: Time" in table and "hierarchy Calendar" in table.replace("'", ""),
                    "Check calendar metadata")
    require("queryGroup '04 Facts'" in lines, "Missing fact group")
    for block in derived:
        source = block.split()[0]
        name = "Fact" + source[2:]
        require(f"ref table {name}" in lines, f"Missing table reference for {name}")
        table = (definition / "tables" / f"{name}.tmdl").read_text(encoding="utf-8-sig")
        fields = [line.strip().removeprefix("sourceColumn: ") for line in table.splitlines()
                  if line.strip().startswith("sourceColumn: ")]
        require(fields and len(fields) == len(set(fields)) == table.count("summarizeBy: none"),
                f"Check column uniqueness and aggregation defaults in {name}")
        columns = ", ".join(json.dumps(field) for field in fields)
        if "AreaKey" in fields:
            source = f"fnAddAreaKey({source})"
        for token in (f"table {name}", f"partition {name} = m", "mode: import",
                      "queryGroup: '04 Facts'", f"Table.SelectColumns({source}, {{{columns}}})"):
            require(token in table, f"Check {name} projection and partition")
    print("Verified twelve fact partitions and field mappings.")
    require("ref table 'Report Measures'" in lines, "Missing measure table")
    require("ref table 'Purchase Budget'" in lines, "Missing budget selector")
    require("ref table 'Market Sensitivity'" in lines, "Missing sensitivity selector")
    check_relationships(model, definition, dimensions)
    check_metadata(definition)
    print("Verified six dimension tables and their keys.")
    print("Verified eight shared functions and twelve transformation references.")
    print("Verified five required Power Query parameters and the path query.")
    print(f"Verified project references, {len(MAIN)} main canvases and model defaults.")


if __name__ == "__main__":
    check(ROOT)

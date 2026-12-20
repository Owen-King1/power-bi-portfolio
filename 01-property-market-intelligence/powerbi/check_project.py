"""Offline checks for the shared UK Property Desktop project."""
import json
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
                 "fnUnpivotSegments", "fnReportingPeriod"):
        label = f"expression {name} ="
        require(expressions.count(label) == 1, f"Expected one {name}")
        block = expressions.split(label)[1].split("\nexpression ")[0]
        for token in ("=>", "queryGroup: '01 Functions'", "PBI_ResultType = Function"):
            require(token in block, f"Check {name} metadata: {token}")
    require("queryGroup '02 Staging'" in lines, "Missing staging group")
    queries = [x for x in expressions.split("\nexpression ") if x.startswith("stg")]
    require(len(queries) == 18, "Expected 18 staging queries")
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
    require(paths == expected | {"metadata/source_manifest.json"}, "Unexpected staging files")
    print("Verified 18 staging queries against the published file list.")
    group = "02a Transformations"
    require(f"queryGroup '{group}'" in lines, "Missing transformation group")
    derived = [block for block in expressions.split("\nexpression ") if block.startswith("tr")]
    require(len(derived) == 13, "Expected 13 transformation queries")
    for block in derived:
        name = block.split()[0]
        require(f"queryGroup: '{group}'" in block and "PBI_ResultType = Table" in block,
                f"Check {name} configuration")
        require("stg" + name[2:] in block and "Web.Contents(" not in block,
                f"Reference the corresponding staging query in {name}")
    dimensions = {
        "DimDate": "Date", "DimGeography": "AreaCode",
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
        columns = table.split("column '")[1:]
        keys = [c for c in columns if "isKey" in c]
        require(len(keys) == 1 and f"sourceColumn: {key}" in keys[0]
                and "isNullable: false" in keys[0], f"Check {name} key")
        if name == "DimDate":
            require("dataCategory: Time" in table and "hierarchy 'Calendar'" in table,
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
        for token in (f"table {name}", f"partition {name} = m", "mode: import",
                      "queryGroup: '04 Facts'", f"Table.SelectColumns({source}, {{{columns}}})"):
            require(token in table, f"Check {name} projection and partition")
    print("Verified thirteen fact partitions and field mappings.")
    print("Verified six dimension tables and their keys.")
    print("Verified seven shared functions and thirteen transformation references.")
    print("Verified five required Power Query parameters and the path query.")
    print(f"Verified project references, {len(MAIN)} main canvases and model defaults.")


if __name__ == "__main__":
    check(ROOT)

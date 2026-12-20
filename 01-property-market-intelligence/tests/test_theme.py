"""Check the reusable theme against the copy saved by Power BI Desktop."""
from powerbi.check_project import ROOT, read

REPORT = ROOT / "UKProperty.Report"
SOURCE = ROOT.parents[2] / "brand" / "Whitfell-Pine-Copper.json"


def test_report_theme_matches_source():
    config = read(REPORT / "definition/report.json")
    theme = config["themeCollection"]["customTheme"]
    assert theme["type"] == "RegisteredResources"
    resource, = [item for package in config["resourcePackages"]
                 if package["type"] == theme["type"]
                 for item in package["items"]
                 if item["name"] == theme["name"] and item["type"] == "CustomTheme"]
    embedded = read(REPORT / "StaticResources" / theme["type"] / resource["path"])
    source = read(SOURCE)
    # Desktop extends the palette on save. Preserve the curated prefix exactly.
    embedded["dataColors"] = embedded["dataColors"][:len(source["dataColors"])]
    assert embedded == source


def test_theme_roles_and_type():
    theme = read(SOURCE)
    assert theme["dataColors"][:2] == ["#006E69", "#A34E24"]
    assert [theme[key] for key in ("good", "neutral", "bad")] == ["#176343", "#895609", "#A1323C"]
    styles = theme["visualStyles"]
    assert styles["page"]["*"]["background"][0]["color"]["solid"]["color"] == "#F6F5F0"
    for heading, size in (("Page heading", 24), ("Section heading", 17)):
        text = styles["textbox"][heading]["text"][0]
        assert (text["fontFamily"], text["fontSize"]) == ("Georgia", size)
    for role, size in (("label", 12), ("title", 13), ("callout", 26)):
        text = theme["textClasses"][role]
        assert text["fontFace"].startswith("Segoe UI") and text["fontSize"] == size


def test_theme_contrast():
    def luminance(code):
        channels = [int(code[i:i+2], 16) / 255 for i in (1, 3, 5)]
        return sum(w * (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
                   for w, c in zip((0.2126, 0.7152, 0.0722), channels))

    theme = read(SOURCE)
    colours = [theme[k] for k in ("foreground", "secondLevelElements", "maximum", "good", "bad", "neutral")]
    for bg in ("background", "secondaryBackground"):
        for colour in colours + theme["dataColors"]:
            assert (luminance(theme[bg]) + 0.05) / (luminance(colour) + 0.05) >= 4.5, colour

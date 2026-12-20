"""Boundary checks for GB market screening."""
from powerbi.tests.reconcile_screening import factors, thin_market
from powerbi.check_project import ROOT


def test_thin_warning_boundary():
    assert thin_market(499, 500)
    assert not thin_market(500, 500)


def test_complete_constant_series():
    assert factors([100] * 61, [1] * 24, [240000] * 12, 40000) == (0, 6, 0, 0, 0)
    assert factors([100] * 61, [0] * 12 + [1] * 12, [240000] * 12, 40000)[2] == -1


def test_missing_factor_inputs():
    inputs = [[100] * 61, [1] * 24, [240000] * 12, 40000]
    for i, bad in [(0, [100] * 60), (0, [100] * 60 + [0]), (1, [1] * 23),
                   (1, [1] * 12 + [0] * 12), (2, [240000] * 11), (3, None)]:
        changed = inputs.copy()
        changed[i] = bad
        assert factors(*changed) is None


def test_independent_sensitivity():
    definition = ROOT / "UKProperty.SemanticModel" / "definition"
    table = (definition / "tables/Market Sensitivity.tmdl").read_text(encoding="utf8")
    assert 'source = { "Include", "Exclude" }' in table
    assert "Market Sensitivity" not in (definition / "relationships.tmdl").read_text(encoding="utf8")

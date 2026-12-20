"""Boundary cases for the independent time-series reference calculation."""
from powerbi.tests.reconcile_time import expected


def test_complete_windows_and_reported_zero():
    prices = {"K02000001": dict.fromkeys(range(61), 100)}
    volumes = {"K02000001": dict.fromkeys(range(24), 10)}
    volumes["K02000001"][0] = 0
    results = expected(prices, volumes, "K02000001")
    assert results == (0, 0, 0, 0, 110, 120, 110 / 120 - 1, 0)


def test_interior_gaps_and_zero_denominator():
    prices = {"K02000001": dict.fromkeys(range(61), 100)}
    volumes = {"K02000001": dict.fromkeys(range(24), 0)}
    del prices["K02000001"][15]
    del volumes["K02000001"][3]
    assert expected(prices, volumes, "K02000001") == (0, 0, 0, 0, None, 0, None, None)
    volumes["K02000001"][3] = 10
    assert expected(prices, volumes, "K02000001")[4:7] == (10, 0, None)

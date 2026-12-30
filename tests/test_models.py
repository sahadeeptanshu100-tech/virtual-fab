"""Every test marked PUBLISHED compares the model with an outside number."""
import json
import re
from pathlib import Path

import pytest

from fab import economics as eco
from fab import lithography as litho
from fab import transistor as tr
from fab import yields as yl

NODES = eco.load_nodes()


def test_published_high_na_prediction():
    """PUBLISHED: fit k1 on the 0.33 NA tool (13 nm), predict 0.55 NA (8 nm)."""
    k1 = litho.k1_from_result(13, 13.5, 0.33)
    assert litho.half_pitch(13.5, 0.55, k1) == pytest.approx(8, rel=0.05)


def test_published_immersion_is_near_the_limit():
    """PUBLISHED: 38 nm at 193 nm light and 1.35 NA."""
    k1 = litho.k1_from_result(38, 193, 1.35)
    assert 0.25 < k1 < 0.28


def test_impossible_k1_is_rejected():
    with pytest.raises(ValueError):
        litho.half_pitch(193, 1.35, 0.2)


def test_splitting_the_pattern():
    assert litho.exposures_needed(45, 193, 1.35, 0.27) == 1
    assert litho.exposures_needed(20, 193, 1.35, 0.27) == 2
    assert litho.exposures_needed(14, 193, 1.35, 0.27) == 3
    assert litho.exposures_needed(14, 13.5, 0.33) == 1


def test_3d_transistors_beat_flat():
    fin = tr.gain_over_flat(tr.finfet_width(2, 44, 7), 56)
    gaa = tr.gain_over_flat(tr.gaa_width(3, 30, 6), 50)
    assert fin > 3 and gaa > 3


def test_monte_carlo_matches_formula():
    for area, d in [(50, 0.1), (100, 0.5), (600, 0.1)]:
        assert yl.simulate(area, d) == pytest.approx(yl.poisson(area, d), abs=0.015)


def test_yield_round_trip():
    d = yl.defects_from_yield(17.92, 0.80)
    assert yl.poisson(17.92, d) == pytest.approx(0.80)


def test_zero_defects_is_perfect():
    assert yl.poisson(100, 0) == yl.murphy(100, 0) == yl.simulate(100, 0) == 1


def test_break_even_really_breaks_even():
    y = eco.break_even_yield(NODES[7], NODES[28], 0.8)
    assert eco.cost_per_billion(NODES[7], y) == pytest.approx(
        eco.cost_per_billion(NODES[28], 0.8))


def test_page_uses_the_same_data():
    page = (Path(__file__).parent.parent / "docs" / "index.html").read_text()
    rows = json.loads(re.search(r"const NODES = (\[.*?\]);", page, re.S).group(1))
    for node, price, density in rows:
        assert NODES[node]["wafer_price_usd"] == price
        assert NODES[node]["density_mtr_per_mm2"] == density

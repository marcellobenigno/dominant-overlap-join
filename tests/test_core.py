"""
Decision rules and field names (pure Python, no QGIS needed):

    python -m pytest -v tests/test_core.py
"""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dominant_overlap_join import core  # noqa: E402
from dominant_overlap_join.core import (ASSIGNED, TIE, NO_INTERSECTION, NO_GEOMETRY,  # noqa: E402
                                        decide)


def test_single_winner_gets_value_and_percent():
    d = decide(100.0, [("a", 70.0), ("b", 30.0)])
    assert d.status == ASSIGNED and d.key == "a" and d.percent == pytest.approx(70.0)


def test_no_minimum_coverage_15_beats_10():
    d = decide(100.0, [("a", 15.0), ("b", 10.0)])
    assert d.status == ASSIGNED and d.key == "a" and d.percent == pytest.approx(15.0)


def test_order_of_candidates_does_not_matter():
    assert decide(100.0, [("b", 10.0), ("a", 15.0)]).key == "a"


def test_exact_tie():
    d = decide(100.0, [("a", 50.0), ("b", 50.0)])
    assert d.status == TIE and d.key is None and d.percent is None and d.tied == 2


def test_floating_point_noise_is_a_tie_even_with_zero_tolerance():
    a = 0.1 + 0.2            # 0.30000000000000004
    d = decide(1.0, [("a", a), ("b", 0.3)], tie_tolerance=0)
    assert d.status == TIE


def test_tie_tolerance_in_percentage_points_of_input_area():
    # areas differ by 0.5 % of the input area
    assert decide(1000.0, [("a", 400.0), ("b", 395.0)], 0.4).status == ASSIGNED
    assert decide(1000.0, [("a", 400.0), ("b", 395.0)], 0.5).status == TIE
    assert decide(1000.0, [("a", 400.0), ("b", 395.0)], 0.6).status == TIE


def test_tie_tolerance_does_not_depend_on_units():
    # same geometry in m² and in km²
    assert decide(1e6, [("a", 5e5), ("b", 4.99e5)], 0.2).status == TIE
    assert decide(1.0, [("a", 0.5), ("b", 0.499)], 0.2).status == TIE


def test_three_way_tie_counts_all():
    assert decide(90.0, [("a", 30.0), ("b", 30.0), ("c", 30.0)]).tied == 3


def test_tie_only_between_the_largest():
    d = decide(100.0, [("a", 40.0), ("b", 30.0), ("c", 30.0)])
    assert d.status == ASSIGNED and d.key == "a"


def test_no_overlaps_and_zero_areas():
    assert decide(100.0, []).status == NO_INTERSECTION
    assert decide(100.0, [("a", 0.0), ("b", 0.0)]).status == NO_INTERSECTION


def test_slivers_below_tolerance_are_no_intersection():
    assert decide(1e6, [("a", 1e-9)]).status == NO_INTERSECTION


def test_sliver_next_to_real_winner_is_ignored():
    d = decide(100.0, [("a", 1e-14), ("b", 2.0)])
    assert d.status == ASSIGNED and d.key == "b"


def test_invalid_input_area_means_no_geometry():
    for area in (0.0, -1.0, float("nan"), None):
        assert decide(area, [("a", 1.0)]).status == NO_GEOMETRY


def test_nan_overlap_area_is_ignored():
    d = decide(100.0, [("a", float("nan")), ("b", 20.0)])
    assert d.status == ASSIGNED and d.key == "b"


def test_percent_capped_at_100():
    assert decide(100.0, [("a", 100.0000000001)]).percent == 100.0


def test_key_can_be_any_hashable_and_none_value_is_kept_by_caller():
    assert decide(10.0, [(0, 6.0), (1, 4.0)]).key == 0


# ---- field names ----------------------------------------------------------------------
def test_shapefile_detection():
    assert core.is_shapefile("/tmp/out.shp")
    assert core.is_shapefile("C:/data/OUT.SHP")
    assert core.is_shapefile("ogr:dbname='/tmp/x' format='ESRI Shapefile'")
    for dest in ("/tmp/out.gpkg", "TEMPORARY_OUTPUT", "memory:", "", None,
                 "/tmp/out.gpkg|layername=shp"):
        assert not core.is_shapefile(dest)


def test_unique_name_avoids_existing_case_insensitive():
    assert core.unique_name("zona", ["ZONA", "zona_1"]) == "zona_2"
    assert core.unique_name("zona", ["area"]) == "zona"


def test_unique_name_respects_limit():
    name = core.unique_name("classification", ["classifica"], limit=10)
    assert name == "classifi_1" and len(name) <= 10


def test_unique_name_compares_truncated_existing_names():
    # a long input field becomes 'populacao_' in a shapefile: the new name must differ
    assert core.unique_name("populacao_total", ["populacao_urbana"], limit=10) == "populaca_1"


def test_shapefile_names_are_ascii():
    assert core.unique_name("ocupação do solo", [], 10, ascii_only=True) == "ocupacao_d"


def test_clean_name_never_empty():
    assert core.clean_name("", False) == "value"
    assert core.clean_name("çã", True) == "ca"
    assert core.clean_name("???", True) == "___"


def test_output_names_default():
    assert core.output_names(["id", "nome"], "zona", "/tmp/o.gpkg") == (
        "zona", "dom_pct", "dom_status")


def test_output_names_avoid_input_fields_and_each_other():
    names = core.output_names(["zona", "dom_pct", "DOM_STATUS"], "zona", "TEMPORARY_OUTPUT")
    assert names == ("zona_1", "dom_pct_1", "dom_status_1")
    names = core.output_names([], "dom_pct", "x.gpkg")
    assert len(set(n.lower() for n in names)) == 3


def test_output_names_shapefile():
    names = core.output_names(["dom_status"], "uso_do_solo_2020", "/tmp/o.shp")
    assert all(len(n) <= 10 for n in names)
    assert names == ("uso_do_sol", "dom_pct", "dom_stat_1")


def test_format_ids_cuts_long_lists():
    assert core.format_ids([1, 2, 3]) == "1, 2, 3"
    assert core.format_ids(range(40), limit=3) == "0, 1, 2 … (+37)"


# ---- release metadata ------------------------------------------------------------------
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_changelog_has_no_percent_sign():
    """qgis-plugin-ci copies CHANGELOG.md into the changelog= of metadata.txt, which QGIS and
    plugins.qgis.org read with configparser: a '%' there breaks the upload (it happened)."""
    with open(os.path.join(ROOT, "CHANGELOG.md"), encoding="utf-8") as f:
        lines = [n for n, line in enumerate(f, 1) if "%" in line]
    assert not lines, f"'%' in CHANGELOG.md, lines {lines}"


def test_metadata_parses_like_qgis():
    import configparser
    meta = configparser.ConfigParser()
    meta.read(os.path.join(ROOT, "dominant_overlap_join", "metadata.txt"), encoding="utf-8")
    general = meta["general"]
    for key in ("name", "version", "description", "about", "changelog", "author", "email",
                "homepage", "tracker", "repository", "qgisMinimumVersion"):
        assert general[key].strip(), key          # interpolation is applied on access


def test_status_labels_english_unless_portuguese_interface():
    english = ["assigned", "tie", "no_intersection", "no_geometry"]
    for loc in ("en_US", "en", "es", "fr_FR", "", None):
        assert [core.status_labels(loc)[s] for s in core.STATUSES] == english
    for loc in ("pt_BR", "pt", "pt_PT", "PT_br"):
        assert [core.status_labels(loc)[s] for s in core.STATUSES] == [
            "atribuido", "empate", "sem_intersecao", "sem_geometria"]

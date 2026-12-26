"""mechanical/J-9005 — charring depth of timber, bare or protected (Eurocode 5)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_FIRE_SCOPE, en1995_fire, missing, on_line, scope_error

CALC_ID = "mechanical/J-9005"


def _rate(v) -> float:
    wood, density, flat = v["wood"], v["density"], v["charring"] == "one_dimensional"
    least = 480.0 if wood == "lvl" else 290.0
    if density < least:
        raise scope_error(CALC_ID, f"Table 3.1 starts at {least:.0f} kg/m³ for this wood.", "Use tested rates.")
    if wood == "hardwood":
        return on_line(density, (290.0, 450.0), (0.65, 0.50) if flat else (0.70, 0.55))
    return 0.65 if flat else 0.8 if wood == "softwood" else 0.7


def _cover(v) -> tuple[float, float | None, float]:
    """Start of charring, time of failure if a rule gives it, and factor behind the protection."""
    kind, thick, inner = v["protection"], v["board_thickness"], v["inner_board"]
    if thick is None:
        raise missing(CALC_ID, "a protection needs board_thickness.", "Give its thickness.")
    if kind in ("wood_panel", "plywood"):
        rate = (1.0 if kind == "plywood" else 0.9) * math.sqrt(450.0 / (v["protection_density"] or 450.0))
        start = thick / (rate * math.sqrt(20.0 / min(thick, 20.0)))
        return start, start, 1.0
    if kind == "rock_wool":
        if v["protection_density"] is None:
            raise missing(CALC_ID, "rock wool needs protection_density.", "Give the density of the batts.")
        if thick < 20.0 or v["protection_density"] < 26.0:
            raise scope_error(CALC_ID, "rock wool needs 20 mm and 26 kg/m³ at least.", "Use tested values.")
        start = 0.07 * (thick - 20.0) * math.sqrt(v["protection_density"])
        return start, None, on_line(thick, (20.0, 45.0), (1.0, 0.6))
    counted = thick + (0.5 if kind == "gypsum_a" else 0.8) * (inner or 0.0)
    start = max(2.8 * counted - (23.0 if v["open_joints"] == "yes" else 14.0), 0.0)
    if kind == "gypsum_a":
        return start, start, 1.0
    return start, None, max(1.0 - 0.018 * (inner or thick), 0.0)


def _formula(v, ctx):
    time, rate = v["time"], _rate(v)
    start = fall = slow = 0.0
    behind = 1.0
    depth = rate * time
    if v["protection"] != "none":
        start, fall, behind = _cover(v)
        if fall is None:
            fall = v["failure_time"]
            if fall is None:
                raise missing(CALC_ID, "this protection needs failure_time.", "Take it from a test of the protection.")
            start = min(start, fall)
        early = (fall - start) * behind * rate
        if fall > start:
            slow = fall + max(25.0 - early, 0.0) / (2.0 * rate)
        else:
            slow = min(2.0 * fall, fall + 25.0 / (2.0 * rate))
        depth = behind * rate * max(min(time, fall) - start, 0.0)
        depth += 2.0 * rate * max(min(time, slow) - fall, 0.0) + rate * max(time - slow, 0.0)
    width = 0.0
    if v["charring"] == "one_dimensional":
        width = 2.0 * depth + 80.0 if depth >= 13.0 else 8.15 * depth
    return {
        "char_depth": depth,
        "charring_rate": rate,
        "char_start": start,
        "fall_time": fall,
        "slow_time": slow,
        "rate_factor": behind,
        "least_width": width,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Charring depth of timber, bare or protected (Eurocode 5)",
        version="1.0.0",
        summary="Depth of char in timber after a time in the standard fire, bare or behind wood panels, gypsum boards or rock wool.",
        keywords=(
            "charring",
            "char depth",
            "charring rate",
            "gypsum",
            "rock wool",
            "fire protection",
            "炭化",
            "炭化深度",
            "炭化速率",
            "石膏板",
            "防火保护",
            "Eurocode 5",
            "EN 1995-1-2",
            "timber",
            "fire",
            "木结构",
            "抗火",
        ),
        inputs=(
            Param(
                "time",
                "Time in the standard fire, in minutes.",
                unit="min",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wood",
                "softwood: solid, also beech. glulam: of softwood. hardwood: solid or glulam. lvl.",
                kind="choice",
                choices=("softwood", "glulam", "hardwood", "lvl"),
            ),
            Param(
                "density",
                "Characteristic density of the timber.",
                unit="kg/m**3",
                symbol="ρ_k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "charring",
                "notional: with the corners in it, for a rectangular section. one_dimensional: a wide flat surface.",
                kind="choice",
                choices=("notional", "one_dimensional"),
                required=False,
                default="notional",
                default_reason="beams and columns",
            ),
            Param(
                "protection",
                "none. wood_panel or plywood. gypsum_a: gypsum board type A or H. gypsum_f: type F. rock_wool: batts of at least 26 kg/m³ that hold together to 1000 °C.",
                kind="choice",
                choices=("none", "wood_panel", "plywood", "gypsum_a", "gypsum_f", "rock_wool"),
                required=False,
                default="none",
                default_reason="bare timber",
            ),
            Param(
                "board_thickness",
                "Thickness of the protection, with two gypsum boards of the outer one.",
                unit="mm",
                symbol="h_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inner_board",
                "Thickness of the inner one of two gypsum boards.",
                unit="mm",
                symbol="h_i",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "open_joints",
                "yes: beside joints of the gypsum boards with gaps of more than 2 mm.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="closed or filled joints",
            ),
            Param(
                "protection_density",
                "Characteristic density of the panel, or density of the rock wool.",
                unit="kg/m**3",
                symbol="ρ_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "failure_time",
                "Time at which the protection falls off, from tests. Needed for gypsum type F and rock wool.",
                unit="min",
                symbol="t_f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("char_depth", "Depth of char.", "mm", "d_ch"),
            Output("charring_rate", "Rate for bare timber.", "mm/min", "β_n"),
            Output("char_start", "Time at which the timber starts to char.", "min", "t_ch"),
            Output("fall_time", "Time at which the protection falls off.", "min", "t_f"),
            Output("slow_time", "Time from which the rate for bare timber holds again.", "min", "t_a"),
            Output("rate_factor", "Factor on the rate behind the protection.", "1", "k_2"),
            Output(
                "least_width",
                "Least width of the section for one-dimensional charring, 0 for the notional rate.",
                "mm",
                "b_min",
            ),
        ),
        formulas=(
            "bare: d_ch = β_n·t",
            "notional β_n: 0.8 softwood, 0.7 glulam and LVL, 0.7 to 0.55 hardwood; one-dimensional: 0.65, hardwood to 0.5",
            "t_ch: gypsum 2.8·h_p - 14, open joints 2.8·h_p - 23",
            "panels h_p/β_p, rock wool 0.07·(h_p - 20)·√ρ_p",
            "t_ch < t < t_f: rate k_2·β_n",
            "k_2 = 1 - 0.018·h_p (gypsum F), 1 to 0.6 (rock wool of 20 to 45 mm)",
            "t_f < t < t_a: rate 2·β_n, then β_n",
            "t_ch = t_f: t_a = min(2·t_f, 25/(2·β_n) + t_f)",
            "t_ch < t_f: t_a = (25 - (t_f - t_ch)·k_2·β_n)/(2·β_n) + t_f",
        ),
        assumptions=(
            "The panels have their characteristic density of 450 kg/m³ unless you give another.",
            "The timber chars at an even rate in the standard fire.",
        ),
        limitations=(
            EC5_FIRE_SCOPE,
            "Not for parametric fires (Annex A) and not for studs and joists between insulation (Annexes C and D).",
            "Protection counts only if its fasteners reach at least 10 mm into timber that has not charred.",
            "Below the least width the notional rate must be used.",
        ),
        sources=(en1995_fire("3.4.1 to 3.4.3, Tables 3.1 and 3.2", "Equations 3.1 to 3.15."),),
        related=(
            "mechanical/J-9006",
            "mechanical/J-9012",
        ),
        formula=_formula,
    )
)

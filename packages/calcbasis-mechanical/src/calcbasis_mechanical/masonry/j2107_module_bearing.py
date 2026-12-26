"""mechanical/J-2107 — local bearing on a concrete module wall (CJJ/T 230)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import buckling, cjj230, missing, on_line, scope_error, wrong

CALC_ID = "mechanical/J-2107"


_LIMIT = {"middle": 2.5, "edge": 2.0, "corner": 1.5, "end": 1.25}  # Table 5.3.5
_PAD = ((0.0, 5.4), (0.2, 5.7), (0.4, 6.0), (0.6, 6.9))  # Table 5.3.8


def _need(v, *names) -> None:
    gaps = [name for name in names if v[name] is None]
    if gaps:
        raise missing(CALC_ID, f"case {v['case']} needs {', '.join(gaps)}.", "Give these inputs.")


def _spread(v, along: float, across: float) -> tuple[float, float]:
    """Area that helps, and the factor of 5.3.4 with the limits of Table 5.3.5."""
    h, place = v["wall_thickness"], v["place"]
    _need(v, "side_1", *(("side_2",) if place == "middle" else ()))
    first = min(v["side_1"], h)
    more = {"middle": first + min(v["side_2"] or 0.0, h), "edge": 2.0 * first, "corner": across + first, "end": first}[
        place
    ]
    around = max((along + more) * h, along * across)
    return around, min(1.0 + 0.35 * math.sqrt(around / (along * across) - 1.0), _LIMIT[place])


def _bearing_beam(v) -> dict:
    _need(v, "beam_stiffness")
    strength, wide = v["strength"], v["depth"]
    height = 2.0 * (v["beam_stiffness"] * 1e9 / (1900.0 * strength * v["wall_thickness"])) ** (1.0 / 3.0)
    above = 0.5 * math.pi * wide * height * v["stress_above"] / 1000.0
    share = 1.0 if v["load_across"] == "even" else 0.8
    return {
        "demand": above + v["load"],
        "capacity": 2.4 * share * strength * wide * height / 1000.0,
        "above": above,
        "equivalent_height": height,
        "least_length": math.pi * height,
    }


def _area(v) -> dict:
    along, strength, load, stress = v["width"], v["strength"], v["load"], v["stress_above"]
    if v["case"] == "even":
        around, spread = _spread(v, along, v["depth"])
        return {
            "demand": load,
            "capacity": spread * strength * along * v["depth"] / 1000.0,
            "above": 0.0,
            "spread": spread,
            "influence_area": around,
        }
    _need(v, "beam_height")
    if v["case"] == "beam":
        length = min(14.0 * math.sqrt(v["beam_height"] / strength), v["depth"])
        area = length * along
        around, spread = _spread(v, along, length)
        above = max(1.5 - 0.5 * around / area, 0.0) * stress * area / 1000.0
        even = 1.0 if v["full_pressure"] == "yes" else 0.7
        return {
            "demand": above + load,
            "capacity": even * spread * strength * area / 1000.0,
            "above": above,
            "spread": spread,
            "influence_area": around,
            "bearing_length": length,
        }
    deep, area = v["depth"], v["depth"] * along
    length = min(on_line(_PAD, stress / strength) * math.sqrt(1.6 * v["beam_height"] / strength), deep)
    above = stress * area / 1000.0
    offset = load * (deep / 2.0 - 0.4 * length) / (above + load)
    factor = buckling(0.0, offset / deep, 0.0)[0]
    around, spread = _spread(v, along, deep)
    spread = max(0.8 * spread, 1.0)
    return {
        "demand": above + load,
        "capacity": factor * spread * strength * area / 1000.0,
        "above": above,
        "spread": spread,
        "influence_area": around,
        "bearing_length": length,
        "factor": factor,
    }


def _formula(v, ctx):
    if v["depth"] > v["wall_thickness"] * (1.0 + 1e-9):
        raise wrong(CALC_ID, "the loaded area is deeper than the wall.", "depth is at most wall_thickness.")
    if v["stress_above"] > 0.6 * v["strength"] * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID, "the load from above takes more than 0.6 of the strength.", "Use a thicker or stronger wall."
        )
    if v["case"] == "bearing_beam":
        out = _bearing_beam(v)
    else:
        _need(v, "width")
        out = _area(v)
    out["utilization"] = out["demand"] / out["capacity"]
    if out["utilization"] > 1.0 + 1e-9:
        ctx.warn("overloaded", "The load is above what the masonry carries.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Local bearing on a concrete module wall (CJJ/T 230)",
        version="1.0.0",
        summary="Local bearing on a filled module wall: below an evenly loaded area, below the end of a beam or slab, below a rigid pad, and below a bearing beam along the wall.",
        keywords=(
            "local bearing",
            "beam end",
            "bearing pad",
            "bearing beam",
            "cover slab",
            "局部受压",
            "梁端支承",
            "刚性梁垫",
            "垫梁",
            "盖板支承",
            "concrete module masonry",
            "drainage works",
            "混凝土模块砌体",
            "排水工程",
            "CJJ/T 230",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            Param(
                "case",
                "even: evenly loaded area. beam: beam or slab right on the wall. pad: beam on a rigid concrete pad. bearing_beam: beam on a concrete beam that runs along the wall.",
                kind="choice",
                choices=("even", "beam", "pad", "bearing_beam"),
            ),
            Param(
                "load",
                "Design load on the area, or reaction of the beam.",
                unit="kN",
                symbol="N_l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stress_above",
                "Design stress from the wall above. Not used for even: give the whole load there.",
                unit="MPa",
                symbol="σ_0",
                required=False,
                default=0.0,
                default_reason="no load from above",
                hard_min=0.0,
            ),
            Param(
                "strength",
                "Design compressive strength of the module masonry from mechanical/J-1010, without the factor γ_a.",
                unit="MPa",
                symbol="f_g",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_thickness", "Thickness of the wall.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "width",
                "Side of the loaded area, the beam or the pad along the wall. Not for bearing_beam.",
                unit="mm",
                symbol="b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "depth",
                "Length into the wall: of the area, of the bearing of the beam, or of the pad. For bearing_beam the width of that beam.",
                unit="mm",
                symbol="a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "place",
                "middle: masonry on all sides. edge: at one face of the wall. corner: at the corner of two walls. end: at the end of a wall.",
                kind="choice",
                choices=("middle", "edge", "corner", "end"),
                required=False,
                default="edge",
                default_reason="a beam that bears on a wall",
            ),
            Param(
                "side_1",
                "Masonry along the wall on one side of the area. It counts up to the thickness of the wall.",
                unit="mm",
                symbol="c_1",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "side_2",
                "The same on the other side, for middle.",
                unit="mm",
                symbol="c_2",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "beam_height",
                "Height of the beam or slab. For beam and pad.",
                unit="mm",
                symbol="h_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "full_pressure",
                "yes: lintel over an opening, the pressure below it is even.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="beam that turns at its end",
            ),
            Param(
                "beam_stiffness",
                "Bending stiffness E_b·I_b of the bearing beam.",
                unit="kN*m**2",
                symbol="EI",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "load_across",
                "even or uneven load across the thickness of the wall, for the bearing beam.",
                kind="choice",
                choices=("even", "uneven"),
                required=False,
                default="uneven",
                default_reason="a beam from one side",
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("demand", "Load that counts.", "kN", "N"),
            Output("capacity", "Load that the masonry carries.", "kN", "N_u"),
            Output("above", "Load from above that counts.", "kN", "N_0"),
            Output("spread", "Factor for the masonry around the area. For the pad with 0.8, at least 1.", "1", "γ"),
            Output("influence_area", "Area of the wall that helps.", "mm**2", "A_0"),
            Output("bearing_length", "Effective bearing length of the beam.", "mm", "a_0"),
            Output("factor", "Factor φ for the eccentricity on the pad.", "1", "φ"),
            Output("equivalent_height", "Equivalent height of the bearing beam.", "mm", "h_0"),
            Output("least_length", "Length of the bearing beam over which the load spreads.", "mm", "l_b"),
        ),
        formulas=(
            "γ = 1 + 0.35·√(A_0/A_l - 1)",
            "even: N ≤ γ·f_g·A_l",
            "beam: ψ·N_0 + N_l ≤ η·γ·f_g·a_0·b, a_0 = 14·√(h_c/f_g), ψ = 1.5 - 0.5·A_0/A_l",
            "pad: N_0 + N_l ≤ φ·γ_l·f_g·A_b, a_0 = δ_1·√(1.6·h_c/f_g), γ_l = 0.8·γ ≥ 1",
            "bearing beam: N_0 + N_l ≤ 2.4·δ_2·f_g·b_b·h_0, h_0 = 2·(E_b·I_b/(E·h))^(1/3), N_0 = π·b_b·h_0·σ_0/2",
        ),
        assumptions=(
            "The strength goes in without γ_a, as the code says for local bearing.",
            "The bearing beam lies on a wall with E = 1900·f_g and is at least as long as least_length.",
            "The pad is rigid: at least 180 mm thick, and it stands out from the beam by no more than its thickness.",
        ),
        limitations=(
            "Follows CJJ/T 230-2015, for buried channels, manholes and tanks of drainage works. Look for a later edition before you build.",
            "At a corner the code counts (a_1 + a_2 + c_1)·h. That is kept here, with one limit of 1.5.",
            "The factor 14 in the bearing length is larger than the 10 of GB 50003: the code expects stiff slabs that turn half as much. Do not use it for slender beams.",
        ),
        sources=(cjj230("5.3.3 to 5.3.9, Tables 5.3.5 and 5.3.8", "Four cases of local bearing."),),
        related=(
            "mechanical/J-1010",
            "mechanical/J-2101",
            "mechanical/J-2102",
            "mechanical/J-2103",
            "mechanical/J-2104",
        ),
        formula=_formula,
    )
)

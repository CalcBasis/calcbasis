"""mechanical/J-6701 — wood beam in bending with lateral stability (NDS)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NDS_E_MIN, NDS_SCOPE, missing, nds2024, nds_stability, scope_error

CALC_ID = "mechanical/J-6701"


# Effective length over the unsupported length, Table 3.3.3: below 7 depths; from there with 3 depths more
_SLOPED = {
    "uniform": (2.06, 1.63),
    "point": (1.80, 1.37),
    "cantilever_uniform": (1.33, 0.90),
    "cantilever_point": (1.87, 1.44),
    "other": (2.06, 1.63),
}
_FIXED = {
    "point_braced": 1.11,
    "third_points": 1.68,
    "quarter_points": 1.54,
    "fifth_points": 1.68,
    "sixth_points": 1.73,
    "seventh_points": 1.78,
    "many_points": 1.84,
    "end_moments": 1.84,
}


def _effective_length(loading: str, length: float, depth: float) -> float:
    if loading in _FIXED:
        return _FIXED[loading] * length
    if loading == "other" and length > 14.3 * depth:
        return 1.84 * length
    short, long = _SLOPED[loading]
    return short * length if length < 7.0 * depth else long * length + 3.0 * depth


def _formula(v, ctx):
    width, depth, strength = v["width"], v["depth"], v["bending_strength"]
    slenderness = length = 0.0
    stability = volume = 1.0
    if v["unsupported_length"] is not None and depth > width:
        length = _effective_length(v["loading"], 1000.0 * v["unsupported_length"], depth)
        slenderness = math.sqrt(length * depth) / width
        if slenderness > 50.0 * (1.0 + 1e-9):
            raise scope_error(CALC_ID, "R_B may not pass 50.", "Hold the compression edge at more points.")
        stability = nds_stability(1.2 * v["modulus_min"] / slenderness**2 / strength, 0.95)
    if v["material"] != "sawn":
        span = v["zero_moment_length"]
        if span is None:
            raise missing(CALC_ID, "glulam needs zero_moment_length.", "For a simple beam it is the span.")
        power = 1.0 / 20.0 if v["material"] == "southern_pine_glulam" else 1.0 / 10.0
        volume = min(1.0, (6.4008 / span * 304.8 / depth * 130.175 / width) ** power)
    allowed = strength * min(stability, volume)
    stress = 6e6 * v["moment"] / (width * depth**2)
    if stress > allowed * (1.0 + 1e-9):
        ctx.warn("overloaded", "The bending stress is above the design value.")
    return {
        "utilization": stress / allowed,
        "bending_stress": stress,
        "design_strength": allowed,
        "stability_factor": stability,
        "volume_factor": volume,
        "slenderness": slenderness,
        "effective_length": length / 1000.0,
        "design_moment": allowed * width * depth**2 / 6e6,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Wood beam in bending with lateral stability (NDS)",
        version="1.0.0",
        summary="Bending stress of a rectangular sawn or glulam beam against its design value with the beam stability factor and, for glulam, the volume factor.",
        keywords=(
            "beam stability factor",
            "CL",
            "lateral buckling",
            "slenderness ratio RB",
            "volume factor",
            "glulam beam",
            "effective length",
            "侧向稳定",
            "梁稳定系数",
            "体积系数",
            "受弯",
            "NDS",
            "NDS 2024",
            "AWC",
            "ASD",
            "LRFD",
            "wood",
            "timber",
            "美国木结构",
        ),
        inputs=(
            Param("width", "Width of the beam.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param("depth", "Depth of the beam.", unit="mm", symbol="d", hard_min=0.0, hard_min_exclusive=True),
            Param("moment", "Largest moment, by ASD or LRFD.", unit="kN*m", symbol="M", hard_min=0.0),
            Param(
                "bending_strength",
                "Bending design value with all factors but C_L, C_V and C_fu.",
                unit="MPa",
                symbol="F_b*",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            NDS_E_MIN,
            Param(
                "unsupported_length",
                "Distance between the points that hold the compression edge sideways. Without it the edge is held all along.",
                unit="m",
                symbol="l_u",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "loading",
                "Load and side supports by Table 3.3.3. point_braced and the next ones: the loads sit at the side supports. third_points: 2 loads, up to seventh_points: 6. many_points: 7 or more.",
                kind="choice",
                choices=(
                    "uniform",
                    "point",
                    "point_braced",
                    "third_points",
                    "quarter_points",
                    "fifth_points",
                    "sixth_points",
                    "seventh_points",
                    "many_points",
                    "end_moments",
                    "cantilever_uniform",
                    "cantilever_point",
                    "other",
                ),
                required=False,
                default="other",
                default_reason="any load, by note 1 of the table",
            ),
            Param(
                "material",
                "sawn or glulam. glulam adds the volume factor.",
                kind="choice",
                choices=("sawn", "southern_pine_glulam", "other_glulam"),
                required=False,
                default="sawn",
                default_reason="sawn lumber",
            ),
            Param(
                "zero_moment_length",
                "Glulam: length between the points of zero moment.",
                unit="m",
                symbol="L_0",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "U"),
            Output("bending_stress", "Bending stress.", "MPa", "f_b"),
            Output("design_strength", "Adjusted bending design value.", "MPa", "F_b'"),
            Output("stability_factor", "Beam stability factor.", "1", "C_L"),
            Output("volume_factor", "Volume factor, 1 for sawn lumber.", "1", "C_V"),
            Output("slenderness", "Slenderness ratio, 0 if the edge is held.", "1", "R_B"),
            Output("effective_length", "Effective length.", "m", "l_e"),
            Output("design_moment", "Moment the beam can carry.", "kN*m", "M_r"),
        ),
        formulas=(
            "f_b = 6·M/(b·d²) ≤ F_b' = F_b*·min(C_L, C_V)",
            "C_L = (1 + F_bE/F_b*)/1.9 - √(((1 + F_bE/F_b*)/1.9)² - (F_bE/F_b*)/0.95)",
            "F_bE = 1.20·E_min'/R_B²",
            "R_B = √(l_e·d/b²) ≤ 50",
            "l_e by Table 3.3.3, for example 1.63·l_u + 3·d for an even load",
            "C_V = ((21 ft/L_0)·(12 in/d)·(5.125 in/b))^(1/x) ≤ 1, x = 20 or 10",
        ),
        assumptions=(
            "The ends are held against rotation at the supports.",
            "The load acts on the narrow face.",
        ),
        limitations=(
            NDS_SCOPE,
            "For several spans use the table values with care, or an analysis.",
            "Check shear with mechanical/J-6702 and bearing with mechanical/J-6705.",
        ),
        sources=(
            nds2024(
                "3.3, Table 3.3.3, 5.3.6, Appendix D", "Bending, effective length, beam stability and volume factors."
            ),
        ),
        related=(
            "mechanical/J-5203",
            "mechanical/J-6702",
            "mechanical/J-6704",
            "mechanical/J-6401",
        ),
        formula=_formula,
    )
)

"""mechanical/Z-6105 — sag of a screw between its bearings."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BEAM, G

CALC_ID = "mechanical/Z-6105"


def _formula(v, ctx):
    outer = v["pipe_diameter"] / 1000.0
    wall = outer / 2.0 if v["wall"] is None else v["wall"] / 1000.0
    if wall > outer / 2.0 * (1.0 + 1e-12):
        raise CalcError("invalid_value", f"{CALC_ID}: the wall is thicker than the radius.", hint="Check the units.")
    ratio = max(0.0, 1.0 - 2.0 * wall / outer)
    area = math.pi * wall * (outer - wall)
    inertia = area * outer**2 * (1.0 + ratio**2) / 16.0
    mass = v["density"] * area + v["flight_line_mass"]
    load, stiffness, span = mass * G, v["youngs_modulus"] * 1e9 * inertia, v["span"]
    sag = 5000.0 * load * span**4 / (384.0 * stiffness)
    out = {
        "sag": sag,
        "line_mass": mass,
        "bending_stress": load * span**2 / 8.0 * outer / 2.0 / inertia / 1e6,
        "end_slope": math.degrees(load * span**3 / (24.0 * stiffness)),
    }
    if v["allowed_sag"] is not None:
        out["longest_span"] = span * (v["allowed_sag"] / sag) ** 0.25
        out["sag_ratio"] = sag / v["allowed_sag"]
        if sag > v["allowed_sag"]:
            ctx.warn("sags_too_much", "The screw sags more than allowed: use a larger pipe or a hanger bearing.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Sag of a screw between its bearings",
        version="1.0.0",
        summary="Deflection, bending stress and end slope of a screw pipe with its flights under its own weight, and the longest span for an allowed sag.",
        keywords=(
            "screw conveyor deflection",
            "sag of a screw pipe",
            "hanger bearing spacing",
            "long screw",
            "螺旋轴挠度",
            "螺旋管轴",
            "吊轴承间距",
            "自重下垂",
            "绞龙轴",
        ),
        inputs=(
            Param("span", "Length between the bearings.", unit="m", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "pipe_diameter",
                "Outer diameter of the pipe.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall",
                "Wall thickness of the pipe; leave out for a solid shaft.",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flight_line_mass",
                "Mass of the flights per metre, for example from mechanical/Z-6009 over the pitch.",
                unit="kg/m",
                symbol="m_f",
                required=False,
                default=0.0,
                default_reason="no flights counted",
                hard_min=0.0,
            ),
            Param(
                "allowed_sag",
                "Allowed sag, below the gap between flight and trough.",
                unit="mm",
                symbol="y_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "youngs_modulus",
                "Young's modulus.",
                unit="GPa",
                symbol="E",
                required=False,
                default=206.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density",
                "Density of the pipe.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=7850.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("sag", "Sag in the middle.", "mm", "y"),
            Output("line_mass", "Mass per metre of pipe and flights.", "kg/m", "m"),
            Output("bending_stress", "Bending stress in the pipe from the weight.", "MPa", "σ_b"),
            Output("end_slope", "Slope at the bearings.", "deg", "θ"),
            Output("longest_span", "Longest span for the allowed sag.", "m", "L_max"),
            Output("sag_ratio", "Sag over allowed sag.", "1", "r_y"),
        ),
        formulas=(
            "m = ρ·A + m_f, I = π/64·(d⁴ − (d − 2·t)⁴)",
            "y = 5·m·g·L⁴/(384·E·I), θ = m·g·L³/(24·E·I)",
            "σ_b = m·g·L²·d/(16·I), L_max = L·(y_a/y)^(1/4)",
        ),
        assumptions=(
            "The screw is a uniform beam, free to turn at both bearings.",
            "The flights add weight but no stiffness.",
        ),
        limitations=(
            "The material in the trough and forces from lumps are not included.",
            "The bending stress alternates once per turn; combine it with the torsion in mechanical/M-2006.",
        ),
        sources=(BEAM,),
        related=(
            "mechanical/Z-6001",
            "mechanical/Z-6009",
            "mechanical/M-2006",
            "mechanical/M-2101",
        ),
        formula=_formula,
    )
)

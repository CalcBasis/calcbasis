"""mechanical/R-7109 — Curved tendons: least radius and U-shaped bars (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    CONCRETE,
    SCOPE,
    STIRRUP_STEEL,
    cube,
    gb50010,
    stirrup_strength,
)
from ._prestress import CONTROL, interpolate

CALC_ID = "mechanical/R-7109"


def _formula(v, ctx):
    cube_now = v["cube_strength"]
    if not 20.0 * (1.0 - 1e-9) <= cube_now <= 80.0 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the cube strength must lie between 20 and 80 MPa.",
            hint="The tables run from C20 to C80.",
        )
    fc = interpolate([(cube(g), values[0]) for g, values in CONCRETE.items()], cube_now)
    ft = interpolate([(cube(g), values[1]) for g, values in CONCRETE.items()], cube_now)
    force = 1.2 * v["control_stress"] * v["tendon_area"]
    if v["unbonded"] == "yes":
        if v["strength"] is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: unbonded tendons need strength.", hint="1860 MPa for the usual strands."
            )
        force = max(force, v["strength"] * v["tendon_area"])
    duct, radius = v["duct_diameter"], v["radius"] * 1e3
    crush = force / (0.35 * fc * duct)
    needed = max(crush, 4000.0)
    result = {
        "needed_radius": needed / 1e3,
        "crush_radius": crush / 1e3,
        "utilization": 100.0 * needed / radius,
        "tendon_force": force / 1e3,
        "radial_force": force / radius,
        "concrete_strength": fc,
        "tensile_strength": ft,
    }
    if radius < crush * (1.0 - 1e-9):
        ctx.warn(
            "radius_too_small",
            "The tendon may crush the concrete inside the curve. Add a mesh or a spiral there, or use a larger radius.",
        )
    elif radius < 4000.0 * (1.0 - 1e-9):
        ctx.warn("below_4_m", "10.3.10 advises a radius of at least 4 m.")
    if v["cover"] is not None:
        burst = force / (ft * (0.5 * duct + v["cover"]))
        fyv = stirrup_strength(v["stirrup_steel"])
        leg = force * v["bar_spacing"] / (2.0 * radius * fyv)
        share = 1.0
        if v["bar_anchorage"] is not None:
            if v["bar_diameter"] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: bar_anchorage needs bar_diameter.",
                    hint="Diameter of the U-shaped bars.",
                )
            share = min(v["bar_anchorage"] / (15.0 * v["bar_diameter"]), v["bar_anchorage"] / 200.0, 1.0)
        by_rule = radius >= burst * (1.0 - 1e-9)
        result |= {"cover_radius": burst / 1e3, "leg_area": 0.0 if by_rule else leg / share, "anchorage_factor": share}
        if by_rule:
            ctx.warn("bars_by_detailing", "The cover alone holds the tendon. U-shaped bars are only a detail here.")
        elif v["bar_diameter"] is not None:
            given = math.pi * v["bar_diameter"] ** 2 / 4.0
            result["bar_utilization"] = 100.0 * leg / share / given
            if leg / share > given * (1.0 + 1e-9):
                ctx.warn("bars_too_thin", "The U-shaped bars are too weak. Use thicker bars or a closer spacing.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Curved tendons: least radius and U-shaped bars (GB/T 50010)",
        version="1.0.0",
        summary="Least radius of a curved tendon so that it does not crush the concrete, and the U-shaped bars that hold it back where the cover inside the curve is thin.",
        keywords=(
            "curved tendon",
            "radius of curvature",
            "tendon pull-out",
            "U-bars",
            "radial force",
            "post-tensioned",
            "GB/T 50010",
            "曲线预应力束",
            "最小曲率半径",
            "防崩裂",
            "U形插筋",
            "崩裂力",
        ),
        inputs=(
            positive("radius", "Radius of the tendon curve.", "m", "r_p"),
            CONTROL,
            positive(
                "tendon_area",
                "Area of the tendon. Add up all ducts whose centres are not more than 2 duct diameters apart.",
                "mm**2",
                "A_p",
            ),
            positive("duct_diameter", "Outer diameter of the duct.", "mm", "d_p"),
            positive("cube_strength", "Cube strength of the concrete when the tendon is stressed.", "MPa", "f'_cu"),
            Param(
                "unbonded",
                "Is the tendon unbonded?",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="ducts filled with grout",
            ),
            positive("strength", "Characteristic strength of the tendon, for unbonded ones.", "MPa", "f_ptk", False),
            positive(
                "cover",
                "Net cover of the duct on the inner side of the curve, if the member is hollow or curved there.",
                "mm",
                "c_p",
                False,
            ),
            Param(
                "bar_spacing",
                "Spacing of the U-shaped bars.",
                unit="mm",
                symbol="s_v",
                default=150.0,
                default_reason="a usual spacing",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            STIRRUP_STEEL,
            positive("bar_diameter", "Diameter of the U-shaped bars, for a check.", "mm", "d", False),
            positive("bar_anchorage", "Real anchorage length of these bars, if it is below l_a.", "mm", "l_e", False),
        ),
        outputs=(
            Output("needed_radius", "Least radius.", "m", "r_req"),
            Output("crush_radius", "Least radius from the pressure on the concrete alone.", "m", "r_c"),
            Output("utilization", "Least radius over the real one.", "percent", "η"),
            Output("tendon_force", "Design force of the tendon.", "kN", "P"),
            Output("radial_force", "Push of the tendon per length.", "kN/m", "p_r"),
            Output("cover_radius", "Radius from which the cover alone holds the tendon.", "m", "r_t"),
            Output("leg_area", "Area of one leg of a U-shaped bar. 0 if the cover is enough.", "mm**2", "A_sv1"),
            Output("anchorage_factor", "Factor for a short anchorage.", "1", "k"),
            Output("bar_utilization", "Needed over given area of one leg.", "percent", "η_v"),
            Output("concrete_strength", "Design strength of the concrete at that time.", "MPa", "f_c"),
            Output("tensile_strength", "Design tensile strength at that time.", "MPa", "f_t"),
        ),
        formulas=(
            "P = 1.2·σ_con·A_p; unbonded: at least f_ptk·A_p",
            "r_c = P/(0.35·f_c·d_p), r_req = max(r_c, 4 m), η = r_req/r_p",
            "p_r = P/r_p",
            "r_t = P/(f_t·(0.5·d_p + c_p))",
            "A_sv1 = P·s_v/(2·r_p·f_yv)/k, f_yv ≤ 360 MPa, if r_p < r_t",
            "k = min(l_e/(15·d), l_e/200 mm) ≤ 1",
        ),
        assumptions=("The tendon lies on a circular arc.",),
        limitations=(
            SCOPE,
            "At bends of folded tendons the radius may be smaller (10.3.10).",
            "f_c and f_t are read between the grades by straight lines, as the standard asks.",
            "The friction in the curve is in R-7003.",
        ),
        sources=(gb50010("10.3.8, 10.3.10, 10.3.11", "Force and radius of curved tendons, U-shaped bars."),),
        related=(
            "mechanical/R-7003",
            "mechanical/R-7107",
            "mechanical/R-7013",
        ),
        formula=_formula,
    )
)

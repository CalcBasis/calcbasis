"""mechanical/R-5506 — Concrete wall: axial load and shear in its plane (IS 456)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._abroad import (
    BAR_STRENGTH,
    CUBE_STRENGTH,
    SCOPE_IS,
    check_range,
    is456,
)

CALC_ID = "mechanical/R-5506"


def _formula(v, ctx):
    f, fy, thick = v["concrete_strength"], v["yield_strength"], v["thickness"]
    check_range("is456", f, fy, CALC_ID)
    if thick < 100.0 * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a wall is at least 100 mm thick (32.1).",
            hint="Enter the thickness in millimetres.",
        )
    high, length = v["height"] * 1e3, v["length"] * 1e3
    free = high if v["cross_wall_distance"] is None else min(high, v["cross_wall_distance"] * 1e3)
    if v["ends_fixed"] == "yes":
        free *= 0.75
    if free / thick > 30.0 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the wall is too slender. The effective height may be at most 30 times the thickness.",
            hint="Make the wall thicker, or hold it by cross walls.",
        )
    off = max(v["eccentricity"], 0.05 * thick)
    extra = free**2 / (2500.0 * thick)
    working = thick - 1.2 * off - 2.0 * extra
    if working <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the load lies too far off the middle of the wall.",
            hint="Design the wall as a column with bending, clause 39.",
        )
    strength = 0.3 * working * f
    small = v["bars"] == "ribbed_up_to_16" and fy >= 415.0 * (1.0 - 1e-9)
    upright, level = (0.12, 0.20) if small else (0.15, 0.25)
    result = {
        "axial_strength": strength,
        "effective_height": free / 1e3,
        "slenderness": free / thick,
        "eccentricity_used": off,
        "extra_eccentricity": extra,
        "least_vertical": 10.0 * upright * thick,
        "least_horizontal": 10.0 * level * thick,
        "spacing_limit": min(3.0 * thick, 450.0),
    }
    if thick > 200.0:
        ctx.warn("two_grids", "A wall thicker than 200 mm needs bars near both faces.")
    if v["axial_load"] is not None:
        result["axial_utilization"] = 100.0 * v["axial_load"] / strength
        if v["axial_load"] > strength * (1.0 + 1e-9):
            ctx.warn("too_weak", "The axial load is above the strength of the wall.")
    if v["shear"] is not None:
        depth = 0.8 * length
        stress = v["shear"] * 1e3 / (thick * depth)
        shape, root = high / length, math.sqrt(f)
        concrete = (3.0 - min(shape, 3.0)) * 0.2 * root
        if shape > 1.0:
            concrete = max(min(concrete, 0.045 * root * (shape + 1.0) / (shape - 1.0)), 0.15 * root)
        need = max(stress - concrete, 0.0) / (0.87 * min(fy, 415.0))
        ratio = max(100.0 * need, level)
        result.update(
            {
                "shear_stress": stress,
                "stress_limit": 0.17 * f,
                "concrete_shear": concrete,
                "horizontal_steel": 10.0 * ratio * thick,
            }
        )
        if shape <= 1.0:
            result["vertical_steel"] = 10.0 * max(100.0 * need, upright) * thick
        if stress > 0.17 * f * (1.0 + 1e-9):
            ctx.warn("wall_too_thin", "The shear stress is above 0.17 f_ck, whatever the steel. Make the wall thicker.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Concrete wall: axial load and shear in its plane (IS 456)",
        version="1.0.0",
        summary="Axial strength of a braced concrete wall by the empirical method, shear strength in the plane of the wall, and the least steel, to IS 456:2000, clause 32.",
        keywords=(
            "concrete wall",
            "braced wall",
            "empirical method",
            "in-plane shear",
            "wall steel",
            "IS 456",
            "印度规范",
            "混凝土墙",
            "墙轴压经验法",
            "墙受剪",
        ),
        inputs=(
            positive("thickness", "Thickness of the wall.", "mm", "t"),
            positive("height", "Clear height between the floors.", "m", "H_w"),
            positive("length", "Length of the wall.", "m", "L_w"),
            positive(
                "cross_wall_distance",
                "Distance between the centres of cross walls that hold the wall. Left out: only the floors hold it.",
                "m",
                "L_1",
                False,
            ),
            Param(
                "ends_fixed",
                "yes: the floors, or the cross walls, keep the ends of the wall from turning.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="the safe choice",
            ),
            zero(
                "eccentricity",
                "Eccentricity of the load at right angles to the wall. At least 0.05 t is used.",
                "mm",
                "e",
                "a load in the middle of the wall",
            ),
            CUBE_STRENGTH,
            BAR_STRENGTH,
            Param(
                "bars",
                "Bars of the wall. ribbed_up_to_16: ribbed bars or welded fabric up to 16 mm.",
                kind="choice",
                choices=("ribbed_up_to_16", "other"),
                default="ribbed_up_to_16",
                default_reason="the usual bars of walls",
            ),
            not_negative("axial_load", "Design load on each metre of wall.", "kN/m", "P_u", False),
            positive("shear", "Design shear force in the plane of the wall.", "kN", "V_u", False),
        ),
        outputs=(
            Output("axial_strength", "Axial strength for each metre of wall.", "kN/m", "P_uw"),
            Output("axial_utilization", "Load over strength.", "percent", "η"),
            Output("effective_height", "Effective height.", "m", "H_we"),
            Output("slenderness", "Effective height over thickness. At most 30.", "1", "λ"),
            Output("eccentricity_used", "Eccentricity that counts.", "mm", "e_u"),
            Output("extra_eccentricity", "Extra eccentricity from slenderness.", "mm", "e_a"),
            Output("shear_stress", "Shear stress.", "MPa", "τ_vw"),
            Output("stress_limit", "Largest shear stress.", "MPa", "τ_max"),
            Output("concrete_shear", "Shear stress that the concrete takes.", "MPa", "τ_cw"),
            Output("horizontal_steel", "Horizontal bars of both faces that the shear needs.", "mm**2/m", "a_h"),
            Output("vertical_steel", "Upright bars that the shear needs. Only for H_w ≤ L_w.", "mm**2/m", "a_v"),
            Output("least_horizontal", "Least horizontal bars.", "mm**2/m", "a_1"),
            Output("least_vertical", "Least upright bars.", "mm**2/m", "a_2"),
            Output("spacing_limit", "Largest spacing of the bars.", "mm", "s_max"),
        ),
        formulas=(
            "P_uw = 0.3·(t − 1.2·e_u − 2·e_a)·f_ck, η = P_u/P_uw",
            "e_u = max(e, 0.05·t), e_a = H_we²/(2500·t)",
            "H_we = min(H_w, L_1), times 0.75 with fixed ends, λ = H_we/t ≤ 30",
            "τ_vw = V_u/(t·0.8·L_w), τ_max = 0.17·f_ck",
            "H_w/L_w ≤ 1: τ_cw = (3 − H_w/L_w)·0.2·√f_ck",
            "H_w/L_w > 1: the lesser of this and 0.045·√f_ck·(H_w/L_w + 1)/(H_w/L_w − 1), at least 0.15·√f_ck",
            "a_h = max[(τ_vw − τ_cw)·t/(0.87·f_y), a_1], f_y = min(f_yk, 415 MPa)",
            "H_w ≤ L_w: a_v = max[(τ_vw − τ_cw)·t/(0.87·f_y), a_2]",
            "a_1 = 0.0020·t, a_2 = 0.0012·t for ribbed bars up to 16 mm of 415 MPa or more, else 0.0025·t and 0.0015·t",
            "s_max = min(3·t, 450 mm)",
        ),
        assumptions=(
            "The wall is braced: walls in two directions carry the sideways loads, and the floors pass them on.",
            "The strength does not count the steel in compression.",
        ),
        limitations=(
            SCOPE_IS,
            "The scanned text prints the extra eccentricity without the square on H_we. Only with the square is it a length, so the square is used.",
            "Bending in the plane of the wall may be left out only if the whole section stays in compression.",
            "For walls in earthquakes see mechanical/R-5507.",
            "A slab that ends on the wall presses at a third of its bearing depth from the inner face.",
        ),
        sources=(
            is456("32.2", "Empirical method for braced walls."),
            is456("32.4, 32.5", "Shear in the plane of the wall, and least steel."),
            is456("40.4", "Shear steel, with at most 415 MPa."),
        ),
        related=(
            "mechanical/R-5501",
            "mechanical/R-5507",
        ),
        formula=_formula,
    )
)

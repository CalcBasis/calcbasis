"""mechanical/M-5401 — disc spring (Belleville washer) and stacks."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import exactly_one, positive, whole
from ._strength import MODULUS, bisect

CALC_ID = "mechanical/M-5401"
ROTATION = Source(
    title="Cone ring whose section turns without changing its shape",
    license_status="own_derivation",
    note="The section turns about the circle r_c = (r_e − r_i)/ln(r_e/r_i), where the hoop forces are in balance. The hoop strain at the radius r and the "
    "height z over the middle is φ·[(r − r_c)·(β − φ/2) + z]/r. Its energy, differentiated by the angle, gives the force. This is the model "
    "that Almen and Laszlo published in 1936; their paper was not read.",
)


def _formula(v, ctx):
    outer, inner, t, h = v["outer_diameter"] / 2.0, v["inner_diameter"] / 2.0, v["thickness"], v["cone_height"]
    if inner >= outer:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the inner diameter is not smaller than the outer diameter.",
            hint="Give outer_diameter and inner_diameter of the single disc.",
        )
    wide, log = outer - inner, math.log(outer / inner)
    centre = wide / log
    beta = h / wide
    stiff = v["elastic_modulus"] / (1.0 - v["poisson_ratio"] ** 2)
    dish = wide * ((outer + inner) / 2.0 - centre)  # ∫(r − r_c)²/r dr

    def force(s: float) -> float:
        phi = s / wide
        return math.pi * stiff * phi / wide * (2.0 * t * dish * (beta - phi / 2.0) * (beta - phi) + t**3 * log / 6.0)

    def rate(s: float) -> float:
        phi = s / wide
        inside = 2.0 * t * dish * (beta**2 - 3.0 * beta * phi + 1.5 * phi**2) + t**3 * log / 6.0
        return math.pi * stiff / wide**2 * inside

    # first maximum of the force, if there is one before the disc is flat
    tilt = beta**2 - t**2 * log / (6.0 * dish)  # rate = 0: φ = β − √[(β² − t²·ln/(6·dish))/3]
    top = wide * (beta - math.sqrt(tilt / 3.0)) if tilt > 0.0 else h
    top = min(top, h)
    parallel = whole(CALC_ID, v["parallel"], "the number of discs in parallel", 1)
    series = whole(CALC_ID, v["series"], "the number of packets in series", 1)
    if exactly_one(CALC_ID, v, "deflection", "force") == "deflection":
        s = v["deflection"] / series
        if s > h * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the stack is flat after {series * h:.5g} mm.",
                hint="Use a smaller deflection or more packets in series.",
            )
    else:
        wanted = v["force"] / parallel
        if wanted > force(top) * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the stack carries at most {parallel * force(top):.5g} N before it is flat or snaps through.",
                hint="Use more discs in parallel, thicker discs or a smaller force.",
            )
        s = bisect(lambda x: force(x) - wanted, 0.0, top) if wanted < force(top) else top
    phi = s / wide

    def hoop(r: float, side: float) -> float:
        # tension is positive; side +1 is the upper face, the one with the raised inner edge
        return -stiff * phi * ((centre - r) * (beta - phi / 2.0) + side * t / 2.0) / r

    out = {
        "force_result": parallel * force(s),
        "deflection_result": series * s,
        "rate": parallel * rate(s) / series,
        "flat_force": parallel * force(h),
        "disc_force": force(s),
        "disc_deflection": s,
        "deflection_share": 100.0 * s / h,
        "height_ratio": h / t,
        "stress_1": hoop(inner, 1.0),
        "stress_2": hoop(inner, -1.0),
        "stress_3": hoop(outer, -1.0),
        "stress_4": hoop(outer, 1.0),
        "middle_stress": -stiff * phi * t / 2.0 / centre,
        "free_length": series * (h + parallel * t),
        "loaded_length": series * (h + parallel * t - s),
        "energy": parallel * series * _work(force, s) / 1e3,
    }
    if tilt > 0.0 and top < h:
        out["snap_force"] = parallel * force(top)
        out["snap_deflection"] = series * top
        if s > top * (1.0 + 1e-9):
            ctx.warn("past_maximum", "The force already falls again with more deflection. The disc can snap through.")
    if s > 0.75 * h * (1.0 + 1e-9):
        ctx.warn(
            "nearly_flat",
            "Beyond 75 % of the cone height real discs roll on their faces and get much stiffer than calculated.",
        )
    if v["yield_strength"] is not None and abs(out["middle_stress"]) > v["yield_strength"] * (1.0 + 1e-9):
        ctx.warn("sets", "The stress in the middle of the section is above the yield strength. The disc loses height.")
    return out


def _work(force, s: float) -> float:
    """∫F ds; the force is a cubic, so Simpson's rule is exact."""
    return s / 6.0 * (force(0.0) + 4.0 * force(s / 2.0) + force(s))


register(
    Calculation(
        id=CALC_ID,
        name="Disc spring and disc spring stack",
        version="1.0.0",
        summary="Force, deflection, rate and edge stresses of a disc spring (Belleville washer), alone or stacked in parallel and in series, with the point "
        "where it snaps through.",
        keywords=(
            "disc spring",
            "Belleville washer",
            "Belleville spring",
            "conical spring washer",
            "disc spring stack",
            "coned disc spring",
            "碟形弹簧",
            "碟簧",
            "碟簧组",
            "贝氏弹簧",
            "对合叠合",
        ),
        inputs=(
            positive("outer_diameter", "Outer diameter of the disc.", "mm", "D_e"),
            positive("inner_diameter", "Inner diameter of the disc.", "mm", "D_i"),
            positive("thickness", "Thickness of one disc.", "mm", "t"),
            positive(
                "cone_height", "Height of the unloaded cone inside, the free height less the thickness.", "mm", "h_0"
            ),
            positive("deflection", "Deflection of the whole stack.", "mm", "s", required=False),
            positive("force", "Force on the stack.", "N", "F", required=False),
            Param(
                "parallel",
                "Discs in parallel in one packet.",
                unit="1",
                symbol="n",
                default=1.0,
                default_reason="single disc",
                hard_min=1.0,
            ),
            Param(
                "series",
                "Packets in series.",
                unit="1",
                symbol="i",
                default=1.0,
                default_reason="single packet",
                hard_min=1.0,
            ),
            MODULUS,
            Param(
                "poisson_ratio",
                "Poisson's ratio of the disc.",
                symbol="ν",
                default=0.3,
                default_reason="steel",
                hard_min=0.0,
                hard_max=0.5,
            ),
            positive(
                "yield_strength",
                "Yield strength, to check that the disc keeps its height.",
                "MPa",
                "R_e",
                required=False,
            ),
        ),
        outputs=(
            Output("force_result", "Force of the stack.", "N", "F_s"),
            Output("deflection_result", "Deflection of the stack.", "mm", "s_g"),
            Output("rate", "Rate of the stack at this deflection.", "N/mm", "R"),
            Output("flat_force", "Force that presses the discs flat.", "N", "F_c"),
            Output("snap_force", "Largest force before the discs snap through.", "N", "F_m"),
            Output("snap_deflection", "Deflection of the stack at this force.", "mm", "s_m"),
            Output("disc_force", "Force on one disc.", "N", "F_1"),
            Output("disc_deflection", "Deflection of one disc.", "mm", "s_1"),
            Output("deflection_share", "Deflection over the cone height.", "percent", "q"),
            Output("height_ratio", "Cone height over thickness.", "1", "x"),
            Output("stress_1", "Hoop stress at the inner edge, upper face (I).", "MPa", "σ_I"),
            Output("stress_2", "Hoop stress at the inner edge, lower face (II).", "MPa", "σ_II"),
            Output("stress_3", "Hoop stress at the outer edge, lower face (III).", "MPa", "σ_III"),
            Output("stress_4", "Hoop stress at the outer edge, upper face (IV).", "MPa", "σ_IV"),
            Output("middle_stress", "Hoop stress on the upper face over the turning circle.", "MPa", "σ_OM"),
            Output("free_length", "Length of the unloaded stack.", "mm", "L_0"),
            Output("loaded_length", "Length of the loaded stack.", "mm", "L"),
            Output("energy", "Energy stored in the stack.", "J", "W"),
        ),
        formulas=(
            "w = (D_e − D_i)/2, Λ = ln(D_e/D_i), D_c = (D_e − D_i)/Λ, β = h_0/w, φ = s_1/w",
            "A = w·[(D_e + D_i) − 2·D_c]/4, E' = E/(1 − ν²)",
            "F_1 = (π·E'·φ/w)·[2·t·A·(β − φ/2)·(β − φ) + t³·Λ/6]",
            "F_s = n·F_1, s_g = i·s_1, R = (n/i)·dF_1/ds_1, F_c = F_s at s_1 = h_0",
            "σ_I, σ_II = −E'·φ·[(D_c − D_i)·(β − φ/2) ± t]/D_i",
            "σ_IV, σ_III = E'·φ·[(D_e − D_c)·(β − φ/2) ∓ t]/D_e, σ_OM = −E'·φ·t/D_c",
            "s_m = i·w·{β − √[(β² − t²·Λ/(6·A))/3]} if this is less than i·h_0",
            "L_0 = i·(h_0 + n·t), L = L_0 − s_g, W = ∫F_s ds_g",
        ),
        assumptions=(
            "The section of the disc turns but does not bend.",
            "The force acts at the inner and the outer edge, without contact faces ground on.",
            "The discs slide on each other without friction.",
        ),
        limitations=(
            "Friction makes the force larger in loading and smaller in unloading, more so with many discs in parallel.",
            "The standards simplify the bending part of the formula, so their forces differ from these by about 1 %.",
            "For alternating load compare σ_II and σ_III with the fatigue diagrams of the maker.",
        ),
        sources=(ROTATION,),
        related=("mechanical/M-5009", "mechanical/M-5503"),
        formula=_formula,
    )
)

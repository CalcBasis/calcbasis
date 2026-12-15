"""mechanical/P-312 — resistance coefficient of pipe bends and single mitre bends (Crane form)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p304_darcy_weisbach import DIAMETER
from .p309_fitting_k_crane import COMPLETE_TURBULENCE, f_turbulent

CALC_ID = "mechanical/P-312"
BEND_TYPES = ("smooth_bend", "mitre")

# 90° smooth bends: bend radius over inside diameter, and K as a multiple of f_T.
RADIUS_RATIOS = (1.0, 1.5, 2.0, 3.0, 4.0, 6.0, 8.0, 10.0, 12.0, 14.0, 16.0, 20.0)
BEND_MULTIPLES = (20.0, 14.0, 12.0, 12.0, 14.0, 17.0, 24.0, 30.0, 34.0, 38.0, 42.0, 50.0)
# Single mitre bends: deflection angle in degrees, and K as a multiple of f_T.
MITRE_ANGLES = (0.0, 15.0, 30.0, 45.0, 60.0, 75.0, 90.0)
MITRE_MULTIPLES = (2.0, 4.0, 8.0, 15.0, 25.0, 40.0, 60.0)

CRANE_BENDS = Source(
    title="Crane Co., Flow of Fluids Through Valves, Fittings, and Pipe, Technical Paper No. 410 (2009): "
    "resistance of 90° pipe bends, of bends of other angles, and of mitre bends",
    license_status="method_cited",
    note="K of a 90° bend as a multiple of the complete-turbulence friction factor f_T for r/d from 1 to 20; "
    "K_B = (n − 1)·(0.25·π·f_T·r/d + 0.5·K_90) + K_90 for a bend of n times 90°; K of a single mitre as a "
    "multiple of f_T for 0° to 90°. Crane TP-410 was not read for this entry. The multiples and the formula "
    "were taken from the fluids library (MIT licence, C. Bell), which cites the 2009 edition, and are arranged "
    "here in our own layout. Values between tabulated points are linearly interpolated here; fluids fits a "
    "polynomial through the bend multiples, so results differ by up to about 3 % between tabulated points.",
    url="https://github.com/CalebBell/fluids/blob/master/fluids/fittings.py",
)


def _interp(x: float, xs: tuple[float, ...], ys: tuple[float, ...]) -> float:
    for i in range(1, len(xs)):
        if x <= xs[i]:
            return ys[i - 1] + (ys[i] - ys[i - 1]) * (x - xs[i - 1]) / (xs[i] - xs[i - 1])
    return ys[-1]


def bend_multiple(radius_ratio: float, angle: float) -> float:
    """K/f_T of a smooth bend of the given r/d and angle in degrees."""
    k90 = _interp(radius_ratio, RADIUS_RATIOS, BEND_MULTIPLES)
    return (angle / 90.0 - 1.0) * (0.25 * math.pi * radius_ratio + 0.5 * k90) + k90


def mitre_multiple(angle: float) -> float:
    return _interp(angle, MITRE_ANGLES, MITRE_MULTIPLES)


def _formula(v, ctx):
    kind, angle, ratio = v["bend_type"], v["angle"], v["radius_ratio"]
    f_t = f_turbulent(v["inside_diameter"])
    if kind == "smooth_bend":
        if ratio is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a smooth bend needs radius_ratio, the bend radius over the inside diameter.",
                hint="A long-radius elbow has about 1.5, a short-radius elbow 1, a 5D bend 5.",
            )
        if not RADIUS_RATIOS[0] <= ratio <= RADIUS_RATIOS[-1]:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: r/d = {ratio:g} is outside the tabulated range "
                f"{RADIUS_RATIOS[0]:g} to {RADIUS_RATIOS[-1]:g}. No result is returned.",
                hint="For a sharper turn use bend_type mitre; a very large radius is close to straight pipe.",
            )
        multiple = bend_multiple(ratio, angle)
        if angle < 90.0:
            ctx.warn(
                "angle_below_90",
                "The bend-angle formula is stated for bends of 90° and more (coils and return bends). It is "
                f"applied here to {angle:g}° as an estimate.",
            )
    else:
        if ratio is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: radius_ratio does not apply to a mitre bend.",
                hint="Leave radius_ratio out, or choose bend_type smooth_bend.",
            )
        if angle > MITRE_ANGLES[-1]:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: mitre data end at 90°, {angle:g}° was given. No "
                "result is returned.",
                hint="For a multi-cut mitre bend use mechanical/P-310 (miter_90_2_welds and similar).",
            )
        multiple = mitre_multiple(angle)
    return {
        "resistance_coefficient": multiple * f_t,
        "equivalent_length_ratio": multiple,
        "turbulent_friction_factor": f_t,
        "equivalent_length": multiple * v["inside_diameter"] * 1e-3,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Resistance of pipe bends and mitre bends",
        version="1.0.0",
        summary=(
            "Resistance coefficient K and equivalent length of a smooth pipe bend of any radius ratio from 1 "
            "to 20 and any angle, or of a single mitre bend up to 90°, as a multiple of the "
            "complete-turbulence friction factor."
        ),
        keywords=(
            "pipe bend loss coefficient",
            "bend radius ratio K",
            "mitre bend resistance",
            "5D bend pressure drop",
            "return bend coil K",
            "弯管阻力系数",
            "弯曲半径比",
            "斜接弯头",
        ),
        inputs=(
            DIAMETER,
            Param(
                "bend_type",
                "smooth_bend: a pipe bend or elbow with a bend radius. mitre: a single mitre joint (one cut). "
                "No default.",
                kind="choice",
                choices=BEND_TYPES,
            ),
            Param(
                "angle",
                "Angle through which the flow turns. Smooth bends may exceed 90° (180° return bend, 360° per "
                "coil turn).",
                unit="degree",
                symbol="α",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "radius_ratio",
                "Smooth bend: centre-line bend radius over inside diameter, 1 to 20.",
                symbol="r/d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("resistance_coefficient", "Loss coefficient of the bend, on the pipe velocity.", "1", "K"),
            Output("equivalent_length_ratio", "Equivalent length in pipe diameters, K/f_T.", "1", "L_e/d"),
            Output("equivalent_length", "Equivalent length of straight pipe.", "m", "L_e"),
            Output(
                "turbulent_friction_factor",
                "Complete-turbulence friction factor of clean commercial steel pipe of this bore.",
                "1",
                "f_T",
                intermediate=True,
            ),
        ),
        formulas=(
            "K_90 = N(r/d)·f_T",
            "K = (α/90° − 1)·(0.25·π·f_T·(r/d) + 0.5·K_90) + K_90",
            "K_mitre = N(α)·f_T",
            "f_T = 0.25/[log10(ε/(3.7·d))]²,  ε = 0.046 mm",
            "L_e = (K/f_T)·d",
        ),
        assumptions=(
            "Fully turbulent flow in clean commercial steel pipe; the bend has the same bore as the pipe.",
            "K covers the loss due to the bend including the friction over its length.",
            "Linear interpolation between tabulated radius ratios and mitre angles.",
        ),
        limitations=(
            "Not for laminar flow, where bend losses are much larger relative to friction (use the 2-K or 3-K "
            "method, mechanical/P-310).",
            "Single mitre joints only; multi-cut mitre bends are in mechanical/P-310.",
            "Bends close together interact; the sum of single-bend K values is then an estimate.",
        ),
        sources=(CRANE_BENDS, COMPLETE_TURBULENCE),
        related=("mechanical/P-309", "mechanical/P-310", "mechanical/P-320", "mechanical/P-313"),
        formula=_formula,
    )
)

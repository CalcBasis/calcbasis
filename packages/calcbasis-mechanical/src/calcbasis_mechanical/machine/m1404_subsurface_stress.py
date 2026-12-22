"""mechanical/M-1404 — stresses below a Hertz contact and the depth down to which the core has to be hardened."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._contact import positive

CALC_ID = "mechanical/M-1404"

AXIS = Source(
    title="Stresses on the axis below a Hertz contact (theory of elasticity)",
    license_status="own_derivation",
    note="Line contact: the half-plane under an elliptical strip pressure, in plane strain. Circular contact: the "
    "half-space under an ellipsoidal pressure. Both follow by integrating the point or line load solution over the "
    "contact; the verification cases repeat that integration numerically.",
)


def stresses(shape: str, depth: float, nu: float) -> tuple[float, float, float]:
    """(across, along, down) on the axis at depth z/b, as multiples of the largest pressure; compression negative."""
    root = math.hypot(1.0, depth)
    if shape == "line":
        across = -((root - depth) ** 2) / root
        down = -1.0 / root
        return across, nu * (across + down), down
    down = -1.0 / (1.0 + depth * depth)
    # 1 − ζ·arctan(1/ζ) loses digits far below the surface, where its series 1/(3ζ²) − 1/(5ζ⁴) + … is used
    if depth > 30.0:
        x = 1.0 / (depth * depth)
        bracket = x * (1.0 / 3.0 - x * (1.0 / 5.0 - x * (1.0 / 7.0 - x / 9.0)))
    else:
        bracket = 1.0 - depth * math.atan2(1.0, depth)
    across = -(1.0 + nu) * bracket - 0.5 * down
    return across, across, down


def shear(shape: str, depth: float, nu: float) -> float:
    values = stresses(shape, depth, nu)
    return 0.5 * (max(values) - min(values))


def mises(shape: str, depth: float, nu: float) -> float:
    x, y, z = stresses(shape, depth, nu)
    return math.sqrt(0.5 * ((x - y) ** 2 + (y - z) ** 2 + (z - x) ** 2))


def peak(function, shape: str, nu: float) -> tuple[float, float]:
    """(depth, value) of the largest value on the axis, by golden section after a coarse search."""
    grid = [0.02 * i for i in range(151)]
    best = max(range(151), key=lambda i: function(shape, grid[i], nu))
    low, high = grid[max(best - 1, 0)], grid[min(best + 1, 150)]
    ratio = 0.5 * (math.sqrt(5.0) - 1.0)
    for _step in range(60):
        first, second = high - ratio * (high - low), low + ratio * (high - low)
        if function(shape, first, nu) >= function(shape, second, nu):
            high = second
        else:
            low = first
    depth = 0.5 * (low + high)
    if function(shape, 0.0, nu) >= function(shape, depth, nu):
        depth = 0.0
    return depth, function(shape, depth, nu)


def _formula(v, ctx):
    shape, b, p, nu = v["contact_shape"], v["half_width"], v["max_pressure"], v["poisson_ratio"]
    shear_depth, shear_peak = peak(shear, shape, nu)
    mises_depth, mises_peak = peak(mises, shape, nu)
    out = {
        "max_shear_stress": shear_peak * p,
        "max_shear_depth": shear_depth * b,
        "max_equivalent_stress": mises_peak * p,
        "max_equivalent_depth": mises_depth * b,
    }
    if shape == "line":
        out["orthogonal_shear_stress"] = 0.25 * p
        out["orthogonal_shear_depth"] = 0.5 * b
    if v["depth"] is not None:
        at = v["depth"] / b
        across, along, down = stresses(shape, at, nu)
        out.update(
            stress_across=across * p,
            stress_along=along * p,
            stress_down=down * p,
            shear_at_depth=shear(shape, at, nu) * p,
            equivalent_at_depth=mises(shape, at, nu) * p,
        )
    strength = v["core_yield_strength"]
    if strength is not None:
        allowed = strength / v["safety_factor"] / p
        out["yield_safety"] = strength / (mises_peak * p)
        if mises_peak <= allowed:
            out["hardened_depth"] = 0.0
        else:
            low, high = mises_depth, 1.0
            while mises(shape, high, nu) > allowed:
                low, high = high, 2.0 * high
            for _step in range(200):
                middle = 0.5 * (low + high)
                if mises(shape, middle, nu) > allowed:
                    low = middle
                else:
                    high = middle
            out["hardened_depth"] = high * b
            ctx.warn(
                "core_yields",
                f"The equivalent stress {mises_peak * p:.4g} MPa is above the {allowed * p:.4g} MPa allowed for the "
                f"core. A harder layer has to reach below {high * b:.3g} mm.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stresses below a Hertz contact and hardening depth",
        version="1.0.0",
        summary=(
            "Largest shear stress and von Mises stress below a line or circular Hertz contact with the depths where "
            "they act, the stresses at any depth on the axis, and the depth below which the stress falls under the "
            "strength of the core."
        ),
        keywords=(
            "subsurface stress",
            "maximum shear stress depth",
            "Hertzian contact",
            "orthogonal shear stress",
            "case depth",
            "hardening depth",
            "rolling contact fatigue",
            "pitting",
            "次表面应力",
            "最大剪应力深度",
            "硬化层深度",
            "渗碳层深度",
            "接触疲劳",
            "赫兹接触",
        ),
        inputs=(
            Param(
                "contact_shape",
                "line: parallel cylinders, rollers, gear teeth. circle: balls and other bodies with a round contact.",
                kind="choice",
                choices=("line", "circle"),
            ),
            positive(
                "max_pressure",
                "Largest contact pressure, from mechanical/M-1401 or mechanical/M-1402.",
                "MPa",
                "p_0",
            ),
            positive("half_width", "Half width of the contact strip or radius of the contact circle.", "mm", "b"),
            Param(
                "poisson_ratio",
                "Poisson's ratio of the body.",
                symbol="ν",
                default=0.3,
                default_reason="steel",
                hard_min=0.0,
                hard_max=0.5,
                range_reason="Poisson's ratio of solids lies between 0 and 0.5",
            ),
            Param(
                "depth",
                "Depth on the axis at which to give the stresses (optional).",
                unit="mm",
                symbol="z",
                required=False,
                hard_min=0.0,
            ),
            positive(
                "core_yield_strength",
                "Yield strength of the core below a hardened layer, or of the whole body (optional).",
                "MPa",
                "R_c",
                required=False,
            ),
            Param(
                "safety_factor",
                "Safety factor on the yield strength used for the hardening depth.",
                symbol="S",
                default=1.0,
                default_reason="no margin",
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output("max_shear_stress", "Largest shear stress on the axis.", "MPa", "τ_max"),
            Output("max_shear_depth", "Depth of the largest shear stress.", "mm", "z_τ"),
            Output("max_equivalent_stress", "Largest von Mises stress on the axis.", "MPa", "σ_v"),
            Output("max_equivalent_depth", "Depth of the largest von Mises stress.", "mm", "z_v"),
            Output("orthogonal_shear_stress", "Amplitude of the shear parallel to the surface.", "MPa", "τ_0"),
            Output("orthogonal_shear_depth", "Depth of that shear stress.", "mm", "z_0"),
            Output("yield_safety", "Yield strength over the largest von Mises stress.", "1", "S_F"),
            Output("hardened_depth", "Depth that has to be harder than the core.", "mm", "z_h"),
            Output("stress_across", "Stress across the strip at the given depth.", "MPa", "σ_x"),
            Output("stress_along", "Stress along the strip at the given depth.", "MPa", "σ_y"),
            Output("stress_down", "Stress normal to the surface at the given depth.", "MPa", "σ_z"),
            Output("shear_at_depth", "Largest shear stress at the given depth.", "MPa", "τ_z"),
            Output("equivalent_at_depth", "Von Mises stress at the given depth.", "MPa", "σ_vz"),
        ),
        formulas=(
            "ζ = z/b",
            "line: σ_z = −p_0/√(1 + ζ²), σ_x = −p_0·[√(1 + ζ²) − ζ]²/√(1 + ζ²), σ_y = ν·(σ_x + σ_z)",
            "circle: σ_z = −p_0/(1 + ζ²)",
            "circle: σ_x = σ_y = −p_0·{(1 + ν)·[1 − ζ·arctan(1/ζ)] − 1/[2·(1 + ζ²)]}",
            "τ = (σ_max − σ_min)/2",
            "σ_v = √{[(σ_x − σ_y)² + (σ_y − σ_z)² + (σ_z − σ_x)²]/2}",
            "line: τ_0 = 0.25·p_0 at z_0 = 0.5·b",
            "z_h: σ_v(z_h) = R_c/S",
        ),
        assumptions=(
            "Elastic, isotropic bodies without friction and without residual stress.",
            "The orthogonal shear acts beside the axis, at 0.87·b, and changes sign as the contact rolls over a point.",
            "The hardening depth compares the von Mises stress on the axis with the strength of the core.",
        ),
        limitations=(
            "Sliding friction moves the largest stress towards the surface; it is not covered.",
            "The hardening depth is a check against yielding of the core. Gear and bearing standards give their own "
            "rules for the case depth, with fatigue and residual stress included.",
            "Elliptical contacts lie between the two shapes.",
        ),
        sources=(AXIS,),
        related=("mechanical/M-1401", "mechanical/M-1402", "mechanical/M-1113"),
        formula=_formula,
    )
)

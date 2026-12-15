"""mechanical/P-333 — resistance of perforated plates and wire screens across a flow."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p304_darcy_weisbach import DENSITY

CALC_ID = "mechanical/P-333"

G = 9.80665

IDELCHIK = Source(
    title="I. E. Idelchik, Handbook of Hydraulic Resistance, chapter 8 (grids, screens, perforated plates)",
    license_status="method_cited",
    note="Thin sharp-edged perforated plate: ζ = (0.707·(1 − f)^0.375 + 1 − f)²/f². Thick plate or grid, "
    "without friction in the holes: ζ = (0.5·(1 − f)^0.75 + (1 − f)²)/f². Woven round-wire screen: "
    "ζ = 1.3·(1 − f) + (1/f − 1)². All refer to the approach velocity. The wire screen expression was "
    "checked against the Engineers Edge page that quotes Idelchik and Fried (1989). The two plate "
    "expressions are quoted from memory of the handbook; the thin plate one was compared with the "
    "square-edged screen table of the open-source fluids library (from Blevins), which lies within 15 % "
    "of it for f from 0.2 to 0.8. The handbook itself was not consulted.",
    url="https://www.engineersedge.com/fluid_flow/head_loss_fluid_across_screen_13944.htm",
)


def loss_coefficient(element: str, f: float) -> float:
    if element == "thin_perforated_plate":
        return (0.707 * (1.0 - f) ** 0.375 + 1.0 - f) ** 2 / f**2
    if element == "thick_perforated_plate":
        return (0.5 * (1.0 - f) ** 0.75 + (1.0 - f) ** 2) / f**2
    return 1.3 * (1.0 - f) + (1.0 / f - 1.0) ** 2


def _formula(v, ctx):
    clean, blocked = v["free_area_ratio"], v["blockage"]
    if clean >= 1.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the free area ratio must be below 1.",
            hint="It is the open area divided by the face area of the plate or screen.",
        )
    if blocked >= 1.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a blockage of 1 closes the element completely.",
            hint="Give the fraction of the open area that is blocked, below 1.",
        )
    f = clean * (1.0 - blocked)
    k = loss_coefficient(v["element"], f)
    velocity, rho = v["approach_velocity"], v["density"]
    dp = k * rho * velocity**2 / 2.0
    if f < 0.1:
        ctx.warn(
            "low_free_area",
            f"The effective free area ratio is {f:.3f}. Below about 0.1 the coefficient is very sensitive to "
            "the open area and to edge condition; treat the result as an estimate.",
        )
    if v["element"] == "wire_screen" and f < 0.3:
        ctx.warn(
            "screen_outside_usual_range",
            f"Woven wire screens usually have free area ratios above 0.3; {f:.3f} is outside the range the "
            "expression is used for.",
        )
    return {
        "loss_coefficient": k,
        "pressure_drop": dp / 1e3,
        "head_loss": dp / (rho * G),
        "hole_velocity": velocity / f,
        "effective_free_area_ratio": f,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Screen, strainer element and perforated plate resistance",
        version="1.0.0",
        summary=(
            "Resistance coefficient and pressure drop of a thin or thick perforated plate or a woven wire "
            "screen set across the flow, from its free area ratio, with an allowance for partial blockage."
        ),
        keywords=(
            "perforated plate pressure drop",
            "wire screen loss coefficient",
            "strainer pressure drop",
            "free area ratio resistance",
            "Idelchik perforated plate",
            "多孔板阻力",
            "滤网压降",
            "过滤器阻力",
            "开孔率",
        ),
        inputs=(
            Param(
                "element",
                "thin_perforated_plate (sharp-edged holes, thickness below about 0.015 hole diameters), "
                "thick_perforated_plate (thickness of about 2 hole diameters or more, so the jet re-attaches "
                "in the hole) or wire_screen (woven round wire). No default.",
                kind="choice",
                choices=("thin_perforated_plate", "thick_perforated_plate", "wire_screen"),
            ),
            Param(
                "free_area_ratio",
                "Open area of the clean element divided by its face area.",
                symbol="f_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "blockage",
                "Fraction of the open area blocked by debris.",
                symbol="b",
                default=0.0,
                default_reason="A clean element. Strainers are usually also checked at the blockage at which "
                "they are cleaned, often 0.5.",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "approach_velocity",
                "Mean velocity over the face area of the element. For a basket or Y strainer this is the flow "
                "divided by the screen face area, not the pipe velocity.",
                unit="m/s",
                symbol="v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            DENSITY,
        ),
        outputs=(
            Output("loss_coefficient", "Resistance coefficient referred to the approach velocity.", "1", "ζ"),
            Output("pressure_drop", "Pressure drop across the element.", "kPa", "Δp"),
            Output("head_loss", "Head loss in metres of the flowing fluid.", "m", "h"),
            Output("hole_velocity", "Mean velocity through the open area.", "m/s", "v_o", intermediate=True),
            Output("effective_free_area_ratio", "Free area ratio after blockage.", "1", "f", intermediate=True),
        ),
        formulas=(
            "f = f_0·(1 − b)",
            "Thin plate: ζ = (0.707·(1 − f)^0.375 + 1 − f)²/f²",
            "Thick plate: ζ = (0.5·(1 − f)^0.75 + (1 − f)²)/f²",
            "Wire screen: ζ = 1.3·(1 − f) + (1/f − 1)²",
            "Δp = ζ·ρ·v²/2, h = Δp/(ρ·g)",
        ),
        assumptions=(
            "Fully turbulent flow through the openings: a hole Reynolds number above about 10⁵ for the thin "
            "plate, and a wire Reynolds number above about 400 for the screen. At lower values the "
            "coefficient is higher.",
            "The element spans the whole cross-section and the flow approaches it uniformly and at a right angle.",
            "Blockage is spread evenly, so it only reduces the free area.",
        ),
        limitations=(
            "Plates between the thin and thick limits fall between the two results; friction in the holes of "
            "very thick plates is not included.",
            "The body of a Y or basket strainer adds turning and area-change losses to the element loss. Use "
            "the supplier's coefficient for the complete strainer where it is available.",
            "Incompressible flow. For a gas the drop must stay a small fraction of the absolute pressure.",
        ),
        sources=(IDELCHIK,),
        related=("mechanical/P-309", "mechanical/P-311", "mechanical/P-316", "mechanical/P-320"),
        formula=_formula,
    )
)

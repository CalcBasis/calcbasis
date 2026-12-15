"""mechanical/P-307 — Hazen-Williams head loss for water in a full pipe."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-307"
G = 9.80665
K_SI = 0.849  # v = K·C·R^0.63·S^0.54 with v in m/s and R in m

# Typical design C factors, as (low, high). They allow for some ageing.
C_FACTORS = {
    "asbestos_cement": (140.0, 140.0),
    "cast_iron_new": (130.0, 130.0),
    "cast_iron_10_years": (107.0, 113.0),
    "cast_iron_20_years": (89.0, 100.0),
    "cement_lined_ductile_iron": (140.0, 140.0),
    "concrete": (100.0, 140.0),
    "copper": (130.0, 140.0),
    "steel": (90.0, 120.0),
    "galvanized_iron": (120.0, 120.0),
    "polyethylene": (140.0, 140.0),
    "pvc": (150.0, 150.0),
    "frp": (150.0, 150.0),
}

WILLIAMS_HAZEN = Source(
    title="Williams, G. S. and Hazen, A., Hydraulic Tables, John Wiley and Sons, New York (1905; 3rd ed. 1920)",
    license_status="public_domain",
    note="The empirical formula v = k·C·R^0.63·S^0.54, with k = 1.318 in foot units and 0.849 in metre units.",
)
C_TABLE = Source(
    title="Typical Hazen-Williams C factors used in design, as collected in the Wikipedia article "
    "'Hazen–Williams equation' (which cites The Engineering ToolBox)",
    license_status="open_license",
    url="https://en.wikipedia.org/wiki/Hazen%E2%80%93Williams_equation",
    note="Values read from the article on 2026-12-15 and restated here. They are typical design figures, not "
    "measurements of a particular pipe; water-works standards and pipe makers publish their own.",
)


def _formula(v, ctx):
    c, material = v["c_factor"], v["material"]
    if (c is None) == (material is None):
        raise CalcError(
            "missing_input" if c is None else "invalid_value",
            f"{CALC_ID}: give either c_factor or material (to look up a typical C factor), "
            + ("neither was given." if c is None else "not both."),
            hint="For example material pvc, or c_factor 120.",
        )
    if c is None:
        low, high = C_FACTORS[material]
        c = low
        if high > low:
            ctx.warn(
                "c_factor_range",
                f"Typical C for {material} ranges from {low:g} to {high:g}; the lower value, which gives the "
                "larger loss, was used. Give c_factor to use another value.",
            )
    d = v["inside_diameter"] * 1.0e-3
    q = v["volumetric_flow"] / 3600.0
    vel = q / (math.pi / 4.0 * d**2)
    slope = (vel / (K_SI * c * (d / 4.0) ** 0.63)) ** (1.0 / 0.54)
    head = slope * v["length"]
    if d < 0.05:
        ctx.warn(
            "small_diameter",
            f"The bore of {d * 1e3:.0f} mm is below about 50 mm, where the Hazen-Williams formula loses "
            "accuracy. Prefer mechanical/P-304.",
        )
    if vel > 3.0:
        ctx.warn(
            "high_velocity",
            f"The velocity of {vel:.2f} m/s is above about 3 m/s, outside the range the formula was fitted to. "
            "Prefer mechanical/P-304.",
        )
    return {
        "head_loss": head,
        "pressure_drop": head * v["density"] * G * 1.0e-3,
        "hydraulic_slope": slope,
        "velocity": vel,
        "c_factor_used": c,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Hazen-Williams head loss for water",
        version="1.0.0",
        summary=(
            "Friction head loss of water in a full round pipe by the Hazen-Williams formula, as used for water "
            "supply, irrigation and fire sprinkler piping. Give the C factor, or name the pipe material to use "
            "a typical design value. The formula is empirical and for water near room temperature only; for "
            "other fluids, temperatures or small bores use the Darcy-Weisbach calculation (mechanical/P-304)."
        ),
        keywords=(
            "Hazen-Williams",
            "C factor",
            "water main head loss",
            "sprinkler pipe friction loss",
            "water pipe pressure drop",
            "海曾-威廉",
            "海澄威廉公式",
            "给水管水头损失",
            "消防管道阻力",
        ),
        inputs=(
            Param(
                "inside_diameter",
                "Inside diameter of the pipe.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("length", "Length of pipe.", unit="m", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "volumetric_flow",
                "Volumetric flow rate of water.",
                unit="m**3/h",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "c_factor",
                "Hazen-Williams roughness coefficient C. Give this or material.",
                symbol="C",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=60.0,
                soft_max=160.0,
                range_reason="published C factors run from about 60 for badly tuberculated iron to 150 for plastics.",
            ),
            Param(
                "material",
                "Pipe material, to look up a typical design C factor instead of giving c_factor. For a material "
                "with a range the lower value is used.",
                kind="choice",
                choices=tuple(C_FACTORS),
                required=False,
            ),
            Param(
                "density",
                "Density of the water, used only to turn head into pressure.",
                unit="kg/m**3",
                symbol="ρ",
                default=998.2,
                default_reason="water at 20 °C; the formula itself is only valid for water near room temperature",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=950.0,
                soft_max=1050.0,
                range_reason="the Hazen-Williams formula applies to water only.",
            ),
        ),
        outputs=(
            Output("head_loss", "Friction head loss in metres of water.", "m", "h_f"),
            Output("pressure_drop", "Friction pressure drop, ρ·g·h_f.", "kPa", "Δp"),
            Output("velocity", "Mean velocity.", "m/s", "v"),
            Output("hydraulic_slope", "Head loss per length, h_f/L.", "1", "S", intermediate=True),
            Output("c_factor_used", "C factor used.", "1", intermediate=True),
        ),
        formulas=(
            "v = 4·Q/(π·d²)",
            "v = 0.849·C·(d/4)^0.63·S^0.54  (v in m/s, d in m)",
            "h_f = S·L = L·(v/(0.849·C·(d/4)^0.63))^(1/0.54)",
            "Δp = ρ·g·h_f",
        ),
        assumptions=(
            "Water near room temperature in turbulent flow, filling a round pipe.",
            "C is a constant of the pipe wall, independent of velocity and diameter.",
        ),
        limitations=(
            "Empirical: no viscosity or temperature term. Not for other liquids, hot water, or gases.",
            "Loses accuracy below about 50 mm bore and above about 3 m/s; warnings are given.",
            "The 0.849 factor is the customary rounded value; the common shortcut h_f = 10.67·L·Q^1.852/"
            "(C^1.852·d^4.8704) differs from this form by a few tenths of a percent.",
            "Typical C factors are design figures; the real value of an old main can be much lower.",
        ),
        sources=(WILLIAMS_HAZEN, C_TABLE),
        related=("mechanical/P-304", "mechanical/P-302"),
        formula=_formula,
    )
)

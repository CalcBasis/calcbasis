"""mechanical/S-3006 — inclined plate oil-water separator."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Check, Output, Param, register

from ._common import MECHANICS, PLATE_SEPARATOR, droplet_velocity, positive

CALC_ID = "mechanical/S-3006"


def _formula(v, ctx):
    mu, flow = v["water_viscosity"] / 1000.0, v["water_flow"] / 3600.0
    rise = droplet_velocity(v["droplet_diameter"] * 1e-6, v["water_density"] - v["oil_density"], mu)
    slope = math.cos(math.radians(v["plate_angle"]))
    projected = flow / rise
    out = {
        "plate_area": projected / slope,
        "projected_area": projected,
        "rise_velocity": rise * 1000.0,
    }
    if not 45.0 <= v["plate_angle"] <= 60.0:
        ctx.warn("unusual_angle", "Plates usually stand at 45 to 60 degrees, so that oil and sludge slide off.")
    if (v["plate_length"] is None) != (v["plate_width"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give both plate_length and plate_width, or neither.",
            hint="Together they give the number of plates.",
        )
    if v["plate_length"] is not None:
        length, width, gap = (v[k] / 1000.0 for k in ("plate_length", "plate_width", "plate_spacing"))
        plates = math.ceil(projected / slope / (length * width) * (1.0 - 1e-9))
        speed = flow / (plates * gap * width)
        reynolds = v["water_density"] * speed * 2.0 * gap / mu
        out |= {
            "plates": plates,
            "gap_velocity": speed * 1000.0,
            "reynolds": reynolds,
            "gap_time": length / speed / 60.0,
        }
        if reynolds > 500.0:
            ctx.warn("not_laminar", "The Reynolds number between the plates is above 500; use more or wider plates.")
        if v["plate_spacing"] < 19.0:
            ctx.warn("narrow_gap", "Gaps below 19 mm (0.75 in) clog easily.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Inclined plate oil-water separator",
        version="1.0.0",
        summary=(
            "Plate area of a coalescing plate separator that takes oil droplets of 60 µm out of water, from the "
            "rise velocity and the slope of the plates. With the number of plates and the check that the flow "
            "between them is laminar."
        ),
        keywords=(
            "coalescing plate separator",
            "parallel plate interceptor",
            "corrugated plate interceptor",
            "CPI separator",
            "inclined plate oil separator",
            "oil water separator plate area",
            "斜板隔油池",
            "波纹板隔油",
            "平行板聚结器",
            "斜板除油器",
            "油水分离板面积",
        ),
        inputs=(
            positive("water_flow", "Flow of oily water.", "m**3/h", "Q"),
            positive("water_density", "Density of the water.", "kg/m**3", "ρ_w"),
            positive("oil_density", "Density of the oil.", "kg/m**3", "ρ_o"),
            positive("water_viscosity", "Dynamic viscosity of the water at its lowest temperature.", "mPa*s", "μ_w"),
            positive(
                "droplet_diameter",
                "Smallest oil droplet to be caught.",
                "um",
                "d",
                required=False,
                default=60.0,
                default_reason="the usual size for plate separators",
            ),
            Param(
                "plate_angle",
                "Angle between the plates and the horizontal.",
                unit="deg",
                symbol="β",
                required=False,
                default=60.0,
                default_reason="oil and sludge slide off",
                hard_min=0.0,
                hard_max=80.0,
            ),
            positive(
                "plate_length",
                "Length of a plate along the slope, in the direction of the flow.",
                "mm",
                "l_p",
                required=False,
            ),
            positive("plate_width", "Width of a plate across the flow.", "mm", "b_p", required=False),
            positive(
                "plate_spacing",
                "Gap between two plates, square to them.",
                "mm",
                "s_p",
                required=False,
                default=19.05,
                default_reason="0.75 in, the least gap in the source",
            ),
        ),
        checks=(
            Check(
                "oil_floats",
                "hard",
                "The oil must be lighter than the water",
                lambda v: v["oil_density"] < v["water_density"],
                hint="Check whether the two densities were swapped.",
            ),
        ),
        outputs=(
            Output("plate_area", "Area of the plates, one side.", "m**2", "A_p"),
            Output("projected_area", "Area seen from above.", "m**2", "A_h"),
            Output("rise_velocity", "Rise velocity of the droplet.", "mm/s", "w"),
            Output("plates", "Number of plates.", "1", "n_p"),
            Output("gap_velocity", "Velocity between the plates.", "mm/s", "v_p"),
            Output("reynolds", "Reynolds number between the plates.", "1", "Re"),
            Output("gap_time", "Time between the plates.", "min", "t_p"),
        ),
        formulas=(
            "w = g·d²·(ρ_w − ρ_o)/(18·μ_w)",
            "A_h = Q/w, A_p = A_h/cos β",
            "n_p = A_p/(l_p·b_p), rounded up",
            "v_p = Q/(n_p·s_p·b_p), t_p = l_p/v_p",
            "Re = 2·ρ_w·v_p·s_p/μ_w",
        ),
        assumptions=(
            ("The water spreads evenly over all plates, and the droplets follow Stokes' law."),
            (
                "The Reynolds number uses twice the gap, the hydraulic diameter of a wide slot. The source gives "
                "the limit of 500 without a definition."
            ),
        ),
        limitations=(
            (
                "Emulsified and dissolved oil passes. Detergents and centrifugal pumps before the separator make "
                "droplets that are too small."
            ),
            ("Suppliers of plate packs give the usable area of their packs; use their figures for the order."),
            ("Space for sludge below and for oil above the plates comes on top."),
        ),
        sources=(
            PLATE_SEPARATOR,
            MECHANICS,
        ),
        related=(
            "mechanical/S-3007",
            "mechanical/S-3001",
            "mechanical/S-6101",
        ),
        formula=_formula,
    )
)

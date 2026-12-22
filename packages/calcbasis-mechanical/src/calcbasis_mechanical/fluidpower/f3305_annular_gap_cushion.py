"""mechanical/F-3305 — cushion with a cylindrical plunger."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil import DENSITY, LAMINAR_RE_MAX, NPTEL_FILM, VISCOSITY, positive

CALC_ID = "mechanical/F-3305"

PLUNGER = Source(
    title="CalcBasis derivation: mass braked by oil that leaves through a ring gap that gets longer",
    license_status="own_derivation",
    note="Laminar flow through a narrow ring gap whose length grows with the way. The pressure is proportional to the speed "
    "and to the length, so the speed falls with the square of the way and the equation can be solved in closed form.",
)


def _formula(v, ctx):
    gap, plunger = v["radial_gap"] / 1000.0, v["plunger_diameter"] / 1000.0
    if v["radial_gap"] > 0.05 * v["plunger_diameter"]:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the gap is not narrow against the plunger. No result is returned.",
            hint="Give the radial gap: half of the difference of the diameters.",
        )
    area, mass, v0 = v["cushion_area"] / 1e4, v["mass"], v["entry_speed"]
    lead, way = v["starting_length"] / 1000.0, v["cushion_length"] / 1000.0
    viscosity = v["dynamic_viscosity"] / 1000.0
    ease = 1.0 + 1.5 * v["eccentricity"] ** 2
    # pressure per speed and per gap length, Pa·s/m²
    k = 12.0 * viscosity * area / (math.pi * plunger * gap**3 * ease)
    c = k * area / mass  # 1/(m·s)
    # v = v0 - c·(y² - L0²)/2 with the gap length y
    whole = v0 + c * lead**2 / 2.0
    stop = math.sqrt(2.0 * whole / c)
    last = lead + way
    stopped = stop <= last
    end = 0.0 if stopped else whole - c * last**2 / 2.0
    peak_at = min(max(math.sqrt(2.0 * whole / (3.0 * c)), lead), last)
    peak = k * peak_at * (whole - c * peak_at**2 / 2.0)
    speed_in_gap = area * v0 / (math.pi * plunger * gap)
    reynolds = 2.0 * v["density"] * speed_in_gap * gap / viscosity
    if reynolds > LAMINAR_RE_MAX:
        ctx.warn(
            "not_laminar",
            f"The Reynolds number in the gap is {reynolds:.0f}: the flow is turbulent and the real pressure is higher.",
        )
    out = {
        "peak_pressure": peak / 1e5,
        "peak_position": 1000.0 * (peak_at - lead),
        "end_speed": end,
        "energy_share_left": (end / v0) ** 2,
        "way_to_stop": 1000.0 * (stop - lead),
        "end_pressure": k * last * end / 1e5,
        "gap_reynolds": reynolds,
    }
    if v["driving_force"] > 0.0:
        out["creep_speed_at_end"] = 1000.0 * v["driving_force"] / (k * area * last)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cylinder cushion with a plunger gap: pressure, end speed and oil viscosity",
        version="1.0.0",
        summary=(
            "Pressure peak and speed of a cylinder cushion whose oil leaves through the narrow ring gap around a "
            "cylindrical plunger. The gap gets longer along the way, so the braking changes with the way and, "
            "above all, with the viscosity of the oil."
        ),
        keywords=(
            "cushion plunger gap",
            "annular cushion",
            "cushion with cold oil",
            "cushion spear clearance",
            "viscosity and cushioning",
            "缓冲套间隙",
            "环形间隙缓冲",
            "缓冲 油温影响",
            "间隙缓冲",
            "缓冲环缝",
        ),
        inputs=(
            positive("mass", "Moving mass with piston and rod.", "kg", "m"),
            positive("entry_speed", "Speed when the plunger enters its bore.", "m/s", "v_0"),
            positive("cushion_area", "Area that pushes the oil out.", "cm**2", "A"),
            positive("cushion_length", "Way of the cushion.", "mm", "s"),
            positive("plunger_diameter", "Diameter of the plunger.", "mm", "d_K"),
            positive("radial_gap", "Radial gap around the plunger.", "mm", "h"),
            VISCOSITY,
            DENSITY,
            Param(
                "starting_length",
                "Gap length already formed when the braking starts.",
                unit="mm",
                symbol="L_0",
                required=False,
                default=0.0,
                default_reason="plunger enters a sharp edge",
                hard_min=0.0,
            ),
            Param(
                "eccentricity",
                "Offset of the plunger over the radial gap: 0 centred, 1 touching.",
                symbol="e",
                required=False,
                default=0.0,
                default_reason="centred plunger, highest pressure",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "driving_force",
                "Steady push, only to get the creep speed at the end.",
                unit="kN",
                symbol="F",
                required=False,
                default=0.0,
                default_reason="mass runs freely",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("peak_pressure", "Highest pressure in the cushion.", "bar", "p_max"),
            Output("peak_position", "Way at which it occurs.", "mm", "x_p"),
            Output("end_speed", "Speed at the end of the cushion.", "m/s", "v_e"),
            Output("energy_share_left", "Share of the entry energy left at the end.", "1", "x_E"),
            Output("way_to_stop", "Way in which the free mass would stop.", "mm", "x_0"),
            Output("end_pressure", "Pressure at the end of the cushion.", "bar", "p_e"),
            Output("creep_speed_at_end", "Speed at which the push alone moves on at the end.", "m/s", "v_c"),
            Output("gap_reynolds", "Reynolds number in the gap at the start.", "1", "Re", intermediate=True),
        ),
        formulas=(
            "k = 12·μ·A/[π·d_K·h³·(1 + 1.5·e²)], c = k·A/m, y = L_0 + x",
            "p = k·y·v",
            "v = v_0 − c·(y² − L_0²)/2",
            "x_0 = √(2·v_0/c + L_0²) − L_0",
            "p_max at y = √[(2·v_0/c + L_0²)/3], but between L_0 and L_0 + s",
            "x_E = (v_e/v_0)², p_e = k·(L_0 + s)·v_e",
            "v_c = F/[k·A·(L_0 + s)]",
            "Re = 2·ρ·A·v_0/(π·d_K·μ)",
        ),
        assumptions=(
            ("Laminar flow in a narrow gap, and the oil keeps its viscosity."),
            ("The mass runs freely: no push from the other side and no friction."),
            ("The oil is stiff, and the other side of the piston has no pressure."),
        ),
        limitations=(
            (
                "At the very start the gap is short and the flow passes its sharp edge: there the real pressure "
                "is higher than shown."
            ),
            ("A push on the piston adds to the pressure and leaves the creep speed at the end."),
            ("Cold oil brakes many times harder than warm oil: check both ends of the temperature range."),
        ),
        sources=(
            PLUNGER,
            NPTEL_FILM,
        ),
        related=(
            "mechanical/F-3304",
            "mechanical/F-3301",
            "mechanical/F-1406",
            "mechanical/F-3306",
        ),
        formula=_formula,
    )
)

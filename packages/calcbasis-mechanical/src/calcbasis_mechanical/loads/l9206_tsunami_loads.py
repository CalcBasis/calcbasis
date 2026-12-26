"""mechanical/L-9206 — tsunami loads on a structure, FEMA P-646 second edition, chapter 6."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-9206"
RHO, G = 1100.0, 9.81


def _length(name, text, symbol, **extra):
    return Param(name, text, unit="m", symbol=symbol, required=False, hard_min=0.0, hard_min_exclusive=True, **extra)


def _formula(v, ctx):
    runup, ground = 1.3 * v["runup_elevation"], v["ground_elevation"]
    if ground >= runup:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the ground lies above the design runup of {runup:.4g} m, so no water reaches the structure.",
            hint="Both elevations need the same sea level datum.",
        )
    base = ground if v["wall_base_elevation"] is None else v["wall_base_elevation"]
    if base >= runup:
        raise CalcError("invalid_value", f"{CALC_ID}: the base of the wall is above the design runup.", hint="Check wall_base_elevation.")  # fmt: skip
    share = ground / runup
    flux = v["momentum_flux"]
    if flux is None:
        flux = G * runup**2 * (0.125 - 0.235 * share + 0.11 * share**2)
        ctx.warn("estimated_flow", "Momentum flux and velocity are estimates for a uniform beach without friction. Compare them with a numerical simulation.")  # fmt: skip
    speed = v["velocity"] or sqrt(2.0 * G * runup * (1.0 - share))
    depth = runup - base
    pressure = 0.5 * RHO * flux / 1000.0  # kN/m, before the drag coefficient
    drag = v["drag_coefficient"] * pressure
    out = {
        "design_runup": runup,
        "water_depth": runup - ground,
        "momentum_flux": flux,
        "flow_velocity": speed,
        "drag_per_width": drag,
        "impulsive_per_width": 1.5 * drag,
    }
    if v["width"] is not None:
        out["drag_force"] = drag * v["width"]
        out["impulsive_force"] = 1.5 * drag * v["width"]
        wall = v["wall_height"]
        gamma = RHO * G / 1000.0
        if wall is not None and wall < depth:
            out["hydrostatic_force"] = gamma * (depth - wall / 2.0) * wall * v["width"]
        else:
            out["hydrostatic_force"] = 0.5 * gamma * depth**2 * v["width"]
    if v["debris_mass"] is not None:
        if v["debris_stiffness"] is None:
            raise CalcError("missing_input", f"{CALC_ID}: the debris impact needs debris_stiffness.", hint="A log has about 2.4 MN/m.")  # fmt: skip
        k = v["debris_stiffness"]
        if v["structure_stiffness"] is not None:
            k = 1.0 / (1.0 / k + 1.0 / v["structure_stiffness"])
        out["debris_impact_force"] = 1.3 * speed * sqrt(k * v["debris_mass"] * (1.0 + v["added_mass_coefficient"])) / 1000.0  # fmt: skip
        ctx.warn("one_impact", "Combine one debris impact with the drag force, not with the impulsive force.")
    bay = v["bay_width"]
    if bay is not None:
        out["damming_force"] = drag * max(bay, 12.0)
        out["damming_width"] = max(bay, 12.0)
    if v["displaced_volume"] is not None:
        out["buoyant_force"] = RHO * G * v["displaced_volume"] / 1000.0
    if v["floor_height"] is not None:
        retained = max(runup - ground - v["floor_height"], 0.0)
        if v["retaining_wall_height"] is not None:
            retained = min(retained, v["retaining_wall_height"])
        out["retained_water_load"] = RHO * G * retained / 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tsunami loads on a structure (FEMA P-646)",
        version="1.0.0",
        summary="Depth, momentum flux and velocity of a tsunami at a site from its runup, with the hydrostatic, drag, impulsive, debris impact, debris damming, buoyant and retained water loads of FEMA P-646.",
        keywords=(
            "tsunami load",
            "FEMA P-646",
            "vertical evacuation structure",
            "tsunami hydrodynamic force",
            "bore impulsive force",
            "floating debris impact",
            "debris damming",
            "momentum flux runup",
            "海啸荷载",
            "海啸水平力",
            "漂浮物撞击",
            "海啸冲击",
        ),
        inputs=(
            Param(
                "runup_elevation",
                "Predicted greatest runup elevation above sea level from the inundation map or a simulation; it is raised by 30 %.",
                unit="m",
                symbol="R_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=60.0,
            ),
            Param(
                "ground_elevation",
                "Elevation of the ground at the structure above the same sea level.",
                unit="m",
                symbol="z",
                hard_min=0.0,
            ),
            _length("width", "Width of the wall, column or structure across the flow.", "B"),
            Param(
                "wall_base_elevation",
                "Elevation of the base of the wall for the hydrostatic force; the ground when left out.",
                unit="m",
                symbol="z_w",
                required=False,
            ),
            _length("wall_height", "Height of the wall panel, for a panel that is fully under water.", "h_w"),
            Param(
                "drag_coefficient",
                "Drag coefficient.",
                symbol="C_d",
                default=2.0,
                default_reason="The value of FEMA P-646, on the safe side.",
                hard_min=0.1,
                hard_max=3.0,
            ),
            Param(
                "momentum_flux",
                "Greatest momentum flux h u² from a simulation, when known.",
                unit="m^3/s^2",
                symbol="hu²",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "velocity",
                "Greatest flow velocity that carries the debris, when known.",
                unit="m/s",
                symbol="u",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "debris_mass",
                "Mass of the floating debris: 450 kg for a log.",
                unit="kg",
                symbol="m_d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "debris_stiffness",
                "Stiffness of the debris: 2.4 MN/m for a log lengthwise.",
                unit="N/m",
                symbol="k_d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "structure_stiffness",
                "Stiffness of the member that is hit; rigid when left out.",
                unit="N/m",
                symbol="k_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "added_mass_coefficient",
                "Hydrodynamic mass coefficient: 0 for a log lengthwise, up to 1.0 for a container broadside.",
                symbol="c",
                default=0.0,
                default_reason="A log that floats lengthwise.",
                hard_min=0.0,
                hard_max=2.0,
            ),
            _length("bay_width", "Width of a structural bay, for the debris dam; at least 12 m is used.", "B_d"),
            Param(
                "displaced_volume",
                "Volume of the watertight part below the design water level.",
                unit="m^3",
                symbol="V_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "floor_height",
                "Height of an elevated floor above the ground, for the water it holds back.",
                unit="m",
                symbol="h_1",
                required=False,
                hard_min=0.0,
            ),
            _length("retaining_wall_height", "Greatest depth of water that the walls on that floor can hold.", "h_b"),
        ),
        outputs=(
            Output("design_runup", "Design runup elevation.", "m", "R"),
            Output("water_depth", "Greatest water depth at the structure.", "m", "h_max"),
            Output("momentum_flux", "Greatest momentum flux per mass and width.", "m^3/s^2", "hu²"),
            Output("flow_velocity", "Greatest flow velocity.", "m/s", "u"),
            Output("drag_per_width", "Hydrodynamic drag per width.", "kN/m", "f_d"),
            Output("impulsive_per_width", "Impulsive force of a bore per width.", "kN/m", "f_s"),
            Output("drag_force", "Hydrodynamic drag.", "kN", "F_d"),
            Output("impulsive_force", "Impulsive force on a wall at the leading edge.", "kN", "F_s"),
            Output("hydrostatic_force", "Hydrostatic force on a wall with water on one side.", "kN", "F_h"),
            Output("debris_impact_force", "Impact force of the debris.", "kN", "F_i"),
            Output("damming_force", "Drag on the debris dam.", "kN", "F_dm"),
            Output("damming_width", "Width of the debris dam.", "m", "B_1", True),
            Output("buoyant_force", "Buoyant force.", "kN", "F_b"),
            Output("retained_water_load", "Load of retained water on the floor.", "kPa", "f_r"),
        ),
        formulas=(
            "R = 1.3 R_0, h_max = R − z",
            "hu² = g R² (0.125 − 0.235 z/R + 0.11 (z/R)²), u = √(2 g R (1 − z/R))",
            "F_d = ½ ρ_s C_d B hu², F_s = 1.5 F_d",
            "F_h = ½ ρ_s g B h²; wall under water: F_h = ρ_s g (h − h_w/2) h_w B; h = R − z_w",
            "F_i = 1.3 u √(k m_d (1 + c)), 1/k = 1/k_s + 1/k_d",
            "F_dm = ½ ρ_s C_d B_d hu², B_d ≥ 12 m",
            "F_b = ρ_s g V_w, f_r = ρ_s g min(h_max − h_1, h_b)",
        ),
        assumptions=(
            "Sea water with sediment: ρ_s = 1100 kg/m³.",
            "The velocity estimate is for debris with almost no draft, such as a log.",
        ),
        limitations=(
            "Not all loads act at the same time: impulsive forces act on the leading edge, drag behind it.",
            "Uplift by rising water, scour and the load combinations are not included.",
            "ASCE 7 has a tsunami chapter of its own; this is not that method.",
        ),
        sources=(
            Source(
                title="FEMA P-646 Guidelines for Design of Structures for Vertical Evacuation from Tsunamis, Second Edition",
                publisher="Federal Emergency Management Agency",
                license_status="public_domain",
                year=2012,
                section="6.5.1 to 6.5.9, 6.6, equations (6-1) to (6-18), Table 6-1",
                note="Design runup, water depth, momentum flux, velocity and all forces.",
            ),
        ),
        related=("mechanical/L-9203", "mechanical/L-9204", "mechanical/L-9205"),
        formula=_formula,
    )
)

"""mechanical/S-5102 — jet mixing of a tank."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import JET_MIXING, JET_RECIRCULATION, MECHANICS, positive

CALC_ID = "mechanical/S-5102"


def _formula(v, ctx):
    if v["jet_flow"] is None and v["wanted_time"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give jet_flow or wanted_time.",
            hint="With the flow you get the time, with the time the flow.",
        )
    tank, height, nozzle = (v[k] / 1000.0 for k in ("tank_diameter", "liquid_height", "nozzle_diameter"))
    angle = math.radians(v["nozzle_angle"])
    path = min(height / math.sin(angle) if angle > 0.0 else math.inf, tank / math.cos(angle))
    factor = 9.34 if v["nozzle_angle"] > 15.0 else 13.8
    hole = math.pi * nozzle**2 / 4.0
    group = factor * tank**2 * height * hole / (nozzle * path)
    out = {}
    if v["wanted_time"] is not None:
        out["needed_flow"] = group / v["wanted_time"] * 60.0
    flow = v["jet_flow"] if v["jet_flow"] is not None else out["needed_flow"]
    speed = flow / 3600.0 / hole
    volume = math.pi * tank**2 / 4.0 * height
    reynolds = v["liquid_density"] * speed * nozzle / (v["liquid_viscosity"] / 1000.0)
    out |= {
        "mixing_time": group / (flow / 3600.0) / 60.0,
        "comparison_time": 9.0 * tank**2 / (speed * nozzle) / 60.0,
        "jet_velocity": speed,
        "jet_path": path * 1000.0,
        "turnover_time": volume / flow * 60.0,
        "jet_power": v["liquid_density"] * flow / 3600.0 * speed**2 / 2.0 / 1000.0,
        "reynolds": reynolds,
    }
    if not 0.4 <= height / tank <= 1.0:
        ctx.warn("outside_tests", "The tests covered a liquid height of 0.4 to 1 tank diameter; the time is a guess.")
    if reynolds < 10000.0:
        ctx.warn("weak_jet", "The jet is hardly turbulent; mixing takes longer than calculated.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Jet mixing time of a tank with a recirculation nozzle",
        version="1.0.0",
        summary=(
            "Time in which a jet from a pump-around nozzle blends the contents of a tank, after Grenville and "
            "Tilton, or the flow the nozzle needs for a wanted time. With the older relation of Fossett and "
            "Prosser for comparison and the power in the jet."
        ),
        keywords=(
            "jet mixing time",
            "jet mixer",
            "recirculation nozzle tank mixing",
            "pump around mixing",
            "Grenville Tilton",
            "Fossett Prosser",
            "射流混合",
            "喷射混合器",
            "射流混合时间",
            "循环泵混合",
            "喷嘴混合",
        ),
        inputs=(
            positive("tank_diameter", "Inside diameter of the tank.", "mm", "T_k"),
            positive("liquid_height", "Height of the liquid.", "mm", "H"),
            positive("nozzle_diameter", "Inside diameter of the nozzle.", "mm", "d_j"),
            positive(
                "jet_flow", "Flow through the nozzle. Give this, wanted_time or both.", "m**3/h", "Q", required=False
            ),
            positive("wanted_time", "Mixing time wanted.", "min", "t_g", required=False),
            Param(
                "nozzle_angle",
                "Angle of the jet above the horizontal.",
                unit="deg",
                symbol="β",
                required=False,
                default=30.0,
                default_reason="example value; the jet then crosses the tank upwards",
                hard_min=0.0,
                hard_max=80.0,
            ),
            positive(
                "liquid_density",
                "Density of the liquid.",
                "kg/m**3",
                "ρ",
                required=False,
                default=1000.0,
                default_reason="water",
            ),
            positive(
                "liquid_viscosity",
                "Dynamic viscosity of the liquid.",
                "mPa*s",
                "μ",
                required=False,
                default=1.0,
                default_reason="water at 20 °C",
            ),
        ),
        outputs=(
            Output("mixing_time", "Time until the tank is nearly uniform.", "min", "t_m"),
            Output("needed_flow", "Flow for the wanted time.", "m**3/h", "Q_g"),
            Output("comparison_time", "Mixing time after Fossett and Prosser.", "min", "t_F"),
            Output("jet_velocity", "Velocity in the nozzle.", "m/s", "u_j"),
            Output("jet_path", "Length of the jet to the surface or the far wall.", "mm", "z_j"),
            Output("turnover_time", "Time to pump the contents once.", "min", "t_c"),
            Output("jet_power", "Power in the jet.", "kW", "P_j"),
            Output("reynolds", "Reynolds number of the jet.", "1", "Re"),
        ),
        formulas=(
            "u_j = 4·Q/(π·d_j²), Q = Q_g if no flow is given",
            "z_j = min(H/sin β, T_k/cos β)",
            "φ = 9.34 for β > 15°, 13.8 for β ≤ 15°",
            "t_m = φ·T_k²·H/(u_j·d_j·z_j)",
            "Q_g = π·φ·T_k²·H·d_j/(4·t_g·z_j)",
            "t_F = 9·T_k²/(u_j·d_j)",
            "t_c = π·T_k²·H/(4·Q), P_j = ρ·Q·u_j²/2, Re = ρ·u_j·d_j/μ",
        ),
        assumptions=(
            (
                "One nozzle near the bottom at the wall that points through the axis of the tank; the pump draws "
                "from the same tank."
            ),
            ("Liquids of nearly equal density and a fully turbulent jet."),
        ),
        limitations=(
            (
                "A different density of the added liquid can stop the mixing altogether: it lies as a layer at "
                "the top or bottom."
            ),
            (
                "The path of the jet is taken from the angle and the tank; it is a CalcBasis assumption for a "
                "nozzle at the lower edge."
            ),
            ("At 15° the constant jumps by almost half; near this angle count on the longer time."),
            ("For suspending solids jets need their own test."),
        ),
        sources=(
            JET_MIXING,
            JET_RECIRCULATION,
            MECHANICS,
        ),
        related=(
            "mechanical/S-5005",
            "mechanical/S-5101",
            "mechanical/S-5004",
        ),
        formula=_formula,
    )
)

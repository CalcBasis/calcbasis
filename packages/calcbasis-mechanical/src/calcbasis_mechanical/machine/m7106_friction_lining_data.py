"""mechanical/M-7106 — friction, pressure and temperature limits of lining materials."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._strength import optional

CALC_ID = "mechanical/M-7106"
IITM = Source(
    title="K. Gopinath and M. M. Mayuram, Machine Design II, lecture 3.5, table 3.2.1: Properties of common clutch and brake "
    "lining materials",
    publisher="Indian Institute of Technology Madras (NPTEL)",
    license_status="method_cited",
    url="https://archive.nptel.ac.in/content/storage2/courses/112106137/pdf/3_5.pdf",
    note="Read on 2026-12-23: molded and woven linings, sintered metal and cast iron on hard steel.",
)
ROYMECH = Source(
    title="Friction Materials for Clutches and Brakes",
    publisher="RoyMech",
    license_status="method_cited",
    url="https://www.roymech.co.uk/Useful_Tables/Drive/Brake_Clutch_mat.html",
    note="Read on 2026-12-23: the other pairs. The page calls its values very general. Its asbestos linings are left out.",
)
# friction dry (low, high), friction in oil (low, high), largest pressure (low, high) in MPa, largest temperature (low, high) in °C
PAIRS = {
    "molded_lining": ((0.25, 0.45), (0.06, 0.09), (1.03, 2.07), (204.0, 260.0)),
    "woven_lining": ((0.25, 0.45), (0.08, 0.10), (0.345, 0.69), (204.0, 260.0)),
    "sintered_metal": ((0.15, 0.45), (0.05, 0.08), (1.03, 2.07), (232.0, 677.0)),
    "cast_iron_on_hard_steel": ((0.15, 0.25), (0.03, 0.06), (0.69, 0.72), (260.0, 260.0)),
    "cast_iron_on_cast_iron": ((0.15, 0.20), (0.05, 0.05), (0.8, 0.8), (300.0, 300.0)),
    "hard_steel_on_hard_steel": ((0.15, 0.20), (0.05, 0.05), (0.7, 0.7), (300.0, 300.0)),
    "aramid_lining": ((0.35, 0.35), (0.05, 0.10), (3.0, 3.0), (325.0, 325.0)),
    "carbon_graphite": ((0.25, 0.25), (0.05, 0.10), (2.1, 2.1), (500.0, 500.0)),
    "wood": ((0.20, 0.35), (0.16, 0.16), (0.6, 0.6), (150.0, 150.0)),
    "leather": ((0.30, 0.50), (0.12, 0.15), (0.25, 0.25), (100.0, 100.0)),
    "cork": ((0.30, 0.50), (0.15, 0.25), (0.1, 0.1), (100.0, 100.0)),
    "felt": ((0.22, 0.22), (0.18, 0.18), (0.06, 0.06), (140.0, 140.0)),
}


def _formula(v, ctx):
    dry, oil, pressures, temperatures = PAIRS[v["pair"]]
    low, high = dry if v["condition"] == "dry" else oil
    out = {
        "lowest_friction": low,
        "highest_friction": high,
        "pressure_limit": pressures[0],
        "highest_pressure_limit": pressures[1],
        "temperature_limit": temperatures[0],
        "highest_temperature_limit": temperatures[1],
    }
    pressure, heat = v["pressure"], v["temperature"]
    if pressure is not None:
        out["pressure_use"] = pressure / pressures[0]
        out["friction_stress"] = low * pressure * 1000.0
        if pressure > pressures[1] * (1.0 + 1e-9):
            ctx.warn("pressure_high", "The pressure is above the limit for this material.")
        elif pressure > pressures[0] * (1.0 + 1e-9):
            ctx.warn(
                "pressure_needs_grade", "Only the stronger grades of this material take this pressure. Ask the maker."
            )
        if v["sliding_speed"] is not None:
            out["heat_flux"] = high * pressure * 1000.0 * v["sliding_speed"]
    if heat is not None:
        if heat > temperatures[1] + 1e-9:
            ctx.warn("temperature_high", "The temperature is above the limit for this material.")
        elif heat > temperatures[0] + 1e-9:
            ctx.warn(
                "temperature_needs_grade",
                "Only the better grades of this material take this temperature. Ask the maker.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Friction linings: friction, pressure and temperature",
        version="1.0.0",
        summary="Usual friction coefficients of clutch and brake linings, dry and in oil, with the pressure and temperature they "
        "take, and a check of your own pressure and temperature.",
        keywords=(
            "friction material data",
            "brake lining friction coefficient",
            "clutch lining material",
            "allowable lining pressure",
            "maximum lining temperature",
            "sintered metal friction",
            "wet clutch friction coefficient",
            "摩擦材料数据",
            "摩擦片 摩擦系数",
            "刹车片 许用比压",
            "离合器摩擦材料",
            "摩擦片 许用温度",
        ),
        inputs=(
            Param(
                "pair",
                "Friction material. Linings run against steel or cast iron.",
                kind="choice",
                choices=tuple(PAIRS),
            ),
            Param(
                "condition",
                "Dry, or running in oil.",
                kind="choice",
                choices=("dry", "in_oil"),
                default="dry",
                default_reason="most brakes",
            ),
            optional("pressure", "Largest pressure on the lining.", "MPa", "p"),
            Param("temperature", "Highest temperature of the lining.", unit="degC", symbol="T", required=False),
            optional("sliding_speed", "Sliding speed at the start of the slip.", "m/s", "v"),
        ),
        outputs=(
            Output("lowest_friction", "Low end of the friction coefficient. Use it for the torque.", "1", "μ_min"),
            Output(
                "highest_friction", "High end of the friction coefficient. Use it for shocks and heat.", "1", "μ_max"
            ),
            Output("pressure_limit", "Pressure that every grade takes.", "MPa", "p_1"),
            Output("highest_pressure_limit", "Pressure that the best grades take.", "MPa", "p_2"),
            Output("temperature_limit", "Temperature that every grade takes.", "degC", "T_1"),
            Output("highest_temperature_limit", "Temperature that the best grades take.", "degC", "T_2"),
            Output("pressure_use", "Your pressure over p_1.", "1", "u_p"),
            Output("friction_stress", "Friction force on each square metre of lining, with μ_min.", "kPa", "τ_f"),
            Output("heat_flux", "Heat per area at the start of the slip, with μ_max.", "kW/m**2", "q"),
        ),
        formulas=(
            "μ, p_1, p_2, T_1 and T_2 from the tables of the sources",
            "u_p = p/p_1, τ_f = μ_min·p",
            "q = μ_max·p·v",
        ),
        assumptions=("Clean faces, run in. The other face is steel or cast iron.",),
        limitations=(
            "The values are ranges for a first design. The data sheet of your lining always goes first.",
            "Friction falls when a dry lining gets hot (fade), or when oil or water reaches it.",
            "Cork, leather, wood and felt are found only in light or old machines.",
        ),
        sources=(IITM, ROYMECH),
        related=("mechanical/M-7101", "mechanical/M-7102", "mechanical/M-7107"),
        formula=_formula,
    )
)

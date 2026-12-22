"""mechanical/F-3304 — cushion with a fixed orifice along its stroke."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import exactly_one
from ._oil import DENSITY, SHARP_EDGE_CD, UFL_ORIFICE, positive

CALC_ID = "mechanical/F-3304"

BRAKE_LINE = Source(
    title="CalcBasis derivation: mass braked by oil that leaves through a fixed orifice",
    license_status="own_derivation",
    note="With a pressure that grows with the square of the speed, the square of the speed falls along an exponential "
    "curve over the way.",
)


def _formula(v, ctx):
    given = exactly_one(
        CALC_ID, v, ("orifice_diameter", "allowed_pressure"), "Orifice, or the peak pressure it may cause."
    )
    area = v["cushion_area"] / 1e4  # m²
    mass, v0, way = v["mass"], v["entry_speed"], v["cushion_length"] / 1000.0
    push = 1000.0 * v["driving_force"]
    rho, cd = v["density"], v["discharge_coefficient"]
    if given == "orifice_diameter":
        hole = math.pi * v["orifice_diameter"] ** 2 / 4e6
    else:
        hole = area * v0 / cd * math.sqrt(rho / (2e5 * v["allowed_pressure"]))
    factor = rho / 2.0 * (area / (cd * hole)) ** 2  # Pa/(m/s)²
    creep = math.sqrt(push / (factor * area))
    if creep >= v0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the push moves the mass at {creep:.4g} m/s through this orifice, faster than it arrives. "
            "Nothing is braked and no result is returned.",
            hint="Use a smaller orifice.",
        )
    reach = mass / (factor * area)

    def speed(x: float) -> float:
        return math.sqrt(creep**2 + (v0**2 - creep**2) * math.exp(-2.0 * x / reach))

    end = speed(way)
    out = {
        "peak_pressure": factor * v0**2 / 1e5,
        "end_pressure": factor * end**2 / 1e5,
        "end_speed": end,
        "creep_speed": creep,
        "peak_deceleration": (factor * v0**2 * area - push) / mass,
        "end_energy": mass * end**2 / 2.0,
        "energy_share_left": (end / v0) ** 2,
        "braking_length": 1000.0 * reach,
        "used_orifice": 1000.0 * math.sqrt(4.0 * hole / math.pi),
        "entry_flow": 6e4 * area * v0,
    }
    if v["position"] is not None:
        if v["position"] > v["cushion_length"]:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the position lies beyond the cushion. No result is returned.",
                hint="Measure the position from the start of the cushion.",
            )
        here = speed(v["position"] / 1000.0)
        out["speed_at_position"] = here
        out["pressure_at_position"] = factor * here**2 / 1e5
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cylinder cushion with a fixed orifice: pressure and speed along the stroke",
        version="1.0.0",
        summary=(
            "Pressure peak, speed at the end and the whole curve of a cylinder cushion or shock absorber whose "
            "oil leaves through one fixed orifice, or the orifice that keeps the peak at an allowed pressure."
        ),
        keywords=(
            "cushion orifice",
            "cushion pressure curve",
            "fixed orifice shock absorber",
            "end speed after cushioning",
            "cushion throttle size",
            "缓冲节流孔",
            "缓冲压力曲线",
            "固定节流缓冲",
            "缓冲行程末速度",
            "缓冲腔峰值压力",
        ),
        inputs=(
            positive("mass", "Moving mass with piston and rod.", "kg", "m"),
            positive("entry_speed", "Speed at the start of the cushion.", "m/s", "v_0"),
            positive("cushion_area", "Area that pushes the oil out.", "cm**2", "A"),
            positive("cushion_length", "Length of the cushion.", "mm", "s"),
            positive("orifice_diameter", "Diameter of the orifice.", "mm", "d_0", required=False),
            positive(
                "allowed_pressure",
                "Highest pressure allowed in the cushion, to get the orifice.",
                "bar",
                "p_all",
                required=False,
            ),
            Param(
                "driving_force",
                "Steady push against the cushion: working pressure, or weight.",
                unit="kN",
                symbol="F",
                required=False,
                default=0.0,
                default_reason="mass runs freely",
                hard_min=0.0,
            ),
            Param(
                "position",
                "Way inside the cushion for a point of the curve.",
                unit="mm",
                symbol="x",
                required=False,
                hard_min=0.0,
            ),
            DENSITY,
            Param(
                "discharge_coefficient",
                "Discharge coefficient of the orifice.",
                symbol="C_d",
                required=False,
                default=SHARP_EDGE_CD,
                default_reason="sharp edge",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("peak_pressure", "Pressure at the start, the highest one.", "bar", "p_max"),
            Output("end_speed", "Speed at the end of the cushion.", "m/s", "v_e"),
            Output("end_energy", "Energy that still hits the end cover.", "J", "E_e"),
            Output("energy_share_left", "Share of the entry energy left at the end.", "1", "x_E"),
            Output("used_orifice", "Diameter of the orifice used here.", "mm", "d_K"),
            Output("peak_deceleration", "Largest deceleration.", "m/s**2", "a_max"),
            Output("end_pressure", "Pressure at the end of the cushion.", "bar", "p_e"),
            Output("speed_at_position", "Speed at the given position.", "m/s", "v"),
            Output("pressure_at_position", "Pressure at the given position.", "bar", "p"),
            Output("creep_speed", "Speed the push would keep up for ever.", "m/s", "v_c"),
            Output("braking_length", "Way over which the free mass loses 63 % of its speed.", "mm", "l_b"),
            Output("entry_flow", "Flow through the orifice at the start.", "L/min", "Q_0"),
        ),
        formulas=(
            "A_0 = π·d_K²/4, k = ρ/2·[A/(C_d·A_0)]²",
            "p = k·v², p_max = k·v_0², p_e = k·v_e²",
            "v_c = √[F/(k·A)], l_b = m/(k·A)",
            "v² = v_c² + (v_0² − v_c²)·exp(−2·x/l_b), v_e = v(s)",
            "a_max = (p_max·A − F)/m",
            "E_e = m·v_e²/2, x_E = (v_e/v_0)²",
            "from p_all: A_0 = A·v_0/C_d·√[ρ/(2·p_all)]",
            "Q_0 = A·v_0",
        ),
        assumptions=(
            ("The orifice keeps its size over the whole cushion, and the flow in it is turbulent."),
            ("The other side of the piston has no pressure besides the driving force; the oil is stiff."),
        ),
        limitations=(
            ("The leakage through the gap around the cushion plunger adds to the orifice, more so with hot oil."),
            (
                "A fixed orifice brakes hard at the start and little at the end; tapered plungers spread the "
                "pressure more evenly."
            ),
        ),
        sources=(
            BRAKE_LINE,
            UFL_ORIFICE,
        ),
        related=(
            "mechanical/F-3301",
            "mechanical/F-3306",
            "mechanical/F-1401",
            "mechanical/F-3009",
        ),
        formula=_formula,
    )
)

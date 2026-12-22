"""mechanical/F-9208 — sonic conductance and critical pressure ratio of a pneumatic tube."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Check, Output, Param, Source, register

from ._air import KELVIN, gauge
from ._oil import ATMOSPHERE, positive
from .f9201_pneumatic_valve_flow import T_REF

CALC_ID = "mechanical/F-9208"

FRICTION = {"resin": 2.35e-3, "steel": 3.61e-3}
"""Factor of k = factor·d^(-0.31) with d in metres, formulas (17) and (18) of ISO 6358-3."""

ISO6358_3_TUBES = Source(
    title="ISO 6358-3:2014, Pneumatic fluid power: determination of flow-rate characteristics, part 3: method for "
    "calculating steady-state flow-rate characteristics of systems (free sample), pipes and tubes",
    publisher="ISO, sample by iTeh Standards",
    license_status="method_cited",
    section="5.3.2.3, formulas (13), (14), (17) and (18)",
    url="https://cdn.standards.iteh.ai/samples/56616/21f0d545a09447a2962dcc414057a899/ISO-6358-3-2014.pdf",
    note="Read for C, b and k of tubes, fitted to tests with air at an inlet pressure of 5 bar, and for the error of "
    "up to 15 % from the tolerance of the bore. The square root of formula (13) is lost in the text of the sample; it "
    "was put back here and checked with the theory below.",
)
FANNO = Source(
    title="CalcBasis derivation: choked adiabatic flow with friction in a tube",
    license_status="own_derivation",
    note="Used as a check only. With the friction factor of a smooth tube the theory gives a C that is within 11 % of "
    "the formula for bores of 2.5 to 13 mm and lengths of 0.1 to 30 m.",
)


def _formula(v, ctx):
    d, length = v["inside_diameter"] / 1000.0, v["length"]
    k = FRICTION[v["material"]] * d**-0.31
    drag = k * length / d
    # 1 m³/(s·Pa) is 10⁸ L/(s·bar)
    open_end = 1.0e8 * math.pi * d**2 / 2000.0
    conductance = open_end / math.sqrt(1.0 + drag)
    ratio = 480.0 * conductance * 1.0e-8 / d**2
    if ratio > 0.528:
        ctx.warn(
            "tube_very_short",
            f"The formula gives b = {ratio:.2f}, above the 0.528 of an ideal nozzle. In a tube this short the fittings "
            "and the inlet decide; take C and b of the fittings and combine them with mechanical/F-9206.",
        )
    out = {
        "conductance": conductance,
        "pressure_ratio": ratio,
        "share_of_open_bore": conductance / open_end,
        "friction_coefficient": k,
    }

    wanted = v["wanted_conductance"]
    if wanted is not None:
        if wanted >= open_end:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: a bore of {v['inside_diameter']:g} mm passes at most C = {open_end:.3g} L/(s·bar), even "
                "without any length. No result is returned.",
                hint="Choose a larger inside_diameter or a smaller wanted_conductance.",
            )
        out["longest_length"] = ((open_end / wanted) ** 2 - 1.0) * d / k
        if conductance < wanted:
            ctx.warn(
                "tube_too_narrow",
                f"The tube has C = {conductance:.3g} L/(s·bar), below the {wanted:g} wanted. Take a larger bore or at "
                f"most {out['longest_length']:.2g} m.",
            )

    p1, p2 = v["inlet_pressure"], v["outlet_pressure"]
    if (p1 is None) != (p2 is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the flow needs inlet_pressure and outlet_pressure.",
            hint="Give 0 for an outlet into the open, or leave both out.",
        )
    if p1 is not None:
        inlet, outlet = p1 + v["atmospheric_pressure"], p2 + v["atmospheric_pressure"]
        x = outlet / inlet
        # ISO 6358-3 gives the exponent as 0.58 - 0.1·b
        share = 1.0 if x <= ratio else (1.0 - ((x - ratio) / (1.0 - ratio)) ** 2) ** (0.58 - 0.1 * ratio)
        out["flow"] = 60.0 * conductance * inlet * share * math.sqrt(T_REF / (v["air_temperature"] + KELVIN))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pneumatic tube: sonic conductance C and ratio b from bore and length",
        version="1.0.0",
        summary=(
            "Sonic conductance and critical pressure ratio of a plastic or steel air tube from its inside diameter and "
            "length, the flow at given pressures and the longest tube that still has a wanted conductance."
        ),
        keywords=(
            "tube sonic conductance",
            "tubing C value",
            "air tube flow capacity",
            "tubing length and bore",
            "polyurethane tube flow",
            "气管声速流导",
            "气管流量特性",
            "气管内径选择",
            "气管长度影响",
            "气管 C 值",
        ),
        inputs=(
            positive(
                "inside_diameter",
                "Inside diameter of the tube, not the outside diameter it is sold by.",
                "mm",
                "d",
                soft_min=2.0,
                soft_max=50.0,
                range_reason="usual bores of pneumatic tubes; the sample of the standard gives no range",
            ),
            positive("length", "Length of the tube.", "m", "L"),
            Param(
                "material",
                "resin: polyurethane, nylon and other plastic tubes. steel: steel tubes.",
                kind="choice",
                choices=tuple(FRICTION),
                required=False,
                default="resin",
                default_reason="most machine tubing is plastic",
            ),
            positive(
                "wanted_conductance",
                "Conductance the tube should have, to get its longest length.",
                "L/(s*bar)",
                "C_w",
                required=False,
            ),
            gauge("inlet_pressure", "Pressure at the start of the tube, to get the flow.", "p_1", required=False),
            gauge(
                "outlet_pressure",
                "Pressure at the end of the tube; 0 when it blows into the open.",
                "p_2",
                required=False,
            ),
            Param(
                "air_temperature",
                "Temperature of the air.",
                unit="degC",
                symbol="T",
                required=False,
                default=20.0,
                default_reason="reference temperature of ISO 6358",
                hard_min=-KELVIN,
                hard_min_exclusive=True,
                soft_min=-20.0,
                soft_max=80.0,
                range_reason="usual limits of pneumatic components; check the unit",
            ),
            ATMOSPHERE,
        ),
        checks=(
            Check(
                "flow_direction",
                "hard",
                "The outlet pressure must not be above the inlet pressure.",
                lambda v: (
                    v["inlet_pressure"] is None
                    or v["outlet_pressure"] is None
                    or v["outlet_pressure"] <= v["inlet_pressure"]
                ),
                hint="Check that the two pressures were not swapped.",
            ),
        ),
        outputs=(
            Output("conductance", "Sonic conductance of the tube.", "L/(s*bar)", "C"),
            Output("pressure_ratio", "Critical pressure ratio of the tube.", "1", "b"),
            Output("flow", "Flow as free air (20 °C, 1 bar).", "L/min", "Q"),
            Output("longest_length", "Longest tube with the wanted conductance.", "m", "L_max"),
            Output("share_of_open_bore", "Conductance over that of the same bore without length.", "1", "x_C"),
            Output("friction_coefficient", "Friction coefficient of the tube.", "1", "k", True),
        ),
        formulas=(
            "k = 2.35·10⁻³·d^(−0.31) for plastic, 3.61·10⁻³·d^(−0.31) for steel, d in m",
            "C = π·d²/{2·10³·√(k·L/d + 1)} in m³/(s·Pa), d and L in m",
            "b = 4.8·10²·C/d²",
            "Q = C·p_1·√(293.15 K/T) for p_2/p_1 ≤ b",
            "Q = C·p_1·√(293.15 K/T)·{1 − [(p_2/p_1 − b)/(1 − b)]²}^m, m = 0.58 − 0.1·b",
            "L_max = [(C_0/C_w)² − 1]·d/k, C_0 = π·d²/(2·10³)",
        ),
        assumptions=(
            "The tube is straight or in wide bends, and the fittings are counted apart with mechanical/F-9206.",
            "The formulas hold for an inlet pressure of 5 bar and are used at the given pressure without a change; the "
            "standard counts about 2 % more or less conductance per bar.",
        ),
        limitations=(
            "The tolerance of the bore alone can change the result by up to 15 %.",
            "The flow is the steady one. How long the pressure takes to arrive at the far end is in mechanical/F-9213.",
        ),
        sources=(ISO6358_3_TUBES, FANNO),
        related=("mechanical/F-9206", "mechanical/F-9201", "mechanical/F-9205", "mechanical/F-9404"),
        formula=_formula,
    )
)

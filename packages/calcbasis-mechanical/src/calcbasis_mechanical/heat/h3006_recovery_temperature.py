"""mechanical/H-3006 — recovery temperature of a surface in fast gas."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import coefficient, own, positive, scope_error, temperature

CALC_ID = "mechanical/H-3006"


UTAH = Source(
    title="Survey of literature on convective heat transfer coefficients and recovery factors for high atmosphere "
    "thermometry, NASA-CR-138595",
    publisher="S. Chung and F. L. Staffanson, University of Utah, for NASA",
    year=1973,
    license_status="method_cited",
    section="Part II, sections 1 and 2.1, equations 63 to 72",
    url="https://ntrs.nasa.gov/citations/19740019690",
    note="Read for the recovery factors of laminar and turbulent layers, the values measured in air, and the reference "
    "temperature.",
)
SOUND = own(
    "Speed of sound and stagnation temperature of an ideal gas", "Derived from the balance of energy and the gas law."
)


def _formula(v, ctx):
    c, kelvin = v["specific_heat"], v["gas_temperature"] + 273.15
    if (v["velocity"] is None) == (v["mach_number"] is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: velocity or mach_number is needed, one of them.", hint="Give one."
        )
    if kelvin <= 0.0:
        raise scope_error(CALC_ID, "the gas is at absolute zero.", "Check the temperature.")
    sound = math.sqrt((v["heat_ratio"] - 1.0) * c * kelvin)
    speed = v["velocity"] if v["velocity"] is not None else v["mach_number"] * sound
    mach, rise = speed / sound, speed * speed / (2.0 * c)
    if mach > 5.0:
        ctx.warn("very_fast", "Above Mach 5 the specific heat changes with temperature and the gas may come apart.")
    r = v["prandtl"] ** (0.5 if v["layer"] == "laminar" else 1.0 / 3.0)
    recovery = v["gas_temperature"] + r * rise
    out = {
        "recovery_temperature": recovery,
        "total_temperature": v["gas_temperature"] + rise,
        "recovery_factor": r,
        "mach": mach,
        "speed": speed,
        "reference_temperature": v["gas_temperature"] + 0.72 * r * rise,
    }
    if (v["wall_temperature"] is None) != (v["coefficient"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the heat flux needs wall_temperature and coefficient.",
            hint="Give both or none.",
        )
    if v["coefficient"] is not None:
        out["heat_flux"] = v["coefficient"] * (recovery - v["wall_temperature"])
        out["apparent_flux"] = v["coefficient"] * (v["gas_temperature"] - v["wall_temperature"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Recovery temperature of a surface in fast gas flow",
        version="1.0.0",
        summary=(
            "Temperature that an insulated surface takes in a fast stream of gas, warmed by the friction in the "
            "layer along it, with the stagnation temperature, the Mach number and the heat flux for a given wall "
            "temperature."
        ),
        keywords=(
            "recovery temperature",
            "adiabatic wall temperature",
            "aerodynamic heating",
            "recovery factor laminar turbulent",
            "stagnation temperature gas flow",
            "frictional heating high speed gas",
            "恢复温度",
            "绝热壁温",
            "气动加热",
            "恢复系数",
            "滞止温度",
            "高速气流换热",
        ),
        inputs=(
            Param("layer", "Flow along the surface.", kind="choice", choices=("laminar", "turbulent")),
            temperature("gas_temperature", "Static temperature of the gas outside the layer.", "t_f"),
            positive(
                "velocity", "Velocity of the gas; leave out if the Mach number is given.", "m/s", "v", required=False
            ),
            positive("mach_number", "Mach number; leave out if the velocity is given.", "1", "Ma", required=False),
            positive("specific_heat", "Specific heat of the gas at constant pressure.", "J/(kg*K)", "c"),
            Param(
                "heat_ratio",
                "Ratio of the specific heats of the gas.",
                unit="1",
                symbol="γ",
                hard_min=1.0,
                hard_min_exclusive=True,
                hard_max=1.67,
            ),
            Param("prandtl", "Prandtl number of the gas.", unit="1", symbol="Pr", hard_min=0.5, hard_max=5.0),
            temperature("wall_temperature", "Temperature of the wall, for the heat flux.", "t_w", required=False),
            coefficient("coefficient", "Heat transfer coefficient, for the heat flux.", "h", required=False),
        ),
        outputs=(
            Output("recovery_temperature", "Temperature of the insulated surface.", "degC", "t_r"),
            Output("total_temperature", "Temperature of the gas brought to rest.", "degC", "t_0"),
            Output("recovery_factor", "Recovery factor.", "1", "r"),
            Output("mach", "Mach number.", "1", "Ma_f"),
            Output("speed", "Velocity of the gas.", "m/s", "v_f"),
            Output(
                "reference_temperature",
                "Temperature at which to take the properties of the gas at an insulated surface.",
                "degC",
                "t_x",
            ),
            Output("heat_flux", "Heat flux into the wall; negative if the wall gives off heat.", "W/m**2", "q"),
            Output("apparent_flux", "The same if the static temperature were used by mistake.", "W/m**2", "q_x"),
        ),
        formulas=(
            "r = Pr^(1/2) (laminar), r = Pr^(1/3) (turbulent)",
            "a = [(γ − 1)·c·T_f]^(1/2), Ma_f = v_f/a",
            "t_0 = t_f + v_f²/(2·c)",
            "t_r = t_f + r·v_f²/(2·c)",
            "t_x = t_f + 0.72·(t_r − t_f)",
            "q = h·(t_r − t_w), q_x = h·(t_f − t_w)",
        ),
        assumptions=(
            "An ideal gas with one specific heat; the pressure along the surface is even.",
            "The coefficient is that of slow flow with the properties at the reference temperature.",
        ),
        limitations=(
            (
                "Holds for flat and slender surfaces along the flow. Probes and wires across the flow have other "
                "recovery factors: see mechanical/H-9303."
            ),
            (
                "At several times the speed of sound the specific heat changes with temperature; then enthalpies have "
                "to be used in place of temperatures."
            ),
            "Behind a shock wave put in the state of the gas behind the shock.",
            "Air so thin that its free path compares with the size of the body is not covered.",
        ),
        sources=(
            UTAH,
            SOUND,
        ),
        related=(
            "mechanical/H-3001",
            "mechanical/H-9303",
            "mechanical/H-8103",
        ),
        formula=_formula,
    )
)

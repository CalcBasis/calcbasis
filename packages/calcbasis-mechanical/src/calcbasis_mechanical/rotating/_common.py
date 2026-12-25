"""Shared sources, inputs and relations of the pump, fan, compressor and vacuum calculations (IDs Q-1xxx to Q-9xxx).

Units inside the formulas follow the declared inputs; pressures of gases are absolute unless a name says gauge.
"""

from __future__ import annotations

import math

from calcbasis import CalcError, Param, Source

from ..unitops._common import ATMOSPHERE, PSYCHROLIB, WATER_HEAT, G, bisect, one_of, positive, scope_error, share  # noqa: F401

R_GAS = 8.314462618  # kJ/(kmol·K), CODATA 2018 (exact)
KELVIN = 273.15
M_AIR = 28.9647  # g/mol, dry air
M_WATER = 18.01528  # g/mol


def _own(title: str, note: str) -> Source:
    return Source(title=title, license_status="own_derivation", note=note)


BALANCE = _own(
    "Balances of mass, energy and momentum",
    "Derived from the conservation laws and the definitions of the quantities; no empirical constant is used.",
)
SIMILARITY = _own(
    "Similarity of flow machines",
    "Derived by dimensional analysis: with equal shape and equal flow angles, flow scales with speed and the cube of "
    "the diameter, head with the square of the tip speed, and power with the density as well.",
)
CURVE = _own(
    "Pump and system curves as parabolas",
    "Head that falls and friction that rises with the square of the flow, moved by the similarity laws.",
)
LEAST_SQUARES = _own(
    "Least squares fit of a parabola", "Normal equations of the polynomial fit, solved in scaled variables."
)
IDEAL_GAS = _own(
    "Compression of an ideal gas",
    "Derived from the first and second law with a constant ratio of specific heats; a constant compressibility "
    "factor multiplies the work.",
)
KINEMATICS = _own(
    "Kinematics of the crank drive",
    "Piston travel, swept volume and inertia force of a crank with a connecting rod, the latter to the second order.",
)
EULER = _own(
    "Euler equation of turbomachinery",
    "Derived from the moment of momentum of the flow through the impeller and the velocity triangle at its outlet.",
)
SWING = _own(
    "Equation of rotation with a load that follows the square of the speed",
    "Solved in closed form: after the drive fails the speed falls as 1/(1 + t/t_c).",
)
CYCLES = _own(
    "Water balance of a wet well",
    "The time between two starts is the filling time plus the emptying time; it is shortest when the inflow is half "
    "the flow of the pump.",
)
VACUUM = _own(
    "Conductances of a vacuum line",
    "Definition of conductance as gas flow over pressure difference; in series the reciprocals add, side by side the "
    "values.",
)


def standard_pressure(altitude: float) -> float:
    """Pressure of the standard atmosphere in kPa; altitude in m."""
    return ATMOSPHERE * (1.0 - 2.25577e-5 * altitude) ** 5.2559


def altitude_input(description: str) -> Param:
    return Param("altitude", description, unit="m", symbol="Z", required=False, hard_min=-500.0, hard_max=11000.0)


def site_pressure(calc_id: str, v, ctx) -> float:
    """Atmospheric pressure in kPa from atmospheric_pressure, the altitude or the standard value."""
    if v["atmospheric_pressure"] is not None and v["altitude"] is not None:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: give atmospheric_pressure or altitude, not both.",
            hint="The altitude only serves to estimate the pressure.",
        )
    if v["altitude"] is not None:
        return standard_pressure(v["altitude"])
    if v["atmospheric_pressure"] is None:
        ctx.default_used("atmospheric_pressure", ATMOSPHERE, "kPa", "standard atmosphere at sea level")
        return ATMOSPHERE
    return v["atmospheric_pressure"]


ATMOSPHERIC_PRESSURE = positive(
    "atmospheric_pressure",
    "Atmospheric pressure at the site. Without it and without the altitude 101.325 kPa is used.",
    "kPa",
    "p_a",
    required=False,
)


def circle(diameter_mm: float) -> float:
    """Area in m² of a circle; diameter in mm."""
    return math.pi / 4.0 * (diameter_mm / 1000.0) ** 2


def isentropic_exponent(k: float) -> float:
    return (k - 1.0) / k


HEAT_RATIO = Param(
    "heat_capacity_ratio",
    "Ratio of the specific heats cp/cv of the gas at the mean temperature (1.4 for air).",
    symbol="k",
    hard_min=1.0,
    hard_min_exclusive=True,
    hard_max=1.7,
)


def ordered(calc_id: str, low: float, high: float) -> None:
    if high <= low:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the discharge pressure must be above the suction pressure.",
            hint="Give both as absolute pressures.",
        )


WATER = Source(
    title="Density and vapour pressure of water, as implemented in mechanical/P-122",
    license_status="method_cited",
    note="Kell's equation for the density and IAPWS-IF97 for the vapour pressure; see the sources there.",
)


LINE = _own(
    "Hydraulic grade line",
    "Derived from the energy balance of a pipeline with an even loss per length between points of the ground profile.",
)
START = _own(
    "Equation of rotation during a start",
    "Solved in closed form for a constant torque of the motor and a load that follows the square of the speed.",
)
AIR_CUSHION = _own(
    "Gas cushion of a pressure tank",
    "Derived from the law of Boyle: the gas keeps its temperature between the two switching pressures.",
)
STEAM_IN_GAS = _own(
    "Water vapour in a compressed gas",
    "Derived from Dalton's law: the gas holds water up to the vapour pressure at its temperature; the rest condenses.",
)
MIXING = _own(
    "Pressure after volumes are connected",
    "Derived from the balance of mass and energy of ideal gases with equal specific heats in vessels without heat loss.",
)
SCREW = _own(
    "Compression with a fixed built-in volume ratio",
    "Derived from a compression without heat loss to the built-in volume, followed by the equalization with the line at constant volume.",
)
SOUND = _own(
    "Addition and spreading of sound",
    "Derived from the sum of the intensities of independent sources and the spreading of a point source over a sphere or a part of it.",
)
DUCT = _own(
    "Friction in ducts",
    "Darcy-Weisbach equation with the hydraulic diameter, solved for the size; the friction factor is that of mechanical/P-303.",
)


PRESENT_VALUE = _own(
    "Present value of yearly payments",
    "Sum of a geometric series: each payment is divided by the interest that has run until it falls due.",
)
VALVE = _own(
    "Flow coefficient of a valve",
    "Definition of Kv as the flow of water in m³/h at 1 bar of pressure drop, and of an equal percentage characteristic.",
)
VACUUM_TIME = _own(
    "Balance of gas in a vessel that is pumped down",
    "Linear differential equation for the pressure with a constant pumping speed and a constant leak, solved in closed form.",
)
MOLECULAR = _own(
    "Leak rates of different gases",
    "In free molecular flow the leak rate follows the mean speed of the molecules, the inverse root of the molar mass.",
)
SLIP = _own(
    "Power balance of a slip drive",
    "Equal torque on both sides, so the share of the power lost is the slip; the largest loss follows from its derivative.",
)
WEAR = _own(
    "Least cost of overhaul and wear",
    "The cost per hour is the overhaul spread over its interval plus the mean loss by a linear wear; its least value follows from the derivative.",
)


def annuity(interest: float, growth: float, years: float) -> float:
    """Sum of [(1 + growth)/(1 + interest)]^j for j = 1 to years."""
    x = (1.0 + growth) / (1.0 + interest)
    return sum(x**j for j in range(1, round(years) + 1))


FLUID_COLUMN = _own(
    "Acceleration of a rigid liquid column",
    "Newton's law for the liquid in the suction line, with the flow that the plungers ask for at each crank angle.",
)
SLIP_FLOW = _own(
    "Slip through the gaps of a rotary pump",
    "In narrow gaps a laminar flow grows with pressure over viscosity and a turbulent one with the root of the pressure.",
)
REGAIN = _own(
    "Static regain",
    "Energy balance of the air behind a branch: part of the velocity pressure that is given up returns as static pressure.",
)
INDICATED = _own(
    "Indicated power",
    "Work of the mean effective pressure over the stroke, added over the working ends of the cylinders.",
)
DISSOLVED = _own(
    "Gas that leaves a liquid at lower pressure",
    "Henry's law and Dalton's law for a liquid that is saturated with gas at the pressure of its source.",
)
SQUARE_TORQUE = _own(
    "Load with square torque on a converter",
    "Similarity laws for the load; constant flux up to the rated frequency and constant voltage above it for the motor.",
)


CURVE_SHAPE = _own(
    "Shape of a head curve",
    "Straight lines between the points of the curve; where the head rises with the flow, one head belongs to two flows.",
)
ERROR_PROPAGATION = _own(
    "Propagation of independent errors",
    "First order series of the measured result; independent relative errors add as the root of the sum of squares.",
)
VORTEX = _own(
    "Free vortex behind an impeller",
    "Without friction the moment of the swirl stays constant, so the swirl velocity falls with one over the radius.",
)
GAP_FLOW = _own(
    "Flow through a narrow ring gap",
    "The pressure difference pays for the entry, the wall friction over the length and the lost velocity at the exit.",
)
BULK = _own(
    "Compression of a liquid with a constant bulk modulus",
    "The density grows with the exponential of the pressure rise over the bulk modulus.",
)
SONIC = _own(
    "Sonic flow through a passage",
    "Energy and continuity equation of an ideal gas at Mach number one; in a turning passage the relative velocity and "
    "the constant rothalpy take the place of the absolute values.",
)
VALVE_WORK = _own(
    "Pressure loss of a compressor valve over the stroke",
    "The loss grows with the square of the gas velocity, which follows the piston; it is averaged over the volume.",
)
LOAD_SHARING = _own(
    "Machines that share a demand in a fixed order",
    "Each machine fills up before the next starts; the last one runs at part load with a straight power line.",
)
DALTON = _own(
    "Gas and vapour in a condenser",
    "Dalton's law: the vapour that leaves with the gas has the vapour pressure at the outlet temperature.",
)

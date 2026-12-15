"""mechanical/P-809 — cooling time and freezing time of a stagnant liquid in an insulated pipe."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p801_bare_pipe_heat_loss import (
    AIR_PRESSURE,
    AIR_PROPERTIES,
    AMBIENT_TEMPERATURE,
    CHURCHILL_BERNSTEIN,
    CHURCHILL_CHU,
    EMISSIVITY,
    MIXED,
    RADIATION,
    WIND_SPEED,
)
from .p802_insulated_pipe_heat_loss import CONDUCTIVITY, CYLINDER_CONDUCTION, PIPE_DIAMETER, insulated_pipe
from .p808_fluid_temperature_drop import SPECIFIC_HEAT

CALC_ID = "mechanical/P-809"

LUMPED = Source(
    title="Lumped-capacity cooling of a stagnant liquid in a pipe, followed by freezing at constant temperature",
    license_status="own_derivation",
    note="C·dT/dt = −U_l·(T − T_a) gives t = (C/U_l)·ln((T_i − T_a)/(T_f − T_a)), with C the heat capacity of "
    "liquid and pipe wall per metre and U_l the loss per metre and kelvin from the P-802 model at the mean of "
    "the start and end temperatures. Freezing a mass fraction f then takes f·ρ·A_i·h_fs/q_l, with q_l the "
    "loss at the freezing temperature. ISO 12241 treats cooling and freezing times the same way; it was not "
    "read.",
)


def _formula(v, ctx):
    t_i, t_f, ta = v["initial_temperature"], v["final_temperature"], v["ambient_temperature"]
    if not (ta < t_f < t_i or t_i < t_f < ta):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the final temperature ({t_f:g} °C) must lie strictly "
            f"between the initial ({t_i:g} °C) and the ambient ({ta:g} °C) temperature. No result is returned.",
            hint="The liquid can only approach the ambient temperature and never reaches it in finite time.",
        )
    d = v["outside_diameter"] / 1e3
    wall = v["wall_thickness"] / 1e3
    if 2.0 * wall >= d:
        raise CalcError(
            "invalid_value",
            "The wall thickness must be less than half the outside diameter.",
            hint="Check the units of wall_thickness and outside_diameter.",
        )
    bore = math.pi / 4.0 * (d - 2.0 * wall) ** 2
    metal = math.pi / 4.0 * d**2 - bore
    liquid_mass = v["liquid_density"] * bore
    capacity = liquid_mass * v["specific_heat"] + v["pipe_density"] * metal * v["pipe_specific_heat"]
    layers = [(v["insulation_thickness"] / 1e3, v["insulation_conductivity"])]

    def loss(temp_c: float) -> float:
        r = insulated_pipe(d, layers, temp_c, ta, v["emissivity"], v["wind_speed"], v["air_pressure"], CALC_ID)
        return r["per_length"]

    mean = 0.5 * (t_i + t_f)
    u = loss(mean) / (mean - ta)
    seconds = capacity / u * math.log((t_i - ta) / (t_f - ta))
    out = {
        "cooling_time": seconds / 3600.0,
        "linear_transmittance": u,
        "heat_capacity_per_length": capacity / 1e3,
        "time_constant": capacity / u / 3600.0,
    }
    latent, fraction = v["latent_heat"], v["frozen_fraction"]
    if (latent is None) != (fraction is None):
        raise CalcError(
            "missing_input",
            "latent_heat and frozen_fraction must be given together.",
            hint="Give both for the freezing time (final_temperature is then the freezing point), or neither.",
        )
    if latent is not None:
        if t_i < t_f:
            raise CalcError(
                "invalid_value",
                "A freezing time needs a liquid that cools: the initial temperature must be above the final one.",
                hint="Leave out latent_heat and frozen_fraction for a line that warms up.",
            )
        freeze = fraction / 100.0 * liquid_mass * latent * 1e3 / loss(t_f)
        out["freezing_time"] = freeze / 3600.0
        out["total_time"] = (seconds + freeze) / 3600.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cooling and freezing time of a stagnant liquid in a pipe",
        version="1.0.0",
        summary=(
            "Time for the liquid in a shut-in insulated pipe to cool (or warm) from a start temperature to a "
            "given temperature, t = (C/U_l)·ln((T_i − T_a)/(T_f − T_a)), and, if wanted, the extra time to "
            "freeze a given fraction of it at the freezing point. Heat loss from the insulated-pipe model of P-802."
        ),
        keywords=(
            "pipe freezing time",
            "cooling time stagnant pipe",
            "time to freeze water pipe",
            "frost protection insulation",
            "no-flow cooldown",
            "管道冻结时间",
            "停流冷却时间",
            "防冻保温计算",
        ),
        inputs=(
            PIPE_DIAMETER,
            Param("wall_thickness", "Wall thickness of the pipe.", unit="mm", symbol="t", hard_min=0.0),
            Param(
                "insulation_thickness",
                "Thickness of the insulation. Use 0 for a bare pipe.",
                unit="mm",
                symbol="s",
                hard_min=0.0,
            ),
            CONDUCTIVITY,
            Param(
                "initial_temperature",
                "Temperature of the liquid when the flow stops.",
                unit="degC",
                symbol="T_i",
                hard_min=-200.0,
                hard_max=700.0,
            ),
            Param(
                "final_temperature",
                "Temperature to cool to: the freezing point for a freeze calculation, or a pour point, wax or "
                "minimum handling temperature.",
                unit="degC",
                symbol="T_f",
                hard_min=-200.0,
                hard_max=700.0,
            ),
            AMBIENT_TEMPERATURE,
            EMISSIVITY,
            Param(
                "liquid_density",
                "Density of the liquid (water about 1000 kg/m³). No default.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            SPECIFIC_HEAT,
            Param(
                "pipe_density",
                "Density of the pipe material.",
                unit="kg/m**3",
                symbol="ρ_p",
                default=7850.0,
                default_reason="carbon steel; use about 7900 for stainless steel, 8900 for copper, 950 for "
                "polyethylene",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pipe_specific_heat",
                "Specific heat capacity of the pipe material.",
                unit="J/(kg*K)",
                symbol="c_pipe",
                default=480.0,
                default_reason="carbon steel near ambient temperature; use about 500 for stainless steel, 385 "
                "for copper, 1900 for polyethylene",
                hard_min=0.0,
            ),
            Param(
                "latent_heat",
                "Latent heat of freezing of the liquid (water 334 kJ/kg). Optional, with frozen_fraction.",
                unit="kJ/kg",
                symbol="h_fs",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "frozen_fraction",
                "Mass fraction of the liquid allowed to freeze, in percent. A quarter is a common criterion for "
                "water lines; 100 % is complete freezing. Optional, with latent_heat. No default.",
                unit="percent",
                symbol="f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            WIND_SPEED,
            AIR_PRESSURE,
        ),
        outputs=(
            Output("cooling_time", "Time to reach the final temperature.", "h", "t_c"),
            Output("freezing_time", "Extra time to freeze the given fraction.", "h", "t_fr"),
            Output("total_time", "Cooling time plus freezing time.", "h", "t_tot"),
            Output("linear_transmittance", "Heat loss per metre and kelvin.", "W/(m*K)", "U_l"),
            Output("heat_capacity_per_length", "Heat capacity of liquid and pipe per metre.", "kJ/(m*K)", "C"),
            Output("time_constant", "Time constant C/U_l of the cooling.", "h", "τ", intermediate=True),
        ),
        formulas=(
            "C = ρ·A_i·c_p + ρ_p·A_m·c_pipe",
            "U_l = q_l(T_m)/(T_m − T_a),   T_m = (T_i + T_f)/2",
            "t_c = (C/U_l)·ln((T_i − T_a)/(T_f − T_a))",
            "t_fr = f·ρ·A_i·h_fs/q_l(T_f)",
        ),
        assumptions=(
            "The liquid and the pipe wall are at one temperature (well mixed), and the insulation stores no heat.",
            "The pipe is full, horizontal and long; heat leaves only through the insulation to air at a "
            "constant temperature.",
            "Freezing happens at one temperature, with no supercooling, and the loss stays at its value at the "
            "freezing point.",
        ),
        limitations=(
            "Valves, flanges, supports, instrument legs and dead ends cool faster than the plain run and freeze "
            "first; small-bore lines are the critical ones.",
            "Ignoring the heat stored in the insulation makes the time a little short, which is on the safe side.",
            "How much ice is acceptable is a project decision; a line can burst well before it is frozen solid.",
            "Not for liquids that gel or wax over a temperature range rather than freeze at one temperature.",
        ),
        sources=(LUMPED, CYLINDER_CONDUCTION, CHURCHILL_CHU, CHURCHILL_BERNSTEIN, MIXED, AIR_PROPERTIES, RADIATION),
        related=("mechanical/P-802", "mechanical/P-808", "mechanical/P-810"),
        formula=_formula,
    )
)

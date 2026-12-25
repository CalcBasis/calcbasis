"""mechanical/H-3304 — heat transfer between gas and the particles of a bed."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import own, positive, scope_error, temperature
from ._convection import FLUID, prandtl, reynolds
from ._packed import PARTICLE, VOID, bed_report

CALC_ID = "mechanical/H-3304"


BED = bed_report(
    "Table 3.1-2 and nomenclature",
    "Read for the three equations and their ranges. The table prints the group with the void fraction only for the "
    "range of McConnachie and Thodos; the same group is used in their equation, which then agrees with the others.",
)
NTU = own("Gas that passes a solid of even temperature", "Derived from the balance of energy of the gas along the bed.")


def _formula(v, ctx):
    d, void = v["particle_diameter"] / 1000.0, v["void_fraction"]
    fluid = {**v, "velocity": v["superficial_velocity"]}
    re, pr = reynolds(fluid, d), prandtl(v)
    flow = v["density"] * v["superficial_velocity"] * v["specific_heat"]
    group = re / (1.0 - void)
    j = {"gamson": 1.95 * re**-0.51 if re < 350.0 else 1.06 * re**-0.41}
    if 70.0 <= group <= 7000.0:
        j["mcconnachie"] = 1.192 / (group**0.41 - 1.52)
    if 10.0 <= re <= 10000.0:
        j["gupta"] = (2.786 / re + 0.3023 / re**0.35) / void
    if v["equation"] not in j:
        raise scope_error(
            CALC_ID, f"the Reynolds number {re:.4g} is outside the range of this equation.", "Choose another equation."
        )
    if re < 10.0:
        ctx.warn("slow_flow", "Below a Reynolds number of 10 the published results differ widely.")
    every = {n: x * flow * pr ** (-2.0 / 3.0) for n, x in j.items()}
    h = every[v["equation"]]
    surface = 6.0 * (1.0 - void) / d
    length = flow / (h * surface)
    out = {
        "coefficient": h,
        "reynolds": re,
        "j_factor": j[v["equation"]],
        "nusselt": h * d / v["conductivity"],
        "surface": surface,
        "volumetric": h * surface / 1000.0,
        "transfer_length": length * 1000.0,
        **every,
    }
    names = ("bed_length", "gas_inlet", "solid_temperature")
    given = [v[n] is not None for n in names]
    if any(given) and not all(given):
        raise CalcError(
            "missing_input", f"{CALC_ID}: the outlet needs {', '.join(names)}.", hint="Give all three or none."
        )
    if all(given):
        drop = (v["gas_inlet"] - v["solid_temperature"]) * -math.expm1(-v["bed_length"] / 1000.0 / length)
        out["gas_outlet"] = v["gas_inlet"] - drop
        out["heat_flux"] = flow * drop / 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fixed bed of particles: heat transfer between gas and solid",
        version="1.0.0",
        summary=(
            "Heat transfer coefficient between a gas and the balls or grains of a fixed bed by three published "
            "equations, the surface of the bed, and how fast the gas takes the temperature of the solid."
        ),
        keywords=(
            "packed bed heat transfer coefficient",
            "gas to particle heat transfer",
            "fixed bed Nusselt number",
            "j factor packed bed",
            "pebble bed heat transfer",
            "rock bed heat storage coefficient",
            "固定床换热系数",
            "颗粒床气固换热",
            "填充床传热因子",
            "球床换热",
            "卵石床蓄热换热",
        ),
        inputs=(
            PARTICLE,
            VOID,
            positive("superficial_velocity", "Velocity of the gas as if the vessel were empty.", "m/s", "v_0"),
            *FLUID,
            Param(
                "equation",
                "Equation for the coefficient that is used further.",
                kind="choice",
                choices=("gamson", "mcconnachie", "gupta"),
                default="gamson",
                default_reason="holds without a stated end of its range",
            ),
            positive(
                "bed_length",
                "Length of the bed along the flow, for the temperature of the gas.",
                "mm",
                "L",
                required=False,
            ),
            temperature("gas_inlet", "Temperature of the gas at the inlet.", "t_1", required=False),
            temperature(
                "solid_temperature", "Temperature of the solid, the same in the whole bed.", "t_s", required=False
            ),
        ),
        outputs=(
            Output("coefficient", "Heat transfer coefficient per surface of the particles.", "W/(m**2*K)", "h"),
            Output("reynolds", "Reynolds number on the diameter and the velocity in the empty vessel.", "1", "Re"),
            Output("j_factor", "Factor j of the chosen equation.", "1", "j_H"),
            Output("nusselt", "Nusselt number of the particle.", "1", "Nu"),
            Output("surface", "Surface of the particles per volume of the bed.", "m**2/m**3", "a_s"),
            Output("volumetric", "Heat transfer coefficient per volume of the bed.", "kW/(m**3*K)", "h_V"),
            Output(
                "transfer_length", "Length in which the difference between gas and solid falls to 37 %.", "mm", "L_1"
            ),
            Output("gamson", "Coefficient by Gamson, Thodos and Hougen.", "W/(m**2*K)", "h_a"),
            Output("mcconnachie", "Coefficient by McConnachie and Thodos, within its range.", "W/(m**2*K)", "h_b"),
            Output("gupta", "Coefficient by Gupta, Chaube and Upadhyay, within its range.", "W/(m**2*K)", "h_c"),
            Output("gas_outlet", "Temperature of the gas at the end of the bed.", "degC", "t_2"),
            Output("heat_flux", "Heat that the gas gives off per cross-section of the bed.", "kW/m**2", "q"),
        ),
        formulas=(
            "Re = ρ·v_0·d_p/μ, Pr = μ·c/k",
            "h = j_H·c·ρ·v_0·Pr^(−2/3), Nu = h·d_p/k",
            "j_H = 1.95·Re^(−0.51) (Re < 350), j_H = 1.06·Re^(−0.41) (Re ≥ 350) (gamson)",
            "j_H = 1.192/{[Re/(1 − ε)]^0.41 − 1.52} (mcconnachie)",
            "j_H = (2.786/Re + 0.3023/Re^0.35)/ε (gupta)",
            "a_s = 6·(1 − ε)/d_p, h_V = h·a_s, L_1 = ρ·v_0·c/h_V",
            "t_2 = t_s + (t_1 − t_s)·e^(−L/L_1), q = ρ·v_0·c·(t_1 − t_2)",
        ),
        assumptions=(
            "Balls or grains of one size, evenly packed, with the gas spread evenly over the cross-section.",
            (
                "For the outlet temperature the solid has one temperature in the whole bed and does not change while "
                "the gas passes."
            ),
        ),
        limitations=(
            (
                "The equation of McConnachie and Thodos holds for Re/(1 − ε) from 70 to 7000, that of Gupta for Re "
                "from 10 to 10 000. Outside, their value is left out. Results of different authors differ by 20 % and "
                "more."
            ),
            (
                "Near the wall the packing is looser. With fewer than about ten particles across the vessel part of "
                "the gas passes there."
            ),
            "A bed that stores heat over time has a front that moves; that needs a calculation in steps.",
        ),
        sources=(
            BED,
            NTU,
        ),
        related=(
            "mechanical/H-3004",
            "mechanical/H-3305",
            "mechanical/S-6301",
            "mechanical/D-4012",
        ),
        formula=_formula,
    )
)

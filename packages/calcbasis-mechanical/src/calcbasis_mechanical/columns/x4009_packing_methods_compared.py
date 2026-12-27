"""mechanical/X-4009 — flooding and pressure loss by several methods."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..process._common import PACKED_FLOODING, ROBBINS, STICHLMAIR
from ..process.s4101_packed_column_eckert import _formula as _eckert
from ..process.s4102_packed_column_flooding import _formula as _stichlmair
from ..process.s4103_packed_column_robbins import _formula as _robbins
from ._common import positive

CALC_ID = "mechanical/X-4009"


SOURCES = (PACKED_FLOODING, STICHLMAIR, ROBBINS)


def _formula(v, ctx):
    base = {name: v[name] for name in ("gas_flow", "liquid_flow", "gas_density", "liquid_density", "liquid_viscosity")}
    base["column_diameter"] = v["column_diameter"] / 1000.0
    general = _eckert({**base, "packing_factor": v["packing_factor"], "flooding_share": 0.7}, ctx)
    names = ("gas_viscosity", "void_fraction", "packing_area", "constant_1", "constant_2", "constant_3")
    second = _stichlmair({**base, **{name: v[name] for name in names}, "packed_height": 1.0}, ctx)
    third = _robbins(
        {**base, "packing_factor": v["dry_packing_factor"], "allowed_gradient": None, "packed_height": 1.0}, ctx
    )
    speeds = general["flooding_velocity"], second["flooding_velocity"]
    losses = second["pressure_gradient"], third["pressure_gradient"]
    shares = general["flooding_approach"], second["flooding_approach"]
    if max(speeds) > 1.3 * min(speeds):
        ctx.warn("spread", "The flooding velocities differ by more than 30 %: check the data of the packing.")
    return {
        "gas_velocity": general["gas_velocity"],
        "flooding_velocity_general": speeds[0],
        "flooding_velocity_stichlmair": speeds[1],
        "approach_general": shares[0],
        "approach_stichlmair": shares[1],
        "gradient_stichlmair": losses[0],
        "gradient_robbins": losses[1],
        "flooding_spread": max(speeds) / min(speeds),
        "gradient_spread": max(losses) / min(losses),
        "safe_approach": max(shares),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Packed column: flooding and pressure loss by three methods side by side",
        version="1.0.1",
        summary=(
            "Flooding velocity and pressure loss of the same packed column by the general flooding correlation, "
            "by Stichlmair and by Robbins, with the spread between them."
        ),
        keywords=(
            "compare flooding correlations",
            "packed column methods comparison",
            "Eckert Stichlmair Robbins",
            "uncertainty packed column flooding",
            "pressure drop packing comparison",
            "填料塔 方法对比",
            "泛点气速 对比",
            "填料压降 对比",
            "液泛 不同方法",
        ),
        inputs=(
            positive("gas_flow", "Gas flow at the pressure and temperature in the column.", "m**3/h", "Q_g"),
            positive("liquid_flow", "Liquid flow.", "m**3/h", "Q_l"),
            positive("column_diameter", "Inside diameter of the column.", "mm", "D"),
            positive("gas_density", "Density of the gas.", "kg/m**3", "ρ_g"),
            positive("liquid_density", "Density of the liquid.", "kg/m**3", "ρ_l"),
            positive("gas_viscosity", "Dynamic viscosity of the gas.", "mPa*s", "μ_g"),
            positive("liquid_viscosity", "Dynamic viscosity of the liquid.", "mPa*s", "μ_l"),
            positive("packing_factor", "Packing factor for flooding, for the general correlation.", "1/m", "F_p"),
            positive("dry_packing_factor", "Dry packing factor, for the method of Robbins.", "1/m", "F_d"),
            positive("void_fraction", "Void fraction of the packing.", "1", "ε", hard_max=0.999),
            positive("packing_area", "Surface of the packing per volume.", "1/m", "a"),
            Param("constant_1", "First constant of the packing after Stichlmair.", symbol="C_1", hard_min=0.0),
            Param("constant_2", "Second constant of the packing after Stichlmair.", symbol="C_2", hard_min=0.0),
            positive("constant_3", "Third constant of the packing after Stichlmair.", "1", "C_3"),
        ),
        outputs=(
            Output("gas_velocity", "Gas velocity in the empty column.", "m/s", "u_g"),
            Output("flooding_velocity_general", "Flooding velocity by the general correlation.", "m/s", "u_1"),
            Output("flooding_velocity_stichlmair", "Flooding velocity by Stichlmair.", "m/s", "u_2"),
            Output("approach_general", "Share of flooding by the general correlation.", "1", "f_1"),
            Output("approach_stichlmair", "Share of flooding by Stichlmair.", "1", "f_2"),
            Output("gradient_stichlmair", "Pressure loss per metre by Stichlmair.", "Pa/m", "G_2"),
            Output("gradient_robbins", "Pressure loss per metre by Robbins.", "Pa/m", "G_3"),
            Output("flooding_spread", "Larger over smaller flooding velocity.", "1", "r_u"),
            Output("gradient_spread", "Larger over smaller pressure loss.", "1", "r_G"),
            Output("safe_approach", "Higher of the two shares of flooding.", "1", "f_m"),
        ),
        formulas=(
            "u_1, f_1 from mechanical/S-4101",
            "u_2, f_2, G_2 from mechanical/S-4102",
            "G_3 from mechanical/S-4103",
            "r_u = max(u_1, u_2)/min(u_1, u_2)",
            "r_G = max(G_2, G_3)/min(G_2, G_3)",
            "f_m = max(f_1, f_2)",
        ),
        assumptions=("All methods get the same flows, properties and packing.",),
        limitations=(
            "Agreement of the methods does not prove that they are right: data of the maker come first.",
            "The two packing factors are different numbers in most tables.",
            "The density ratio in the flooding chart is that of water over the liquid, as in mechanical/S-4101. Some handbooks print it the other way round.",
        ),
        sources=(*SOURCES,),
        related=(
            "mechanical/S-4101",
            "mechanical/S-4102",
            "mechanical/S-4103",
            "mechanical/X-4002",
        ),
        formula=_formula,
    )
)

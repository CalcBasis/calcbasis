"""mechanical/N-8112 — evaporating temperature raised by the static head."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import missing, own, scope_error

CALC_ID = "mechanical/N-8112"


def _formula(v, ctx):
    head = v["liquid_density"] * (1.0 - v["void_fraction"]) * 9.80665 * v["height"] / 1000.0
    net = head - v["friction_drop"]
    if net <= 0.0:
        raise scope_error(
            CALC_ID, "the friction takes more than the head gives.", "Lower friction_drop or raise the height."
        )
    rise = net / v["saturation_slope"]
    out = {
        "static_pressure": head,
        "net_pressure": net,
        "temperature_rise": rise,
        "bottom_temperature": v["evaporating_temperature"] + rise,
        "mean_temperature": v["evaporating_temperature"] + rise / 2.0,
    }
    coefficient, area = v["overall_coefficient"], v["area"]
    if (coefficient is None) != (area is None):
        raise missing(CALC_ID, "the evaporator is half given.", "Give overall_coefficient and area together.")
    if coefficient is not None:
        out["lost_capacity"] = coefficient * area * rise / 2000.0
    if rise > 2.0:
        ctx.warn("large_rise", "The head costs more than 2 K of evaporating temperature. Lower the column.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Static head of liquid refrigerant: the evaporating temperature it raises",
        version="1.0.0",
        summary=(
            "Pressure that a column of liquid refrigerant adds at the bottom of a flooded evaporator or of a "
            "riser, the rise of the evaporating temperature that goes with it, and the loss of temperature "
            "difference it costs."
        ),
        keywords=(
            "static head refrigerant",
            "flooded evaporator head",
            "liquid column pressure",
            "evaporating temperature rise",
            "refrigerant riser",
            "saturation line slope",
            "液柱静压",
            "蒸发温度升高",
            "满液式蒸发器",
            "立管静压",
            "饱和线斜率",
        ),
        inputs=(
            Param(
                "height",
                "Height of the liquid column.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            Param(
                "liquid_density",
                "Density of the liquid refrigerant.",
                unit="kg/m**3",
                symbol="ρ_l",
                hard_min=100.0,
                hard_max=2000.0,
            ),
            Param(
                "saturation_slope",
                "Slope of the saturation line of the refrigerant at the evaporating temperature, dp/dt.",
                unit="kPa/K",
                symbol="s_p",
                hard_min=0.5,
                hard_max=500.0,
            ),
            Param(
                "evaporating_temperature",
                "Evaporating temperature at the top of the column, at the surface.",
                unit="degC",
                symbol="t_e",
                hard_min=-70.0,
                hard_max=30.0,
            ),
            Param(
                "friction_drop",
                "Pressure that the flow loses in the pipe between the two points, which works against the head.",
                unit="kPa",
                symbol="Δp_f",
                hard_min=0.0,
                hard_max=500.0,
                default=0.0,
                default_reason="the static head alone",
            ),
            Param(
                "void_fraction",
                "Share of the column that is vapour, for a riser in which the refrigerant already boils.",
                symbol="α_v",
                hard_min=0.0,
                hard_max=0.98,
                default=0.0,
                default_reason="a column of liquid only",
            ),
            Param(
                "overall_coefficient",
                "Overall heat transfer coefficient of the evaporator, for the capacity that the rise costs.",
                unit="W/(m**2*K)",
                symbol="U_o",
                hard_min=1.0,
                hard_max=20000.0,
                required=False,
            ),
            Param(
                "area",
                "Surface of the evaporator, with the coefficient.",
                unit="m**2",
                symbol="A_o",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("static_pressure", "Pressure that the column adds at the bottom.", "kPa", "Δp_s"),
            Output("net_pressure", "Pressure left after the friction.", "kPa", "Δp_n"),
            Output("temperature_rise", "Rise of the saturation temperature at the bottom.", "delta_degC", "Δt_s"),
            Output("bottom_temperature", "Saturation temperature at the bottom.", "degC", "t_b"),
            Output("mean_temperature", "Mean of the saturation temperature over the column.", "degC", "t_m"),
            Output("lost_capacity", "Capacity that the rise of the mean temperature costs.", "kW", "ΔQ"),
        ),
        formulas=(
            "Δp_s = ρ_l·(1 − α_v)·g·H/1000",
            "Δp_n = Δp_s − Δp_f",
            "Δt_s = Δp_n/s_p",
            "t_b = t_e + Δt_s",
            "t_m = t_e + Δt_s/2",
            "ΔQ = U_o·A_o·Δt_s/2000",
        ),
        assumptions=(
            (
                "The liquid stands still, or moves so slowly that only the friction that is given works against the "
                "head."
            ),
            "The slope of the saturation line stays the same over the small rise.",
            "The vapour in the column weighs nothing.",
        ),
        limitations=(
            (
                "The head is why a tall flooded evaporator loses capacity at the bottom. Makers keep the column low "
                "or feed the refrigerant from below with a pump."
            ),
            (
                "The loss of capacity is found with the mean rise over the column and the coefficient that is given. "
                "It is an estimate, because the local heat transfer changes with the head too."
            ),
            (
                "A refrigerant with a flat saturation line, such as one at a low temperature, suffers most: the same "
                "head costs more kelvin."
            ),
            (
                "The friction of a riser in which the refrigerant boils needs the two-phase pressure drop; give it as "
                "friction_drop from a pipe calculation."
            ),
        ),
        sources=(
            own(
                "Hydrostatic pressure and the slope of the saturation line",
                "Δp = ρ·g·H, and the saturation temperature follows the line with dt = dp/(dp/dt).",
            ),
        ),
        related=(
            "mechanical/N-8105",
            "mechanical/N-8101",
            "mechanical/P-301",
        ),
        formula=_formula,
    )
)

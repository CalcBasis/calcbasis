"""mechanical/U-9209 — share of the lower explosive limit and heat of a waste gas."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import positive
from ._treatment import INCINERATOR_MANUAL

CALC_ID = "mechanical/U-9209"


def _formula(v, ctx):
    rows = v["organics"]
    total = sum(r["share"] for r in rows)
    if not 0.0 < total <= 1.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the shares must add up to more than 0 and at most 1.", hint="Check share."
        )
    share = sum(r["share"] / r["limit"] for r in rows)
    dilution = max(share / v["permitted"] - 1.0, 0.0)
    volume = 1000.0 * sum(r["share"] * r["heat"] for r in rows)
    heat = volume / v["gas_density"]
    out = {
        "mixture_limit": total / share,
        "share_of_limit": share,
        "dilution_ratio": dilution,
        "heat_volume": volume,
        "heat_mass": heat,
    }
    if v["gas_flow"] is not None:
        out["dilution_air"] = dilution * v["gas_flow"]
    if share < 1.0:
        out["rise"] = heat / v["specific_heat"]
    else:
        ctx.warn("explosive", "The waste gas itself can explode. No temperature rise is given.")
    if share > v["permitted"]:
        ctx.warn("above_permitted", "The gas is above the permitted share of the lower explosive limit.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Waste gas with organics: share of the lower explosive limit and temperature rise",
        version="1.0.0",
        summary=(
            "Lower explosive limit of a mixture of organics in air, the share that a waste gas reaches, the "
            "dilution air for a permitted share, the heat of combustion and the adiabatic temperature rise."
        ),
        keywords=(
            "percent LEL",
            "lower explosive limit mixture",
            "Le Chatelier rule",
            "waste gas heat of combustion",
            "VOC temperature rise",
            "dilution air LEL",
            "25 percent LEL",
            "爆炸下限",
            "LEL占比",
            "有机废气浓度",
            "混合气爆炸下限",
            "燃烧温升",
            "稀释风量",
        ),
        inputs=(
            Param(
                "organics",
                "Combustible gases in the waste gas.",
                kind="table",
                min_rows=1,
                max_rows=20,
                fields=(
                    Param(
                        "share", "Volume fraction in the waste gas.", unit="1", symbol="x_i", hard_min=0.0, hard_max=1.0
                    ),
                    Param(
                        "limit",
                        "Lower explosive limit in air, volume fraction.",
                        unit="1",
                        symbol="L_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                        hard_max=1.0,
                    ),
                    positive("heat", "Lower heat of combustion per volume at 25 °C and 1 atm.", "MJ/m**3", "H_i"),
                ),
            ),
            Param(
                "permitted",
                "Permitted share of the lower explosive limit.",
                unit="1",
                symbol="f_p",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
                default=0.25,
                default_reason="limit of insurers without monitoring, in the manual",
            ),
            positive(
                "gas_flow", "Waste gas at 25 °C and 1 atm, for the dilution air.", "m**3/h", "q_w", required=False
            ),
            positive(
                "gas_density",
                "Density of the waste gas at 25 °C and 1 atm.",
                "kg/m**3",
                "ρ_w",
                required=False,
                default=1.18376,
                default_reason="air, 0.0739 lb/ft³",
            ),
            positive(
                "specific_heat",
                "Mean specific heat capacity of the gas.",
                "kJ/(kg*K)",
                "c_p",
                required=False,
                default=1.03832,
                default_reason="air up to 400 °C, value of the manual",
            ),
        ),
        outputs=(
            Output("mixture_limit", "Lower explosive limit of the mixture, volume fraction.", "1", "L_m"),
            Output("share_of_limit", "Share of the lower explosive limit.", "1", "f_L"),
            Output("dilution_ratio", "Air to be added per volume of waste gas.", "1", "r_d"),
            Output("dilution_air", "Air to be added.", "m**3/h", "q_d"),
            Output("heat_volume", "Heat of combustion per volume of waste gas.", "kJ/m**3", "H_v"),
            Output("heat_mass", "Heat of combustion per mass of waste gas.", "kJ/kg", "h_w"),
            Output("rise", "Adiabatic temperature rise at complete combustion.", "delta_degC", "Δ t"),
        ),
        formulas=(
            "L_m = Σx_i/Σ(x_i/L_i), f_L = Σx_i/L_m",
            "r_d = f_L/f_p − 1, not less than 0; q_d = r_d·q_w",
            "H_v = 1000·Σx_i·H_i, h_w = H_v/ρ_w, Δt = h_w/c_p",
        ),
        assumptions=(
            ("The rest of the gas is air. The rule of mixing assumes that the organics do not influence each other."),
        ),
        limitations=(
            "With other inert gases or less than about 20 % oxygen the limit in air does not apply.",
            "Explosive limits fall with rising temperature; the usual tables are for room temperature.",
            "The permitted share follows the local rules.",
        ),
        sources=(INCINERATOR_MANUAL,),
        related=(
            "mechanical/U-9207",
            "mechanical/U-9208",
            "mechanical/D-4602",
        ),
        formula=_formula,
    )
)

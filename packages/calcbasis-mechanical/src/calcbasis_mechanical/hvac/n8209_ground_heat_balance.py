"""mechanical/N-8209 — yearly heat balance of the ground of a ground source heat pump."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import own, scope_error

CALC_ID = "mechanical/N-8209"


def _formula(v, ctx):
    into = v["cooling_energy"] * (1.0 + 1.0 / v["cooling_eer"]) - v["other_rejection"]
    out_of = v["heating_energy"] * (1.0 - 1.0 / v["heating_cop"]) + v["hot_water_energy"] * (
        1.0 - 1.0 / v["hot_water_cop"]
    )
    if into <= 0.0 and out_of <= 0.0:
        raise scope_error(CALC_ID, "the ground carries nothing.", "Give the cooling or the heating of the year.")
    imbalance = into - out_of
    out = {
        "rejected": into,
        "extracted": out_of,
        "imbalance": imbalance,
        "imbalance_ratio": imbalance / max(into, out_of),
    }
    if imbalance > 0.0:
        out["needed_cooling"] = imbalance / (1.0 + 1.0 / v["cooling_eer"])
    elif imbalance < 0.0:
        out["needed_heating"] = -imbalance / (1.0 - 1.0 / v["heating_cop"])
    if v["borehole_length"] is not None:
        length = v["borehole_length"]
        out["per_metre"] = imbalance / length
        out["mean_flux"] = 1000.0 * imbalance / (8760.0 * length)
        out["in_per_metre"] = into / length
        out["out_per_metre"] = out_of / length
    if abs(out["imbalance_ratio"]) > 0.2:
        ctx.warn("imbalance_large", "More than a fifth of the year is out of balance. The ground drifts over time.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Ground source heat pump: yearly balance of the heat put into the ground and taken out",
        version="1.0.0",
        summary=(
            "Heat that a ground source heat pump puts into the ground over a cooling season and takes out over a "
            "heating season, the imbalance between the two, what it comes to per metre of borehole, and the "
            "cooling or heating that would even it out."
        ),
        keywords=(
            "ground source heat pump",
            "borehole heat balance",
            "ground thermal imbalance",
            "heat rejected to ground",
            "heat extracted from ground",
            "cooling dominated building",
            "地源热泵",
            "土壤热平衡",
            "全年冷热不平衡",
            "埋管换热量",
            "热堆积",
        ),
        inputs=(
            Param(
                "cooling_energy",
                "Cooling that the machines deliver over the year.",
                unit="kW*h",
                symbol="Q_c",
                hard_min=0.0,
            ),
            Param(
                "cooling_eer",
                "Mean energy efficiency ratio over the cooling season.",
                symbol="EER",
                hard_min=0.1,
                hard_max=30.0,
                default=5.0,
                default_reason="usual seasonal value of a water cooled machine",
            ),
            Param(
                "heating_energy",
                "Heating that the machines deliver over the year.",
                unit="kW*h",
                symbol="Q_h",
                hard_min=0.0,
            ),
            Param(
                "heating_cop",
                "Mean coefficient of performance over the heating season.",
                symbol="COP",
                hard_min=0.1,
                hard_max=30.0,
                default=4.0,
                default_reason="usual seasonal value of a ground source machine",
            ),
            Param(
                "hot_water_energy",
                "Hot water that the machines make over the year, which also takes heat out of the ground.",
                unit="kW*h",
                symbol="Q_w",
                hard_min=0.0,
                default=0.0,
                default_reason="no hot water from the ground",
            ),
            Param(
                "hot_water_cop",
                "Coefficient of performance when the machines make hot water.",
                symbol="COP_w",
                hard_min=0.1,
                hard_max=30.0,
                default=3.0,
                default_reason="usual value at the higher temperature of hot water",
            ),
            Param(
                "borehole_length",
                "Total length of the boreholes or of the buried pipe.",
                unit="m",
                symbol="L_b",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "other_rejection",
                "Heat that a cooling tower or another source puts into the ground or takes the load off the ground with over the year.",
                unit="kW*h",
                symbol="Q_o",
                hard_min=0.0,
                default=0.0,
                default_reason="the ground carries everything",
            ),
        ),
        outputs=(
            Output("rejected", "Heat that goes into the ground over the year.", "kW*h", "E_in"),
            Output("extracted", "Heat that comes out of the ground over the year.", "kW*h", "E_out"),
            Output("imbalance", "Heat into the ground less heat out of it.", "kW*h", "E_im"),
            Output("imbalance_ratio", "Imbalance over the larger of the two.", "1", "r_im"),
            Output("per_metre", "Imbalance per metre of borehole and year.", "kW*h/m", "e_m"),
            Output("mean_flux", "Imbalance per metre spread over the whole year.", "W/m", "q_m"),
            Output(
                "needed_cooling", "Cooling that would have to come off the ground to even the year out.", "kW*h", "Q_x"
            ),
            Output("needed_heating", "Heating that would have to come off the ground to even it out.", "kW*h", "Q_y"),
            Output("in_per_metre", "Heat into the ground per metre and year.", "kW*h/m", "e_in"),
            Output("out_per_metre", "Heat out of the ground per metre and year.", "kW*h/m", "e_out"),
        ),
        formulas=(
            "E_in = Q_c·(1 + 1/EER) − Q_o",
            "E_out = Q_h·(1 − 1/COP) + Q_w·(1 − 1/COP_w)",
            "E_im = E_in − E_out",
            "r_im = E_im/max(E_in, E_out)",
            "e_m = E_im/L_b, q_m = 1000·E_im/(8760·L_b)",
            "Q_x = E_im/(1 + 1/EER) if E_im > 0, Q_y = −E_im/(1 − 1/COP) if E_im < 0",
        ),
        assumptions=(
            (
                "The machines work with the mean seasonal values that are given, so the power of the compressor goes "
                "into the ground when they cool and comes out of the load when they heat."
            ),
            "Everything that is not given to another source passes through the ground loop.",
            "Pumps and losses of the pipes are not counted.",
        ),
        limitations=(
            (
                "The balance says nothing about how warm the ground becomes. How much imbalance the ground takes "
                "depends on the ground, the spacing of the boreholes and the years of use, and has to be checked with "
                "a simulation over the design life."
            ),
            (
                "Clause 3.1.1 of the ground source standards asks for a balance over the year; where it cannot be "
                "reached, a tower or solar collectors take the rest, which is what Q_o is for."
            ),
            (
                "Domestic hot water takes heat out of the ground all year and moves a cooling dominated building "
                "towards balance."
            ),
            (
                "The mean flux spreads the imbalance over 8760 hours and is only a figure to compare with; the real "
                "flux follows the load."
            ),
            (
                "For the length of the boreholes use mechanical/H-6202, for the pipes mechanical/H-6203 to "
                "mechanical/H-6205."
            ),
        ),
        sources=(
            own(
                "Yearly energy balance of the ground loop",
                "What the condenser gives off over the cooling season less what the evaporator takes up over the heating season, each with the power of the compressor.",
            ),
        ),
        related=(
            "mechanical/N-8208",
            "mechanical/N-8205",
            "mechanical/H-6202",
        ),
        formula=_formula,
    )
)

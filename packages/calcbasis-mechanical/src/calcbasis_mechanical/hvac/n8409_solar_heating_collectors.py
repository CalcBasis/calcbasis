"""mechanical/N-8409 — collector area of a solar heating system."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50495_OLD, missing

CALC_ID = "mechanical/N-8409"


def _formula(v, ctx):
    useful = v["irradiation"] * v["collector_efficiency"] * (1.0 - v["loss_share"])
    daily = 86400.0 * v["heat_demand"] / 1e6
    direct = daily * v["solar_fraction"] / useful
    out = {
        "direct_area": direct,
        "daily_heat": daily,
        "solar_heat": daily * v["solar_fraction"],
        "useful_irradiation": useful,
    }
    area = direct
    if v["system"] == "indirect":
        if v["loss_coefficient"] is None or v["exchanger_coefficient"] is None or v["exchanger_area"] is None:
            raise missing(
                CALC_ID,
                "an indirect system needs the loss coefficient of the collectors and the exchanger.",
                "Give the loss coefficient, the coefficient of the exchanger and its area.",
            )
        area = direct * (1.0 + v["loss_coefficient"] * direct / (v["exchanger_coefficient"] * v["exchanger_area"]))
        out["indirect_area"] = area
        out["area_increase"] = area / direct
    out["area"] = area
    out["heat_per_area"] = daily * v["solar_fraction"] / area
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Solar heating: total collector area from the solar fraction (GB 50495-2009, superseded)",
        version="1.0.0",
        summary=(
            "Total area of the collectors of a short term solar heating system from the heat the building needs, "
            "the daily irradiation on the plane of the collectors and the solar fraction, after clause 3.4.3 of "
            "GB 50495-2009, for a direct and for an indirect system."
        ),
        keywords=(
            "solar heating collector area",
            "solar fraction",
            "daily solar irradiation",
            "indirect solar heating system",
            "太阳能供热采暖",
            "集热器总面积",
            "太阳能保证率",
            "日太阳辐照量",
            "间接系统",
        ),
        inputs=(
            Param(
                "heat_demand",
                "Heat the building loses, which the heating has to cover.",
                unit="W",
                symbol="Q_H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "irradiation",
                "Mean daily solar irradiation on the plane of the collectors at the site, from annex B of the code.",
                unit="MJ/(m**2*d)",
                symbol="J_T",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=50.0,
            ),
            Param(
                "solar_fraction",
                "Solar fraction: the share of the heat of the heating season that the sun carries. Annex B of the code gives it by region.",
                symbol="f",
                hard_min=0.0,
                hard_max=1.0,
                default=0.5,
                default_reason="the middle of the range of the regions",
            ),
            Param(
                "collector_efficiency",
                "Mean efficiency of the collectors over the day, on their total area, by annex C of the code.",
                symbol="η_cd",
                hard_min=0.0,
                hard_max=1.0,
                default=0.5,
                default_reason="a usual glazed flat plate collector",
            ),
            Param(
                "loss_share",
                "Share of the heat that the pipes and the store lose, by annex D of the code.",
                symbol="η_L",
                hard_min=0.0,
                hard_max=1.0,
                default=0.2,
                default_reason="a usual system with a store",
            ),
            Param(
                "system",
                "direct: the fluid of the collectors goes to the store itself. indirect: an exchanger sits between them.",
                kind="choice",
                choices=("direct", "indirect"),
                default="direct",
                default_reason="the simpler system",
            ),
            Param(
                "loss_coefficient",
                "Total heat loss coefficient U_L of the collectors, from their test, for an indirect system.",
                unit="W/(m**2*K)",
                symbol="U_L",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "exchanger_coefficient",
                "Heat transfer coefficient U_hx of the exchanger, for an indirect system.",
                unit="W/(m**2*K)",
                symbol="U_hx",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "exchanger_area",
                "Area of the exchanger A_hx, for an indirect system.",
                unit="m**2",
                symbol="A_hx",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("direct_area", "Total collector area of a direct system.", "m**2", "A_C"),
            Output("indirect_area", "Total collector area of an indirect system.", "m**2", "A_IN"),
            Output("area", "Collector area of the system that was chosen.", "m**2", "A"),
            Output("daily_heat", "Heat the building needs in a day.", "MJ", "Q_d"),
            Output("solar_heat", "Heat the sun has to carry in a day.", "MJ", "Q_s"),
            Output(
                "useful_irradiation",
                "Irradiation that becomes useful heat, after the efficiency and the losses.",
                "MJ/(m**2*d)",
                "J_u",
            ),
            Output("area_increase", "Area of the indirect system over that of the direct one.", "1", "f_x"),
            Output("heat_per_area", "Heat one m² of collector carries in a day.", "MJ/(m**2*d)", "q_A"),
        ),
        formulas=(
            "A_C = 86400·Q_H·f/[J_T·η_cd·(1 − η_L)]",
            "A_IN = A_C·[1 + U_L·A_C/(U_hx·A_hx)]",
        ),
        assumptions=(
            (
                "The heat the building needs is steady over the day, which is where the 86 400 seconds of the day "
                "come from."
            ),
            "The collectors work at the mean efficiency of the annex over the whole day.",
            "The losses of the pipes and the store are a fixed share.",
        ),
        limitations=(
            (
                "This calculation follows GB 50495-2009, which the edition of 2019 replaces. Use it for reference "
                "only and work the design to the current edition."
            ),
            (
                "The area follows from a mean day of the heating season. The coldest day needs the other heat source, "
                "which the solar fraction already allows for."
            ),
            (
                "The solar fraction, the irradiation, the efficiency and the loss all come from annexes of the code, "
                "which are not part of this calculation."
            ),
            (
                "The code sets this way of working out the area for a short term storage system. A seasonal store "
                "follows another method."
            ),
        ),
        sources=(GB_50495_OLD,),
        related=(
            "mechanical/N-8408",
            "mechanical/N-8413",
            "mechanical/H-4305",
            "mechanical/N-7001",
        ),
        formula=_formula,
    )
)

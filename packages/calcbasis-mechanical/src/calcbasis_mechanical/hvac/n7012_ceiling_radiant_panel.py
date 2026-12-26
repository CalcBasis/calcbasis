"""mechanical/N-7012 — output of a hot water ceiling panel."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GB_50736_PANEL

CALC_ID = "mechanical/N-7012"


def _formula(v, ctx):
    tilt = v["tilt"]
    points = ((0.0, 1.0), (10.0, 1.022), (20.0, 1.043), (30.0, 1.066), (40.0, 1.088))
    if tilt > 40.0:
        raise CalcError(
            "out_of_scope",
            "Table 5.4.14 of the code stops at 40°.",
            hint="Give an angle of 40 degrees or less, or ask the maker for the output at a steeper angle.",
        )
    factor = points[-1][1]
    for index in range(len(points) - 1):
        (x0, y0), (x1, y1) = points[index], points[index + 1]
        if x0 <= tilt <= x1:
            factor = y0 + (y1 - y0) * (tilt - x0) / (x1 - x0)
            break
    effective = factor * v["panel_output"]
    if v["flow_state"] == "below_minimum":
        effective /= 1.18
    count = math.ceil(v["heat_load"] / effective)
    supply, back = v["supply_temperature"], v["return_temperature"]
    if supply <= back:
        raise CalcError(
            "out_of_scope",
            "The water does not cool down in the panels.",
            hint="Give a return temperature below the supply temperature.",
        )
    height = v["mounting_height"]
    if height < 3.0 or height > 30.0:
        ctx.warn("height_outside", "Clause 5.4.11 covers buildings of 3 m to 30 m.")
    if supply < 40.0 or supply > 95.0:
        ctx.warn("temperature_outside", "Clause 5.4.12 advises a supply temperature of 40 °C to 95 °C.")
    if v["roof_share"] is not None and v["roof_share"] > 0.30:
        ctx.warn(
            "roof_loss",
            "More than 30 % of the loss goes through the roof, so clause 5.4.13 asks for more insulation there.",
        )
    out = {
        "angle_factor": factor,
        "effective_output": effective,
        "panel_count": count,
        "installed_output": count * effective,
        "mean_water_temperature": 0.5 * (supply + back),
        "water_flow": v["heat_load"] / (1.163 * (supply - back)) / 1000.0,
        "load_per_panel": v["heat_load"] / count,
    }
    if v["ceiling_area"] is not None and v["panel_area"] is not None:
        out["coverage"] = count * v["panel_area"] / v["ceiling_area"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hot water ceiling panels: effective output, number of panels and the checks of GB 50736",
        version="1.0.0",
        summary=(
            "Effective output of a hot water ceiling panel after clause 5.4.14 of GB 50736: the rated output "
            "corrected for the angle it hangs at and for a flow that is not turbulent, the panels a room needs, "
            "the water they carry, and the checks on the height of the room and on the water temperature that "
            "clauses 5.4.11 to 5.4.13 set."
        ),
        keywords=(
            "hot water ceiling panel",
            "radiant panel output",
            "tilted radiant panel",
            "panel heating of a hall",
            "high bay radiant heating",
            "热水吊顶辐射板",
            "有效散热量",
            "安装角度修正",
            "辐射板供暖",
            "吊顶辐射供暖",
        ),
        inputs=(
            Param(
                "heat_load",
                "Heat load of the room or of the zone the panels heat.",
                unit="W",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "panel_output",
                "Rated output of one panel at the water temperatures and the room temperature of the job, from the product.",
                unit="W",
                symbol="Q_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tilt",
                "Angle between the panel and the horizontal. Table 5.4.14 goes to 40°.",
                unit="deg",
                symbol="θ",
                hard_min=0.0,
                hard_max=60.0,
                default=0.0,
                default_reason="a panel that hangs flat",
            ),
            Param(
                "flow_state",
                "turbulent: the water in the panel reaches the least flow the product asks for. below_minimum: it does not, so the output is divided by the 1.18 of clause 5.4.14.",
                kind="choice",
                choices=("turbulent", "below_minimum"),
                default="turbulent",
                default_reason="the state the panels are rated in",
            ),
            Param(
                "mounting_height",
                "Height the panels hang at. Clause 5.4.11 covers buildings of 3 m to 30 m.",
                unit="m",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=50.0,
            ),
            Param(
                "supply_temperature",
                "Temperature of the water going in. Clause 5.4.12 advises 40 °C to 95 °C.",
                unit="degC",
                symbol="t_g",
                hard_min=20.0,
                hard_max=130.0,
            ),
            Param(
                "return_temperature",
                "Temperature of the water coming back.",
                unit="degC",
                symbol="t_h",
                hard_min=20.0,
                hard_max=130.0,
            ),
            Param(
                "ceiling_area",
                "Area of the ceiling, to report what share of it the panels cover. Table 5.4.15 reads the highest mean water temperature from that share and the height.",
                unit="m**2",
                symbol="A_c",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "panel_area",
                "Area of one panel.",
                unit="m**2",
                symbol="A_p",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "roof_share",
                "Share of the heat loss of the room that goes through the roof. Over 0.30 clause 5.4.13 asks for more insulation there.",
                symbol="x_r",
                hard_min=0.0,
                hard_max=1.0,
                required=False,
            ),
        ),
        outputs=(
            Output("angle_factor", "Correction for the angle, from table 5.4.14.", "1", "k_a"),
            Output("effective_output", "Output one panel really gives.", "W", "Q_e"),
            Output("panel_count", "Panels the room needs.", "1", "n"),
            Output("installed_output", "Output of the panels that are put in.", "W", "Q_i"),
            Output("mean_water_temperature", "Mean temperature of the water in the panels.", "degC", "t_pj"),
            Output("water_flow", "Water the panels carry.", "m**3/h", "G"),
            Output("coverage", "Share of the ceiling the panels cover.", "1", "x_p"),
            Output("load_per_panel", "Heat load over the number of panels.", "W", "q_p"),
        ),
        formulas=(
            "k_a from table 5.4.14: 1 at 0°, 1.022 at 10°, 1.043 at 20°",
            "1.066 at 30° and 1.088 at 40°, with a straight line between them",
            "Q_e = k_a·Q_m, divided by 1.18 when the flow stays under the least flow",
            "n = ceil(Q/Q_e)",
            "t_pj = (t_g + t_h)/2",
            "G = Q/[1.163·(t_g − t_h)]",
        ),
        assumptions=(
            (
                "The rated output of the panel holds for the water temperatures and the room temperature of the job; "
                "it is not corrected for them here."
            ),
            "Water has 1000 kg/m³ and 4.1868 kJ/(kg·K), which make the 1.163 Wh/(kg·K) of the flow.",
            "The panels of a room all carry the same water temperatures.",
        ),
        limitations=(
            "Table 5.4.14 stops at 40°. A panel that hangs steeper than that is outside the code.",
            (
                "The highest mean water temperature of table 5.4.15 depends on the height and on the share of the "
                "ceiling that is covered. That whole table is not in this calculation, so the mean temperature is "
                "only reported, not checked against it."
            ),
            (
                "The output of a panel is measured with the water turbulent. The 1.18 of the code is a safety factor "
                "for a flow under that, not a real characteristic of the panel."
            ),
            (
                "Gas fired radiant heaters follow clauses 5.6.1 to 5.6.9 and not this calculation: they hang at least "
                "3 m high, at least two of them light a workplace, and the heaters along the outside walls should "
                "carry at least 60 % of the load."
            ),
        ),
        sources=(GB_50736_PANEL,),
        related=(
            "mechanical/N-7001",
            "mechanical/N-7002",
            "mechanical/N-2008",
            "mechanical/N-5004",
        ),
        formula=_formula,
    )
)

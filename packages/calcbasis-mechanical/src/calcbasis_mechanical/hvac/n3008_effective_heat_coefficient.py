"""mechanical/N-3008 — effective heat coefficient and outlet temperature."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50019_NATURAL

CALC_ID = "mechanical/N-3008"


def _formula(v, ctx):
    heights = ((2.0, 1.0), (4.0, 0.85), (6.0, 0.75), (8.0, 0.65), (10.0, 0.6), (12.0, 0.55), (14.0, 0.5))
    shares = (
        (0.40, 1.00),
        (0.45, 1.03),
        (0.50, 1.07),
        (0.55, 1.12),
        (0.60, 1.18),
        (0.65, 1.30),
        (0.70, 1.45),
    )

    def _read(rows, value):
        if value <= rows[0][0]:
            return rows[0][1]
        if value >= rows[-1][0]:
            return rows[-1][1]
        for (x0, y0), (x1, y1) in zip(rows, rows[1:], strict=False):
            if value <= x1:
                return y0 + (y1 - y0) * (value - x0) / (x1 - x0)
        return rows[-1][1]

    height_factor = _read(heights, v["source_height"])
    radiant_factor = _read(shares, v["radiant_share"])
    coefficient = v["plan_factor"] * height_factor * radiant_factor
    out = {
        "plan_factor_used": v["plan_factor"],
        "height_factor": height_factor,
        "radiant_factor": radiant_factor,
        "effective_coefficient": coefficient,
    }
    if v["radiant_share"] > 0.70:
        ctx.warn(
            "share_above_table",
            "The radiant share is above the 0.70 that table H.0.3-2 ends at, so the last line of the table was used.",
        )
    if v["source_height"] > 14.0:
        ctx.warn(
            "height_above_table",
            "The sources sit above the 14 m that table H.0.3-1 ends at, so the last line of the table was used.",
        )
    room = v["indoor_temperature"]
    if room is not None and v["height"] is not None and v["gradient"] is not None:
        rise = v["gradient"] * (v["height"] - 2.0)
        out["rise_above_room"] = rise
        out["exhaust_by_gradient"] = room + rise
        if v["height"] < 5.0 or v["height"] > 15.0:
            ctx.warn(
                "height_outside_table",
                "Table H.0.2 covers workshops of 5 m to 15 m, so the gradient handed in lies outside it.",
            )
    if room is not None and v["supply_temperature"] is not None:
        out["exhaust_by_coefficient"] = v["supply_temperature"] + (room - v["supply_temperature"]) / coefficient
    return out


register(
    Calculation(
        id=CALC_ID,
        name=(
            "Effective heat coefficient of a hot workshop and the temperature of the air at the outlet (GB 50019 "
            "annex H)"
        ),
        version="1.0.0",
        summary=(
            "Effective heat coefficient of a hot workshop and the temperature its air reaches at the outlet, "
            "after clauses H.0.2 and H.0.3 of GB 50019: the coefficient is the product of three factors, for the "
            "share of the floor the sources take, for the height they sit at and for the part of their heat that "
            "is radiation, and the outlet temperature follows either from the gradient of the room or from the "
            "coefficient itself."
        ),
        keywords=(
            "effective heat coefficient",
            "exhaust air temperature of a hot shop",
            "temperature gradient of a workshop",
            "heat source height factor",
            "radiant share factor",
            "有效热量系数",
            "排风温度",
            "温度梯度",
            "热源高度系数",
            "辐射散热比例",
        ),
        inputs=(
            Param(
                "plan_factor",
                "Factor m1 of figure H.0.3, read off against the share of the floor the heat sources take. The figure runs from about 0.05 where they take almost none of it to 1.0 at a share of 0.7.",
                unit="1",
                symbol="m_1",
                hard_min=0.01,
                hard_max=1.0,
            ),
            Param(
                "source_height",
                "Height the heat sources sit at, for the factor m2 of table H.0.3-1.",
                unit="m",
                symbol="h_s",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=40.0,
            ),
            Param(
                "radiant_share",
                "Share of the heat of the sources that leaves them as radiation, for the factor m3 of table H.0.3-2. The table runs from 0.40 to 0.70.",
                unit="1",
                symbol="Q_r",
                hard_min=0.0,
                hard_max=1.0,
                default=0.4,
                default_reason="the first line of table H.0.3-2",
            ),
            Param(
                "indoor_temperature",
                "Design temperature of the work place.",
                unit="degC",
                symbol="t_n",
                hard_min=-10.0,
                hard_max=60.0,
                required=False,
            ),
            Param(
                "height",
                "Height of the workshop, from the floor to the middle of the outlet.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=60.0,
                required=False,
            ),
            Param(
                "gradient",
                "Temperature gradient of table H.0.2, in K for each m of height. The table runs from 0.2 to 1.5 and goes by the heat the room gives off for each m³ and by its height. It holds only up to 116 W per m³.",
                unit="K/m",
                symbol="Δt_H",
                hard_min=0.1,
                hard_max=2.0,
                required=False,
            ),
            Param(
                "supply_temperature",
                "Temperature of the air that comes in, for the second way of clause H.0.2.",
                unit="degC",
                symbol="t_wf",
                hard_min=-40.0,
                hard_max=45.0,
                required=False,
            ),
        ),
        outputs=(
            Output("plan_factor_used", "Factor m1 the calculation worked with.", "1", "m_1"),
            Output("height_factor", "Factor m2 for the height of the sources.", "1", "m_2"),
            Output("radiant_factor", "Factor m3 for the radiation of the sources.", "1", "m_3"),
            Output("effective_coefficient", "Effective heat coefficient, the three of them multiplied.", "1", "m"),
            Output(
                "exhaust_by_gradient",
                "Temperature at the outlet worked out from the gradient of the room.",
                "degC",
                "t_pg",
            ),
            Output(
                "exhaust_by_coefficient",
                "Temperature at the outlet worked out from the effective heat coefficient.",
                "degC",
                "t_pm",
            ),
            Output("rise_above_room", "How far the outlet is above the work place, by the gradient.", "K", "Δt_p"),
        ),
        formulas=(
            "m = m_1·m_2·m_3",
            "t_p = t_n + Δt_H·(H − 2)",
            "t_p = t_wf + (t_n − t_wf)/m",
        ),
        assumptions=(
            (
                "The heat of the sources rises in a plume and the room is in a steady state, which is what annex H "
                "takes."
            ),
            (
                "The gradient of table H.0.2 is counted from 2 m above the floor, which is the height of the work "
                "place in clause H.0.2-1."
            ),
            (
                "The factors of tables H.0.3-1 and H.0.3-2 are read between their lines where the height or the share "
                "falls in between."
            ),
        ),
        limitations=(
            (
                "Table H.0.2 holds only where the room gives off no more than 116 W for each m³ and the workshop is 5 "
                "m to 15 m tall. Outside that the gradient has to come from a measurement."
            ),
            (
                "Figure H.0.3 is a curve, so the factor m1 has to be read off it and handed in. The standard prints "
                "no formula for it."
            ),
            (
                "The effective heat coefficient is for a hot workshop with its sources near the floor. A source high "
                "up heats the roof rather than the work place, which is what the small values of m2 stand for."
            ),
            "The air the workshop moves follows from this coefficient with mechanical/N-3007.",
        ),
        sources=(GB_50019_NATURAL,),
        related=(
            "mechanical/N-3007",
            "mechanical/N-3001",
            "mechanical/N-3003",
            "mechanical/N-3006",
        ),
        formula=_formula,
    )
)

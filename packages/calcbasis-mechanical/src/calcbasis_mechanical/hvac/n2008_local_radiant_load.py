"""mechanical/N-2008 — load of a floor that heats part of a room."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import JGJ_142_LOADS

CALC_ID = "mechanical/N-2008"


def _formula(v, ctx):
    ratio = v["heated_area"] / v["room_area"]
    if ratio > 1.0:
        raise CalcError(
            "out_of_scope",
            "The heated floor is larger than the room.",
            hint="Give the heated area as a part of the floor area of the room.",
        )
    points = ((0.20, 0.30), (0.25, 0.38), (0.40, 0.54), (0.55, 0.72), (0.75, 1.0))
    if ratio <= points[0][0]:
        factor = points[0][1]
    elif ratio >= points[-1][0]:
        factor = 1.0
    else:
        factor = points[-1][1]
        for index in range(len(points) - 1):
            (x0, y0), (x1, y1) = points[index], points[index + 1]
            if x0 <= ratio <= x1:
                factor = y0 + (y1 - y0) * (ratio - x0) / (x1 - x0)
                break
    local = factor * v["whole_room_load"]
    height = v["height"]
    addition = min(0.01 * (height - 4.0), 0.08) if height > 4.0 else 0.0
    design = local * (1.0 + addition)
    if ratio >= 0.75:
        ctx.warn(
            "whole_room",
            "Three quarters or more of the room are heated, so the explanation asks for the load of the whole room.",
        )
    out = {
        "area_ratio": ratio,
        "factor": factor,
        "local_load": local,
        "height_addition": addition,
        "design_load": design,
        "load_per_heated_area": design / v["heated_area"],
    }
    if v["convective_temperature"] is not None:
        out["radiant_temperature"] = v["convective_temperature"] - 2.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat load of radiant floor heating that covers only part of a room, with the addition for height",
        version="1.0.0",
        summary=(
            "Heat load of a radiant floor that heats part of a room after clause 3.3.3 of JGJ 142: the load of "
            "heating the whole room multiplied by the factor that belongs to the share of the floor that is "
            "heated, with the addition for a room higher than 4 m of clause 3.3.6 and the design temperature that "
            "clause 3.3.2 allows to be 2 °C lower."
        ),
        keywords=(
            "local radiant heating",
            "partly heated floor",
            "factor of table 3.3.3",
            "addition for height of a radiant room",
            "design temperature of a radiant room",
            "局部辐射供暖",
            "局部供暖热负荷",
            "计算系数",
            "高度附加率",
            "辐射供暖设计温度",
        ),
        inputs=(
            Param(
                "whole_room_load",
                "Heat loss of the room when the whole of it is heated by the floor, before the additions.",
                unit="W",
                symbol="Q_q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "heated_area",
                "Area of the floor that carries the pipes or the cable.",
                unit="m**2",
                symbol="A_h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "room_area",
                "Floor area of the whole room.",
                unit="m**2",
                symbol="A_r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "height",
                "Height of the room. Above 4 m, 1 % is added for every metre, up to 8 %.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=30.0,
                default=3.0,
                default_reason="a usual room, with no addition",
            ),
            Param(
                "convective_temperature",
                "Design temperature of the room with convective heating, to report the temperature a radiant floor may be designed for.",
                unit="degC",
                symbol="t_c",
                hard_min=5.0,
                hard_max=30.0,
                required=False,
            ),
        ),
        outputs=(
            Output("area_ratio", "Share of the room that is heated.", "1", "K"),
            Output("factor", "Factor of table 3.3.3 for that share.", "1", "k"),
            Output("local_load", "Load of the local system, before the addition for height.", "W", "Q_l"),
            Output("height_addition", "Addition for the height of the room.", "1", "β_h"),
            Output("design_load", "Load the local system is sized for.", "W", "Q"),
            Output("load_per_heated_area", "Design load per m² of heated floor.", "W/m**2", "q_h"),
            Output(
                "radiant_temperature",
                (
                    "Design temperature that clause 3.3.2 allows for whole floor radiant heating: 2 °C under the "
                    "convective one."
                ),
                "degC",
                "t_r",
            ),
        ),
        formulas=(
            "K = A_h/A_r",
            "k from table 3.3.3: 1 at K ≥ 0.75, 0.72 at 0.55, 0.54 at 0.40",
            "0.38 at 0.25 and 0.30 at K ≤ 0.20, with a straight line between them",
            "β_h = min(0.01·(H − 4 m)/m, 0.08) for H > 4 m",
            "Q = k·Q_q·(1 + β_h)",
        ),
        assumptions=(
            "The load of heating the whole room is worked out first, as clause 3.3.1 asks, by GB 50736.",
            (
                "Between the shares of table 3.3.3 the factor is read in a straight line, which the code does not "
                "spell out."
            ),
            (
                "The addition for height is put on the load of the local system, as clause 3.3.6 puts it on the sum "
                "of the basic loss and its additions."
            ),
        ),
        limitations=(
            (
                "The factors of table 3.3.3 are for a floor that heats the part of the room where people are. A "
                "heated strip along an outside wall of the same area does not behave the same way."
            ),
            (
                "A room deeper than 6 m should be split at 6 m from the outside wall and each part worked out on its "
                "own, which clause 3.3.4 asks and this calculation does not do."
            ),
            "The 2 °C that clause 3.3.2 allows are for whole floor radiant heating, not for a local system.",
            "Stairwells are left out of the addition for height.",
        ),
        sources=(JGJ_142_LOADS,),
        related=(
            "mechanical/N-2007",
            "mechanical/N-2001",
            "mechanical/N-7001",
            "mechanical/N-1001",
        ),
        formula=_formula,
    )
)

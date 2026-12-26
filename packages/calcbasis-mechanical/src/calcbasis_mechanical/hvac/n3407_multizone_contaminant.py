"""mechanical/N-3407 — pollutant that spreads through a few rooms."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import NIST_CONTAM

CALC_ID = "mechanical/N-3407"


def _formula(v, ctx):
    zones = v["zones"]
    paths = v["paths"]
    count = len(zones)
    for path in paths:
        if int(path["from_zone"]) > count or int(path["to_zone"]) > count:
            raise CalcError(
                "out_of_scope",
                "A flow names a room that the table of rooms does not hold.",
                hint="Number the rooms from 1 in the order of the table of rooms, and use 0 for outdoors.",
            )
        if int(path["from_zone"]) == int(path["to_zone"]):
            raise CalcError(
                "out_of_scope",
                "A flow goes from a room to itself.",
                hint="Give two different rooms for every flow, with 0 for outdoors.",
            )
    balance = [0.0] * count
    for path in paths:
        a, b = int(path["from_zone"]), int(path["to_zone"])
        if a > 0:
            balance[a - 1] -= path["flow"]
        if b > 0:
            balance[b - 1] += path["flow"]
    scale = max((path["flow"] for path in paths), default=0.0)
    if scale <= 0.0:
        raise CalcError(
            "out_of_scope",
            "No air moves, so no steady concentration exists.",
            hint="Give at least one flow that is larger than zero.",
        )
    if max(abs(x) for x in balance) > 1e-6 * scale:
        raise CalcError(
            "out_of_scope",
            "The flows do not balance: a room takes in more air than it gives out, or the other way round.",
            hint="Make the flows into each room add up to the flows out of it, for example with the pressures of mechanical/N-3406.",
        )
    matrix = [[0.0] * count for _ in range(count)]
    rhs = [0.0] * count
    for index, zone in enumerate(zones):
        matrix[index][index] -= zone["removal"] * zone["volume"]
        rhs[index] -= zone["generation"]
    for path in paths:
        a, b = int(path["from_zone"]), int(path["to_zone"])
        flow = path["flow"]
        passing = (1.0 - path["filter_efficiency"]) * flow
        if a > 0:
            matrix[a - 1][a - 1] -= flow
        if b > 0:
            if a > 0:
                matrix[b - 1][a - 1] += passing
            else:
                rhs[b - 1] -= passing * v["outdoor_level"]
    levels = _solve(matrix, rhs)
    if levels is None:
        raise CalcError(
            "out_of_scope",
            "The rooms cannot be solved: one of them has no air leaving it.",
            hint="Give every room a flow that leaves it, to another room or to outdoors.",
        )
    if min(levels) < -1e-9:
        ctx.warn("negative", "A room comes out below zero, which means the flows or the filters are not consistent.")
    out = {"highest": max(levels)}
    leaving = [0.0] * count
    for path in paths:
        a = int(path["from_zone"])
        if a > 0:
            leaving[a - 1] += path["flow"]
    exfiltration = sum(
        (1.0 - path["filter_efficiency"]) * path["flow"] * levels[int(path["from_zone"]) - 1]
        for path in paths
        if int(path["to_zone"]) == 0 and int(path["from_zone"]) > 0
    )
    for index in range(count):
        out[f"level_{index + 1}"] = levels[index]
        if index < 2:
            out[f"time_constant_{index + 1}"] = (
                zones[index]["volume"] / leaving[index] if leaving[index] > 0.0 else None
            )
    out["exfiltration"] = exfiltration
    out["generation"] = sum(z["generation"] for z in zones)
    out["removed"] = sum(z["removal"] * z["volume"] * levels[i] for i, z in enumerate(zones))
    return out


def _solve(matrix, rhs):
    size = len(matrix)
    rows = [list(matrix[i]) + [rhs[i]] for i in range(size)]
    for column in range(size):
        pivot = max(range(column, size), key=lambda r: abs(rows[r][column]))
        if abs(rows[pivot][column]) < 1e-18:
            return None
        rows[column], rows[pivot] = rows[pivot], rows[column]
        for row in range(size):
            if row == column:
                continue
            factor = rows[row][column] / rows[column][column]
            for k in range(column, size + 1):
                rows[row][k] -= factor * rows[column][k]
    return [rows[i][size] / rows[i][i] for i in range(size)]


register(
    Calculation(
        id=CALC_ID,
        name=(
            "Pollutant that spreads through up to four rooms: steady concentrations from the flows between them "
            "(CONTAM method)"
        ),
        version="1.0.0",
        summary=(
            "Concentration of a pollutant in up to four rooms that air flows between, after the dispersal model "
            "of CONTAM: every flow carries the concentration of the room it leaves, a filter in the path holds "
            "part of it back, each room makes its own and takes part of it out again, and the steady "
            "concentrations follow from the balance of the species in every room."
        ),
        keywords=(
            "multizone contaminant transport",
            "pollutant between rooms",
            "filter efficiency in a path",
            "steady concentration of a zone",
            "CONTAM contaminant model",
            "多区污染物传播",
            "房间之间污染物",
            "过滤效率",
            "稳态浓度",
            "污染物质量平衡",
        ),
        inputs=(
            Param(
                "zones",
                "Rooms, in order: the first row is room 1 and so on. At most four.",
                kind="table",
                min_rows=1,
                max_rows=4,
                fields=(
                    Param(
                        "volume", "Volume of the room.", unit="m**3", symbol="V", hard_min=0.0, hard_min_exclusive=True
                    ),
                    Param(
                        "generation",
                        "Pollutant the room itself makes.",
                        unit="mg/h",
                        symbol="G",
                        hard_min=0.0,
                        hard_max=1.0e9,
                    ),
                    Param(
                        "removal",
                        "Part of the air of the room that is cleaned of the pollutant in an hour, by settling, by sticking to surfaces or by decay.",
                        unit="1/h",
                        symbol="κ",
                        hard_min=0.0,
                        hard_max=100.0,
                        default=0.0,
                        default_reason="nothing is taken out inside the room",
                    ),
                ),
            ),
            Param(
                "paths",
                "Flows between the rooms. Each row is one flow, in the direction it goes. Room 0 is outdoors.",
                kind="table",
                min_rows=1,
                max_rows=24,
                fields=(
                    Param(
                        "from_zone",
                        "Number of the zone, counted from 1. The number 0 means outdoors.",
                        symbol="a",
                        hard_min=0.0,
                        hard_max=4.0,
                        whole=True,
                    ),
                    Param(
                        "to_zone",
                        "Number of the zone, counted from 1. The number 0 means outdoors.",
                        symbol="b",
                        hard_min=0.0,
                        hard_max=4.0,
                        whole=True,
                    ),
                    Param(
                        "flow",
                        "Air that goes this way.",
                        unit="m**3/h",
                        symbol="F",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "filter_efficiency",
                        "Part of the pollutant that a filter in the path holds back.",
                        symbol="η",
                        hard_min=0.0,
                        hard_max=1.0,
                        default=0.0,
                        default_reason="no filter in the path",
                    ),
                ),
            ),
            Param(
                "outdoor_level",
                "Concentration of the pollutant outdoors.",
                unit="mg/m**3",
                symbol="C_0",
                hard_min=0.0,
                hard_max=1.0e6,
                default=0.0,
                default_reason="clean air outdoors",
            ),
        ),
        outputs=(
            Output("level_1", "Steady concentration in room 1.", "mg/m**3", "C_1"),
            Output("level_2", "Steady concentration in room 2.", "mg/m**3", "C_2"),
            Output("level_3", "Steady concentration in room 3.", "mg/m**3", "C_3"),
            Output("level_4", "Steady concentration in room 4.", "mg/m**3", "C_4"),
            Output("highest", "Concentration of the room that has the most.", "mg/m**3", "C_x"),
            Output("time_constant_1", "Time room 1 needs to cover 63 % of the way to its steady level.", "h", "τ_1"),
            Output("time_constant_2", "Time room 2 needs for the same.", "h", "τ_2"),
            Output("exfiltration", "Pollutant that leaves the building with the air.", "mg/h", "G_o"),
            Output("generation", "Pollutant that the rooms make in all.", "mg/h", "G_t"),
            Output("removed", "Pollutant that is taken out inside the rooms.", "mg/h", "G_r"),
        ),
        formulas=(
            "into room i: Σ (1 − η)·F_j,i·C_j + G_i",
            "out of room i: Σ F_i,j·C_i + κ_i·V_i·C_i",
            "steady state: the two are equal in every room",
            "τ_i = V_i / Σ F_i,j",
        ),
        assumptions=(
            (
                "Each room is well mixed, so the air that leaves it carries the concentration of the room, which is "
                "the central assumption of the model."
            ),
            (
                "The flows are the ones that are given and they do not change while the pollutant spreads. Work them "
                "out first, with mechanical/N-3406 or by hand."
            ),
            "The pollutant is a trace: it does not change the density of the air.",
            ("Nothing reacts with anything else; only the first order removal of each room takes the pollutant out."),
        ),
        limitations=(
            (
                "Steady state only. The model of CONTAM also runs in time with an implicit step; here the time "
                "constant of each room is reported as a measure of how long that takes."
            ),
            (
                "The flows that are given have to balance for every room, or no steady state exists. The calculation "
                "checks that and refuses when they do not."
            ),
            "At most four rooms. CONTAM itself handles a whole building.",
            (
                "The generation of a room is a number that is given. Where it comes from a material or from people, "
                "work it out with mechanical/N-1207 or mechanical/N-1208 first."
            ),
        ),
        sources=(NIST_CONTAM,),
        related=(
            "mechanical/N-3406",
            "mechanical/N-1204",
            "mechanical/N-1209",
            "mechanical/N-1207",
        ),
        formula=_formula,
    )
)

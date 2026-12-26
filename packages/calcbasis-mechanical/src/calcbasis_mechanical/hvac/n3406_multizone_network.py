"""mechanical/N-3406 — air flow network of a few rooms."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import NIST_CONTAM

CALC_ID = "mechanical/N-3406"


_G = 9.80665
_R = 287.055


def _density(temperature, pressure):
    return pressure * 1000.0 / (_R * (temperature + 273.15))


def _flow(coefficient, exponent, drop):
    if drop == 0.0:
        return 0.0, coefficient * exponent * 1e-6 ** (exponent - 1.0)
    magnitude = abs(drop) ** exponent
    derivative = coefficient * exponent * abs(drop) ** (exponent - 1.0)
    return coefficient * math.copysign(magnitude, drop), derivative


def _formula(v, ctx):
    zones = v["zones"]
    paths = v["paths"]
    count = len(zones)
    bar = v["barometric_pressure"]
    densities = [_density(v["outdoor_temperature"], bar)] + [_density(z["temperature"], bar) for z in zones]
    for path in paths:
        for key in ("from_zone", "to_zone"):
            if int(path[key]) > count:
                raise CalcError(
                    "out_of_scope",
                    "A path names a room that the table of rooms does not hold.",
                    hint="Number the rooms from 1 in the order of the table of rooms, and use 0 for outdoors.",
                )
        if int(path["from_zone"]) == int(path["to_zone"]):
            raise CalcError(
                "out_of_scope",
                "A path joins a room to itself.",
                hint="Give two different rooms for every path, with 0 for outdoors.",
            )
    fixed = [z["supply"] / 3600.0 * densities[index + 1] for index, z in enumerate(zones)]

    def balances(pressures):
        total = [fixed[i] for i in range(count)]
        flows = []
        for path in paths:
            a, b = int(path["from_zone"]), int(path["to_zone"])
            height = path["height"]
            pa = (v["outdoor_pressure"] if a == 0 else pressures[a - 1]) - densities[a] * _G * height
            pb = (v["outdoor_pressure"] if b == 0 else pressures[b - 1]) - densities[b] * _G * height
            flow, slope = _flow(path["coefficient"], path["exponent"], pa - pb)
            flows.append((a, b, flow, slope))
            if a > 0:
                total[a - 1] -= flow
            if b > 0:
                total[b - 1] += flow
        return total, flows

    pressures = [0.0] * count
    residual = 0.0
    steps = 0
    while steps < 60:
        steps += 1
        total, flows = balances(pressures)
        residual = max(abs(x) for x in total)
        if residual < 1e-9:
            break
        jacobian = [[0.0] * count for _ in range(count)]
        for a, b, _flow_value, slope in flows:
            if a > 0:
                jacobian[a - 1][a - 1] -= slope
                if b > 0:
                    jacobian[a - 1][b - 1] += slope
            if b > 0:
                jacobian[b - 1][b - 1] -= slope
                if a > 0:
                    jacobian[b - 1][a - 1] += slope
        step = _solve(jacobian, total)
        if step is None:
            raise CalcError(
                "out_of_scope",
                "The network cannot be solved: a room has no path that lets air in or out.",
                hint="Give every room at least one path to another room or to outdoors.",
            )
        limit = max(abs(x) for x in step)
        scale = min(1.0, 200.0 / limit) if limit > 0.0 else 1.0
        pressures = [p - scale * s for p, s in zip(pressures, step, strict=True)]
    total, flows = balances(pressures)
    residual = max(abs(x) for x in total)
    if residual > 1e-6:
        ctx.warn(
            "not_converged", "The iteration did not bring the mass balance of every room below a millionth of a kg/s."
        )
    out = {"residual": residual, "iterations": float(steps)}
    inflow = [0.0] * count
    outdoor = 0.0
    for a, b, flow, _slope in flows:
        if flow > 0.0:
            if b > 0:
                inflow[b - 1] += flow
            if a == 0:
                outdoor += flow
        elif flow < 0.0:
            if a > 0:
                inflow[a - 1] -= flow
            if b == 0:
                outdoor -= flow
    for index in range(count):
        density = densities[index + 1]
        out[f"pressure_{index + 1}"] = pressures[index]
        out[f"inflow_{index + 1}"] = inflow[index] / density * 3600.0
        if index < 2 and zones[index]["volume"] is not None:
            out[f"changes_{index + 1}"] = inflow[index] / density * 3600.0 / zones[index]["volume"]
    out["outdoor_inflow"] = outdoor / densities[0] * 3600.0
    out["largest_flow"] = max(abs(f) for _a, _b, f, _s in flows) / densities[0] * 3600.0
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
        name="Air flow network of up to four rooms: zone pressures and the flows between them (CONTAM method)",
        version="1.0.0",
        summary=(
            "Air flow network of a building with up to four rooms after the method of CONTAM: every opening "
            "carries a power law flow driven by the pressure difference and by the stack effect, and the pressure "
            "of each room is found by Newton iteration so that the mass of air in it stays the same, which gives "
            "the flow through every path and the air each room gets."
        ),
        keywords=(
            "multizone airflow network",
            "zone pressure solution",
            "Newton Raphson airflow",
            "power law flow path",
            "CONTAM airflow model",
            "多区气流网络",
            "房间压力求解",
            "风量平衡迭代",
            "幂函数流量",
            "气流路径",
        ),
        inputs=(
            Param(
                "zones",
                "Rooms of the network, in order: the first row is room 1, the second room 2 and so on. At most four.",
                kind="table",
                min_rows=1,
                max_rows=4,
                fields=(
                    Param(
                        "temperature",
                        "Temperature of the air in the room.",
                        unit="degC",
                        symbol="t",
                        hard_min=-40.0,
                        hard_max=60.0,
                    ),
                    Param(
                        "volume",
                        "Volume of the room, for its air changes.",
                        unit="m**3",
                        symbol="V",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                        required=False,
                    ),
                    Param(
                        "supply",
                        "Air a fan blows into the room. Negative where a fan takes air out.",
                        unit="m**3/h",
                        symbol="L_f",
                        hard_min=-100000.0,
                        hard_max=100000.0,
                        default=0.0,
                        default_reason="no fan on the room",
                    ),
                ),
            ),
            Param(
                "paths",
                "Openings, cracks and doors. Each one joins two rooms, or a room and outdoors, which is room 0.",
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
                        "coefficient",
                        "Flow coefficient of the path, for the mass flow in kg/s at one pascal.",
                        unit="kg/(s*Pa**0.65)",
                        symbol="C",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "exponent",
                        "Flow exponent of the path. 0.5 for a sharp opening, about 0.65 for a crack.",
                        unit="1",
                        symbol="n",
                        hard_min=0.5,
                        hard_max=1.0,
                    ),
                    Param(
                        "height",
                        "Height of the path above the floor of the building, for the stack effect.",
                        unit="m",
                        symbol="z",
                        hard_min=-100.0,
                        hard_max=500.0,
                        default=0.0,
                        default_reason="the datum of the building",
                    ),
                ),
            ),
            Param(
                "outdoor_temperature", "Temperature outdoors.", unit="degC", symbol="t_o", hard_min=-60.0, hard_max=60.0
            ),
            Param(
                "outdoor_pressure",
                "Pressure outdoors at the datum, which every pressure is counted from. The wind on a wall can be put in here where one path leads to the windward side.",
                unit="Pa",
                symbol="P_0",
                hard_min=-5000.0,
                hard_max=10000.0,
                default=0.0,
                default_reason="the datum of the pressures",
            ),
            Param(
                "barometric_pressure",
                "Air pressure of the place, for the density of the air.",
                unit="kPa",
                symbol="p",
                hard_min=50.0,
                hard_max=110.0,
                default=101.325,
                default_reason="sea level",
            ),
        ),
        outputs=(
            Output("pressure_1", "Pressure of room 1 at the datum, against outdoors.", "Pa", "P_1"),
            Output("pressure_2", "Pressure of room 2.", "Pa", "P_2"),
            Output("pressure_3", "Pressure of room 3.", "Pa", "P_3"),
            Output("pressure_4", "Pressure of room 4.", "Pa", "P_4"),
            Output("inflow_1", "Air that comes into room 1 through the paths.", "m**3/h", "L_1"),
            Output("inflow_2", "Air that comes into room 2.", "m**3/h", "L_2"),
            Output("inflow_3", "Air that comes into room 3.", "m**3/h", "L_3"),
            Output("inflow_4", "Air that comes into room 4.", "m**3/h", "L_4"),
            Output("changes_1", "Air changes of room 1.", "1/h", "n_1"),
            Output("changes_2", "Air changes of room 2.", "1/h", "n_2"),
            Output("outdoor_inflow", "Air that comes in from outdoors through all the paths.", "m**3/h", "L_o"),
            Output("largest_flow", "Flow through the busiest path.", "m**3/h", "L_x"),
            Output("residual", "Largest mass that is left over in a room after the iteration.", "kg/s", "ε"),
            Output("iterations", "Iterations the Newton method needed.", "1", "k"),
        ),
        formulas=(
            "F = C·sign(ΔP)·|ΔP|ⁿ for every path",
            "ΔP = (P_a − ρ_a·g·z) − (P_b − ρ_b·g·z)",
            "Σ F into room i = 0 for every room (quasi steady, equation 5)",
            "{P}* = {P} − {C}, with [J]{C} = {B}: B_i = Σ F_j,i and J_ik = ∂B_i/∂P_k",
        ),
        assumptions=(
            ("The air in a room is well mixed and at one temperature, so its density is the same everywhere in it."),
            (
                "The flows are quasi steady: the air that goes into a room in a time step also comes out of it, which "
                "is equation 5 of the method."
            ),
            (
                "The pressure in a room falls with height by the weight of its own air, so the stack effect comes "
                "from the difference of the densities."
            ),
            (
                "The wind is not worked out here. Where it matters, its pressure on each wall is added to the outdoor "
                "pressure of the paths that face it."
            ),
        ),
        limitations=(
            "At most four rooms, which is what a hand check of a network needs. CONTAM itself solves thousands.",
            (
                "The Newton iteration may not reach an answer when the network is almost closed, when a path is very "
                "stiff or when the first guess is far away. The residual that is reported says how well the mass "
                "balances in the end."
            ),
            (
                "Each path gets one coefficient and one exponent, which have to come from a test, from the crack "
                "models of mechanical/N-3404 or from the leakage area of mechanical/N-3402."
            ),
            (
                "A large door with air going both ways at once is not in this model. Use the two way flow of "
                "mechanical/N-3405 for it."
            ),
            (
                "Only one wind condition and one set of temperatures is solved. For a year of weather a program like "
                "CONTAM is the right tool."
            ),
        ),
        sources=(NIST_CONTAM,),
        related=(
            "mechanical/N-3404",
            "mechanical/N-3405",
            "mechanical/N-3407",
            "mechanical/N-3403",
        ),
        formula=_formula,
    )
)

"""mechanical/H-6001 — heat loss of a supply and a return pipe side by side in the ground."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Source, register

from ._common import own, positive, scope_error, temperature

CALC_ID = "mechanical/H-6001"


TWO = own(
    "Two line sources and their images",
    "Each pipe is a line source at its axis with an equal sink above the surface. The resistance of a single pipe is exact; the effect on the other is that of the line source. The result was compared with a numerical solution of the plane problem with both pipes and their insulation.",
)
C81 = Source(
    title="CJJ/T 81-2013 Technical specification for directly buried hot-water heating pipeline in city (城镇供热直埋热水管道技术规程)",
    publisher="Ministry of Housing and Urban-Rural Development of the People's Republic of China",
    year=2013,
    license_status="method_cited",
    section="Clauses 3.1.7 and 3.2.1",
    url="https://www.yuanlin8.com/guifan/nuantong/e11f7715.html",
    note="Read for the limit of 50 °C at the outside of the insulation. Its own equations are not used.",
)
WALL = 2.0 * math.pi


def _formula(v, ctx):
    k_g, s, t_g = v["ground_conductivity"], v["spacing"], v["ground_temperature"]
    film = k_g / v["surface_coefficient"] if v["surface_coefficient"] is not None else 0.0
    k = [v["insulation_conductivity"], v["return_conductivity"] or v["insulation_conductivity"]]
    bare = [v["pipe_diameter_1"] / 1000.0, v["pipe_diameter_2"] / 1000.0]
    jacket = [v["jacket_diameter_1"] / 1000.0, v["jacket_diameter_2"] / 1000.0]
    depth = [v["depth_1"], v["depth_2"]]
    for i in range(2):
        if jacket[i] < bare[i]:
            raise scope_error(CALC_ID, f"jacket {i + 1} is smaller than its pipe.", "Check the diameters.")
        if depth[i] <= jacket[i] / 2.0:
            raise scope_error(CALC_ID, f"pipe {i + 1} is not wholly in the ground.", "Give the depth of the axis.")
    apart = math.hypot(s, depth[0] - depth[1])
    if apart <= sum(jacket) / 2.0:
        raise scope_error(CALC_ID, "the two jackets overlap.", "Check the spacing and the diameters.")
    lining = [math.log(jacket[i] / bare[i]) / (WALL * k[i]) for i in range(2)]
    own_ = [lining[i] + math.acosh(2.0 * (depth[i] + film) / jacket[i]) / (WALL * k_g) for i in range(2)]
    mutual = math.log(math.hypot(s, sum(depth) + 2.0 * film) / apart) / (WALL * k_g)
    over = [v["temperature_1"] - t_g, v["temperature_2"] - t_g]
    base = own_[0] * own_[1] - mutual**2
    if base <= 0.0:
        raise scope_error(CALC_ID, "the pipes are too close for line sources.", "Move them apart.")
    q1 = (over[0] * own_[1] - over[1] * mutual) / base
    q2 = (over[1] * own_[0] - over[0] * mutual) / base
    shell = [v["temperature_1"] - q1 * lining[0], v["temperature_2"] - q2 * lining[1]]
    if max(shell) >= 50.0:
        ctx.warn("hot_jacket", "A jacket is at 50 °C or above: CJJ/T 81 and CJJ/T 104 ask for thicker insulation.")
    if q1 * q2 < 0.0:
        ctx.warn("takes_heat", "The colder pipe takes up heat from the warmer one.")
    if apart < 0.75 * sum(jacket):
        ctx.warn("close_pipes", "The gap is under half a diameter: the line sources are an approximation here.")
    alone = over[0] / own_[0] + over[1] / own_[1]
    out = {
        "loss_1": q1,
        "loss_2": q2,
        "loss_total": q1 + q2,
        "jacket_1": shell[0],
        "jacket_2": shell[1],
        "mutual_resistance": mutual,
        "resistance_1": own_[0],
        "resistance_2": own_[1],
    }
    if over[0] * over[1] > 0.0:
        out["neighbour_saving"] = 1.0 - (q1 + q2) / alone
    if v["length"] is not None:
        out["total_power"] = (q1 + q2) * v["length"] / 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Supply and return pipe buried side by side: heat loss of both",
        version="1.0.0",
        summary=(
            "Heat loss of two insulated pipes buried side by side, such as the supply and return of a district "
            "heating line or a steam pipe with its condensate pipe, with the heat that one passes to the other "
            "and the temperature of both jackets."
        ),
        keywords=(
            "district heating pipe heat loss",
            "supply and return pipe buried heat loss",
            "twin buried pipes",
            "two buried pipes heat loss",
            "steam and condensate buried pipes",
            "jacket temperature preinsulated pipe",
            "双管直埋 散热损失",
            "供回水管 直埋 热损失",
            "直埋热水管道 保温",
            "外护管表面温度",
            "蒸汽管 凝结水管 直埋",
            "预制直埋保温管",
        ),
        inputs=(
            positive("pipe_diameter_1", "Outside diameter of the supply pipe, bare.", "mm", "d_1"),
            positive(
                "jacket_diameter_1", "Outside diameter over insulation and jacket of the supply pipe.", "mm", "D_1"
            ),
            positive("depth_1", "Depth of the axis of the supply pipe below the surface.", "m", "H_1"),
            temperature("temperature_1", "Temperature of the supply pipe.", "t_1"),
            positive("pipe_diameter_2", "Outside diameter of the return pipe, bare.", "mm", "d_2"),
            positive(
                "jacket_diameter_2", "Outside diameter over insulation and jacket of the return pipe.", "mm", "D_2"
            ),
            positive("depth_2", "Depth of the axis of the return pipe below the surface.", "m", "H_2"),
            temperature("temperature_2", "Temperature of the return pipe.", "t_2"),
            positive("spacing", "Horizontal distance between the axes.", "m", "s"),
            positive(
                "insulation_conductivity",
                "Conductivity of the insulation of the supply pipe, and of the return unless given.",
                "W/(m*K)",
                "k_1",
            ),
            positive(
                "return_conductivity",
                "Conductivity of the insulation of the return pipe, when it differs.",
                "W/(m*K)",
                "k_2",
                required=False,
            ),
            positive("ground_conductivity", "Thermal conductivity of the ground.", "W/(m*K)", "k_g"),
            temperature(
                "ground_temperature", "Undisturbed temperature of the ground at the depth of the pipes.", "t_g"
            ),
            positive(
                "surface_coefficient",
                "Surface coefficient between the ground and the air; left out, the surface of the ground keeps its temperature.",
                "W/(m**2*K)",
                "h",
                required=False,
            ),
            positive("length", "Length of the line.", "m", "L", required=False),
        ),
        outputs=(
            Output("loss_1", "Heat loss of the supply pipe per metre.", "W/m", "q_1"),
            Output("loss_2", "Heat loss of the return pipe per metre; negative when it takes up heat.", "W/m", "q_2"),
            Output("loss_total", "Heat loss of both per metre.", "W/m", "q"),
            Output("jacket_1", "Mean temperature of the jacket of the supply pipe.", "degC", "t_J1"),
            Output("jacket_2", "Mean temperature of the jacket of the return pipe.", "degC", "t_J2"),
            Output("mutual_resistance", "Resistance by which one pipe warms the other.", "m*K/W", "R_m"),
            Output("resistance_1", "Resistance of insulation and ground of the supply pipe.", "m*K/W", "R_1"),
            Output("resistance_2", "The same of the return pipe.", "m*K/W", "R_2"),
            Output(
                "neighbour_saving", "Share by which the loss of both is below that of two pipes far apart.", "1", "x_n"
            ),
            Output("total_power", "Heat loss of the line.", "kW", "Q"),
        ),
        formulas=(
            "H'_i = H_i + k_g/h",
            "R_i = ln(D_i/d_i)/(2·π·k_i) + arcosh(2·H'_i/D_i)/(2·π·k_g)",
            "R_m = ln{√[(H'_1 + H'_2)² + s²]/√[(H_1 − H_2)² + s²]}/(2·π·k_g)",
            "t_1 − t_g = q_1·R_1 + q_2·R_m, t_2 − t_g = q_1·R_m + q_2·R_2",
            "t_Ji = t_i − q_i·ln(D_i/d_i)/(2·π·k_i)",
            "q = q_1 + q_2, Q = q·L, x_n = 1 − q/[(t_1 − t_g)/R_1 + (t_2 − t_g)/R_2]",
        ),
        assumptions=(
            "Steady state; the ground is even and its conductivity constant.",
            "The steel pipe and the jacket have no resistance, and the jacket is thin.",
            "Each pipe acts on the other like a line source at its axis with its image above the surface.",
            "The film at the ground surface counts as an added layer of k_g/h.",
        ),
        limitations=(
            (
                "For the loss of a year use the mean temperatures of the year; the ground follows a change only over "
                "months."
            ),
            "Damp ground conducts two to three times better than dry ground: check the result with both.",
            (
                "With jackets that nearly touch, the line source leaves a small error; a numerical solution with a "
                "gap of 0.6 of a diameter differs by 0.5 % in the loss."
            ),
            "CJJ/T 81-2013 has its own equations, which are not reproduced here.",
        ),
        sources=(
            TWO,
            C81,
        ),
        related=(
            "mechanical/P-812",
            "mechanical/H-6003",
            "mechanical/H-6004",
            "mechanical/H-1201",
        ),
        formula=_formula,
    )
)

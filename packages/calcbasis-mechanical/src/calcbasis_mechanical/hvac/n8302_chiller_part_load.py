"""mechanical/N-8302 — part load efficiency of a chiller."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import AHRI_550_590

CALC_ID = "mechanical/N-8302"


def _formula(v, ctx):
    standard = v["rating"] == "iplv"
    water = v["cooling"] == "water"
    points = (1.0, 0.75, 0.50, 0.25)
    if standard:
        table = (29.44, 23.89, 18.33, 18.33) if water else (35.0, 26.67, 18.33, 12.78)
        conditions = table
    else:
        design = v["design_temperature"]
        floor, knee = (18.33, 0.5) if water else (12.78, 1.0 / 3.0)
        conditions = tuple(
            floor if load <= knee else floor + (design - floor) * (load - knee) / (1.0 - knee) for load in points
        )
    measured = [v["full_load"], v["three_quarter"], v["half"], v["quarter"]]
    minimum = v["minimum_capacity"]
    corrected, degradations = [], []
    for load, value in zip(points, measured, strict=True):
        if minimum > 0.0 and load < minimum:
            factor = 1.13 - 0.13 * (load / minimum)
            corrected.append(value / factor)
        else:
            factor = 1.0
            corrected.append(value)
        degradations.append(factor)
    if minimum > 0.0 and minimum > points[1]:
        ctx.warn(
            "unloads_poorly",
            "The machine cannot even hold three quarters of its capacity, so three of the four points are "
            "worked out from the cycling of equation 30 rather than measured.",
        )
    weights = (0.01, 0.42, 0.45, 0.12)
    out = {
        "part_load_value": sum(w * x for w, x in zip(weights, corrected, strict=True)),
        "full_load_condition": conditions[0],
        "three_quarter_condition": conditions[1],
        "half_condition": conditions[2],
        "quarter_condition": conditions[3],
        "three_quarter_corrected": corrected[1],
        "half_corrected": corrected[2],
        "quarter_corrected": corrected[3],
        "quarter_degradation": degradations[3],
    }
    if measured[0] > measured[2]:
        ctx.warn(
            "no_part_load_gain",
            "The machine is no better at half load than at full load, which a chiller with a working capacity "
            "control usually is.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Part load efficiency of a chiller, IPLV and NPLV, with its test conditions (AHRI 550/590)",
        version="1.0.0",
        summary=(
            "Part load efficiency of a water chilling package after clause 5.4.3 of AHRI 550/590: the efficiency "
            "measured at 100 %, 75 %, 50 % and 25 % of the rated capacity is weighted 0.01, 0.42, 0.45 and 0.12 "
            "into one figure, the standard rating takes the condenser temperatures of table 6 while the "
            "non-standard rating follows the selected full load temperature down a straight line, and a machine "
            "that cannot unload to a point has its measured efficiency corrected with the degradation factor of "
            "the cycling it then does."
        ),
        keywords=(
            "part load efficiency of a chiller",
            "integrated part load value",
            "non-standard part load value",
            "chiller degradation factor",
            "condenser entering temperature at part load",
            "冷水机组部分负荷性能",
            "综合部分负荷性能系数",
            "非标准工况部分负荷",
            "冷凝器进水温度",
            "冷水机组循环修正",
        ),
        inputs=(
            Param(
                "rating",
                "Which rating is wanted. The integrated value is run at the conditions of table 6; the non-standard value starts from a full load condenser temperature of the designer and follows the straight line of the standard down.",
                kind="choice",
                choices=["iplv", "nplv"],
                default="iplv",
                default_reason="the integrated value at the standard rating conditions",
            ),
            Param(
                "cooling",
                "How the condenser is cooled, which sets its temperatures at the four points.",
                kind="choice",
                choices=["water", "air"],
                default="water",
                default_reason="a water cooled condenser",
            ),
            Param(
                "full_load",
                "Efficiency measured at the full load point, as the coefficient of performance or the energy efficiency ratio. Keep the same measure in all four.",
                unit="1",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=50.0,
            ),
            Param(
                "three_quarter",
                "Efficiency measured at 75 % of the rated capacity.",
                unit="1",
                symbol="B",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=50.0,
            ),
            Param(
                "half",
                "Efficiency measured at 50 % of the rated capacity.",
                unit="1",
                symbol="C",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=50.0,
            ),
            Param(
                "quarter",
                "Efficiency measured at 25 % of the rated capacity.",
                unit="1",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=50.0,
            ),
            Param(
                "design_temperature",
                "Condenser temperature the machine is selected for at full load, for a non-standard rating: the entering water temperature of a water cooled machine or the entering air temperature of an air cooled one.",
                unit="degC",
                symbol="T_100",
                hard_min=10.0,
                hard_max=60.0,
                default=29.44,
                default_reason="the 85 °F of table 6, which is the standard rating condition",
            ),
            Param(
                "minimum_capacity",
                "Smallest net capacity the machine can hold, as a share of its full load capacity. Below that share it cycles, and the points under it are corrected. Give 0 where it can unload all the way.",
                unit="1",
                symbol="x_min",
                hard_min=0.0,
                hard_max=1.0,
                default=0.0,
                default_reason="the machine unloads to every point",
            ),
        ),
        outputs=(
            Output(
                "part_load_value", "Part load efficiency, as the integrated or the non-standard value.", "1", "IPLV"
            ),
            Output("full_load_condition", "Condenser temperature at the full load point.", "degC", "T_A"),
            Output("three_quarter_condition", "Condenser temperature at the 75 % point.", "degC", "T_B"),
            Output("half_condition", "Condenser temperature at the 50 % point.", "degC", "T_C"),
            Output("quarter_condition", "Condenser temperature at the 25 % point.", "degC", "T_D"),
            Output(
                "three_quarter_corrected", "Efficiency at the 75 % point after the correction for cycling.", "1", "B_c"
            ),
            Output("half_corrected", "Efficiency at the 50 % point after the correction.", "1", "C_c"),
            Output("quarter_corrected", "Efficiency at the 25 % point after the correction.", "1", "D_c"),
            Output(
                "quarter_degradation",
                "Degradation factor at the 25 % point, 1 where the machine still unloads that far.",
                "1",
                "C_D",
            ),
        ),
        formulas=(
            "IPLV or NPLV = 0.01·A + 0.42·B + 0.45·C + 0.12·D",
            "C_D = 1.13 − 0.13·LF",
            "LF = (%Load·Q_100)/Q_min",
            "corrected efficiency = measured efficiency/C_D",
            "non-standard, water cooled: EWT 65 °F to half load, then a line up to T_100",
            "non-standard, air cooled: EDB 55 °F to a third of the load, then a line up to T_100",
        ),
        assumptions=(
            (
                "The four points are measured on the same machine with the same water flow as at full load, which is "
                "what note 3 of table 6 asks for."
            ),
            "The efficiencies handed in are already corrected for the fouling factors of the table.",
            (
                "A machine that cannot unload to a point holds its smallest step and cycles, which is what the "
                "degradation factor of equation 30 stands for."
            ),
        ),
        limitations=(
            (
                "The weights stand for the hours a chiller of a commercial building in the United States runs at each "
                "load. They are not the hours of a plant that runs flat out, and they are not the hours of another "
                "climate."
            ),
            (
                "The non-standard value only means something beside the conditions it was worked out at, which is why "
                "the standard asks for them to be reported with it."
            ),
            (
                "The standard is written in I-P units; the temperatures of table 6 are given here in degrees Celsius, "
                "rounded from 85, 75, 65, 95, 80 and 55 °F."
            ),
            (
                "The correction of equation 30 is for a machine that cycles on and off. A machine with hot gas bypass "
                "is measured as it runs instead."
            ),
            "This takes the efficiencies as measured. Running them is a test of the standard, not a calculation.",
        ),
        sources=(AHRI_550_590,),
        related=(
            "mechanical/N-8301",
            "mechanical/N-8303",
            "mechanical/N-8304",
            "mechanical/N-8001",
        ),
        formula=_formula,
    )
)

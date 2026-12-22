"""mechanical/F-4108 — setting and pilot pressure of a counterbalance valve."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import MECHANICS, pressure
from ._oil import positive

CALC_ID = "mechanical/F-4108"

REXROTH_COUNTERBALANCE = Source(
    title="Compact hydraulics catalogue: counterbalance valves, technical notes",
    publisher="Bosch Rexroth",
    license_status="method_cited",
    url="https://apps.boschrexroth.com/products/compact-hydraulics/CH-Catalog/pdf/Counterbalance.pdf",
    note="Read for the pilot pressure with the area ratio of the cylinder, the setting of at least 1.3 times the load "
    "pressure and the advice on pilot ratios. The formulas are garbled in the text of the PDF; they were derived again "
    "here from the balance of the piston and agree.",
)
DANFOSS_COUNTERBALANCE = Source(
    title="Counterbalance valves, catalogue BC332375678109",
    publisher="Danfoss",
    license_status="method_cited",
    url="https://assets.danfoss.com/documents/370519/BC332375678109en-000202.pdf",
    note="Read for the setting of 1.3 times the highest load pressure and for the effect of back pressure: times "
    "(ratio + 1) on the relief setting and times (1 + 1/ratio) on the pilot pressure.",
)


def _formula(v, ctx):
    ratio, load, back = v["pilot_ratio"], v["load_pressure"], v["back_pressure"]
    phi = v["area_ratio"]
    if v["load_side"] == "motor":
        feedback = 1.0
    elif phi is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a cylinder needs its area ratio.",
            hint="Give area_ratio, the piston area over the ring area, from mechanical/F-3001.",
        )
    else:
        feedback = 1.0 / phi if v["load_side"] == "piston_side" else phi
    setting = v["valve_setting"] if v["valve_setting"] is not None else 1.3 * load
    opening = setting + back * (1.0 + ratio)
    if setting <= load:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a valve set to {setting:g} bar does not hold a load of {load:g} bar. No result is returned.",
            hint="Set the valve to at least 1.3 times the highest load pressure.",
        )
    if setting < 1.3 * load * (1.0 - 1e-9):
        ctx.warn(
            "setting_too_low",
            f"The setting is {setting / load:.2f} times the load pressure; makers ask for at least 1.3 so that the "
            "valve closes tight again.",
        )
    pilot = (opening - load) / (ratio + feedback)
    return {
        "pilot_pressure": pilot,
        "valve_setting_used": setting,
        "load_side_pressure": load + feedback * pilot,
        "relief_opening_pressure": opening,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Counterbalance valve: setting and pilot pressure",
        version="1.0.0",
        summary=(
            "Pressure setting of a counterbalance (overcentre) valve for a load, and the pilot pressure that opens it "
            "to lower the load, with the pilot ratio of the valve, the area ratio of the cylinder and the back "
            "pressure behind the valve."
        ),
        keywords=(
            "counterbalance valve",
            "overcentre valve",
            "over-center valve",
            "pilot ratio",
            "pilot pressure",
            "load holding",
            "lowering",
            "平衡阀",
            "先导比",
            "先导压力",
            "平衡阀设定压力",
            "负载下放",
        ),
        inputs=(
            Param(
                "load_side",
                "Side that holds the load and carries the valve. piston_side: the load pushes the rod in. rod_side: "
                "the load pulls the rod out. motor: a hydraulic motor or a cylinder with equal areas.",
                kind="choice",
                choices=("piston_side", "rod_side", "motor"),
            ),
            positive("load_pressure", "Highest pressure the load makes at the valve.", "bar", "p_L"),
            Param(
                "pilot_ratio",
                "Pilot ratio of the valve: pilot area over the area on which the load pressure opens it, for example "
                "3 for 3:1.",
                symbol="R",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_max=12.0,
                range_reason="common valves have ratios from about 1.5 to 10",
            ),
            Param(
                "area_ratio",
                "Piston area over ring area of the cylinder; not needed for a motor.",
                symbol="φ",
                required=False,
                hard_min=1.0,
            ),
            positive(
                "valve_setting",
                "Relief setting of the valve; without it 1.3 times the load pressure is used.",
                "bar",
                "p_s",
                required=False,
            ),
            pressure(
                "back_pressure",
                "Pressure behind the valve while the load goes down, for valves whose spring side is not vented.",
                "p_b",
                required=False,
                default=0.0,
                default_reason="free return or a vented valve",
            ),
        ),
        outputs=(
            Output("pilot_pressure", "Pressure on the other side that starts to open the valve.", "bar", "p_x"),
            Output("valve_setting_used", "Relief setting.", "bar", "p_s"),
            Output("load_side_pressure", "Pressure on the load side while the valve opens.", "bar", "p_1"),
            Output("relief_opening_pressure", "Load pressure that opens the valve without pilot.", "bar", "p_o"),
        ),
        formulas=(
            "p_s = 1.3·p_L if no setting is given",
            "p_o = p_s + p_b·(1 + R)",
            "p_x = (p_o − p_L)/(R + a), a = 1/φ (piston_side), φ (rod_side), 1 (motor)",
            "p_1 = p_L + a·p_x",
        ),
        assumptions=(
            "The pilot line is connected to the opposite side of the cylinder, where the pilot pressure also pushes.",
            "Friction of the seals and the pressure drop of the open valve are neglected.",
        ),
        limitations=(
            "A high pilot ratio saves power with a steady load; for a load that changes, makers advise a low one, 4:1 "
            "or less, because it is more stable.",
            "The pressure for full opening is higher; take it from the curve of the valve.",
        ),
        sources=(MECHANICS, REXROTH_COUNTERBALANCE, DANFOSS_COUNTERBALANCE),
        related=("mechanical/F-4109", "mechanical/F-4110", "mechanical/F-3001"),
        formula=_formula,
    )
)

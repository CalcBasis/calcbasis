"""mechanical/F-2211 — hydraulic motor of a winch or winder."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import DISPLACEMENT_HINT, MECHANICS, efficiency
from ._oil import positive

CALC_ID = "mechanical/F-2211"

LIEBHERR = Source(
    title="Design manual: winch systems",
    publisher="Liebherr",
    license_status="method_cited",
    section="Drum speed, mean winding diameter and efficiencies",
    url="https://www-assets.liebherr.com/media/bu-media/lhbu-cot/documents/systems/"
    "liebherr-design-manual-winch-systems-product-catalogue-en-web.pdf",
    note="Read for the drum speed from rope speed and winding diameter and for the efficiency of planetary gearboxes: "
    "0.96, 0.94 and 0.92 with 2, 3 and 4 stages.",
)
PARKER_WINDER = Source(
    title="Winding technology white paper",
    publisher="Parker Hannifin",
    license_status="method_cited",
    url="https://www.parker.com/content/dam/Parker-com/Literature/Hydraulics-Group-US/"
    "MSG_DCP_windingtechnologywhitepaper.pdf",
    note="Read for the worked example of a winder: 288 lbf at a 72 in roll, 864 lbf·ft, 2000 ft/min, 106 rpm, a motor "
    "of 23.3 in³ at 2800 psi and 10.7 gpm.",
)


def _formula(v, ctx):
    d_n = v["drum_diameter"] + v["rope_diameter"] * (1.0 + 2.0 * v["layer_spacing"] * (v["layer"] - 1))
    drum = v["rope_pull"] * d_n / 2.0  # kN·mm = N·m
    motor = drum / (v["gear_ratio"] * v["gear_efficiency"])
    out = {"winding_diameter": d_n, "drum_torque": drum, "motor_torque": motor}
    d_1 = v["drum_diameter"] + v["rope_diameter"]
    out["first_layer_pull"] = v["rope_pull"] * d_n / d_1
    if v["rope_speed"] is not None:
        out["drum_speed"] = v["rope_speed"] * 1000.0 / (math.pi * d_n)
        out["motor_speed"] = out["drum_speed"] * v["gear_ratio"]
        out["rope_power"] = v["rope_pull"] * v["rope_speed"] / 60.0
    if v["displacement"] is not None:
        out["pressure_difference"] = 20.0 * math.pi * motor / (v["displacement"] * v["motor_mechanical_efficiency"])
        if v["rope_speed"] is not None:
            out["motor_flow"] = v["displacement"] * out["motor_speed"] / 1000.0 / v["motor_volumetric_efficiency"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic winch drive: drum torque, motor pressure and flow by rope layer",
        version="1.0.0",
        summary=(
            "Torque and speed of a winch drum for a rope pull and speed at a chosen rope layer, and through the gearbox "
            "the torque, speed, pressure difference and flow of the hydraulic motor. The same relations hold for "
            "winders of web, cable or hose."
        ),
        keywords=(
            "hydraulic winch",
            "winch motor",
            "drum torque",
            "line pull",
            "rope layer",
            "hoist drum",
            "winder drive",
            "液压绞车",
            "卷扬马达",
            "卷筒扭矩",
            "绳拉力",
            "钢丝绳层数",
            "卷扬驱动",
        ),
        inputs=(
            positive("rope_pull", "Pull in the rope at the drum.", "kN", "F"),
            positive("drum_diameter", "Diameter of the bare drum.", "mm", "D"),
            positive("rope_diameter", "Diameter of the rope.", "mm", "d"),
            Param(
                "layer",
                "Rope layer that leaves the drum: 1 on the bare drum.",
                symbol="z",
                required=False,
                default=1,
                default_reason="first layer",
                hard_min=1.0,
                soft_max=10.0,
                range_reason="winches usually carry up to about 7 layers",
                whole=True,
            ),
            Param(
                "layer_spacing",
                "Height of a further layer over the rope diameter: 1 when the ropes lie on top of each other, 0.866 "
                "when they lie in the grooves of the layer below.",
                symbol="k",
                required=False,
                default=1.0,
                default_reason="ropes on top of each other, which gives the larger torque",
                hard_min=0.5,
                hard_max=1.0,
            ),
            Param(
                "gear_ratio",
                "Motor speed over drum speed.",
                symbol="i",
                required=False,
                default=1.0,
                default_reason="motor directly on the drum",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            efficiency(
                "gear_efficiency",
                "Efficiency of the gearbox and the drum bearings.",
                "η_G",
                required=False,
                default=1.0,
                default_reason="no gearbox; Liebherr gives 0.96, 0.94 and 0.92 for 2, 3 and 4 planetary stages",
            ),
            positive("rope_speed", "Speed of the rope.", "m/min", "v", required=False),
            positive(
                "displacement",
                f"Displacement of the motor per revolution. {DISPLACEMENT_HINT}",
                "cm**3/rev",
                "V_g",
                required=False,
            ),
            efficiency(
                "motor_mechanical_efficiency",
                "Hydraulic-mechanical efficiency of the motor.",
                "η_hm",
                required=False,
                default=1.0,
                default_reason="loss of the motor left out; take the value of the catalogue",
            ),
            efficiency(
                "motor_volumetric_efficiency",
                "Volumetric efficiency of the motor.",
                "η_v",
                required=False,
                default=1.0,
                default_reason="leakage of the motor left out; take the value of the catalogue",
            ),
        ),
        outputs=(
            Output("drum_torque", "Torque at the drum.", "N*m", "T_D"),
            Output("motor_torque", "Torque of the hydraulic motor.", "N*m", "T_M"),
            Output("pressure_difference", "Pressure difference over the motor.", "bar", "Δp"),
            Output("motor_flow", "Flow into the motor.", "L/min", "Q"),
            Output("drum_speed", "Speed of the drum.", "rpm", "n_D"),
            Output("motor_speed", "Speed of the motor.", "rpm", "n_M"),
            Output("rope_power", "Power at the rope.", "kW", "P"),
            Output("first_layer_pull", "Pull the same torque gives on the first layer.", "kN", "F_1"),
            Output("winding_diameter", "Winding diameter to the middle of the rope.", "mm", "D_z", intermediate=True),
        ),
        formulas=(
            "D_z = D + d·[1 + 2·k·(z − 1)]",
            "T_D = F·D_z/2",
            "T_M = T_D/(i·η_G)",
            "n_D = v/(π·D_z), n_M = i·n_D",
            "Δp = 2·π·T_M/(V_g·η_hm)",
            "Q = V_g·n_M/η_v",
            "P = F·v",
            "F_1 = F·D_z/(D + d)",
        ),
        assumptions=("Steady speed; the pull is the one at the drum, with the losses of the sheaves included.",),
        limitations=(
            "Starting and braking need more torque, see mechanical/F-8002. When lowering, the losses act the other way.",
            "Rope, drum and brake must also stand the higher pull on the first layer.",
            "The safety rules for hoisting loads and people are not covered.",
        ),
        sources=(LIEBHERR, PARKER_WINDER, MECHANICS),
        related=("mechanical/F-8002", "mechanical/F-2204", "mechanical/F-2202", "mechanical/F-4108"),
        formula=_formula,
    )
)

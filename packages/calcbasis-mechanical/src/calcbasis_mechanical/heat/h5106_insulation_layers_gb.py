"""mechanical/H-5106 — layers and expansion joints of insulation to GB 50264."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import positive, temperature
from ._gb50264 import STEP, gb50264, missing, rounded

CALC_ID = "mechanical/H-5106"


DIVISION = gb50264(
    "Clauses 6.2.3 to 6.2.5 and 6.2.12",
    "Read for the steps of 10 mm, the least thicknesses, two or more layers above 80 mm, the spacing and the width of "
    "the expansion joints and the movement of pipe and insulation.",
)


def _formula(v, ctx):
    least = {"rigid_foam": 20.0, "rigid": 30.0, "soft": 10.0}[v["material"]]
    whole = max(rounded(v["thickness"]), least)
    count = 1 if whole <= 80.0 else math.ceil(whole / 80.0)
    steps = round(whole / STEP)
    out = {
        "rounded_thickness": whole,
        "layers": count,
        "thickest_layer": STEP * math.ceil(steps / count),
        "thinnest_layer": STEP * (steps // count),
    }
    if v["material"] == "soft":
        if v["run"] is not None:
            ctx.warn("no_joints", "Soft insulation needs no expansion joints.")
        return out
    hot, air, skin = v["medium_temperature"], v["ambient_temperature"], v["surface_temperature"]
    if v["run"] is not None:
        out["joints"] = max(math.ceil(round(v["run"] / v["joint_spacing"], 9)) - 1, 0)
    if hot is not None:
        out["joint_width"] = 25.0 if hot >= 350.0 else 20.0
    if hot is None or air is None:
        return out
    span = v["joint_spacing"] * 1000.0
    pipe = v["pipe_expansion"] * span * (hot - air)
    out["pipe_movement"] = pipe
    if v["insulation_expansion"] is None:
        return out
    if skin is None:
        raise missing(CALC_ID, "the movement of the insulation needs surface_temperature.", "Give it.")
    between = v["interface_temperature"]
    if (between is None) != (v["outer_expansion"] is None):
        raise missing(CALC_ID, "two layers need interface_temperature and outer_expansion.", "Give both or none.")
    inner = v["insulation_expansion"] * span * ((hot + (skin if between is None else between)) / 2.0 - air)
    out["insulation_movement"], out["joint_movement"] = inner, pipe - inner
    moves = [pipe - inner]
    if between is not None:
        outer = v["outer_expansion"] * span * ((between + skin) / 2.0 - air)
        out["outer_joint_movement"] = inner - outer
        moves.append(inner - outer)
    if "joint_width" in out and min(moves) < -out["joint_width"]:
        ctx.warn("joint_closes", "The insulation grows by more than the joint is wide: set the joints closer.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Number of insulation layers and width of expansion joints (GB 50264)",
        version="1.0.0",
        summary=(
            "Division of a thickness of insulation into layers with steps of 10 mm, number of expansion joints of "
            "rigid insulation on a straight run and the movement that each joint has to take, after GB "
            "50264-2013."
        ),
        keywords=(
            "GB 50264 insulation layers",
            "number of layers insulation 80 mm",
            "insulation expansion joint width",
            "保温层分层",
            "绝热层 双层 错缝",
            "绝热层伸缩缝",
            "保温伸缩缝宽度",
            "保温厚度大于80mm分层",
            "GB 50264 6.2.4",
            "GB 50264 6.2.12",
            "硬质保温制品",
        ),
        inputs=(
            Param(
                "thickness",
                "Thickness needed.",
                unit="mm",
                symbol="δ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1000.0,
            ),
            Param(
                "material",
                "rigid_foam: hard foamed plastic; rigid: other hard products such as calcium silicate and foam glass; soft: mats and semi-rigid products.",
                kind="choice",
                choices=("rigid_foam", "rigid", "soft"),
            ),
            positive(
                "run", "Length of a straight run between fixed rings, elbows or flanges.", "m", "L_r", required=False
            ),
            Param(
                "joint_spacing",
                "Distance of the expansion joints, 3.5 to 5 m.",
                unit="m",
                symbol="L",
                hard_min=3.5,
                hard_max=5.0,
                default=3.5,
                default_reason="lower end, for high and very low temperatures",
            ),
            temperature("medium_temperature", "Temperature of the pipe.", "T_0", required=False),
            temperature(
                "ambient_temperature", "Temperature of the air in which it was insulated.", "T_a", required=False
            ),
            temperature("surface_temperature", "Temperature of the outer surface.", "T_s", required=False),
            temperature("interface_temperature", "Temperature between two layers.", "T_1", required=False),
            positive(
                "pipe_expansion",
                "Coefficient of thermal expansion of the pipe.",
                "1/K",
                "α_L0",
                default=1.2e-5,
                default_reason="carbon steel near room temperature",
            ),
            positive(
                "insulation_expansion",
                "Coefficient of thermal expansion of the insulation, or of its inner layer.",
                "1/K",
                "α_L1",
                required=False,
            ),
            positive(
                "outer_expansion", "Coefficient of thermal expansion of the outer layer.", "1/K", "α_L2", required=False
            ),
        ),
        outputs=(
            Output("rounded_thickness", "Thickness in steps of 10 mm.", "mm", "δ_r"),
            Output("layers", "Number of layers.", "1", "n_l"),
            Output("thickest_layer", "Inner layers.", "mm", "δ_i"),
            Output("thinnest_layer", "Outermost layer.", "mm", "δ_o"),
            Output("joints", "Expansion joints on the run.", "1", "n_j"),
            Output("joint_width", "Width of a joint when it is built.", "mm", "b_j"),
            Output("pipe_movement", "Growth of the pipe between two joints; negative when it shrinks.", "mm", "ΔL_0"),
            Output("insulation_movement", "Growth of the insulation or its inner layer.", "mm", "ΔL_1"),
            Output(
                "joint_movement",
                "Growth of the pipe less that of the insulation: the joint opens by this, or closes when negative.",
                "mm",
                "ΔL",
            ),
            Output("outer_joint_movement", "The same between the inner and the outer layer.", "mm", "ΔL_o"),
        ),
        formulas=(
            "δ_r = 10 mm·⌈δ/10 mm⌉, not less than 20 mm (rigid_foam) or 30 mm (rigid)",
            (
                "n_l = 1 for δ_r ≤ 80 mm, else n_l = ⌈δ_r/80 mm⌉, layers as equal as the steps allow, the thicker "
                "ones inside"
            ),
            "n_j = ⌈L_r/L⌉ − 1, b_j = 25 mm for T_0 ≥ 350 °C, else 20 mm",
            "ΔL_0 = α_L0·L·(T_0 − T_a)",
            "one layer: ΔL_1 = α_L1·L·[(T_0 + T_s)/2 − T_a]",
            "two layers: ΔL_1 = α_L1·L·[(T_0 + T_1)/2 − T_a], ΔL_2 = α_L2·L·[(T_1 + T_s)/2 − T_a]",
            "ΔL = ΔL_0 − ΔL_1, ΔL_o = ΔL_1 − ΔL_2",
        ),
        assumptions=(
            (
                "Layers are products of up to 80 mm; the code asks for two or more layers above 80 mm and leaves the "
                "number open."
            ),
            "Rings, elbows and flanges get their own joints, which are not counted here.",
        ),
        limitations=(
            "Stagger the joints: 100 to 150 mm between the layers and along the pipe.",
            "Soft products take up the movement themselves and need no expansion joints.",
            (
                "Fill the joints with a soft material that stands the temperature; above 400 °C and on cold equipment "
                "cover them with another layer."
            ),
            (
                "For two layers of different materials the split follows from the temperature between them, "
                "mechanical/H-5004."
            ),
            (
                "The code prints the means of the two layers with T_s and with a T_2 that it does not explain; the "
                "temperatures of the two faces of each layer are used here."
            ),
        ),
        sources=(DIVISION,),
        related=(
            "mechanical/H-5004",
            "mechanical/H-5107",
            "mechanical/H-5103",
            "mechanical/H-5012",
        ),
        formula=_formula,
    )
)

"""mechanical/J-7004 — bolts, dowels, lag screws and nails in shear (GB 50005)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import FACTORS, GB_SCOPE, GROUP_FACTOR, HOT, MOIST, gb50005

CALC_ID = "mechanical/J-7004"


_PARTIAL = {"bolt": (4.38, 3.63, 2.22, 1.88), "nail": (3.42, 2.83, 2.22, 1.88)}  # Table 6.2.7
_LIFE = {"5": 1.10, "25": 1.05, "50": 1.00, "100": 0.90}  # Table 4.3.9-2


def _formula(v, ctx):
    double = v["joint"] == "double"
    side, diameter, f_side = v["side_thickness"], v["diameter"], v["side_embedment"]
    ratio, thick = v["main_embedment"] / f_side, v["main_thickness"] / side
    steel = 1.647 * v["hardening"] * v["yield_strength"] / (3.0 * f_side)
    slender = steel * (diameter / side) ** 2
    # Mode III with the hinge in the main member. The standard prints 1 + 2R_e under the root, equilibrium gives
    # 2 + R_e; the smaller one is used, so the result is never above either of them.
    print_or_statics = min(1.0 + 2.0 * ratio, 2.0 + ratio)
    third = ratio / (2.0 + ratio) * (math.sqrt(2.0 * (1.0 + ratio) / ratio + print_or_statics * slender / ratio) - 1.0)
    second = None
    if double:
        first = min(ratio * thick, 2.0) / 2.0
    else:
        first = min(ratio * thick, 1.0)
        root = math.sqrt(ratio + 2.0 * ratio**2 * (1.0 + thick + thick**2) + thick**2 * ratio**3)
        second = (root - ratio * (1.0 + thick)) / (1.0 + ratio)
        inner = 2.0 * (1.0 + ratio) + (1.0 + 2.0 * ratio) * slender / (ratio * thick**2)
        third = min(third, thick * ratio / (1.0 + 2.0 * ratio) * (math.sqrt(inner) - 1.0))
    fourth = diameter / side * math.sqrt(steel * ratio / (1.0 + ratio))
    partial = _PARTIAL[v["fastener"]]
    modes = {
        number: value / factor
        for number, (value, factor) in enumerate(zip((first, second, third, fourth), partial, strict=True), 1)
        if value is not None
    }
    mode = min(modes, key=modes.get)
    reference = modes[mode] * side * diameter * f_side / 1000.0
    plane = FACTORS[v["moist"]] * FACTORS[v["hot"]] * _LIFE[v["design_life"]] * v["group_factor"] * reference
    total = plane * (2 if double else 1) * v["fasteners"]
    if v["force"] > total * (1.0 + 1e-9):
        ctx.warn("overloaded", "The joint is not strong enough.")
    return {
        "plane_capacity": plane,
        "capacity": total,
        "utilization": v["force"] / total,
        "mode": mode,
        "coefficient": modes[mode],
        "k_1": modes[1],
        "k_3": modes[3],
        "k_4": modes[4],
        "reference": reference,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Bolts, dowels, lag screws and nails in shear (GB 50005)",
        version="1.0.0",
        summary="Design shear capacity of a bolt, dowel, lag screw or nail between two or three timber members from the four yield modes.",
        keywords=(
            "bolt",
            "dowel",
            "nail",
            "lag screw",
            "yield mode",
            "single shear",
            "double shear",
            "Johansen",
            "螺栓连接",
            "钉连接",
            "销连接",
            "屈服模式",
            "单剪",
            "双剪",
            "GB 50005",
            "timber",
            "connection",
            "木结构",
            "连接",
        ),
        inputs=(
            Param(
                "joint",
                "single: two members, one shear plane. double: three members with equal outer ones, two shear planes.",
                kind="choice",
                choices=("single", "double"),
            ),
            Param(
                "fastener",
                "bolt: also a dowel or a lag screw. nail: a round nail.",
                kind="choice",
                choices=("bolt", "nail"),
                required=False,
                default="bolt",
                default_reason="bolts, dowels and lag screws",
            ),
            Param(
                "diameter",
                "Diameter of the fastener.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=25.0,
                metric_thread=True,
            ),
            Param(
                "side_thickness",
                "Thickness of the thinner member of two, or of one outer member of three.",
                unit="mm",
                symbol="t_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "main_thickness",
                "Thickness of the thicker member of two, or of the middle one. For nails and lag screws the length of the shank in it.",
                unit="mm",
                symbol="t_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "side_embedment",
                "Embedment strength of the thinner or outer member, from mechanical/J-7005.",
                unit="MPa",
                symbol="f_es",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "main_embedment",
                "Embedment strength of the thicker or middle member, from mechanical/J-7005.",
                unit="MPa",
                symbol="f_em",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "yield_strength",
                "Characteristic yield strength of the fastener.",
                unit="MPa",
                symbol="f_yk",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "hardening",
                "Factor for strain hardening. 1 for Q235 and whenever nothing better is known.",
                symbol="k_ep",
                hard_min=1.0,
                required=False,
                default=1.0,
                default_reason="steel with a clear yield point",
            ),
            Param(
                "fasteners",
                "Number of fasteners in the joint.",
                symbol="n",
                required=False,
                default=1.0,
                default_reason="one fastener",
                hard_min=1.0,
                whole=True,
            ),
            GROUP_FACTOR,
            MOIST,
            HOT,
            Param(
                "design_life",
                "Design working life in years.",
                kind="choice",
                choices=("5", "25", "50", "100"),
                required=False,
                default="50",
                default_reason="an ordinary building",
            ),
            Param(
                "force",
                "Design force on the joint. Brings the utilization.",
                unit="kN",
                symbol="F",
                required=False,
                default=0.0,
                default_reason="only the capacity is wanted",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("plane_capacity", "Design capacity of one shear plane.", "kN", "Z_d"),
            Output("capacity", "Design capacity of the joint, all planes and fasteners.", "kN", "F_u"),
            Output("utilization", "Utilization. The joint is safe up to 1.", "1", "U"),
            Output("mode", "Yield mode that governs, 1 to 4.", "1", "m"),
            Output("coefficient", "Smallest embedment factor.", "1", "k_min"),
            Output("k_1", "Factor of mode I, crushing of one member.", "1", "k_1"),
            Output("k_3", "Factor of mode III, one hinge in the fastener.", "1", "k_3"),
            Output("k_4", "Factor of mode IV, two hinges.", "1", "k_4"),
            Output("reference", "Reference capacity of one plane without the adjustments.", "kN", "Z_r"),
        ),
        formulas=(
            "Z_d = C_m·C_n·C_t·k_g·k_min·t_s·d·f_es",
            "R_e = f_em/f_es, R_t = t_m/t_s",
            "k_1 = min(R_e·R_t, 1)/γ_1 (single), min(R_e·R_t, 2)/(2·γ_1) (double)",
            "k_2 = (√(R_e + 2·R_e²·(1 + R_t + R_t²) + R_t²·R_e³) - R_e·(1 + R_t))/(γ_2·(1 + R_e)) (single)",
            "k_3m = R_t·R_e/(γ_3·(1 + 2·R_e))·(√(2·(1 + R_e) + 1.647·(1 + 2·R_e)·k_ep·f_yk·d²/(3·R_e·R_t²·f_es·t_s²)) - 1) (single)",
            "k_3s = R_e/(γ_3·(2 + R_e))·(√(2·(1 + R_e)/R_e + 1.647·c·k_ep·f_yk·d²/(3·R_e·f_es·t_s²)) - 1), c = min(1 + 2·R_e, 2 + R_e)",
            "k_4 = d/(γ_4·t_s)·√(1.647·R_e·k_ep·f_yk/(3·(1 + R_e)·f_es))",
        ),
        assumptions=(
            "The members touch, the force is at right angles to the fastener, and all distances keep to mechanical/J-7009.",
            "For the hinge in the main member the standard prints the factor 1 + 2·R_e under the root, while equilibrium gives 2 + R_e. The smaller one is used here. For equal timbers the two are the same.",
        ),
        limitations=(
            GB_SCOPE,
            "The partial factors are inside: compare the result with design forces.",
            "Lag screws must reach at least 4 diameters into the main member, without the tip.",
            "With four or more members treat each plane as a single shear joint and take the weakest (6.2.11).",
            "The group factor of Annex K is an input. Check splitting and the net section of the members on their own.",
        ),
        sources=(gb50005("6.2.5, 6.2.6, 6.2.7, Table 6.2.7", "Equations 6.2.5 to 6.2.7-10."),),
        related=(
            "mechanical/J-7005",
            "mechanical/J-7009",
            "mechanical/J-7008",
            "mechanical/J-6001",
        ),
        formula=_formula,
    )
)

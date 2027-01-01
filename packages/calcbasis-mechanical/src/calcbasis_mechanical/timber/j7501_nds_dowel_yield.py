"""mechanical/J-7501 — bolt, screw or nail in shear in wood (NDS yield limit)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NDS_JOINT_SCOPE, PSI, QUARTER_INCH, dowel_yield, missing, nds2024, scope_error

CALC_ID = "mechanical/J-7501"


def _wood(gravity: float, diameter: float, angle: float) -> float:
    """Dowel bearing strength of solid wood in MPa, Table 12.3.3 and Eq. 12.3-11."""
    if diameter < QUARTER_INCH:
        return 16600.0 * gravity**1.84 * PSI
    along = 11200.0 * gravity
    across = 6100.0 * gravity**1.45 / math.sqrt(diameter / 25.4)
    sine = math.sin(math.radians(angle)) ** 2
    return along * across / (along * sine + across * (1.0 - sine)) * PSI


def _formula(v, ctx):
    nominal, root = v["diameter"], v["root_diameter"]
    if root is not None and root > nominal:
        raise scope_error(CALC_ID, "root_diameter is larger than diameter.", "Give the nominal diameter as diameter.")
    d = nominal if root is None else root
    main_angle = 90.0 if v["end_grain"] == "yes" else v["main_angle"]
    main, side = v["main_bearing"], v["side_bearing"]
    if main is None:
        if v["main_gravity"] is None:
            raise missing(CALC_ID, "the main member needs main_gravity or main_bearing.", "Give one of them.")
        main = _wood(v["main_gravity"], nominal, main_angle)
    if side is None:
        gravity = v["main_gravity"] if v["side_gravity"] is None else v["side_gravity"]
        if gravity is None:
            raise missing(CALC_ID, "the side member needs side_gravity or side_bearing.", "Give one of them.")
        side = _wood(gravity, nominal, v["side_angle"])
    turned = 1.0 + 0.25 * max(main_angle, v["side_angle"]) / 90.0
    if d >= QUARTER_INCH:
        terms = (4.0 * turned, 3.6 * turned, 3.2 * turned)
    else:
        inches = d / 25.4
        reduction = 2.2 if inches <= 0.17 * (1.0 + 1e-9) else 10.0 * inches + 0.5
        if nominal >= QUARTER_INCH:
            reduction *= turned
        terms = (reduction, reduction, reduction)
    double = v["shear"] == "double"
    modes = dowel_yield(d, (v["main_length"], main), (v["side_length"], side), v["yield_strength"], terms, double)
    modes = {name: value / 1000.0 for name, value in modes.items()}
    return {
        "reference_value": min(value for value in modes.values() if value > 0.0),
        **modes,
        "bearing_main": main,
        "bearing_side": side,
        "reduction_term": terms[2],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Bolt, screw or nail in shear in wood (NDS yield limit)",
        version="1.0.0",
        summary="Reference lateral design value of one bolt, lag screw, wood screw or nail in single or double shear from the yield limit equations, with the bearing strength of wood at any angle to the grain.",
        keywords=(
            "yield limit equations",
            "European yield model",
            "dowel bearing strength",
            "lateral design value",
            "bolt",
            "lag screw",
            "wood screw",
            "nail",
            "single shear",
            "double shear",
            "yield mode",
            "销槽承压强度",
            "屈服模式",
            "单剪",
            "双剪",
            "螺栓",
            "方头螺钉",
            "木螺钉",
            "钉",
            "NDS",
            "NDS 2024",
            "AWC",
            "ASD",
            "LRFD",
            "wood",
            "timber",
            "美国木结构",
        ),
        inputs=(
            Param(
                "shear",
                "single: two members. double: three members, the main one in the middle.",
                kind="choice",
                choices=("single", "double"),
                required=False,
                default="single",
                default_reason="two members",
            ),
            Param(
                "diameter",
                "Nominal diameter: the unthreaded shank.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=25.4000001,
                metric_thread=True,
            ),
            Param(
                "root_diameter",
                "Diameter at the root of the thread. Give it for lag and wood screws, and for a bolt with threads over more than a quarter of its bearing length.",
                unit="mm",
                symbol="D_r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "main_length",
                "Bearing length in the main member. Screw or nail: penetration less half the tapered tip.",
                unit="mm",
                symbol="l_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "side_length",
                "Bearing length in the side member, in double shear in the thinner one.",
                unit="mm",
                symbol="l_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "main_gravity",
                "Specific gravity of the main member. Needed without main_bearing.",
                symbol="G_m",
                required=False,
                hard_min=0.31,
                hard_max=0.73,
            ),
            Param(
                "side_gravity",
                "Specific gravity of the side member. Without it the same wood as the main one.",
                symbol="G_s",
                required=False,
                hard_min=0.31,
                hard_max=0.73,
            ),
            Param(
                "main_bearing",
                "Dowel bearing strength of the main member, if it is not solid wood.",
                unit="MPa",
                symbol="F_em",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "side_bearing",
                "Dowel bearing strength of the side member, if it is not solid wood. Steel: 87000 psi for A36, 61850 psi for A653 Grade 33; leave side_angle at 0.",
                unit="MPa",
                symbol="F_es",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "main_angle",
                "Angle between the load and the grain of the main member.",
                unit="deg",
                symbol="θ_m",
                required=False,
                default=0.0,
                default_reason="load along the grain",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "side_angle",
                "Angle between the load and the grain of the side member.",
                unit="deg",
                symbol="θ_s",
                required=False,
                default=0.0,
                default_reason="load along the grain",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "end_grain",
                "yes: the fastener stands in the end grain of the main member.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="side grain",
            ),
            Param(
                "yield_strength",
                "Bending yield strength of the fastener. Bolts and lag screws from 3/8 in: 45000 psi. Common nails up to 0.142 in: 100000 psi, to 0.177 in 90000 psi, to 0.236 in 80000 psi.",
                unit="MPa",
                symbol="F_yb",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("reference_value", "Reference lateral design value: the least of the modes.", "kN", "Z"),
            Output("mode_1m", "Mode I_m: the main member is crushed.", "kN", "Z_Im"),
            Output("mode_1s", "Mode I_s: the side member is crushed.", "kN", "Z_Is"),
            Output("mode_2", "Mode II: the fastener turns. 0 in double shear, where it does not exist.", "kN", "Z_II"),
            Output(
                "mode_3m",
                "Mode III_m: one hinge, the main member is crushed. 0 in double shear, where it does not exist.",
                "kN",
                "Z_IIIm",
            ),
            Output("mode_3s", "Mode III_s: one hinge per shear plane, the side member is crushed.", "kN", "Z_IIIs"),
            Output("mode_4", "Mode IV: two hinges per shear plane.", "kN", "Z_IV"),
            Output("bearing_main", "Dowel bearing strength used for the main member.", "MPa", "F_em"),
            Output("bearing_side", "Dowel bearing strength used for the side member.", "MPa", "F_es"),
            Output("reduction_term", "Reduction term of modes III and IV.", "1", "R_d"),
        ),
        formulas=(
            "Z = min(D·l_m·F_em/R_d, D·l_s·F_es/R_d, k1·D·l_s·F_es/R_d, k2·D·l_m·F_em/((1+2·R_e)·R_d), k3·D·l_s·F_em/((2+R_e)·R_d), D²/R_d·√(2·F_em·F_yb/(3·(1+R_e))))",
            "k1 = (√(R_e + 2·R_e²·(1+R_t+R_t²) + R_t²·R_e³) - R_e·(1+R_t))/(1+R_e), R_e = F_em/F_es, R_t = l_m/l_s",
            "k2 = -1 + √(2·(1+R_e) + 2·F_yb·(1+2·R_e)·D²/(3·F_em·l_m²))",
            "k3 = -1 + √(2·(1+R_e)/R_e + 2·F_yb·(2+R_e)·D²/(3·F_em·l_s²))",
            "F_e = 11200·G along and 6100·G^1.45/√D across the grain for D ≥ 1/4 in, 16600·G^1.84 below (psi, in)",
            "F_eθ = F_e∥·F_e⊥/(F_e∥·sin² θ + F_e⊥·cos² θ)",
            "R_d = 4·K_θ (I), 3.6·K_θ (II), 3.2·K_θ (III, IV), K_θ = 1 + 0.25·θ/90°; D < 1/4 in: R_d = K_D = 2.2 up to 0.17 in, then 10·D + 0.5",
        ),
        assumptions=(
            "The members touch and the load acts at right angles to the fastener.",
            "Edge distance, end distance and spacing meet 12.5; otherwise use the geometry factor of J-7504.",
        ),
        limitations=(
            NDS_JOINT_SCOPE,
            "The value is for one fastener without adjustment factors. Fasteners in end grain also need the factor 0.67, toe-nails 0.83.",
            "The penetration must be at least 4 D for lag screws, without the tip, and 6 D for wood screws and nails.",
            "Fasteners up to 1 in. One diameter serves for bearing and bending, as in the tables of the standard.",
            "The strength of the steel plate itself and of the wood around the fasteners is not checked; see J-7506.",
        ),
        sources=(
            nds2024(
                "12.3, Tables 12.3.1A, 12.3.1B, 12.3.3, Appendix I",
                "Yield limit equations, reduction terms, dowel bearing strength and bending yield strength.",
            ),
        ),
        related=(
            "mechanical/J-7502",
            "mechanical/J-7503",
            "mechanical/J-7504",
            "mechanical/J-7506",
        ),
        formula=_formula,
    )
)

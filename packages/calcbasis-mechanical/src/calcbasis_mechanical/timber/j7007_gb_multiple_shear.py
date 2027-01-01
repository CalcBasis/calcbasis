"""mechanical/J-7007 — bolts through three uneven or more members (GB 50005)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import FACTORS, GB_SCOPE, GROUP_FACTOR, HOT, MOIST, gb50005, gb_dowel_plane

CALC_ID = "mechanical/J-7007"


_LIFE = {"5": 1.10, "25": 1.05, "50": 1.00, "100": 0.90}  # Table 4.3.9-2


def _formula(v, ctx):
    members = [(row["thickness"], row["embedment"]) for row in v["members"]]
    steel, kind = v["hardening"] * v["yield_strength"], v["fastener"]
    if len(members) == 3:
        found = [gb_dowel_plane(v["diameter"], outer, members[1], steel, kind, True) for outer in members[::2]]
    else:
        found = [
            gb_dowel_plane(v["diameter"], *sorted(pair), steel, kind, False)
            for pair in zip(members, members[1:], strict=False)
        ]
    index = min(range(len(found)), key=lambda k: found[k][0])
    reference, mode = found[index]
    plane = FACTORS[v["moist"]] * FACTORS[v["hot"]] * _LIFE[v["design_life"]] * v["group_factor"] * reference
    planes = len(members) - 1
    total = plane * planes * v["fasteners"]
    if v["force"] > total * (1.0 + 1e-9):
        ctx.warn("overloaded", "The joint is not strong enough.")
    return {
        "plane_capacity": plane,
        "weakest_plane": index + 1,
        "mode": mode,
        "planes": planes,
        "capacity": total,
        "utilization": v["force"] / total,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Bolts through three uneven or more members (GB 50005)",
        version="1.0.0",
        summary="Finds the weakest shear plane of a bolted timber joint with three unequal members or with four and more, and the capacity of the joint.",
        keywords=(
            "multiple shear",
            "unequal side members",
            "four members",
            "bolt",
            "dowel",
            "多剪面",
            "不对称连接",
            "四个构件",
            "螺栓连接",
            "剪面",
            "GB 50005",
            "timber",
            "wood",
            "木结构",
        ),
        inputs=(
            Param(
                "members",
                "The members in their order along the bolt, 3 to 9.",
                kind="table",
                fields=(
                    Param(
                        "thickness",
                        "Length of the bolt in the member.",
                        unit="mm",
                        symbol="t",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "embedment",
                        "Embedment strength of the member in the direction of the force, from mechanical/J-7005.",
                        unit="MPa",
                        symbol="f_e",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=3,
                max_rows=9,
            ),
            Param(
                "diameter",
                "Diameter of the bolts.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=25.0,
                metric_thread=True,
            ),
            Param(
                "yield_strength",
                "Characteristic yield strength of the bolt.",
                unit="MPa",
                symbol="f_yk",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "hardening",
                "Factor for strain hardening. 1 for Q235 and whenever nothing better is known.",
                symbol="k_ep",
                required=False,
                default=1.0,
                default_reason="steel with a clear yield point",
                hard_min=1.0,
            ),
            Param(
                "fastener",
                "bolt: also a dowel. nail: a round nail.",
                kind="choice",
                choices=("bolt", "nail"),
                required=False,
                default="bolt",
                default_reason="bolts and dowels",
            ),
            Param(
                "fasteners",
                "Number of fasteners.",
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
            Output("plane_capacity", "Design capacity of the weakest shear plane.", "kN", "Z_d"),
            Output("weakest_plane", "Number of the weakest plane, counted from the first member.", "1", "i"),
            Output("mode", "Yield mode there, 1 to 4.", "1", "m"),
            Output("planes", "Shear planes.", "1", "n_v"),
            Output("capacity", "Design capacity of the joint.", "kN", "F_u"),
            Output("utilization", "Utilization.", "1", "U"),
        ),
        formulas=(
            "F_u = n_v·n·Z_d, Z_d = min Z_d,i",
            "three members: n_v = 2, both planes as double shear with the weaker outer member on both sides",
            "four or more: n_v = members - 1, every plane as single shear of its two members",
            "Z_d,i = C_m·C_t·C_n·k_g·k_min·t_s·d·f_es from mechanical/J-7004",
        ),
        assumptions=(
            "The force passes from one member to the next in every plane. With the rule of the standard all planes carry as little as the weakest one.",
            "With three members of different timber both outer ones are tried and the lower result counts. For equal timber this is the thinner one, as the standard says.",
            "For four or more members each member counts with its full thickness in both of its planes.",
        ),
        limitations=(
            GB_SCOPE,
            "The partial factors are inside: compare the result with design forces.",
            "Check that the force in every single plane stays below its capacity if the members take unequal shares.",
            "Check the net section of the members and the distances: mechanical/J-7014 and mechanical/J-7009.",
        ),
        sources=(gb50005("6.2.5 to 6.2.7, 6.2.10, 6.2.11", "Rules for uneven and for four or more members."),),
        related=(
            "mechanical/J-7004",
            "mechanical/J-7005",
            "mechanical/J-7006",
            "mechanical/J-7209",
        ),
        formula=_formula,
    )
)

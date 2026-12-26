"""mechanical/J-7401 — number of nails in a timber joint (IS 2366)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import IS_DURATION, is883, is2366, whole_up

CALC_ID = "mechanical/J-7401"


def _formula(v, ctx):
    factor = (1.5 if v["shear"] == "multiple" else 1.0) * (1.2 if v["points"] == "clenched" else 1.0)
    factor *= IS_DURATION[v["duration"]]
    each, force = factor * v["nail_strength"], (1.0 + v["eccentric_increase"]) * v["force"]
    needed = max(whole_up(force / each), 2)
    nails = needed if v["nails"] is None else v["nails"]
    if nails < 2:
        ctx.warn("too_few", "The code asks for at least 2 nails in a node joint and 4 in a splice, 2 on each side.")
    if nails > 10 and v["joint"] == "lengthening":
        ctx.warn("many_nails", "Many nails: set them in more lines across the member, with few nails in each line.")
    capacity = nails * each
    if force > capacity * (1.0 + 1e-9):
        ctx.warn("overloaded", "The joint needs more nails.")
    return {
        "needed": needed,
        "utilization": force / capacity,
        "load_per_nail": each,
        "capacity": capacity,
        "factor": factor,
        "counted_force": force,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Number of nails in a timber joint (IS 2366)",
        version="1.0.0",
        summary="Nails that a timber joint needs from the permissible load of one nail, with the factors for clenched points, multiple shear and duration of load.",
        keywords=(
            "nail",
            "nailed joint",
            "nails",
            "lateral strength",
            "clenched",
            "truss joint",
            "钉连接",
            "钉数",
            "单钉容许承载力",
            "IS 2366",
            "timber",
            "India",
            "Indian standard",
            "木结构",
            "印度规范",
        ),
        inputs=(
            Param(
                "force",
                "Force in the member at this joint.",
                unit="kN",
                symbol="F",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "nail_strength",
                "Permissible load of one nail for the species, from Table 1 or 2 of IS 2366 (nails in double shear, one value for lengthening joints and one for node joints), or from tests.",
                unit="kN",
                symbol="p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "joint",
                "lengthening: splice in line with the member. node: members that meet at an angle.",
                kind="choice",
                choices=("lengthening", "node"),
                required=False,
                default="node",
                default_reason="joint of a truss",
            ),
            Param(
                "shear",
                "table: as in the table, through three members. multiple: through five members, 1.5 times as much.",
                kind="choice",
                choices=("table", "multiple"),
                required=False,
                default="table",
                default_reason="nails in double shear",
            ),
            Param(
                "points",
                "flush: cut off at the face. clenched: bent over across the grain, 20 % stronger.",
                kind="choice",
                choices=("flush", "clenched"),
                required=False,
                default="flush",
                default_reason="as in the tables",
            ),
            Param(
                "duration",
                "Shortest load in the combination. normal: continuous.",
                kind="choice",
                choices=("normal", "two_months", "seven_days", "wind_earthquake", "impact"),
                required=False,
                default="normal",
                default_reason="permanent load",
            ),
            Param(
                "eccentric_increase",
                "Rise of the force where its line misses the centre of the nails: 0.25 to 0.30.",
                symbol="e_n",
                required=False,
                default=0.0,
                default_reason="nails centred on the member",
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param(
                "nails",
                "Nails in the joint, to check. For a splice: on each side.",
                symbol="n",
                required=False,
                hard_min=1.0,
                hard_max=500.0,
                whole=True,
            ),
        ),
        outputs=(
            Output("needed", "Nails needed, on each side of a splice.", "1", "n_n"),
            Output("utilization", "Utilization. Safe up to 1.", "1", "U"),
            Output("load_per_nail", "Permissible load of one nail with its factors.", "kN", "p_d"),
            Output("capacity", "Permissible force of the joint, with the nails given or needed.", "kN", "F_p"),
            Output("factor", "All factors on the load of one nail.", "1", "K"),
            Output("counted_force", "Force with the rise for eccentric nails.", "kN", "F_e"),
        ),
        formulas=(
            "p_d = K_m·K_c·K_2·p",
            "K_m = 1.5 in multiple shear, K_c = 1.2 for clenched points",
            "F_e = (1 + e_n)·F",
            "n_n = F_e/p_d, rounded up; at least 2",
            "U = F_e/(n·p_d)",
        ),
        assumptions=(
            "The nails share the force evenly: their centre lies on the axis of the member.",
            "Spacings and distances are those of mechanical/J-7402.",
            "A nail through five members carries 1.5 times the table value, as in the example of Appendix B.",
        ),
        limitations=(
            "A code of permissible stresses: forces are working values, without load factors.",
            "IS 2366 gives no permissible load for withdrawal nor for nails through two members only. For these, enter a value from tests with the choice table.",
            "Check the members too: mechanical/J-6607 and the column checks.",
        ),
        sources=(
            is2366("5.6, Tables 1 and 2, Appendix B", "Strength of nailed joints and an example of a truss."),
            is883("6.4, Table 11", "Factor for the duration of load."),
        ),
        related=(
            "mechanical/J-7402",
            "mechanical/J-7403",
            "mechanical/J-5201",
            "mechanical/J-7506",
        ),
        formula=_formula,
    )
)

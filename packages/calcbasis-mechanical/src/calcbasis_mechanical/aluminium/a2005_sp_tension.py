"""mechanical/A-2005 — tension members to SP 128.13330."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import EPS, bad, choice, passes, positive
from ._sp128 import SP_NOTE, STRENGTH, WORKING, sp128

CALC_ID = "mechanical/A-2005"
SMALL_LOSS = 0.85
RAISE = 1.18


def _formula(v, ctx):
    gross, net = v["gross_area"], v["net_area"]
    if net > gross * (1.0 + EPS):
        raise bad("The net area is above the gross area.", "Check the two areas.")
    area = net
    if v["joint"] == "friction_bolts":
        area = gross if net >= SMALL_LOSS * gross * (1.0 - EPS) else RAISE * net
    stress = v["force"] * 1.0e3 / area
    strength = v["design_strength"] * v["working_factor"]
    use = stress / strength
    passes(ctx, use, "The member")
    return {
        "resistance": area * strength / 1.0e3,
        "utilization": use,
        "stress": stress,
        "design_area": area,
        "needed_area": v["force"] * 1.0e3 / strength,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium member in tension (Russian code SP 128)",
        version="1.0.0",
        summary=(
            "Tension that an aluminium member can carry by SP 128.13330.2016, with the net section at holes and the relief "
            "that friction bolts bring."
        ),
        keywords=(
            "SP 128.13330 aluminium tension member",
            "net section aluminium Russian code",
            "центрально растянутый элемент алюминий СП 128",
            "прочность сечения нетто алюминиевые конструкции",
            "俄标 铝合金 受拉构件",
            "俄罗斯规范 铝结构 净截面 抗拉强度",
        ),
        inputs=(
            positive("force", "Design tension.", "kN", "N"),
            positive("gross_area", "Gross area of the section.", "mm**2", "A"),
            positive("net_area", "Net area at the holes; without holes the gross area.", "mm**2", "A_n"),
            STRENGTH,
            WORKING,
            choice(
                "joint",
                "How the member is joined at the checked section: ordinary (welds, rivets, bolts) or friction_bolts "
                "(preloaded high strength bolts).",
                "ordinary",
                "friction_bolts",
                default="ordinary",
                default_reason="No relief by friction.",
            ),
        ),
        outputs=(
            Output("resistance", "Tension that the section can carry.", "kN", "N_R"),
            Output("utilization", "Stress over the design strength.", "1", "U"),
            Output("stress", "Stress in the design area.", "MPa", "σ"),
            Output("design_area", "Area that counts.", "mm**2", "A_d", intermediate=True),
            Output("needed_area", "Area that the force needs.", "mm**2", "A_req"),
        ),
        formulas=(
            "A_d = A_n (ordinary); A for A_n ≥ 0.85·A, otherwise 1.18·A_n (friction bolts)",
            "σ = N/A_d",
            "N_R = A_d·R·γ_c",
            "A_req = N/(R·γ_c)",
            "U = N/(A_d·R·γ_c)",
        ),
        assumptions=(SP_NOTE, "The force acts at the centroid of the section."),
        limitations=(
            "Metal softened by welding has a lower design strength. Check that section with its own strength.",
            "Eccentric force needs the check for tension with bending.",
        ),
        sources=(sp128("7.1.1, formula (1); 10.3.3", "Tension and the section with friction bolts."),),
        related=("mechanical/A-1008", "mechanical/A-6303", "mechanical/A-2001"),
        formula=_formula,
    )
)

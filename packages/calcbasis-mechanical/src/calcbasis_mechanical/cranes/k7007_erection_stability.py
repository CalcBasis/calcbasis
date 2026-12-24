"""mechanical/K-7007 — stability of a tower crane during erection (EN 14439 annex A)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-7007"


def _formula(v, ctx):
    levers = [(r["mass"] * GRAVITY, r["lever"]) for r in v["parts"]]
    hold = sum(w * x for w, x in levers if x > 0.0)
    own = -sum(w * x for w, x in levers if x < 0.0)
    part = v["part_mass"] * GRAVITY
    down, side = 1.16 * part * v["part_radius"], 0.1 * part * v["part_height"]
    other = v["wind_moment"] + v["motion_moment"]
    tip = own + down + side + other
    spare = hold - own - other
    most = spare / (GRAVITY * (1.16 * v["part_radius"] + 0.1 * v["part_height"]))
    out = {
        "holding_moment": hold,
        "own_tipping_moment": own,
        "part_moment": down,
        "side_moment": side,
        "tipping_moment": tip,
        "ratio": hold / tip,
        "largest_part": max(most, 0.0),
        "missing_ballast": max(tip - hold, 0.0) / (GRAVITY * v["ballast_lever"]),
    }
    if hold < tip * (1.0 - 1e-9):
        ctx.warn("not_stable", "The crane is not stable in this step. Place ballast first or lift a lighter part.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tower crane stability during erection",
        version="1.0.0",
        summary="Stability of a partly built tower crane while it lifts its next part, with the load factors for erection and dismantling of EN 14439:2006 annex A, the heaviest part it can lift and the ballast that is missing.",
        keywords=(
            "tower crane stability during erection",
            "EN 14439 annex A erection load factor 1.16",
            "tower crane stable while jib is mounted",
            "塔式起重机 安装 拆卸 稳定",
            "塔吊 安装起重臂 会不会倒",
            "塔吊 安装 配重 顺序",
        ),
        inputs=(
            Param(
                "parts",
                "Parts of the crane that already stand: base, ballast, mast, jib and others.",
                kind="table",
                min_rows=1,
                max_rows=40,
                fields=(
                    Param("mass", "Mass of the part.", unit="t", symbol="m_i", hard_min=0.0),
                    Param(
                        "lever",
                        "Its centre from the tipping line. Positive: on the side that holds. Negative: beyond the line.",
                        unit="m",
                        symbol="x_i",
                    ),
                ),
            ),
            positive("part_mass", "Mass of the part that is lifted, with slings.", "t", "m_P"),
            positive("part_radius", "This part beyond the tipping line.", "m", "R"),
            positive("part_height", "Height above the ground at which this part pulls on the crane.", "m", "h"),
            optional_zero("wind_moment", "Tipping moment of the wind allowed for erection.", "kN*m", "M_W", "no wind"),
            optional_zero("motion_moment", "Tipping moment of inertia forces from the drives.", "kN*m", "M_D", "none"),
            positive(
                "ballast_lever",
                "Place for more ballast, from the tipping line.",
                "m",
                "x_B",
                default=1.0,
                default_reason="ballast per meter of lever",
            ),
        ),
        outputs=(
            Output("ratio", "Holding moment over tipping moment. It must be 1 or more.", "1", "ν"),
            Output("holding_moment", "Moment of the parts that hold.", "kN*m", "M_h"),
            Output("tipping_moment", "Moment that tips the crane, with factors.", "kN*m", "M_k"),
            Output("own_tipping_moment", "Share of the crane parts beyond the line.", "kN*m", "M_1"),
            Output("part_moment", "Share of the lifted part, factor 1.16.", "kN*m", "M_2"),
            Output("side_moment", "Share of the sideways force, 0.1 times the weight of the part.", "kN*m", "M_3"),
            Output("largest_part", "Heaviest part for this step.", "t", "m_max"),
            Output("missing_ballast", "Ballast that is missing at its place.", "t", "m_B"),
        ),
        formulas=(
            "M_h = g·Σ m_i·x_i for x_i > 0, M_1 = −g·Σ m_i·x_i for x_i < 0",
            "M_2 = 1.16·m_P·g·R, M_3 = 0.1·m_P·g·h",
            "M_k = M_1 + M_2 + M_3 + M_W + M_D, ν = M_h/M_k",
            "m_max = (M_h − M_1 − M_W − M_D)/[g·(1.16·R + 0.1·h)]",
            "m_B = max(M_k − M_h, 0)/(g·x_B)",
        ),
        assumptions=(
            "Dead weight, wind and inertia count with a factor of 1.0, as annex A gives for this case.",
            "Ground and base are stiff, and the tipping line is the edge of the base.",
        ),
        limitations=(
            "Follows EN 14439:2006, which has been replaced. The newer edition was not read, so compare with it before use.",
            "Check every step of the erection plan, and both sides. The counter-jib alone can tip the crane backward.",
            "The load cases for work, storm and sudden release are in other rules. See the page for fixed cranes.",
            "Follow the manual of the crane maker. This page does not replace it.",
        ),
        sources=(
            Source(
                title="EN 14439:2006, Cranes: Safety: Tower cranes",
                publisher="European Committee for Standardization",
                license_status="method_cited",
                year=2006,
                section="annex A, table A.1",
                url="https://law.resource.org/pub/us/cfr/ibr/003/bs.en-14439.2006.pdf",
                note="Load factors for stability during erection and dismantling. Read in the British adoption.",
            ),
            STATICS,
        ),
        related=("mechanical/K-7002", "mechanical/K-5011", "mechanical/K-5210", "mechanical/K-7013"),
        formula=_formula,
    )
)

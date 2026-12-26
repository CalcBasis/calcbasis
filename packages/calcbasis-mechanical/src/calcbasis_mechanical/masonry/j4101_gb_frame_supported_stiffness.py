"""mechanical/J-4101 — stiffness of the storeys of a masonry building on a ground-floor frame (JGJ 248)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import gb55002, jgj248, on_line, pier_flexibility, scope_error

CALC_ID = "mechanical/J-4101"


_OPENINGS = ((0.0, 1.0), (0.1, 0.98), (0.2, 0.94), (0.3, 0.88))  # Table A.0.2
_LIMITS = {("1", "6_7"): 2.5, ("1", "8"): 2.0, ("2", "6_7"): 2.0, ("2", "8"): 1.5}  # GB 55002, 5.5.3


def _walls(rows) -> float:
    """Concrete or reinforced block walls, whose top turns: h³/(6·E·I)."""
    total = 0.0
    for row in rows or []:
        length, high, thick, modulus = row["length"], row["height"], row["thickness"] / 1000.0, row["modulus"]
        inertia = row["inertia"] or thick * length**3 / 12.0
        soft = 1.2 * high / (0.4 * modulus * length * thick) + high**3 / (6.0 * modulus * inertia)
        total += row["count"] / soft
    return total  # E in MPa and lengths in m give MN/m, which is kN/mm


def _piers(rows) -> float:
    total = 0.0
    for row in rows or []:
        ratio = row["height"] / row["length"]
        if ratio > 4.0 * (1.0 + 1e-9):
            continue
        one = row["modulus"] * row["thickness"] / 1000.0 / pier_flexibility(ratio)
        total += row["count"] * one * on_line(_OPENINGS, row["opening"])
    return total


def _formula(v, ctx):
    walls, piers, above = _walls(v["base_walls"]), _piers(v["base_piers"]), _piers(v["upper_piers"])
    base = v["frame_stiffness"] + walls + piers
    if walls + piers <= 0.0:
        raise scope_error(
            CALC_ID,
            "the frame storey has no seismic wall that counts.",
            "Such a building needs walls in both directions.",
        )
    if walls > 0.0 and piers > 0.0:
        ctx.warn("mixed_walls", "Concrete walls and masonry walls must not be used together in one direction.")
    if above <= 0.0:
        raise scope_error(CALC_ID, "no wall above counts: all are over 4 times as high as long.", "Check upper_piers.")
    ratio, limit = above / base, _LIMITS[v["frame_storeys"], v["intensity"]]
    if ratio > limit * (1.0 + 1e-9):
        ctx.warn("soft_storey", "The frame storey is too soft against the storey above. Add or lengthen walls.")
    if ratio < 1.0 - 1e-9:
        ctx.warn("stiff_base", "The frame storey is stiffer than the storey above, which moves the damage upward.")
    return {
        "ratio": ratio,
        "base_stiffness": base,
        "upper_stiffness": above,
        "limit": limit,
        "utilization": max(ratio / limit, 1.0 / ratio),
        "wall_stiffness": walls,
        "pier_stiffness": piers,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Stiffness of the storeys of a masonry building on a ground-floor frame (JGJ 248)",
        version="1.0.0",
        summary="Side stiffness of the frame storey with its seismic walls and of the masonry storey above it, and the ratio of both that the code limits.",
        keywords=(
            "storey stiffness",
            "stiffness ratio",
            "soft storey",
            "侧向刚度",
            "刚度比",
            "抗震墙",
            "过渡层",
            "frame-supported masonry",
            "ground floor frame",
            "底部框架-抗震墙",
            "底框房屋",
            "底框结构",
            "JGJ 248",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            Param("intensity", "Seismic intensity: 6_7 for 6 and 7, 8 for 8.", kind="choice", choices=("6_7", "8")),
            Param(
                "frame_storeys",
                "Storeys with a frame at the bottom.",
                kind="choice",
                choices=("1", "2"),
                required=False,
                default="1",
                default_reason="ground floor only",
            ),
            Param(
                "frame_stiffness",
                "Sum of the side stiffness of all frames of the storey, from their columns (D-value method).",
                unit="kN/mm",
                symbol="K_cf",
                hard_min=0.0,
            ),
            Param(
                "base_walls",
                "Walls of concrete or of reinforced blocks in the frame storey, in this direction.",
                kind="table",
                fields=(
                    Param(
                        "length",
                        "Length of the wall or pier.",
                        unit="m",
                        symbol="b_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "height",
                        "Height of the storey, or of the opening beside a small pier.",
                        unit="m",
                        symbol="h_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param("thickness", "Thickness.", unit="mm", symbol="t_i", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "modulus",
                        "Elastic modulus E of the wall.",
                        unit="MPa",
                        symbol="E_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "inertia",
                        "Second moment of area with the end columns. 0 takes the plain rectangle.",
                        unit="m**4",
                        symbol="I_i",
                        required=False,
                        default=0.0,
                        default_reason="rectangle",
                        hard_min=0.0,
                    ),
                    Param(
                        "count",
                        "Number of such walls.",
                        symbol="m_i",
                        required=False,
                        default=1.0,
                        default_reason="one wall",
                        hard_min=1.0,
                        whole=True,
                    ),
                ),
                min_rows=1,
                max_rows=30,
                required=False,
            ),
            Param(
                "base_piers",
                "Confined masonry walls in the frame storey, in this direction.",
                kind="table",
                fields=(
                    Param(
                        "length",
                        "Length of the wall or pier.",
                        unit="m",
                        symbol="b_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "height",
                        "Height of the storey, or of the opening beside a small pier.",
                        unit="m",
                        symbol="h_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param("thickness", "Thickness.", unit="mm", symbol="t_i", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "modulus",
                        "Elastic modulus E of the masonry.",
                        unit="MPa",
                        symbol="E_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "count",
                        "Number of such walls.",
                        symbol="m_i",
                        required=False,
                        default=1.0,
                        default_reason="one wall",
                        hard_min=1.0,
                        whole=True,
                    ),
                    Param(
                        "opening",
                        "Openings over the length of the wall, 0 to 0.3.",
                        symbol="ρ_o",
                        required=False,
                        default=0.0,
                        default_reason="no opening",
                        hard_min=0.0,
                        hard_max=0.3,
                    ),
                ),
                min_rows=1,
                max_rows=30,
                required=False,
            ),
            Param(
                "upper_piers",
                "Masonry walls of the storey above, in this direction.",
                kind="table",
                fields=(
                    Param(
                        "length",
                        "Length of the wall or pier.",
                        unit="m",
                        symbol="b_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "height",
                        "Height of the storey, or of the opening beside a small pier.",
                        unit="m",
                        symbol="h_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param("thickness", "Thickness.", unit="mm", symbol="t_i", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "modulus",
                        "Elastic modulus E of the masonry.",
                        unit="MPa",
                        symbol="E_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "count",
                        "Number of such walls.",
                        symbol="m_i",
                        required=False,
                        default=1.0,
                        default_reason="one wall",
                        hard_min=1.0,
                        whole=True,
                    ),
                    Param(
                        "opening",
                        "Openings over the length of the wall, 0 to 0.3.",
                        symbol="ρ_o",
                        required=False,
                        default=0.0,
                        default_reason="no opening",
                        hard_min=0.0,
                        hard_max=0.3,
                    ),
                ),
                min_rows=1,
                max_rows=50,
            ),
        ),
        outputs=(
            Output("ratio", "Stiffness of the storey above over that of the frame storey.", "1", "λ_K"),
            Output("base_stiffness", "Stiffness of the frame storey.", "kN/mm", "K_1"),
            Output("upper_stiffness", "Stiffness of the storey above.", "kN/mm", "K_2"),
            Output("limit", "Largest ratio.", "1", "λ_max"),
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("wall_stiffness", "Concrete and reinforced block walls of the frame storey.", "kN/mm", "K_cw"),
            Output("pier_stiffness", "Masonry walls of the frame storey.", "kN/mm", "K_b"),
        ),
        formulas=(
            "K_1 = K_cf + K_cw + K_b, λ_K = K_2/K_1, 1 ≤ λ_K ≤ λ_max",
            "concrete, reinforced blocks: K = 1/[1.2·h/(G·A) + h³/(6·E·I)], G = 0.4·E",
            "masonry, h/b < 1: K = E·A/(3·h); 1 to 4: K = E·A/[h·(3 + h²/b²)]; above 4: 0",
            "openings of 0.1, 0.2, 0.3: K·0.98, 0.94, 0.88",
            "λ_max = 2.5 (6, 7), 2.0 (8); two frame storeys: 2.0, 1.5",
        ),
        assumptions=(
            "The shear modulus is 0.4·E for all walls.",
            "Floors are stiff in their plane.",
            "Between the printed shares of openings the factor follows a straight line, from 1 without openings.",
        ),
        limitations=(
            "Follows JGJ 248-2012, Appendix A. The limits of the ratio are those of GB 55002-2021, 5.5.3.",
            "With two frame storeys enter the second one as the frame storey and the third as the storey above. The first and the second should be about equally stiff.",
            "The table for openings holds for walls with tie columns, doors up to 80 % of the height and openings at least 500 mm from the ends. Split walls with larger openings into piers.",
            "For windows lower than half of the wall the standard allows 1.1 times the factor, and it asks for 0.9 times for openings off the middle. Neither is included.",
        ),
        sources=(
            jgj248("Appendix A", "Equations A.0.1-1 to A.0.4 and Table A.0.2."),
            gb55002("5.5.3", "Largest and smallest ratio of the storey stiffness."),
        ),
        related=(
            "mechanical/J-4002",
            "mechanical/J-4003",
            "mechanical/J-4102",
        ),
        formula=_formula,
    )
)

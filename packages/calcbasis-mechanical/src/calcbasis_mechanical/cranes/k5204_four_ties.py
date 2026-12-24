"""mechanical/K-5204 — forces in the four rods of a mast tie."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import optional_zero

CALC_ID = "mechanical/K-5204"


def _solve(matrix: list[list[float]], right: list[float]) -> list[float] | None:
    """Three equations by Cramer's rule; None when the rods cannot hold the mast."""

    def det(m: list[list[float]]) -> float:
        return (
            m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1])
            - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
            + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0])
        )

    whole = det(matrix)
    if whole <= 1e-6 * matrix[0][0] * matrix[1][1] * matrix[2][2]:
        return None
    result = []
    for column in range(3):
        swapped = [[right[i] if j == column else matrix[i][j] for j in range(3)] for i in range(3)]
        result.append(det(swapped) / whole)
    return result


def _formula(v, ctx):
    rods = []
    for row in v["rods"]:
        dx, dy = row["wall_x"] - row["mast_x"], row["wall_y"] - row["mast_y"]
        size = math.hypot(dx, dy)
        if size < 1e-6:
            raise CalcError("invalid_value", f"{CALC_ID}: a rod has no length.", hint="Check its two ends.")
        line = (dx / size, dy / size, (row["mast_x"] * dy - row["mast_y"] * dx) / size)
        rods.append((line, row["area"] / size))
    matrix = [[sum(k * g[i] * g[j] for g, k in rods) for j in range(3)] for i in range(3)]
    unit = [_solve(matrix, [1.0 if i == j else 0.0 for i in range(3)]) for j in range(3)]
    if any(column is None for column in unit):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the rods meet in one point or run side by side, so they cannot hold the mast.",
            hint="Move one end so that the lines of the rods do not share one point.",
        )
    # Force of each rod for a unit force along x, along y and a unit torsion.
    parts = [tuple(-k * sum(g[i] * column[i] for i in range(3)) for column in unit) for g, k in rods]
    force, twist = v["force"], v["torsion"]
    if v["force_angle"] is not None:
        turn = math.radians(v["force_angle"])
        fx, fy = force * math.cos(turn), force * math.sin(turn)
        now = [fx * x + fy * y + twist * t for x, y, t in parts]
    else:
        now = [force * math.hypot(x, y) + twist * abs(t) for x, y, t in parts]
    size = [abs(value) for value in now]
    largest = max(size)
    rod = size.index(largest)
    out = {
        "largest_force": largest,
        "largest_rod": 1.0 + rod,
        "first_rod": now[0],
        "second_rod": now[1],
        "third_rod": now[2],
        "fourth_rod": now[3],
        "largest_stress": 10.0 * max(s / row["area"] for s, row in zip(size, v["rods"], strict=True)),
    }
    if v["force_angle"] is None:
        out["worst_angle"] = math.degrees(math.atan2(parts[rod][1], parts[rod][0])) % 180.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tower crane tie with four rods: rod forces",
        version="1.0.0",
        summary="Forces in the four rods that tie a tower crane mast to a building. The rods share the horizontal force and the torsion by their stiffness.",
        keywords=(
            "four rod wall tie tower crane",
            "statically indeterminate tie rods",
            "tower crane anchorage four struts",
            "tie rod stiffness sharing",
            "四杆附着",
            "塔吊 附着杆 超静定",
            "四根 附墙杆 内力",
        ),
        inputs=(
            Param(
                "rods",
                "Four rows, one for each rod, with both ends seen from above. The middle of the mast is the origin.",
                kind="table",
                min_rows=4,
                max_rows=4,
                fields=(
                    Param("mast_x", "End at the mast, along the wall.", unit="m", symbol="x_m"),
                    Param("mast_y", "End at the mast, toward the wall.", unit="m", symbol="y_m"),
                    Param("wall_x", "End at the building, along the wall.", unit="m", symbol="x_w"),
                    Param("wall_y", "End at the building, toward the wall.", unit="m", symbol="y_w"),
                    Param(
                        "area",
                        "Area of the rod.",
                        unit="cm**2",
                        symbol="A",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
            ),
            Param("force", "Horizontal force of the mast on this tie.", unit="kN", symbol="F", hard_min=0.0),
            optional_zero(
                "torsion", "Torsion of the mast on this tie, anticlockwise from above.", "kN*m", "T", "no torsion"
            ),
            Param(
                "force_angle",
                "Direction of the force, from along the wall toward the wall. Empty: worst case of all directions and both senses of torsion.",
                unit="deg",
                symbol="φ",
                required=False,
                hard_min=-360.0,
                hard_max=360.0,
            ),
        ),
        outputs=(
            Output("largest_force", "Largest rod force by amount.", "kN", "N_max"),
            Output("largest_rod", "Rod with this force.", "1", "i"),
            Output(
                "worst_angle", "Direction of the force that loads this rod most, or the opposite one.", "deg", "φ_w"
            ),
            Output("first_rod", "Force in rod 1. For one direction tension is positive, else the amount.", "kN", "N_1"),
            Output("second_rod", "Force in rod 2, in the same way.", "kN", "N_2"),
            Output("third_rod", "Force in rod 3, in the same way.", "kN", "N_3"),
            Output("fourth_rod", "Force in rod 4, in the same way.", "kN", "N_4"),
            Output("largest_stress", "Largest stress of a rod.", "MPa", "σ"),
        ),
        formulas=(
            "l_i = √((x_w − x_m)² + (y_w − y_m)²), a_i = (x_w − x_m)/l_i, b_i = (y_w − y_m)/l_i, c_i = x_m·b_i − y_m·a_i",
            "g_i = (a_i, b_i, c_i), k_i = A_i/l_i, K = Σ k_i·g_i·g_iᵀ",
            "N_i = −k_i·g_i·K⁻¹·(F·cos φ, F·sin φ, T) = F·(u_i·cos φ + v_i·sin φ) + T·t_i",
            "Worst case: N_i = F·√(u_i² + v_i²) + T·|t_i|, φ_w = arctan(v_i/u_i)",
            "σ = max(|N_i|/A_i)",
        ),
        assumptions=(
            "The rods are straight, lie in one level, have hinges at both ends and are of the same material.",
            "The frame around the mast and the building are stiff.",
        ),
        limitations=(
            "Rods with play or a wrong length take less than their share, and the others take more.",
            "In the worst case all rods show their own largest force. These do not act at the same time.",
            "Buckling of the rods, their pins, the anchors and the building are separate checks.",
        ),
        sources=(
            Source(
                title="Displacement method for a stiff body on elastic rods",
                license_status="own_derivation",
                note="Balance of forces with rod forces in proportion to their stretch, derived for this page.",
            ),
        ),
        related=("mechanical/K-5203", "mechanical/K-5201", "mechanical/K-2401"),
        formula=_formula,
    )
)

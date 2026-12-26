"""mechanical/J-4003 — sharing the seismic shear of a storey among masonry walls (GB/T 50011)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import SEISMIC_SCOPE, gb50011, missing, pier_flexibility, scope_error

CALC_ID = "mechanical/J-4003"


def _formula(v, ctx):
    walls, chosen = v["walls"], int(v["wall"]) - 1
    if chosen >= len(walls):
        raise scope_error(CALC_ID, f"there are only {len(walls)} rows of walls.", "Give the number of a row.")
    ratios = [row["height"] / row["length"] for row in walls]
    stiff = [
        0.0 if ratio > 4.0 * (1.0 + 1e-9) else row["factor"] * row["thickness"] / pier_flexibility(ratio)
        for row, ratio in zip(walls, ratios, strict=True)
    ]
    total = sum(row["count"] * k for row, k in zip(walls, stiff, strict=True))
    if total <= 0.0:
        raise scope_error(CALC_ID, "all piers are higher than 4 times their length.", "The storey needs longer walls.")
    by_stiffness = [k / total for k in stiff]
    loads = [row["gravity"] for row in walls]
    by_area = None
    if sum(loads) > 0.0:
        weight = sum(row["count"] * row["gravity"] for row in walls)
        by_area = [load / weight for load in loads]
    if v["floor"] == "rigid":
        shares = by_stiffness
    elif by_area is None:
        raise missing(CALC_ID, "this floor needs the gravity load of every wall.", "Fill in gravity in each row.")
    elif v["floor"] == "flexible":
        shares = by_area
    else:
        shares = [(a + b) / 2.0 for a, b in zip(by_stiffness, by_area, strict=True)]
    forces = [share * v["storey_shear"] for share in shares]
    stresses = [1000.0 * f / (1000.0 * row["length"] * row["thickness"]) for f, row in zip(forces, walls, strict=True)]
    worst = max(range(len(walls)), key=lambda i: stresses[i] * (1.0 + 1e-12 * (len(walls) - i)))
    out = {
        "force": forces[chosen],
        "share": shares[chosen],
        "stress": stresses[chosen],
        "worst_wall": worst + 1,
        "worst_stress": stresses[worst],
        "worst_force": forces[worst],
        "share_by_stiffness": by_stiffness[chosen],
    }
    if by_area is not None:
        out["share_by_area"] = by_area[chosen]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Sharing the seismic shear of a storey among masonry walls (GB/T 50011)",
        version="1.0.0",
        summary="Share of each masonry wall in the seismic shear of a storey for stiff, soft and semi-rigid floors, and the wall with the highest shear stress.",
        keywords=(
            "storey shear",
            "load distribution",
            "rigid floor",
            "semi-rigid floor",
            "tributary area",
            "shear wall",
            "楼层剪力分配",
            "刚性楼盖",
            "半刚性楼盖",
            "柔性楼盖",
            "从属面积",
            "墙段剪力",
            "masonry",
            "seismic",
            "earthquake",
            "砌体",
            "抗震",
            "地震",
        ),
        inputs=(
            Param(
                "storey_shear",
                "Design seismic shear of the storey in the direction of the walls, from mechanical/L-8101 with its load factor.",
                unit="kN",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "floor",
                "rigid: concrete floors cast in place or precast with a topping. semi_rigid: usual precast slabs. flexible: timber floor or roof.",
                kind="choice",
                choices=("rigid", "semi_rigid", "flexible"),
            ),
            Param(
                "walls",
                "Walls or piers of the storey in this direction, one row for each kind.",
                kind="table",
                fields=(
                    Param(
                        "height",
                        "Height of the storey, or of the opening beside a small pier.",
                        unit="m",
                        symbol="h_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "length", "Length of the wall.", unit="m", symbol="b_i", hard_min=0.0, hard_min_exclusive=True
                    ),
                    Param("thickness", "Thickness.", unit="mm", symbol="t_i", hard_min=0.0, hard_min_exclusive=True),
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
                        "factor",
                        "Factor for openings from mechanical/J-4002.",
                        symbol="η_i",
                        required=False,
                        default=1.0,
                        default_reason="no opening",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                        hard_max=1.0,
                    ),
                    Param(
                        "gravity",
                        "Representative gravity load of the floor area that belongs to one such wall, or that area. Needed for floors that are not rigid.",
                        symbol="G_i",
                        required=False,
                        default=0.0,
                        default_reason="not given",
                        hard_min=0.0,
                    ),
                ),
                min_rows=1,
                max_rows=50,
            ),
            Param(
                "wall",
                "Row of the wall that is wanted, counted from 1.",
                symbol="j",
                required=False,
                default=1.0,
                default_reason="the first row",
                hard_min=1.0,
                whole=True,
            ),
        ),
        outputs=(
            Output("force", "Shear in the wanted wall, for one such wall.", "kN", "V_j"),
            Output("share", "Its share of the storey shear.", "1", "s_j"),
            Output("stress", "Its mean shear stress.", "MPa", "τ_j"),
            Output("worst_wall", "Row of the wall with the highest shear stress.", "1", "j_m"),
            Output("worst_stress", "Highest mean shear stress.", "MPa", "τ_m"),
            Output("worst_force", "Shear in that wall.", "kN", "V_m"),
            Output("share_by_stiffness", "Share by stiffness.", "1", "s_K"),
            Output("share_by_area", "Share by gravity load, if it is given.", "1", "s_G"),
        ),
        formulas=(
            "K_i = η_i·t_i/(3·ρ_i) for ρ_i < 1, η_i·t_i/(ρ_i³ + 3·ρ_i) up to 4, 0 beyond; ρ_i = h_i/b_i",
            "rigid: s_j = K_j/Σ(m_i·K_i)",
            "flexible: s_j = G_j/Σ(m_i·G_i)",
            "semi-rigid: s_j = (s_K + s_G)/2",
            "V_j = s_j·V, τ_j = V_j/(b_j·t_j)",
        ),
        assumptions=(
            "All walls of the storey have the same elastic modulus.",
            "The storey does not twist. The code asks for a correction where it does.",
        ),
        limitations=(
            SEISMIC_SCOPE,
            "A wall that runs through with several piers can be entered pier by pier; small openings can go into the factor instead.",
            "For the walls along the building the floor counts as stiff in practice, since it is long in that direction.",
        ),
        sources=(gb50011("5.2.6, 7.2.3", "Rules for stiff, soft and semi-rigid floors, and the stiffness of a pier."),),
        related=(
            "mechanical/J-4002",
            "mechanical/J-4004",
            "mechanical/J-4005",
            "mechanical/J-4006",
            "mechanical/L-8101",
        ),
        formula=_formula,
    )
)

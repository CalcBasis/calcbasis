"""mechanical/R-3301 — Punching of a slab without shear steel (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ..foundations._gb import positive, punching_depth_factor, zero
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    gb50010,
)
from ._slab import (
    HEAD,
    OPENING,
    check_place,
    cut_by_opening,
    perimeter,
    punching_factors,
)

CALC_ID = "mechanical/R-3301"


def _formula(v, ctx):
    b, h, round_ = check_place(v, CALC_ID)
    h0, place = v["effective_depth"], v["place"]
    ft = CONCRETE[v["concrete"]][1]
    whole = perimeter(place, b, h, h0 / 2.0, round_)
    cut = cut_by_opening(v, b, h, h0, CALC_ID)
    around = whole - cut
    one, two = punching_factors(place, b, h, round_, h0, around)
    eta = min(one, two)
    push = v["prestress"]
    if push > 0.0 and not 1.0 <= push <= 3.5:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the mean prestress must lie between 1.0 and 3.5 MPa.",
            hint="Leave it out if it is lower.",
        )
    depth = punching_depth_factor(v["thickness"])
    capacity = (0.7 * depth * ft + 0.25 * push) * eta * around * h0 / 1000.0
    use = 100.0 * v["force"] / capacity
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "punching_exceeded",
            "The column punches through. Make the slab thicker, add a column head, or add shear steel (R-3302).",
        )
    return {
        "capacity": capacity,
        "utilization": use,
        "perimeter": around,
        "cut_length": cut,
        "shape_factor": one,
        "size_factor": two,
        "factor": eta,
        "depth_factor": depth,
        "stress": 1000.0 * v["force"] / (around * h0),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Punching of a slab without shear steel (GB/T 50010)",
        version="1.0.0",
        summary="Punching strength of a concrete slab on a column inside the slab, at an edge or at a corner, with an opening beside the column, to GB/T 50010, 6.5.1 and 6.5.2.",
        keywords=(
            "punching shear",
            "two-way shear",
            "flat slab",
            "slab column connection",
            "critical perimeter",
            "opening near column",
            "板冲切",
            "受冲切承载力",
            "临界截面周长",
            "板柱节点",
            "开洞",
            "边柱角柱冲切",
            "GB 50010",
        ),
        inputs=(
            positive(
                "force",
                "Punching force: change of the axial force in the column over the floor, less the load on the slab inside the cone. With a moment take the result of R-3303.",
                "kN",
                "F_l",
            ),
            *HEAD,
            positive("thickness", "Thickness of the slab.", "mm", "h"),
            positive("effective_depth", "Mean effective depth of the two layers of bars.", "mm", "h_0"),
            CONCRETE_GRADE,
            zero(
                "prestress",
                "Mean compression of the concrete from prestress in the two directions.",
                "MPa",
                "σ_pc",
                "a slab without prestress",
            ),
            *OPENING,
        ),
        outputs=(
            Output("capacity", "Punching strength.", "kN", "F_u"),
            Output("utilization", "Punching force over this strength.", "percent", "η_u"),
            Output("perimeter", "Perimeter at half the effective depth from the column that counts.", "mm", "u_m"),
            Output("cut_length", "Part of the perimeter that the opening takes away.", "mm", "u_c"),
            Output("factor", "Smaller one of the next two factors.", "1", "η"),
            Output("shape_factor", "Factor for the shape of the column.", "1", "η_1"),
            Output("size_factor", "Factor for the length of the perimeter.", "1", "η_2"),
            Output("depth_factor", "Factor for the thickness of the slab.", "1", "β_h"),
            Output("stress", "Shear stress on the perimeter.", "MPa", "τ"),
        ),
        formulas=(
            "F_u = (0.7·β_h·f_t + 0.25·σ_pc)·η·u_m·h_0, η_u = F_l/F_u",
            "η = min(η_1, η_2), η_1 = 0.4 + 1.2/β_s, η_2 = 0.5 + α_s·h_0/(4·u_m)",
            "β_s = long side over short side, 2 ≤ β_s ≤ 4, 2 for a circle; α_s = 40 inside, 30 at an edge, 20 at a corner",
            "inside: u_m = 2·(b_c + h_c) + 4·h_0 − u_c; circle: π·(b_c + h_0) − u_c",
            "edge: u_m = b_c + 2·h_c + 2·h_0 − u_c; corner: u_m = b_c + h_c + h_0 − u_c",
            "u_c = l_t·(c + h_0)/(c + 2·d_o) for d_o ≤ 6·h_0, l_t = l_2, or √(l_1·l_2) if l_1 > l_2; c = b_c or h_c, the larger u_c",
            "β_h = 1.0 for h ≤ 800 mm, 0.9 for h ≥ 2000 mm, linear between",
            "τ = F_l/(u_m·h_0)",
        ),
        assumptions=(
            "The slab breaks on a cone of 45° around the column.",
            "At an edge or a corner the faces of the column are flush with the edge of the slab.",
            "The opening stands in the middle in front of one face of the column.",
        ),
        limitations=(
            SCOPE,
            "A moment between slab and column raises the stress on one side: use R-3303 first.",
            "If the slab reaches past an edge column, the perimeter may run to the edge; compare it with the one of an inner column (F.0.4).",
            "With a column head check the slab at the edge of the head as well.",
            "Several openings each take away their part; add them by hand.",
            "Footings are in C-4101, rafts in C-5102.",
        ),
        sources=(
            gb50010("6.5.1, Figure 6.5.1", "Punching strength without shear steel."),
            gb50010("6.5.2, Figure 6.5.2", "Part of the perimeter that an opening takes away."),
        ),
        related=(
            "mechanical/R-3302",
            "mechanical/R-3303",
            "mechanical/R-3209",
            "mechanical/C-4101",
        ),
        formula=_formula,
    )
)

"""mechanical/J-1301 — static scheme of a masonry building: rigid, semi-rigid or elastic (GB 50003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import SCOPE, gb50003

CALC_ID = "mechanical/J-1301"


# limits in m, Table 4.2.1, and the space factor at steps of 4 m between them, Table 4.2.4
_FLOORS = {
    "concrete": (32.0, (0.33, 0.39, 0.45, 0.50, 0.55, 0.60, 0.64, 0.68, 0.71, 0.74, 0.77)),
    "purlin": (20.0, (0.35, 0.45, 0.54, 0.61, 0.68, 0.73, 0.78, 0.82)),
    "tiles": (16.0, (0.37, 0.49, 0.60, 0.68, 0.75, 0.81)),
}


def _formula(v, ctx):
    low, factors = _FLOORS[v["floor"]]
    high = low + 4.0 * (len(factors) - 1)
    s = v["wall_spacing"]
    out = {"rigid_limit": low, "elastic_limit": high}
    if s > high or v["open_end"] == "yes":
        out["scheme"] = 3.0
    elif s < low:
        out["scheme"] = 1.0
    else:
        out["scheme"] = 2.0
        step = min(int((s - low) / 4.0), len(factors) - 2)
        part = (s - low) / 4.0 - step
        out["space_factor"] = factors[step] + part * (factors[step + 1] - factors[step])
    weak = []
    if v["cross_wall_thickness"] is not None and v["cross_wall_thickness"] < 180.0:
        weak.append("it is thinner than 180 mm")
    if v["opening_share"] is not None and v["opening_share"] > 0.5:
        weak.append("the openings take more than half of its section")
    if v["cross_wall_length"] is not None and v["cross_wall_height"] is not None:
        needed = v["cross_wall_height"] * (1.0 if v["storeys"] == "one" else 0.5)
        out["wall_length_ratio"] = v["cross_wall_length"] / needed
        if out["wall_length_ratio"] < 1.0:
            weak.append("it is too short for its height")
    if weak and out["scheme"] < 3.0:
        ctx.warn(
            "cross_wall_weak",
            f"The cross wall does not meet 4.2.2: {'; '.join(weak)}. It only counts if its largest sway stays below H/4000.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Static scheme of a masonry building: rigid, semi-rigid or elastic (GB 50003)",
        version="1.0.0",
        summary="Decides from the kind of roof or floor and the spacing of the cross walls whether a masonry building counts as rigid, semi-rigid or elastic, gives the space factor for the semi-rigid scheme, and checks the cross walls.",
        keywords=(
            "static scheme",
            "rigid scheme",
            "elastic scheme",
            "cross wall spacing",
            "masonry building",
            "space factor",
            "静力计算方案",
            "刚性方案",
            "刚弹性方案",
            "弹性方案",
            "横墙间距",
            "空间性能影响系数",
            "砌体结构",
            "GB 50003",
        ),
        inputs=(
            Param(
                "floor",
                "Kind of roof or floor. concrete: cast in place, or precast and tied, or precast without purlins. purlin: precast concrete roof on purlins, light steel roof, or timber roof or floor with close boarding. tiles: timber roof or light steel roof covered with tiles.",
                kind="choice",
                choices=("concrete", "purlin", "tiles"),
            ),
            Param(
                "wall_spacing",
                "Distance between the cross walls that hold the building.",
                unit="m",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "open_end",
                "yes: the building has no gable wall, or no cross wall at an expansion joint.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="walls at both ends",
            ),
            Param(
                "cross_wall_thickness",
                "Thickness of the cross walls.",
                unit="mm",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cross_wall_length",
                "Length of a cross wall.",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cross_wall_height",
                "Total height of the cross wall.",
                unit="m",
                symbol="H",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "opening_share",
                "Share of the openings in the horizontal section of the cross wall.",
                symbol="r_o",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "storeys",
                "one or several storeys.",
                kind="choice",
                choices=("one", "several"),
                required=False,
                default="one",
                default_reason="the stricter rule for the length of the cross wall",
            ),
        ),
        outputs=(
            Output("scheme", "1: rigid, 2: semi-rigid, 3: elastic.", "1", "k_s"),
            Output("rigid_limit", "Below this spacing the scheme is rigid.", "m", "s_1"),
            Output("elastic_limit", "Above this spacing the scheme is elastic.", "m", "s_2"),
            Output(
                "space_factor", "Factor on the holding force of the plane frame in the semi-rigid scheme.", "1", "η"
            ),
            Output("wall_length_ratio", "Length of the cross wall over the length it needs.", "1", "r_L"),
        ),
        formulas=(
            "rigid for s < s_1, semi-rigid for s_1 ≤ s ≤ s_2, elastic for s > s_2",
            "s_1, s_2 = 32, 72 m (concrete), 20, 48 m (purlin), 16, 36 m (tiles)",
            "cross walls: h ≥ 180 mm, r_o ≤ 0.5, L ≥ H, with several storeys L ≥ H/2",
        ),
        assumptions=(
            "The space factor between two columns of Table 4.2.4 is interpolated in a straight line. The code does not say how to read between them.",
        ),
        limitations=(
            SCOPE,
            "A building whose top storey has fewer walls than those below is judged storey by storey (4.2.7).",
            "The sway of a cross wall that misses the rules is not calculated here.",
        ),
        sources=(gb50003("4.2.1 to 4.2.4", "Table 4.2.1 with its notes, rules for cross walls, and Table 4.2.4."),),
        related=(
            "mechanical/J-1303",
            "mechanical/J-1401",
            "mechanical/J-1403",
        ),
        formula=_formula,
    )
)

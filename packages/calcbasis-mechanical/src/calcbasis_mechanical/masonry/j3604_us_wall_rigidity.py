"""mechanical/J-3604 — masonry shear wall with openings: rigidity (US manual, 1992)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import US_SCOPE, US_STRENGTH, missing, tm5809, us_modulus, wrong

CALC_ID = "mechanical/J-3604"


def _bend(height: float, length: float, times: float) -> float:
    """Deflection in units of V/(E_m·t); times is 1 for a held and 4 for a free top."""
    ratio = height / length
    return times * ratio**3 + 3.0 * ratio


def _formula(v, ctx):
    height, length = v["height"], v["length"]
    unit = 1000.0 * v["shear"] / (us_modulus(v["masonry_strength"]) * v["equivalent_thickness"])  # mm
    solid = total = _bend(height, length, 4.0 if v["top"] == "free" else 1.0)
    out = {}
    if v["piers"]:
        strip = v["strip_height"]
        if strip is None:
            raise missing(CALC_ID, "a wall with openings needs the height of their strip.", "Give strip_height.")
        if strip > height or sum(p["length"] for p in v["piers"]) >= length:
            raise wrong(CALC_ID, "the openings do not fit into the wall.", "Check strip_height and the piers.")
        if any(p["height"] > strip * (1.0 + 1e-9) for p in v["piers"]):
            raise wrong(CALC_ID, "a pier is higher than the strip.", "Give the clear height of each pier.")
        taken = _bend(strip, length, 4.0 if v["strip_place"] == "foot" and v["top"] == "free" else 1.0)
        parts = [1.0 / _bend(p["height"], p["length"], 1.0) for p in v["piers"]]
        piers = 1.0 / sum(parts)
        total = solid - taken + piers
        out = {
            "pier_deflection": unit * piers,
            "strip_deflection": unit * taken,
            "largest_share": max(parts) * piers,
        }
    return {
        "deflection": unit * total,
        "rigidity": v["shear"] / (unit * total),
        "solid_deflection": unit * solid,
        "rigidity_share": solid / total,
        **out,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Masonry shear wall with openings: rigidity (US manual, 1992)",
        version="1.0.0",
        summary="Deflection and rigidity of a masonry shear wall, whole or with a row of openings, and the share of the shear that goes to the stiffest pier.",
        keywords=(
            "shear wall",
            "rigidity",
            "stiffness",
            "openings",
            "piers",
            "deflection",
            "剪力墙",
            "刚度",
            "开洞墙",
            "墙肢",
            "剪力分配",
            "masonry",
            "砌体结构",
            "TM 5-809-3",
            "CMU",
            "concrete block",
        ),
        inputs=(
            Param("height", "Height of the wall.", unit="m", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param("length", "Length of the wall.", unit="m", symbol="d", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "equivalent_thickness",
                "Thickness if grouted solid, otherwise the equivalent thickness, for example from mechanical/J-1112.",
                unit="mm",
                symbol="t_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            US_STRENGTH,
            Param(
                "top",
                "free: the top can turn, a single storey. held: the top cannot turn.",
                kind="choice",
                choices=("free", "held"),
                required=False,
                default="free",
                default_reason="a single storey",
            ),
            Param(
                "shear",
                "Shear force at the top of the wall.",
                unit="kN",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "strip_height",
                "Height of the strip with the openings: from the foot to the head of the lowest opening edge or between sill and head. Only with piers.",
                unit="m",
                symbol="h_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "strip_place",
                "middle: masonry above and below the openings, so the strip is held at both ends. foot: door openings down to the foot of a wall with a free top, taken like a wall held at the foot.",
                kind="choice",
                choices=("middle", "foot"),
                required=False,
                default="middle",
                default_reason="windows",
            ),
            Param(
                "piers",
                "Piers between the openings in the strip. Leave it out for a wall without openings.",
                kind="table",
                fields=(
                    Param(
                        "length", "Length of the pier.", unit="m", symbol="l_p", hard_min=0.0, hard_min_exclusive=True
                    ),
                    Param(
                        "height",
                        "Clear height of the pier.",
                        unit="m",
                        symbol="h_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=2,
                max_rows=12,
                required=False,
            ),
        ),
        outputs=(
            Output("deflection", "Deflection at the top.", "mm", "Δ"),
            Output("rigidity", "Force for each millimetre of deflection.", "kN/mm", "K"),
            Output("solid_deflection", "Deflection of the wall without its openings.", "mm", "δ_w"),
            Output("rigidity_share", "Rigidity over that of the wall without openings.", "1", "r"),
            Output("pier_deflection", "Deflection of the piers together.", "mm", "δ_p"),
            Output("strip_deflection", "Deflection of the strip without its openings.", "mm", "δ_s"),
            Output("largest_share", "Share of the shear in the stiffest pier.", "1", "s_max"),
        ),
        formulas=(
            "held top: δ = V/(E_m·t_e)·((h/d)³ + 3·h/d)",
            "free top: δ = V/(E_m·t_e)·(4·(h/d)³ + 3·h/d)",
            "Δ = δ_w - δ_s + δ_p, δ_p = 1/Σ(1/δ_i), s_max = max(1/δ_i)·δ_p",
        ),
        assumptions=(
            "Bending and shear deflection of a rectangle, with a shear modulus of 0.4·E_m and the factor 1.2 for shear.",
            "The piers are held at top and foot by the masonry above and below.",
            "The ground does not turn.",
        ),
        limitations=(
            US_SCOPE,
            "The elastic equations hold for any code. The modulus, 1000 times the strength, belongs to this manual.",
            "The method is a common approximation. Use the results to compare walls and to share out forces, not as real deflections.",
            "Openings with different sill heights need the method in steps: first the piers beside the smaller opening, then the whole.",
            "A wall that joins a cross wall at its end is stiffer than this.",
        ),
        sources=(
            tm5809("7-8, equations 7-8 to 7-16", "Deflection of walls and piers."),
            tm5809("7-9, examples 1 and 2", "The way to a wall with openings."),
        ),
        related=(
            "mechanical/J-3603",
            "mechanical/J-1112",
            "mechanical/J-4001",
        ),
        formula=_formula,
    )
)

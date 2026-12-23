"""mechanical/G-7695 — steel fragment that hits a steel plate, after UFC 3-340-02, Section 5-49."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, Param, register

from ._blast import blast_manual

CALC_ID = "mechanical/G-7695"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

OUNCE = 28.349523125  # g
INCH = 25.4  # mm
KFPS = 304.8  # m/s


def _formula(v, ctx):
    lead = 0.30 if v["fragment"] == "armour_piercing" else 0.21
    weight = lead * (v["mass"] / OUNCE) ** 0.33
    speed = v["speed"] / KFPS
    depth = weight * speed**1.22 * INCH
    out = {"penetration": depth}
    if v["plate_thickness"] is not None:
        thick = v["plate_thickness"]
        limit = (thick / INCH / weight) ** (1.0 / 1.22) * KFPS
        out |= {"use": depth / thick, "perforation_speed": limit}
        if depth > thick:
            ctx.warn("perforated", "The fragment goes through the plate.")
            if v["fragment_diameter"] is not None:
                out["residual_speed"] = (
                    v["speed"] * sqrt(1.0 - (limit / v["speed"]) ** 2) / (1.0 + thick / v["fragment_diameter"])
                )
        elif v["fragment_diameter"] is not None:
            out["residual_speed"] = 0.0
    if speed > 8.0:
        ctx.warn("fast_fragment", "The speed is above 2440 m/s, where the charts of the manual end.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Steel fragment hitting a steel plate: penetration and speed behind the plate",
        version="1.0.0",
        summary="Depth that a steel fragment of an explosion goes into a mild steel plate, the speed at which it goes through, and its speed behind the plate.",
        keywords=(
            "steel fragment penetration steel plate",
            "fragment perforation thickness",
            "residual velocity fragment steel barrier",
            "explosion fragment shield plate",
            "破片 侵彻 钢板 厚度",
            "爆炸碎片 穿透 钢板",
            "破片 剩余速度 防护钢板",
        ),
        inputs=(
            Param(
                "fragment",
                "Steel of the fragment: mild steel, or hard armour-piercing steel.",
                kind="choice",
                choices=("mild_steel", "armour_piercing"),
            ),
            Param("mass", "Mass of the fragment.", unit="g", symbol="W_f", **_POS),
            Param("speed", "Speed of the fragment when it hits the plate.", unit="m/s", symbol="V_s", **_POS),
            Param("plate_thickness", "Thickness of the plate.", unit="mm", symbol="t", required=False, **_POS),
            Param(
                "fragment_diameter",
                "Diameter of the cylindrical part of the fragment. It gives the speed behind the plate.",
                unit="mm",
                symbol="d",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output(
                "penetration",
                "Depth of penetration into thick mild steel. A plate of this thickness is just perforated.",
                "mm",
                "x",
            ),
            Output("use", "Penetration over the plate thickness. At most 1.", "1", "η"),
            Output("perforation_speed", "Speed at which the fragment just goes through the plate.", "m/s", "V_x"),
            Output("residual_speed", "Speed of the fragment behind the plate.", "m/s", "V_r"),
        ),
        formulas=(
            "Units in the first two lines: in, oz, 1000 ft/s",
            "x = C·W_f^0.33·V_s^1.22; C = 0.21 mild steel, 0.30 armour-piercing",
            "V_x = (t/(C·W_f^0.33))^(1/1.22)",
            "V_r = V_s·√(1 − (V_x/V_s)²)/(1 + t/d)",
        ),
        assumptions=(
            "The compact standard fragment of the manual, with a blunt nose, hits the plate squarely and stays whole.",
            "The plate is mild steel. Harder plates above 150 Brinell stop more, so the result is on the safe side.",
        ),
        limitations=(
            "Plates above 300 Brinell can fail by a plug that is punched out. This is not covered.",
            "The manual gives no safety margin here. Add one that suits the protection you need.",
            "For several plates one behind the other, use the speed behind each plate as the speed at the next one.",
            "Concrete walls, ricochet and blast pressure are not covered.",
            "This is the 2008 edition of the manual. A later change exists, so check the edition that your project uses.",
        ),
        sources=(blast_manual("Section 5-49, equations 5-64 to 5-66, pages 1531 to 1535"),),
        related=("mechanical/G-7691",),
        formula=_formula,
    )
)

"""mechanical/J-5102 — size and system factors of timber (Eurocode 5)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_SCOPE, TIMBER, en1995, missing

CALC_ID = "mechanical/J-5102"


def _formula(v, ctx):
    timber, size = v["timber"], v["size"]
    if timber == "lvl":
        if v["size_exponent"] is None:
            raise missing(CALC_ID, "LVL needs size_exponent.", "Take s from the declaration of the maker.")
        if v["stress"] == "bending":
            factor = min((300.0 / size) ** v["size_exponent"], 1.2)
        else:
            if v["member_length"] is None:
                raise missing(CALC_ID, "LVL in tension needs member_length.", "Give the length of the member.")
            factor = min((3000.0 / v["member_length"]) ** (v["size_exponent"] / 2.0), 1.1)
    elif timber == "glulam":
        factor = min(max((600.0 / size) ** 0.1, 1.0), 1.1)
    else:
        factor = min(max((150.0 / size) ** 0.2, 1.0), 1.3)
        if v["density"] is not None and v["density"] > 700.0:
            factor = 1.0
            ctx.warn("heavy_timber", "The size factor holds only up to 700 kg/m³, so it is set to 1.")
    system = 1.1 if v["load_sharing"] == "yes" else 1.0
    return {"combined_factor": factor * system, "size_factor": factor, "system_factor": system}


register(
    Calculation(
        id=CALC_ID,
        name="Size and system factors of timber (Eurocode 5)",
        version="1.0.0",
        summary="Increase of the bending and tensile strength for small sections of solid timber, glulam and LVL, and for members that share their load.",
        keywords=(
            "size factor",
            "kh",
            "ksys",
            "system strength",
            "depth factor",
            "LVL",
            "尺寸系数",
            "系统系数",
            "Eurocode 5",
            "EN 1995",
            "timber",
            "wood",
            "欧标木结构",
        ),
        inputs=(
            TIMBER,
            Param(
                "stress",
                "bending or tension along the grain.",
                kind="choice",
                choices=("bending", "tension"),
                required=False,
                default="bending",
                default_reason="a beam",
            ),
            Param(
                "size",
                "Depth in bending; the larger side of the section in tension.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density",
                "Characteristic density of solid timber. The increase holds up to 700 kg/m³.",
                unit="kg/m**3",
                symbol="ρ_k",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "size_exponent",
                "Exponent for LVL that its maker declares.",
                symbol="s",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "member_length",
                "Length of an LVL member in tension.",
                unit="mm",
                symbol="l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "load_sharing",
                "yes: equal members at equal distances, tied by a deck or battens that can pass load to the next member.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="each member stands alone",
            ),
        ),
        outputs=(
            Output("combined_factor", "Product of the two factors, for mechanical/J-5101.", "1", "k"),
            Output("size_factor", "Size factor; for LVL in tension the length factor.", "1", "k_h"),
            Output("system_factor", "System strength factor.", "1", "k_sys"),
        ),
        formulas=(
            "solid: k_h = min((150/h)^0.2, 1.3) for h < 150 mm",
            "glulam: k_h = min((600/h)^0.1, 1.1) for h < 600 mm",
            "LVL: k_h = min((300/h)^s, 1.2) in bending, min((3000/l)^(s/2), 1.1) in tension",
            "k = k_h·k_sys, k_sys = 1.1 with load sharing",
        ),
        assumptions=(
            "The section is a rectangle.",
            "Solid timber has a characteristic density of 700 kg/m³ or less unless you give it.",
        ),
        limitations=(
            EC5_SCOPE,
            "For LVL the factor can fall below 1, and then it must be used. For solid timber and glulam it never does.",
            "The deck that shares the load must be checked for its own strength under short loads.",
            "Laminated decks have their own system factor (Figure 6.12), which is not covered.",
        ),
        sources=(en1995("3.2, 3.3, 3.4, 6.6", "Equations 3.1 to 3.4 and the system factor."),),
        related=(
            "mechanical/J-5101",
            "mechanical/J-6403",
            "mechanical/J-6405",
        ),
        formula=_formula,
    )
)

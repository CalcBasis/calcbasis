"""mechanical/M-5407 — guide clearance, initial deflection and length of a disc spring stack (IS 12511)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive, whole
from ._strength import need, optional

CALC_ID = "mechanical/M-5407"
IS_12511 = Source(
    title="IS 12511 (Part 2):2004, Disc springs — Specification (first revision)",
    publisher="Bureau of Indian Standards, 2004",
    license_status="cite_only",
    section="10 with table 9, and 13.1",
    url="https://law.resource.org/pub/in/bis/S13/is.12511.2.2004.pdf",
    note="Clearance between spring and guide, and the least initial deflection against cracks. Same content as DIN 2093, which was not read.",
)
STACK = Source(
    title="Length of a stack of cones",
    license_status="own_derivation",
    note="n discs in the same direction have the height h_0 + n·t, i such packs one on the other i times that. Every pack takes the same "
    "deflection.",
)
PLAY = ((16.0, 0.2), (20.0, 0.3), (26.0, 0.4), (31.5, 0.5), (50.0, 0.6), (80.0, 0.8), (140.0, 1.0), (250.0, 1.6))


def _formula(v, ctx):
    inside = v["guide"] == "mandrel"
    name = "inner_diameter" if inside else "outer_diameter"
    need(CALC_ID, v, "a mandrel inside" if inside else "a sleeve outside", name)
    d = v[name]
    if (
        v["inner_diameter"] is not None
        and v["outer_diameter"] is not None
        and v["inner_diameter"] >= v["outer_diameter"]
    ):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the inner diameter is not smaller than the outer diameter.",
            hint="Swap inner_diameter and outer_diameter.",
        )
    play = next((p for limit, p in PLAY if d <= limit), None)
    if play is None:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the table of clearances ends at 250 mm, not at {d:g} mm.",
            hint="Ask the spring maker for the clearance of larger springs.",
        )
    n = whole(CALC_ID, v["parallel"], "the number of discs in one pack", 1)
    i = whole(CALC_ID, v["series"], "the number of packs", 1)
    h0, t = v["cone_height"], v["thickness"]
    length = i * (h0 + n * t)
    low = 0.15 * h0 * i
    out = {
        "clearance": play,
        "guide_diameter": d - play if inside else d + play,
        "free_length": length,
        "initial_deflection_low": low,
        "initial_deflection_high": 0.20 * h0 * i,
        "installed_length": length - low,
        "flat_length": i * n * t,
    }
    if v["initial_deflection"] is not None:
        s = v["initial_deflection"]
        if s >= i * h0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: an initial deflection of {s:g} mm presses the stack flat ({i * h0:.4g} mm).",
                hint="Give the deflection of the whole stack when it is installed, before the working stroke.",
            )
        out["installed_length"] = length - s
        out["deflection_share"] = s / (i * h0) * 100.0
        if s < low * (1.0 - 1e-9):
            ctx.warn(
                "deflection_too_small",
                f"Under changing loads the stack needs at least {low:.4g} mm of initial deflection.",
            )
    if v["outer_diameter"] is not None:
        out["slenderness"] = length / v["outer_diameter"]
        if length > 3.0 * v["outer_diameter"]:
            ctx.warn(
                "slender_stack",
                "The stack is longer than three times its diameter. It bends to the side and rubs on the guide.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Disc spring stack: guide clearance and initial deflection",
        version="1.0.0",
        summary="Diameter of the mandrel or sleeve that guides a stack of disc springs, the least initial deflection against cracks, and the "
        "free and installed length of the stack.",
        keywords=(
            "disc spring guide clearance",
            "Belleville washer mandrel diameter",
            "disc spring sleeve",
            "disc spring preload deflection",
            "disc spring stack length",
            "DIN 2093 clearance",
            "EN 16983",
            "碟簧导向间隙",
            "碟形弹簧芯轴直径",
            "碟簧导套",
            "碟簧预压量",
            "碟簧组高度",
        ),
        inputs=(
            Param(
                "guide",
                "Guide of the stack: mandrel inside or sleeve outside.",
                kind="choice",
                choices=("mandrel", "sleeve"),
                default="mandrel",
                default_reason="preferred by the standard",
            ),
            optional("inner_diameter", "Inner diameter of the disc, needed for a mandrel.", "mm", "D_i"),
            optional("outer_diameter", "Outer diameter of the disc, needed for a sleeve.", "mm", "D_e"),
            positive("cone_height", "Height of the free cone of one disc, without the thickness.", "mm", "h_0"),
            positive("thickness", "Thickness of one disc.", "mm", "t"),
            Param(
                "parallel",
                "Discs in the same direction in one pack.",
                symbol="n",
                default=1,
                default_reason="single discs",
                hard_min=1.0,
            ),
            Param(
                "series",
                "Number of packs in alternating direction.",
                symbol="i",
                default=1,
                default_reason="one pack",
                hard_min=1.0,
            ),
            optional(
                "initial_deflection", "Initial deflection of the whole stack, if it is chosen already.", "mm", "s_1"
            ),
        ),
        outputs=(
            Output("guide_diameter", "Diameter of the mandrel, or bore of the sleeve.", "mm", "D_g"),
            Output("clearance", "Clearance on the diameter between spring and guide.", "mm", "c"),
            Output(
                "initial_deflection_low",
                "Least initial deflection of the stack, 15 percent of its travel to flat.",
                "mm",
                "s_a",
            ),
            Output(
                "initial_deflection_high",
                "Initial deflection of the stack at 20 percent of its travel to flat.",
                "mm",
                "s_b",
            ),
            Output("free_length", "Free length of the stack.", "mm", "L_0"),
            Output("installed_length", "Length at the chosen or least initial deflection.", "mm", "L_1"),
            Output("flat_length", "Length of the stack pressed flat.", "mm", "L_c"),
            Output("deflection_share", "Chosen initial deflection over the travel to flat.", "percent", "q"),
            Output("slenderness", "Free length over outer diameter.", "1", "L_0/D_e", intermediate=True),
        ),
        formulas=(
            "mandrel: D_g = D_i − c; sleeve: D_g = D_e + c",
            "c = 0.2, 0.3, 0.4, 0.5 mm up to 16, 20, 26, 31.5 mm of the guided diameter",
            "c = 0.6, 0.8, 1, 1.6 mm up to 50, 80, 140, 250 mm",
            "L_0 = i·(h_0 + n·t), L_c = i·n·t",
            "s_a = 0.15·i·h_0, s_b = 0.20·i·h_0, q = s_1/(i·h_0)",
            "L_1 = L_0 − s_1, or L_0 − s_a if s_1 is not given",
        ),
        assumptions=("All discs are alike and take the same deflection.",),
        limitations=(
            "The initial deflection matters for springs that work many times. It keeps the upper inner edge from cracking.",
            "The warning for a stack longer than three diameters is a rule of thumb of ours, not from the standard.",
            "Guides should be hard and smooth. Friction on the guide is not covered; see M-5404 for friction between the discs.",
        ),
        sources=(IS_12511, STACK),
        related=("mechanical/M-5401", "mechanical/M-5404", "mechanical/M-5405"),
        formula=_formula,
    )
)

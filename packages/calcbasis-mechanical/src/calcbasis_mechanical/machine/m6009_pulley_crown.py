"""mechanical/M-6009 — crown of a flat belt pulley (IS 1691)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Source, register

from ._drive import positive
from ._strength import optional

CALC_ID = "mechanical/M-6009"
IS_1691 = Source(
    title="IS 1691:1980, Cast iron and mild steel flat pulleys (first revision)",
    publisher="Indian Standards Institution, 1980",
    license_status="cite_only",
    section="3.2 and 3.3, tables 2 to 4",
    url="https://law.resource.org/pub/in/bis/S01/is.1691.1980.pdf",
    note="Rule h = 0.003·D from the note to 3.3.2 with its least value of 0.3 mm from table 3, and the flat middle part of 3.3.1.3. Table 4 "
    "with the upper limits for narrow wide-diameter pulleys is not reproduced; its value is an input.",
)
ARC = Source(
    title="Circular arc over the width of the rim and stretch of the belt over the crown",
    license_status="own_derivation",
    note="An arc with the height h over the width B has the radius B²/(8·h) + h/2. The middle of the belt runs on the diameter D, the edges "
    "of the rim on D − 2·h, so the middle is stretched by 2·h/D more, half of the belt thickness left out.",
)


def _formula(v, ctx):
    d, width, limit = v["pulley_diameter"], v["pulley_width"], v["crown_limit"]
    if not 40.0 * (1.0 - 1e-9) <= d <= 2000.0 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a pulley of {d:g} mm is outside 40 to 2000 mm.",
            hint="The standard covers pulley diameters of 40 to 2000 mm.",
        )
    rule = max(0.3, 0.003 * d)
    crown = rule
    if limit is not None:
        crown = min(rule, limit)
    elif d >= 400.0 and width < 400.0:
        ctx.warn(
            "check_width_limit",
            "From 400 mm diameter on, narrow pulleys get less crown. Take the limit from table 4 of the standard.",
        )
    if crown >= width / 4.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a crown of {crown:.3g} mm does not suit a rim of only {width:g} mm.",
            hint="Check pulley_width; the rim has to be wider than the belt.",
        )
    out = {
        "crown_height": crown,
        "edge_diameter": d - 2.0 * crown,
        "arc_radius": width * width / (8.0 * crown) + crown / 2.0,
        "flat_width": 0.4 * width,
        "extra_strain": 2.0 * crown / d * 100.0,
        "rule_height": rule,
    }
    if v["belt_modulus"] is not None:
        out["extra_stress"] = v["belt_modulus"] * 2.0 * crown / d
    belt = v["belt_width"]
    if belt is not None:
        out["rim_margin"] = (width - belt) / 2.0
        if belt >= width:
            ctx.warn("rim_too_narrow", "The rim is not wider than the belt. The belt edge will hang over and wear.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flat belt pulley crown",
        version="1.0.0",
        summary="Height of the crown that keeps a flat belt in the middle of its pulley, the radius of the arc, the widest flat middle part and "
        "the extra stress in the belt.",
        keywords=(
            "crowned pulley",
            "pulley crown height",
            "flat belt tracking",
            "flat pulley width",
            "belt runs off the pulley",
            "ISO 22 pulley",
            "平带轮鼓形",
            "带轮中凸高度",
            "平带跑偏",
            "平带轮宽度",
            "带轮轮冠",
        ),
        inputs=(
            positive("pulley_diameter", "Diameter of the pulley in the middle of its rim.", "mm", "D"),
            positive("pulley_width", "Width of the rim.", "mm", "B"),
            optional(
                "crown_limit",
                "Upper limit of the crown for this width, table 4 of the standard, from 400 mm diameter on.",
                "mm",
                "h_max",
            ),
            optional("belt_width", "Width of the belt.", "mm", "b"),
            optional("belt_modulus", "Modulus of elasticity of the belt in its length.", "MPa", "E_b"),
        ),
        outputs=(
            Output("crown_height", "Height of the crown on the radius.", "mm", "h"),
            Output("edge_diameter", "Diameter at the edges of the rim.", "mm", "D_e"),
            Output("arc_radius", "Radius of the arc over the whole width.", "mm", "R"),
            Output("flat_width", "Widest flat part allowed in the middle.", "mm", "B_f"),
            Output("extra_strain", "Extra stretch of the belt over the middle.", "percent", "ε"),
            Output("extra_stress", "Extra stress in the belt over the middle.", "MPa", "Δσ"),
            Output("rim_margin", "Rim that stands out on each side of the belt.", "mm", "e"),
            Output("rule_height", "Height by the rule without the limit.", "mm", "h_r", intermediate=True),
        ),
        formulas=(
            "h_r = 0.003·D, at least 0.3 mm; h = min(h_r, h_max)",
            "D_e = D − 2·h, R = B²/(8·h) + h/2",
            "B_f = 0.4·B, e = (B − b)/2",
            "ε = 2·h/D, Δσ = E_b·ε",
        ),
        assumptions=(
            "The rim has an even arc. If a flat middle part is used, the arc touches it without a kink.",
            "The extra stretch is for a belt that lies on the whole width of the rim.",
        ),
        limitations=(
            "The standard rounds the height to steps of 0.1 to 1 mm.",
            "Crown one pulley of a drive, usually the larger one. Modern belts with a stiff core need less; follow the belt maker.",
            "ISO 22 and GB/T 11358 were not read.",
        ),
        sources=(IS_1691, ARC),
        related=("mechanical/M-6001", "mechanical/M-6004", "mechanical/M-6206"),
        formula=_formula,
    )
)

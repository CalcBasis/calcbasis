"""mechanical/G-6315 — flexural strength of connecting plates with bolt holes, AISC 360 J4.5 and its Commentary."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-6315"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, with Commentary",
    publisher="AISC",
    license_status="method_cited",
    section="J4.5 and Commentary J4.5",
    note="Available flexural strength of connecting elements: LRFD min(0.9F_yZ_gross, 0.75F_uZ_net), ASD "
    "min(F_yZ_gross/1.67, F_uZ_net/2.00); if deflection is a concern also check the factored loads "
    "against 0.9F_yS_gross. Local buckling and lateral-torsional buckling of long thin plates go to "
    "section F11. Method cited; text not reproduced. Checked against the text of ANSI/AISC 360-22 "
    "(August 1, 2022, as revised in January 2025) on 2026-12-25.",
)
STATICS = Source(
    title="Net plastic modulus of a plate with one line of holes",
    publisher="CalcBasis",
    license_status="own_derivation",
    note="Z_gross less the plastic modulus of the holes about mid-depth. Hole centres lie at ± s/2, ± 3s/2 … for an even n, "
    "and at 0, ± s, ± 2s … for an odd n; the hole at mid-depth removes t·d_h′²/4.",
)


def net_plastic_modulus(t, s, dh, n):
    """Exact net plastic modulus for n bolt rows at pitch s and edge distances of s/2."""
    if n % 2:
        return 0.25 * t * (s - dh) * (n * n * s + dh)
    return 0.25 * t * (s - dh) * n * n * s


def _formula(v, ctx):
    t, d, fy, fu = v["thickness"], v["depth"], v["yield_strength"], v["tensile_strength"]
    n, s, dh = int(v["bolt_rows"]), v["pitch"], v["hole_diameter"]
    if dh >= s:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: d_h′ = {dh:g} mm is not less than the pitch s = {s:g} mm. No result is returned.",
            hint="Holes must be smaller than their spacing.",
        )
    if abs(d - n * s) > 1e-6 * d:
        ctx.warn(
            "edge_distance",
            f"d = {d:g} mm differs from n·s = {n * s:g} mm; Z_net assumes edge distances of s/2.",
        )
    zg = t * d * d / 4.0
    sg = t * d * d / 6.0
    zn = net_plastic_modulus(t, s, dh, n)
    m_yield = fy * zg / 1e6
    m_rupture = fu * zn / 1e6
    if v["design_method"] == "LRFD":
        avail_y, avail_r, elastic = 0.9 * m_yield, 0.75 * m_rupture, 0.9 * fy * sg / 1e6
    else:
        avail_y, avail_r, elastic = m_yield / 1.67, m_rupture / 2.0, fy * sg / 1e6 / 1.67
    out = {
        "available_strength": min(avail_y, avail_r),
        "yield_strength_moment": avail_y,
        "rupture_strength_moment": avail_r,
        "elastic_strength_moment": elastic,
        "gross_plastic_modulus": zg,
        "net_plastic_modulus": zn,
    }
    if v["required_moment"] is not None:
        out["utilization"] = v["required_moment"] / out["available_strength"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Connecting plate in-plane flexure: gross yielding and Z_net flexural rupture (AISC 360 J4.5)",
        version="2.0.0",
        summary=(
            "Available flexural strength of a connecting plate (gusset, shear tab, splice plate) bent in its "
            "plane, to AISC 360-22 J4.5 and its Commentary: flexural yielding on the gross plastic modulus "
            "and flexural rupture on the plastic modulus Z_net left by one line of fasteners, with the "
            "elastic check 0.9F_yS_gross when deflection matters."
        ),
        keywords=(
            "AISC 360 J4.5",
            "connecting element flexure",
            "plate in-plane bending",
            "Znet flexural rupture of plate",
            "flexural rupture",
            "shear tab moment",
            "美标",
            "连接板受弯",
            "节点板弯矩",
            "净截面塑性模量",
        ),
        inputs=(
            Param("design_method", "LRFD or ASD.", kind="choice", choices=("LRFD", "ASD")),
            Param("thickness", "Plate thickness t.", unit="mm", symbol="t", **_POS),
            Param("depth", "Plate depth d in the plane of bending.", unit="mm", symbol="d", **_POS),
            Param("yield_strength", "F_y of the plate.", unit="MPa", symbol="F_y", **_POS),
            Param("tensile_strength", "F_u of the plate.", unit="MPa", symbol="F_u", **_POS),
            Param("bolt_rows", "Number of bolts n in the line across the depth.", symbol="n", whole=True, hard_min=1.0),
            Param("pitch", "Bolt spacing s.", unit="mm", symbol="s", **_POS),
            Param("hole_diameter", "Hole width d_h′ deducted for the net section.", unit="mm", symbol="d_h′", **_POS),
            Param(
                "required_moment",
                "Required flexural strength M_r.",
                unit="kN*m",
                symbol="M_r",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("available_strength", "Lower of the yielding and rupture strengths.", "kN*m", "M_c"),
            Output("yield_strength_moment", "0.9F_yZ_gross or F_yZ_gross/1.67.", "kN*m", "M_c,y"),
            Output("rupture_strength_moment", "0.75F_uZ_net or F_uZ_net/2.00.", "kN*m", "M_c,r"),
            Output("elastic_strength_moment", "0.9F_yS_gross or F_yS_gross/1.67, for deflection.", "kN*m", "M_c,e"),
            Output("utilization", "M_r/M_c.", "1"),
            Output("gross_plastic_modulus", "Z_gross = td²/4.", "mm**3", "Z_gross", intermediate=True),
            Output("net_plastic_modulus", "Net plastic modulus Z_net.", "mm**3", "Z_net", intermediate=True),
        ),
        formulas=(
            "LRFD: M_c = min(0.9F_y·Z_gross, 0.75F_u·Z_net)",
            "ASD: M_c = min(F_y·Z_gross/1.67, F_u·Z_net/2.00)",
            "Z_gross = td²/4,   S_gross = td²/6",
            "n odd: Z_net = (1/4)t(s − d_h′)(n²s + d_h′)",
            "n even: Z_net = (1/4)t(s − d_h′)n²s",
        ),
        assumptions=(
            "Rectangular plate bent in its own plane, with one line of n bolts at pitch s and edge distances of s/2.",
            "Z_net is the exact plastic modulus of the net section. The 2016 Commentary printed (n²s − d_h′) "
            "for an odd n, a little on the low side; the 2022 Commentary prints no equation.",
        ),
        limitations=(
            "Lateral-torsional and local buckling of long thin plates are not checked here; see G-3010 (section F11).",
            "Coped beams, prying and extended single-plate connections follow AISC Manual parts 9 and 10, not covered.",
        ),
        sources=(AISC, STATICS),
        related=("mechanical/G-3010", "mechanical/G-6314", "mechanical/G-6207"),
        formula=_formula,
    )
)

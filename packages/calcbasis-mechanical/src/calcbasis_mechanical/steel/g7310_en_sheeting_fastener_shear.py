"""mechanical/G-7310 — EN 1993-1-3 blind rivets, self-tapping screws and cartridge fired pins in shear (8.3)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7310"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993_1_3 = Source(
    title="EN 1993-1-3:2006, Eurocode 3, Part 1-3: Cold-formed members and sheeting",
    publisher="CEN",
    license_status="method_cited",
    section="8.3(2) to (5), (11), (12); tables 8.1, 8.2 and 8.3 (fasteners loaded in shear)",
    note="Bearing F_b,Rd = α·f_u·d·t/γ_M2. Blind rivets: α = 3.6√(t/d) ≤ 2.1 for t_1 = t, 2.1 for t_1 ≥ 2.5t, "
    "linear between, and F_b,Rd ≤ f_u·e_1·t/(1.2γ_M2). Self-tapping screws: α = 3.2√(t/d) ≤ 2.1 for t_1 = t, "
    "and for t_1 ≥ 2.5t with t < 1.0 mm; α = 2.1 for t_1 ≥ 2.5t and t ≥ 1.0 mm; linear between. Cartridge fired "
    "pins: F_b,Rd = 3.2·f_u·d·t/γ_M2. Net section F_n,Rd = A_net·f_u/γ_M2. Shear resistance F_v,Rd = F_v,Rk/γ_M2 "
    "from tests. Deformation-capacity conditions: rivets F_v,Rd ≥ 1.2F_b,Rd/(n_f·β_Lf) or ≥ 1.2F_n,Rd; screws "
    "F_v,Rd ≥ 1.2F_b,Rd or ΣF_v,Rd ≥ 1.2F_n,Rd; pins F_v,Rd ≥ 1.5ΣF_b,Rd or ΣF_v,Rd ≥ 1.5F_n,Rd. Validity: "
    "rivets e_1, e_2 ≥ 1.5d, p_1, p_2 ≥ 3d, 2.6 ≤ d ≤ 6.4 mm; screws e_1 ≥ 3d, e_2 ≥ 1.5d, p_1, p_2 ≥ 3d, "
    "3.0 ≤ d ≤ 8.0 mm; pins e_1, e_2, p_1, p_2 ≥ 4.5d, 3.7 ≤ d ≤ 6.0 mm, t_sup ≥ 4.0, 6.0, 8.0 mm for d = 3.7, "
    "4.5, 5.2 mm; f_u ≤ 550 MPa. γ_M2 = 1.25 recommended. Rivet hole not over d + 0.1 mm. Method cited; text not "
    "reproduced. Checked against a public copy of BS EN 1993-1-3:2006 on 2026-12-20.",
)

FASTENERS = ("blind_rivet", "self_tapping_screw", "cartridge_fired_pin")
D_RANGE = {"blind_rivet": (2.6, 6.4), "self_tapping_screw": (3.0, 8.0), "cartridge_fired_pin": (3.7, 6.0)}
# minimum e1, e2, p1, p2 in multiples of d
SPACING = {
    "blind_rivet": (1.5, 1.5, 3.0, 3.0),
    "self_tapping_screw": (3.0, 1.5, 3.0, 3.0),
    "cartridge_fired_pin": (4.5, 4.5, 4.5, 4.5),
}
PIN_TSUP = ((3.7, 4.0), (4.5, 6.0), (5.2, 8.0))


def bearing_alpha(fastener: str, t: float, t1: float, d: float) -> float:
    """α of tables 8.1 and 8.2."""
    if fastener == "cartridge_fired_pin":
        return 3.2
    c = 3.6 if fastener == "blind_rivet" else 3.2
    a_equal = min(c * math.sqrt(t / d), 2.1)
    if fastener == "blind_rivet" or t >= 1.0:
        a_thick = 2.1
    else:
        a_thick = a_equal
    if t1 <= t:
        return a_equal
    if t1 >= 2.5 * t:
        return a_thick
    return a_equal + (a_thick - a_equal) * (t1 - t) / (1.5 * t)


def _formula(v, ctx):
    fastener, d, t, fu, gm2 = v["fastener"], v["diameter"], v["thickness"], v["ultimate_strength"], v["gamma_m2"]
    t1 = v.get("thickness_thicker")
    if fastener != "cartridge_fired_pin":
        if t1 is None:
            raise CalcError(
                "missing_input",
                "Rivets and screws need t_1, the thicker connected part.",
                hint="Give thickness_thicker (t_1 ≥ t).",
            )
        if t1 < t:
            raise CalcError(
                "invalid_value",
                "t is the thinner part, next to the head, so t_1 cannot be less than t.",
                hint="Swap the thicknesses.",
            )
    alpha = bearing_alpha(fastener, t, t1 or t, d)
    fb = alpha * fu * d * t / gm2 / 1000.0
    out = {"alpha": alpha}
    e1 = v.get("end_distance")
    if fastener == "blind_rivet" and e1 is not None:
        cap = fu * e1 * t / (1.2 * gm2) / 1000.0
        out["bearing_cap"] = cap
        fb = min(fb, cap)
    out["bearing_resistance"] = fb
    governing = fb
    anet = v.get("net_area")
    fn = None
    if anet is not None:
        fn = anet * fu / gm2 / 1000.0
        out["net_section_resistance"] = fn
        governing = min(fb, fn)
    out["design_resistance"] = governing
    fed = v.get("shear_force")
    if fed is not None:
        out["utilization"] = fed / governing
        if fed > governing:
            ctx.warn("resistance_exceeded", f"F_v,Ed = {fed:.2f} kN exceeds {governing:.2f} kN.")
    fvrk = v.get("shear_resistance_characteristic")
    if fvrk is not None:
        fv = fvrk / gm2
        nf = v["fastener_count"]
        out["shear_resistance"] = fv
        k = 1.5 if fastener == "cartridge_fired_pin" else 1.2
        lhs_b = fb / (nf * v["long_joint_factor"]) if fastener == "blind_rivet" else fb
        ok = fv >= k * lhs_b
        if fn is not None:
            total = fv if fastener == "blind_rivet" else nf * fv
            ok = ok or total >= k * fn
        out["shear_resistance"] = fv
        if fv < governing:
            ctx.warn("shear_governs", "The tested shear resistance F_v,Rd is below the bearing or net-section value.")
        if not ok:
            ctx.warn(
                "deformation_capacity_not_shown",
                "The deformation-capacity condition of the table is not met; show it from other parts of the structure.",
            )
    lo, hi = D_RANGE[fastener]
    bad = not (lo <= d <= hi) or fu > 550.0
    for key, k in zip(
        ("end_distance", "edge_distance", "spacing_along", "spacing_across"), SPACING[fastener], strict=True
    ):
        val = v.get(key)
        if val is not None and val < k * d:
            bad = True
    if fastener == "cartridge_fired_pin":
        tsup = v.get("support_thickness")
        need = next((tm for dd, tm in PIN_TSUP if abs(d - dd) < 1e-9), None)
        if tsup is not None and need is not None and tsup < need:
            bad = True
    if bad:
        ctx.warn("outside_validity", "Outside the range of validity of the table: determine the resistance by tests.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Blind rivets, self-tapping screws and fired pins in shear: bearing and net section (EN 1993-1-3 8.3)",
        version="1.0.0",
        summary=(
            "Design bearing and net-section resistances of blind rivets, self-tapping screws and cartridge fired "
            "pins fixing cold-formed sheeting and members in shear, by tables 8.1 to 8.3 of EN 1993-1-3:2006, with "
            "the deformation-capacity conditions when a tested shear resistance is given and the range of validity."
        ),
        keywords=(
            "self-tapping screw bearing resistance EN 1993-1-3",
            "blind rivet shear resistance",
            "cartridge fired pin bearing",
            "sheeting fastener shear",
            "自攻螺钉 承压承载力",
            "抽芯铆钉 受剪",
            "射钉 承压",
            "压型钢板 紧固件 受剪",
        ),
        inputs=(
            Param(
                "fastener", "blind_rivet, self_tapping_screw or cartridge_fired_pin.", kind="choice", choices=FASTENERS
            ),
            Param("diameter", "Nominal fastener diameter d.", unit="mm", symbol="d", **_POS),
            Param("thickness", "Thickness t of the thinner sheet, next to the head.", unit="mm", symbol="t", **_POS),
            Param(
                "thickness_thicker",
                "Thickness t_1 of the thicker part (rivets and screws).",
                unit="mm",
                symbol="t_1",
                required=False,
                **_POS,
            ),
            Param("ultimate_strength", "Ultimate tensile strength f_u of the sheet.", unit="MPa", symbol="f_u", **_POS),
            Param(
                "net_area",
                "Net area A_net of the connected part, for the net section. Optional.",
                unit="mm**2",
                symbol="A_net",
                required=False,
                **_POS,
            ),
            Param(
                "shear_force",
                "Design shear force per fastener F_v,Ed. Optional.",
                unit="kN",
                symbol="F_v,Ed",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "shear_resistance_characteristic",
                "Tested shear resistance F_v,Rk. Optional.",
                unit="kN",
                symbol="F_v,Rk",
                required=False,
                **_POS,
            ),
            Param(
                "fastener_count",
                "Number of fasteners n_f in the connection.",
                symbol="n_f",
                default=1,
                default_reason="One fastener.",
                hard_min=1,
                whole=True,
            ),
            Param(
                "long_joint_factor",
                "β_Lf of EN 1993-1-8 3.8 (rivet condition).",
                symbol="β_Lf",
                default=1.0,
                default_reason="Not a long joint.",
                **_POS,
            ),
            Param("end_distance", "End distance e_1. Optional.", unit="mm", symbol="e_1", required=False, **_POS),
            Param("edge_distance", "Edge distance e_2. Optional.", unit="mm", symbol="e_2", required=False, **_POS),
            Param(
                "spacing_along",
                "Spacing p_1 in the load direction. Optional.",
                unit="mm",
                symbol="p_1",
                required=False,
                **_POS,
            ),
            Param(
                "spacing_across",
                "Spacing p_2 across the load. Optional.",
                unit="mm",
                symbol="p_2",
                required=False,
                **_POS,
            ),
            Param(
                "support_thickness",
                "Thickness t_sup of the supporting member (pins). Optional.",
                unit="mm",
                symbol="t_sup",
                required=False,
                **_POS,
            ),
            Param(
                "gamma_m2",
                "Partial factor γ_M2.",
                symbol="γ_M2",
                default=1.25,
                default_reason="EN 1993-1-3 8.3(5) recommended value.",
                **_POS,
            ),
        ),
        outputs=(
            Output("bearing_resistance", "F_b,Rd.", "kN", "F_b,Rd"),
            Output("net_section_resistance", "F_n,Rd = A_net·f_u/γ_M2.", "kN", "F_n,Rd"),
            Output("design_resistance", "min(F_b,Rd, F_n,Rd).", "kN", "F_Rd"),
            Output("utilization", "F_v,Ed/F_Rd.", "1", "η"),
            Output("shear_resistance", "F_v,Rd = F_v,Rk/γ_M2.", "kN", "F_v,Rd"),
            Output("alpha", "Bearing factor α.", "1", "α", intermediate=True),
            Output("bearing_cap", "Rivet cap f_u·e_1·t/(1.2γ_M2).", "kN", "F_b,Rd,max", intermediate=True),
        ),
        formulas=(
            "F_b,Rd = α·f_u·d·t/γ_M2",
            "rivets α = 3.6√(t/d) ≤ 2.1 (t_1 = t), 2.1 (t_1 ≥ 2.5t); F_b,Rd ≤ f_u·e_1·t/(1.2γ_M2)",
            "screws α = 3.2√(t/d) ≤ 2.1; 2.1 when t_1 ≥ 2.5t and t ≥ 1.0 mm; pins α = 3.2",
            "F_n,Rd = A_net·f_u/γ_M2",
        ),
        assumptions=(
            "The thinnest sheet is next to the head of the fastener, as the tables assume.",
            "The shear resistance of the fastener itself comes from tests; it is used only when given.",
            "For 2.5t > t_1 > t, α is interpolated linearly between its values at t_1 = t and t_1 = 2.5t.",
        ),
        limitations=(
            "Bolts in thin sheet (table 8.4) and spot welds (8.4) are not covered.",
            "The AISI S100 rules named in the list are not covered.",
            "Tension, pull-through and pull-out are in G-7311.",
        ),
        sources=(EN_1993_1_3,),
        related=("mechanical/G-7311", "mechanical/G-7007"),
        formula=_formula,
    )
)

"""mechanical/G-6306 — shear transfer at an exposed column base: friction and anchor bolts, GB 50017, EN 1993-1-8, HK."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-6306"
GB_FRICTION = 0.4
# Hong Kong Code of Practice table 9.5 design shear strength p_s (MPa) for the ISO grades it lists; other grades 0.4·U_b
HK_SHEAR = {"4.6": 160.0, "6.8": 240.0, "8.8": 375.0, "10.9": 400.0}

# bolt class: (f_yb, f_ub in MPa, α_v with the shear plane through the thread), EN 1993-1-8 tables 3.1 and 3.4
BOLT_CLASSES = {
    "4.6": (240.0, 400.0, 0.6),
    "4.8": (320.0, 400.0, 0.5),
    "5.6": (300.0, 500.0, 0.6),
    "5.8": (400.0, 500.0, 0.5),
    "6.8": (480.0, 600.0, 0.5),
    "8.8": (640.0, 800.0, 0.6),
    "10.9": (900.0, 1000.0, 0.5),
}

GB = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="12.7.4",
    note="Anchor bolts should not be used to carry the horizontal reaction at the column base; it is carried by "
    "friction between the base plate and the foundation (friction coefficient 0.4) or by a shear key. Method "
    "cited; text not reproduced. Checked against a public online copy of the text of GB 50017-2017 on 2026-12-21.",
)
EN = Source(
    title="EN 1993-1-8:2005, Eurocode 3: Design of steel structures, part 1-8: Design of joints",
    publisher="CEN",
    license_status="method_cited",
    section="6.2.2(5) to (8), tables 3.1 and 3.4",
    note="F_f,Rd = C_f,d·N_c,Ed (6.1) with C_f,d = 0.20 for sand-cement mortar, 0 under tension; anchor bolt "
    "F_vb,Rd = min(F_1,vb,Rd, F_2,vb,Rd) with F_1 from table 3.4 (α_v·f_ub·A_s/γ_M2, α_v = 0.6 for classes 4.6, "
    "5.6, 8.8 and 0.5 for 4.8, 5.8, 6.8, 10.9 with the thread in the shear plane) and F_2 = α_bc·f_ub·A_s/γ_M2 "
    "(6.2), α_bc = 0.44 − 0.0003·f_yb for 235 ≤ f_yb ≤ 640 MPa; bolts count only where the holes are not oversized; "
    "F_v,Rd = F_f,Rd + n·F_vb,Rd (6.3). Method cited; text not reproduced. Checked against the text of "
    "EN 1993-1-8:2005 with the corrigenda (PDF page 68) on 2026-12-21.",
)
HK = Source(
    title="Code of Practice for the Structural Use of Steel 2011, Buildings Department, Hong Kong",
    publisher="Buildings Department, HKSAR Government",
    license_status="method_cited",
    section="9.3.6.1.1 (expression 9.15), table 9.5 and 9.4.2",
    note="9.4.2: where no shear key or other restraint is provided the anchor bolts resist the shear, and friction "
    "between base plate and concrete or grout should not normally be counted. Bolt shear capacity P_s = p_s·A_s with "
    "A_s the tensile area when the thread is in the shear plane; table 9.5 p_s = 160, 240, 375 and 400 MPa for ISO "
    "4.6, 6.8, 8.8 and 10.9, and 0.4·U_b for other grades. Method cited; text not reproduced. Checked against the "
    "Buildings Department PDF (printed pages 186, 187, 194 and 195) on 2026-12-21.",
)


def _formula(v, ctx):
    shear, axial = v["shear_force"], v["compression_force"]
    fyb, fub, alpha_v = BOLT_CLASSES[v["bolt_class"]]
    area, n = v["stress_area"], v["bolt_count"]
    hk_ps = HK_SHEAR.get(v["bolt_class"], 0.4 * fub)
    hk_total = n * hk_ps * area / 1000.0
    if not 235.0 <= fyb <= 640.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: expression (6.2) of EN 1993-1-8 covers anchor bolts with 235 ≤ f_yb ≤ 640 MPa; class "
            f"{v['bolt_class']} has f_yb = {fyb:.0f} MPa.",
            hint="Choose an anchor bolt class from 4.6 to 8.8.",
        )
    gm2 = v["gamma_m2"]
    alpha_bc = 0.44 - 0.0003 * fyb
    f1 = alpha_v * fub * area / gm2 / 1000.0
    f2 = alpha_bc * fub * area / gm2 / 1000.0
    fvb = min(f1, f2)
    bolts_count = v["holes"] == "normal"
    friction_en = v["friction_coefficient"] * axial
    en_total = friction_en + (n * fvb if bolts_count else 0.0)
    friction_gb = GB_FRICTION * axial
    out = {
        "gb_friction_resistance": friction_gb,
        "gb_shear_key_force": max(0.0, shear - friction_gb),
        "gb_ratio": shear / friction_gb if friction_gb > 0 else None,
        "en_friction_resistance": friction_en,
        "en_bolt_resistance": fvb,
        "en_shear_resistance": en_total,
        "en_shear_key_force": max(0.0, shear - en_total),
        "en_ratio": shear / en_total if en_total > 0 else None,
        "hk_bolt_shear_strength": hk_ps,
        "hk_shear_capacity": hk_total,
        "hk_ratio": shear / hk_total if hk_total > 0 else None,
        "bolt_shear_f1": f1,
        "bolt_shear_f2": f2,
        "alpha_bc": alpha_bc,
    }
    out = {k: x for k, x in out.items() if x is not None}
    if axial == 0.0:
        ctx.warn("no_compression", "No compression on the base: there is no friction resistance in either code.")
    if shear > friction_gb:
        ctx.warn(
            "gb_shear_key_needed",
            f"GB 50017 12.7.4: friction 0.4·N = {friction_gb:.1f} kN does not carry V = {shear:.1f} kN; provide a "
            "shear key for the difference (anchor bolts should not take it).",
        )
    if shear > en_total:
        ctx.warn(
            "en_shear_key_needed",
            f"EN 1993-1-8 6.2.2: F_v,Rd = {en_total:.1f} kN is below V = {shear:.1f} kN; provide a block or bar shear "
            "connector checked against EN 1992.",
        )
    if shear > hk_total:
        ctx.warn(
            "hk_shear_key_needed",
            f"Hong Kong code 9.4.2: the anchor bolts carry n·p_s·A_s = {hk_total:.1f} kN, below V = {shear:.1f} kN, "
            "and friction is not counted; provide a shear key or more bolts.",
        )
    if not bolts_count:
        ctx.warn("oversized_holes", "Oversized holes: EN 1993-1-8 6.2.2(5) counts friction only, not the anchor bolts.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Column base shear: base plate friction and anchor bolts (GB 50017, EN 1993-1-8, Hong Kong code)",
        version="1.1.0",
        summary=(
            "Checks how the horizontal shear at an exposed steel column base is carried. GB 50017 12.7.4 relies on "
            "friction under the base plate with a coefficient of 0.4 and otherwise a shear key, not the anchor bolts. "
            "EN 1993-1-8 6.2.2 adds the friction C_f,d·N_c,Ed (0.20 for sand-cement mortar) to the shear resistance of "
            "the anchor bolts, each the smaller of the table 3.4 bolt shear and α_bc·f_ub·A_s/γ_M2, when the holes "
            "are not oversized. The Hong Kong Code of Practice 2011 (9.4.2) counts no friction and has the anchor bolts "
            "carry the shear, each p_s·A_s from table 9.5. The result gives each resistance and the force left for a "
            "shear key."
        ),
        keywords=(
            "column base",
            "base plate",
            "shear transfer",
            "friction",
            "anchor bolt shear",
            "shear key",
            "EN 1993-1-8",
            "GB 50017",
            "Hong Kong steel code",
            "柱脚",
            "柱脚抗剪",
            "底板摩擦",
            "锚栓受剪",
            "抗剪键",
        ),
        inputs=(
            Param("shear_force", "Design horizontal shear at the base.", unit="kN", symbol="V", hard_min=0.0),
            Param(
                "compression_force",
                "Design axial compression in the column for the same load case; enter 0 if the column is in tension.",
                unit="kN",
                symbol="N_c",
                hard_min=0.0,
            ),
            Param(
                "bolt_count",
                "Number of anchor bolts in the base plate.",
                unit="1",
                symbol="n",
                hard_min=0.0,
                whole=True,
            ),
            Param(
                "stress_area",
                "Tensile stress area A_s of one anchor bolt (for example 353 mm² for M24).",
                unit="mm**2",
                symbol="A_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bolt_class",
                "Anchor bolt class of EN 1993-1-8 table 3.1; 10.9 is outside expression (6.2).",
                kind="choice",
                choices=tuple(BOLT_CLASSES),
            ),
            Param(
                "holes",
                "Base plate holes: normal clearance, or oversized (then EN counts no bolt shear).",
                kind="choice",
                choices=("normal", "oversized"),
                default="normal",
                default_reason="normal clearance holes",
            ),
            Param(
                "friction_coefficient",
                "EN friction coefficient C_f,d between base plate and grout.",
                unit="1",
                symbol="C_f,d",
                default=0.20,
                default_reason="value EN 1993-1-8 6.2.2(6) gives for sand-cement mortar; other grouts need tests",
                hard_min=0.0,
            ),
            Param(
                "gamma_m2",
                "EN partial factor γ_M2 for bolts.",
                unit="1",
                symbol="γ_M2",
                default=1.25,
                default_reason="recommended value in EN 1993-1-8 table 2.1 note; national annexes may differ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),  # fmt: skip
        outputs=(
            Output("gb_friction_resistance", "GB friction 0.4·N.", "kN", "0.4N"),
            Output("gb_shear_key_force", "Shear left for a key under GB.", "kN", "V_key,GB"),
            Output("gb_ratio", "V over the GB friction.", "1"),
            Output("en_shear_resistance", "EN F_v,Rd = F_f,Rd + n·F_vb,Rd.", "kN", "F_v,Rd"),
            Output("en_shear_key_force", "Shear left for a connector under EN.", "kN", "V_key,EN"),
            Output("en_ratio", "V over F_v,Rd.", "1"),
            Output("hk_shear_capacity", "Hong Kong n·p_s·A_s, no friction.", "kN", "nP_s"),
            Output("hk_ratio", "V over the Hong Kong bolt capacity.", "1"),
            Output("hk_bolt_shear_strength", "Hong Kong p_s of the bolt grade.", "MPa", "p_s", intermediate=True),
            Output("en_friction_resistance", "F_f,Rd = C_f,d·N_c,Ed.", "kN", "F_f,Rd", intermediate=True),
            Output("en_bolt_resistance", "F_vb,Rd per anchor bolt.", "kN", "F_vb,Rd", intermediate=True),
            Output("bolt_shear_f1", "F_1,vb,Rd = α_v·f_ub·A_s/γ_M2.", "kN", "F_1,vb,Rd", intermediate=True),
            Output("bolt_shear_f2", "F_2,vb,Rd = α_bc·f_ub·A_s/γ_M2.", "kN", "F_2,vb,Rd", intermediate=True),
            Output("alpha_bc", "α_bc = 0.44 − 0.0003·f_yb.", "1", "α_bc", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "GB:  V ≤ 0.4·N, else a shear key takes V − 0.4·N",
            "EN:  F_f,Rd = C_f,d·N_c,Ed",
            "EN:  F_1,vb,Rd = α_v·f_ub·A_s/γ_M2",
            "EN:  F_2,vb,Rd = α_bc·f_ub·A_s/γ_M2,   α_bc = 0.44 − 0.0003·f_yb",
            "EN:  F_v,Rd = F_f,Rd + n·min(F_1,vb,Rd, F_2,vb,Rd)",
            "HK:  V ≤ n·p_s·A_s  (no friction)",
        ),
        assumptions=(
            "The anchor bolt thread lies in the shear plane, so A_s and the threaded α_v of table 3.4 are used.",
            "All anchor bolts share the shear equally (EN 6.2.2(8)).",
        ),
        limitations=(
            "The shear key or shear connector itself (its welds and the concrete bearing) is not designed here.",
            "AISC Design Guide 1 is not covered.",
            "Hong Kong reductions for long joints, long grip and packing (9.3.6.1.4 to 9.3.6.1.6), and the tension and "
            "shear interaction (9.40) of anchor bolts that also carry uplift, are not applied.",
            "Bolt bearing on the base plate and the concrete edge failure of the anchors are not checked.",
        ),
        sources=(GB, EN, HK),
        related=("mechanical/G-6308", "mechanical/G-1110"),
        formula=_formula,
    )
)

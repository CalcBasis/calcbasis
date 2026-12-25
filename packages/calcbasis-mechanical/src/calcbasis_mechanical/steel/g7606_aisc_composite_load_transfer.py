"""mechanical/G-7606 — load transfer in axially loaded encased and filled composite members, AISC 360 section I6."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g5201_aisc_flange_local_bending import available

CALC_ID = "mechanical/G-7606"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_I6 = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, chapter I, section I6",
    publisher="AISC",
    license_status="method_cited",
    section="I6.1; I6.2a, equation I6-1; I6.2b, equations I6-2a and I6-2b; I6.3a to I6.3c, equations I6-3 to "
    "I6-5; I6.4",
    note="Force to be transferred: external force on the steel section V'r = P_r·(1 − F_y·A_s/P_no); on the "
    "concrete V'r = P_r·F_y·A_s/P_no (encased, compact or noncompact filled) or P_r·F_cr·A_s/P_no "
    "(slender filled), P_no by I2-7 (encased), I2-9a or I2-9c (filled, compact or noncompact) or I2-9e "
    "(filled, slender). The 2022 edition writes F_n for F_cr. Mechanisms, not superimposed, the largest "
    "may be used: direct bearing R_n = 1.7·f'c·A_1, φ_B = 0.65, Ω_B = 2.31; shear connection R_c = "
    "ΣQ_cv (available strengths of the anchors by I8.3); direct bond, filled members only, R_n = "
    "p_b·L_in·F_in with F_in = 2100·t/H² ≤ 0.7 MPa (rectangular) or 5300·t/D² ≤ 1.4 MPa (round), φ = "
    "0.50, Ω = 3.00. Load introduction length not more than twice the minimum transverse dimension "
    "(rectangular) or the diameter (round) above and below the load transfer region. Method cited; text "
    "not reproduced. Checked against the text of ANSI/AISC 360-22 (August 1, 2022, as revised in "
    "January 2025) on 2026-12-25.",
)


def bond_stress(shape: str, t: float, size: float) -> float:
    """F_in in MPa (equation I6-5 definitions), t and H or D in mm."""
    if shape == "rectangular":
        return min(2100.0 * t / size**2, 0.7)
    return min(5300.0 * t / size**2, 1.4)


def _formula(v, ctx):
    member, applied, basis = v["member_type"], v["load_applied_to"], v["design_basis"]
    pr, steel = v["required_force"], v["yield_strength"] * v["steel_area"] / 1000.0
    pno = v["squash_load"]
    slender = member == "filled_slender"
    if applied == "steel":
        if slender:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: equation I6-1 defines P_no only for encased and for compact or noncompact filled "
                "members. No result is returned.",
                hint="For a slender filled member apply the force to the concrete (I6-2b), or set up equilibrium "
                "of the section by I6.2c.",
            )
        fraction = steel / pno
        vr = pr * (1.0 - fraction)
    else:
        if slender:
            if v["wall_critical_stress"] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: a slender filled member loaded through the concrete needs wall_critical_stress "
                    "(F_cr from I2-10 or I2-11). No result is returned.",
                    hint="G-7601 reports F_cr for slender walls.",
                )
            fraction = v["wall_critical_stress"] * v["steel_area"] / 1000.0 / pno
        else:
            fraction = steel / pno
        vr = pr * fraction
    if fraction >= 1.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the steel share F·A_s/P_no = {fraction:.3f} is not below 1, so P_no cannot include the "
            "concrete. No result is returned.",
            hint="Check P_no: it is the squash load of the composite section, from G-7601 or G-7602.",
        )
    out = {"steel_share": fraction, "transfer_force": vr}
    capacities = {}
    if v["bearing_area"] is not None:
        if v["concrete_strength"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: direct bearing needs concrete_strength. No result is returned.",
                hint="Give f'c.",
            )
        rn = 1.7 * v["concrete_strength"] * v["bearing_area"] / 1000.0
        out["bearing_strength"] = available(rn, basis, 0.65, 2.31)
        capacities[1] = out["bearing_strength"]
    if v["anchor_strength"] is not None:
        out["anchor_strength_used"] = v["anchor_strength"]
        capacities[2] = v["anchor_strength"]
    bond_inputs = (v["bond_perimeter"], v["introduction_length"], v["wall_thickness"], v["outside_dimension"])
    if any(x is not None for x in bond_inputs):
        if member == "encased":
            ctx.warn(
                "bond_ignored", "I6.3 does not allow direct bond for encased members; the bond inputs are ignored."
            )
        elif any(x is None for x in bond_inputs):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: direct bond needs bond_perimeter, introduction_length, wall_thickness and "
                "outside_dimension. No result is returned.",
                hint="Give all four, or none to leave bond out.",
            )
        else:
            if v["shape"] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: direct bond needs shape (rectangular or round). No result is returned.",
                    hint="Give the tube shape.",
                )
            fin = bond_stress(v["shape"], v["wall_thickness"], v["outside_dimension"])
            rn = v["bond_perimeter"] * v["introduction_length"] * fin / 1000.0
            out["bond_stress"] = fin
            out["bond_strength"] = available(rn, basis, 0.50, 3.00)
            capacities[3] = out["bond_strength"]
            least = v["minimum_dimension"] if v["shape"] == "rectangular" else v["outside_dimension"]
            if least is not None and v["introduction_length"] > 2.0 * least + 1e-9:
                ctx.warn(
                    "introduction_length_long",
                    f"L_in = {v['introduction_length']:g} mm is more than twice {least:g} mm, the I6.4 limit.",
                )
    if not capacities:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give at least one force transfer mechanism: bearing_area, anchor_strength or the bond "
            "inputs. No result is returned.",
            hint="The transfer force alone is reported only when a mechanism is checked.",
        )
    best = max(capacities, key=capacities.get)
    out["available_strength"] = capacities[best]
    out["mechanism"] = float(best)
    out["utilization"] = vr / capacities[best]
    if out["utilization"] > 1.0:
        ctx.warn(
            "strength_exceeded",
            f"V'r is {out['utilization']:.2f} times the strongest single mechanism; mechanisms are not added.",
        )
    return out


def _p(name, description, unit, symbol, **k):
    return Param(name, description, unit=unit, symbol=symbol, **_POS, **k)


register(
    Calculation(
        id=CALC_ID,
        name="Load transfer in composite columns (AISC 360 I6)",
        version="1.1.0",
        summary=(
            "Longitudinal shear V'r that must pass between the steel and the concrete where an external force "
            "enters an encased or filled composite column, by AISC 360 section I6, and the available strength "
            "of direct bearing, shear connection and direct bond (filled members). The strongest single "
            "mechanism is used; mechanisms are not added."
        ),
        keywords=(
            "AISC 360",
            "I6",
            "load transfer",
            "force allocation",
            "composite column",
            "direct bond",
            "direct bearing",
            "shear connection",
            "LRFD",
            "ASD",
            "美标",
            "组合柱荷载传递",
            "钢管混凝土 粘结",
            "型钢混凝土 抗剪连接",
        ),
        inputs=(
            Param(
                "member_type",
                "encased: steel shape in concrete. filled_compact: concrete-filled tube, compact or noncompact "
                "walls. filled_slender: concrete-filled tube with slender walls.",
                kind="choice",
                choices=("encased", "filled_compact", "filled_slender"),
            ),
            Param(
                "load_applied_to",
                "steel: the whole external force is applied to the steel section (I6-1). concrete: the whole "
                "force is applied to the concrete (I6-2a, I6-2b).",
                kind="choice",
                choices=("steel", "concrete"),
            ),
            _p(
                "required_force",
                "Required external force P_r applied to the member, on the design basis chosen.",
                "kN",
                "P_r",
            ),
            _p("steel_area", "Area of the steel section.", "mm**2", "A_s"),
            _p("yield_strength", "Specified minimum yield stress of the steel section.", "MPa", "F_y"),
            _p(
                "squash_load",
                "P_no without length effects: I2-7 for encased members; for filled members I2-9a (compact), "
                "I2-9c (noncompact) or I2-9e (slender walls, force on the concrete). G-7601 and G-7602 "
                "report it.",
                "kN",
                "P_no",
            ),
            _p(
                "wall_critical_stress",
                "F_cr (F_n in the 2022 edition) of the slender wall (I2-10 or I2-11), for slender filled "
                "members loaded through the concrete.",
                "MPa",
                "F_cr",
                required=False,
            ),
            Param(
                "design_basis",
                "LRFD: φ·R_n, to compare with factored loads. ASD: R_n/Ω, to compare with service loads. No "
                "default: it must match the loads.",
                kind="choice",
                choices=("LRFD", "ASD"),
            ),
            _p(
                "bearing_area",
                "Loaded concrete area A_1 of an internal bearing mechanism (direct bearing).",
                "mm**2",
                "A_1",
                required=False,
            ),
            Param(
                "concrete_strength",
                "Specified compressive strength of the concrete, for direct bearing.",
                unit="MPa",
                symbol="f'_c",
                hard_min=21.0,
                hard_max=69.0,
                required=False,
            ),
            _p(
                "anchor_strength",
                "Sum ΣQ_cv of the available shear strengths of the anchors within the load "
                "introduction length (I8.3), on the design basis chosen.",
                "kN",
                "ΣQ_cv",
                required=False,
            ),
            Param(
                "shape",
                "Tube shape, for direct bond: rectangular or round.",
                kind="choice",
                choices=("rectangular", "round"),
                required=False,
            ),
            _p("bond_perimeter", "Perimeter p_b of the steel-concrete bond interface.", "mm", "p_b", required=False),
            _p("introduction_length", "Load introduction length L_in.", "mm", "L_in", required=False),
            _p("wall_thickness", "Design wall thickness t of the tube.", "mm", "t", required=False),
            _p(
                "outside_dimension",
                "Largest transverse dimension H (rectangular) or outside diameter D (round).",
                "mm",
                "H, D",
                required=False,
            ),
            _p(
                "minimum_dimension",
                "Smallest transverse dimension of a rectangular tube, to check L_in. Optional.",
                "mm",
                "B",
                required=False,
            ),
        ),
        outputs=(
            Output("transfer_force", "Longitudinal shear to be transferred.", "kN", "V'_r"),
            Output("available_strength", "Available strength of the strongest mechanism given.", "kN", "R_c"),
            Output("utilization", "V'_r/R_c.", "1"),
            Output("mechanism", "1 direct bearing, 2 shear connection, 3 direct bond.", "1"),
            Output("steel_share", "F_y·A_s/P_no, or F_cr·A_s/P_no for slender filled members.", "1", intermediate=True),
            Output("bearing_strength", "Available direct bearing strength.", "kN", "R_B", intermediate=True),
            Output("anchor_strength_used", "ΣQ_cv as given.", "kN", "ΣQ_cv", intermediate=True),
            Output("bond_stress", "Nominal bond stress F_in.", "MPa", "F_in", intermediate=True),
            Output("bond_strength", "Available direct bond strength.", "kN", "R_bond", intermediate=True),
        ),
        formulas=(
            "force on steel: V'_r = P_r·(1 − F_y·A_s/P_no)",
            "force on concrete: V'_r = P_r·F_y·A_s/P_no",
            "force on concrete, slender filled: V'_r = P_r·F_cr·A_s/P_no",
            "direct bearing: R_n = 1.7·f'_c·A_1, φ_B = 0.65, Ω_B = 2.31",
            "shear connection: R_c = ΣQ_cv",
            "direct bond: R_n = p_b·L_in·F_in, φ = 0.50, Ω = 3.00",
            "rectangular: F_in = 2100·t/H² ≤ 0.7 MPa",
            "round: F_in = 5300·t/D² ≤ 1.4 MPa",
            "R_c = largest single mechanism (not added)",
            "L_in ≤ 2·B (rectangular) or 2·D (round)",
        ),
        assumptions=(
            "The whole external force is applied either to the steel or to the concrete; forces applied to both "
            "at once (I6.2c) need an equilibrium analysis and are not covered.",
            "Direct bond is not used for encased members (I6.3).",
        ),
        limitations=(
            "The anchor strengths ΣQ_cv by I8.3 are inputs; they are not computed here.",
            "Bearing of external forces on the concrete (J8) and anchor spacing (I8.3e) are not checked.",
            "Direct bond may not be used where a bond failure would let the concrete slip without control "
            "(I6.3). The calculation cannot see this.",
        ),
        sources=(AISC_I6,),
        related=("mechanical/G-7601", "mechanical/G-7602", "mechanical/G-7505"),
        formula=_formula,
    )
)

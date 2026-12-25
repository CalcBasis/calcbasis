"""mechanical/G-7766 — forces of coupled composite plate shear walls, AISC 341-22 section H8.3c."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7766"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    hinge = 1.2 * v["beam_expected_moment"]
    factor = hinge / v["beam_design_moment"]
    if factor < 1.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the coupling beams are weaker than their design moment. No result is returned.",
            hint="Check the two moments. The design moment is the mean of all storeys.",
        )
    axial = v["beams"] * 2.0 * hinge / v["beam_clear_span"]
    total = factor * v["overturning_moment"]
    couple = axial * v["wall_distance"]
    rest = total - couple
    if rest <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the couple of the walls is larger than the whole overturning moment. No result is returned.",
            hint="The coupling beams are too strong for this load, or a length is wrong.",
        )
    push, pull = v["stiffness_compression_wall"], v["stiffness_tension_wall"]
    share = push / (push + pull)
    shear = 4.0 * factor * v["base_shear"]
    out = {
        "moment_compression_wall": share * rest,
        "moment_tension_wall": (1.0 - share) * rest,
        "axial_compression_wall": v["gravity_force"] + axial,
        "axial_tension_wall": v["gravity_force"] - axial,
        "shear_compression_wall": share * shear,
        "shear_tension_wall": (1.0 - share) * shear,
        "coupling_axial_force": axial,
        "amplification": factor,
        "coupling_ratio": couple / total,
        "amplified_moment": total,
    }
    if out["axial_tension_wall"] < 0.0:
        ctx.warn("wall_in_tension", "One wall is in tension. Check its bending strength with this tension.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Coupled composite walls: axial force, moment and shear at the base (AISC 341-22)",
        version="1.0.0",
        summary="Forces at the base of two composite plate shear walls when all coupling beams between them have formed plastic hinges: axial force, moment and amplified shear of each wall.",
        keywords=(
            "AISC 341",
            "seismic provisions",
            "抗震 美标 AISC 341",
            "coupled composite plate shear wall",
            "CC-PSW/CF required strength",
            "coupled wall axial force",
            "coupling beam plastic hinges sum",
            "overturning moment amplification gamma",
            "SpeedCore wall demand",
            "联肢 组合剪力墙",
            "双肢墙 倾覆弯矩 轴力",
            "连梁 塑性铰 墙肢 内力",
            "AISC 341 H8.3c",
        ),
        inputs=(
            Param(
                "beams",
                "Number of coupling beams over the height, one for each storey.",
                unit="1",
                symbol="n",
                whole=True,
                hard_min=1.0,
                hard_max=200.0,
            ),
            Param(
                "beam_expected_moment",
                "Expected moment strength of a coupling beam, from mechanical/G-7765. With different beams use the mean.",
                unit="kN*m",
                symbol="M_pe",
                **_POS,
            ),
            Param(
                "beam_design_moment",
                "Moment of a coupling beam from the frame analysis, mean of all storeys.",
                unit="kN*m",
                symbol="M_ucb",
                **_POS,
            ),
            Param("beam_clear_span", "Clear span of the coupling beams.", unit="m", symbol="L_cb", **_POS),
            Param(
                "overturning_moment",
                "Overturning moment at the base from the frame analysis with design loads.",
                unit="kN*m",
                symbol="M_ot",
                **_POS,
            ),
            Param("base_shear", "Shear at the base from the same analysis.", unit="kN", symbol="V_base", **_POS),
            Param("wall_distance", "Distance between the centroids of the two walls.", unit="m", symbol="L_w", **_POS),
            Param(
                "stiffness_compression_wall",
                "Effective bending stiffness of the wall in compression, from mechanical/G-7764.",
                unit="MN*m^2",
                symbol="EI_1",
                **_POS,
            ),
            Param(
                "stiffness_tension_wall",
                "Effective bending stiffness of the wall in tension.",
                unit="MN*m^2",
                symbol="EI_2",
                **_POS,
            ),
            Param(
                "gravity_force",
                "Compression of each wall from the gravity loads of the load combination.",
                unit="kN",
                symbol="P_g",
                default=0.0,
                default_reason="No gravity load.",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("moment_compression_wall", "Moment of the wall in compression.", "kN*m", "M_1"),
            Output("moment_tension_wall", "Moment of the wall in tension.", "kN*m", "M_2"),
            Output("axial_compression_wall", "Axial force of the wall in compression.", "kN", "P_1"),
            Output("axial_tension_wall", "Axial force of the other wall. A negative value is tension.", "kN", "P_2"),
            Output("shear_compression_wall", "Required shear of the wall in compression.", "kN", "V_1"),
            Output("shear_tension_wall", "Required shear of the wall in tension.", "kN", "V_2"),
            Output("coupling_ratio", "Part of the overturning moment carried by the couple of axial forces.", "1", "κ"),
            Output("coupling_axial_force", "Axial force from the coupling beams.", "kN", "P_w", intermediate=True),
            Output(
                "amplification",
                "Factor from the design load to hinges in all coupling beams.",
                "1",
                "γ_1",
                intermediate=True,
            ),
            Output("amplified_moment", "Overturning moment with this factor.", "kN*m", "M_a", intermediate=True),
        ),
        formulas=(
            "γ_1 = Σ(1.2·M_pe)/ΣM_ucb",
            "P_w = n·2.4·M_pe/L_cb",
            "M_a = γ_1·M_ot, κ = P_w·L_w/M_a",
            "M_1 = EI_1/(EI_1 + EI_2)·(M_a − P_w·L_w), M_2 = M_a − P_w·L_w − M_1",
            "P_1 = P_g + P_w, P_2 = P_g − P_w",
            "V_1 = 4·γ_1·V_base·EI_1/(EI_1 + EI_2), V_2 = 4·γ_1·V_base − V_1",
        ),
        assumptions=(
            "Two walls with one row of coupling beams, and all beams have the same clear span.",
            "The shear splits like the moment, by bending stiffness.",
            "The factor 4 is applied to the shear that belongs to the amplified moment.",
        ),
        limitations=(
            "The joint of the wall to the foundation needs the plastic moment of the wall instead, see mechanical/G-7763.",
            "The stiffness of a wall in tension is lower because of cracks. Enter a value that counts this.",
            "Walls with C, I or L shape can be used if their centroids and stiffness are known.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 341-22, Seismic Provisions for Structural Steel Buildings, September 26, 2022",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Section H8.3c, equation H8-7; commentary H8.3c, equations C-H8-1 and C-H8-2",
                note="Hinges in all coupling beams, wall axial force, moment split and shear factor of 4. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
            Source(
                title="Statics and plane geometry of this calculation",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Derived for this calculation",
                note="Couple of the wall axial forces and split of the moment by bending stiffness.",
            ),
        ),
        related=(
            "mechanical/G-7765",
            "mechanical/G-7763",
            "mechanical/G-7764",
        ),
        formula=_formula,
    )
)

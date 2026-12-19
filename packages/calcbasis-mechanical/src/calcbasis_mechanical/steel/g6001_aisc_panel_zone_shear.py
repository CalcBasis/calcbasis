"""mechanical/G-6001 — column web panel-zone shear, AISC 360 section J10.6."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g5201_aisc_flange_local_bending import BASIS, REQUIRED, finish

CALC_ID = "mechanical/G-6001"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_J10_6 = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, chapter J, section J10.6 "
    "(web panel-zone shear)",
    publisher="AISC",
    license_status="method_cited",
    section="J10.6, equations J10-9 to J10-12",
    note="φ = 0.90, Ω = 1.67. Panel-zone deformation not accounted for in the analysis: R_n = 0.60·F_y·d_c·t_w "
    "for αP_r ≤ 0.4P_y, and 0.60·F_y·d_c·t_w·(1.4 − αP_r/P_y) above. Accounted for: R_n = 0.60·F_y·d_c·t_w·"
    "(1 + 3b_cf·t_cf²/(d_b·d_c·t_w)) for αP_r ≤ 0.75P_y, times (1.9 − 1.2αP_r/P_y) above. P_y = F_y·A_g; "
    "α = 1.0 (LRFD), 1.6 (ASD). Method cited; text not reproduced. "
    "Checked against the text of ANSI/AISC 360-16 (printing of July 7, 2016) on 2026-12-19; the 2022 "
    "edition was not read.",
)

ALPHA = {"LRFD": 1.0, "ASD": 1.6}


def panel_zone(fy, dc, tw, ratio, deformation, bcf=None, tcf=None, db=None):
    """(R_n in N, axial factor, flange term) for ratio = αP_r/P_y."""
    base = 0.60 * fy * dc * tw
    if deformation == "not_considered":
        axial = 1.0 if ratio <= 0.4 else 1.4 - ratio
        return base * axial, axial, 1.0
    flange = 1.0 + 3.0 * bcf * tcf**2 / (db * dc * tw)
    axial = 1.0 if ratio <= 0.75 else 1.9 - 1.2 * ratio
    return base * flange * axial, axial, flange


def _formula(v, ctx):
    fy, dc, tw = v["yield_strength"], v["column_depth"], v["web_thickness"]
    py = fy * v["gross_area"]
    ratio = ALPHA[v["design_basis"]] * v["axial_force"] * 1000.0 / py
    if ratio > 1.0:
        raise CalcError(
            "out_of_scope",
            f"αP_r/P_y = {ratio:.2f} exceeds 1: the column cannot carry the axial force.",
            hint="Check the axial force, its basis (LRFD or ASD) and the gross area.",
        )
    if v["panel_deformation"] == "considered":
        missing = [n for n in ("flange_width", "flange_thickness", "beam_depth") if v[n] is None]
        if missing:
            raise CalcError(
                "invalid_value",
                "With panel-zone deformation considered, the column flange and beam depth are needed.",
                hint="Enter " + ", ".join(missing) + ".",
            )
    rn, axial, flange = panel_zone(
        fy, dc, tw, ratio, v["panel_deformation"], v["flange_width"], v["flange_thickness"], v["beam_depth"]
    )
    out = {
        "nominal_strength": rn / 1000.0,
        "axial_ratio": ratio,
        "axial_factor": axial,
        "flange_factor": flange,
        "yield_axial": py / 1000.0,
    }
    if axial < 1.0:
        ctx.warn("axial_reduction", "The axial force exceeds the threshold: the panel-zone strength is reduced.")
    return finish(out, v, ctx, 0.90, 1.67)


register(
    Calculation(
        id=CALC_ID,
        name="Column web panel-zone shear (AISC 360 J10.6)",
        version="1.0.0",
        summary=(
            "Shear strength of the column web panel zone at a moment connection by AISC 360 section J10.6, "
            "with the reduction for high axial force, in the two forms: panel-zone deformation not considered "
            "in the frame analysis (J10-9, J10-10), or considered (J10-11, J10-12, with the column flange "
            "contribution). φ = 0.90 and Ω = 1.67."
        ),
        keywords=(
            "AISC 360 J10.6",
            "panel zone shear",
            "column web panel zone",
            "beam to column moment connection",
            "doubler plate need",
            "0.60 Fy dc tw",
            "LRFD",
            "ASD",
            "美标",
            "节点域受剪",
            "柱腹板节点域",
            "梁柱刚接",
        ),
        inputs=(
            Param(
                "yield_strength",
                "Specified minimum yield stress of the column web. No default: it depends on the steel.",
                unit="MPa",
                symbol="F_y",
                soft_min=200.0,
                soft_max=700.0,
                range_reason="Structural steels covered by AISC 360 lie in this range.",
                **_POS,
            ),
            Param("column_depth", "Depth of the column.", unit="mm", symbol="d_c", **_POS),
            Param("web_thickness", "Thickness of the column web.", unit="mm", symbol="t_w", **_POS),
            Param("gross_area", "Gross area of the column.", unit="mm**2", symbol="A_g", **_POS),
            Param(
                "axial_force",
                "Required axial strength of the column, on the same basis as the shear (LRFD or ASD). Enter 0 for "
                "none.",
                unit="kN",
                symbol="P_r",
                hard_min=0.0,
            ),
            Param(
                "panel_deformation",
                "not_considered: the frame analysis ignores inelastic panel-zone deformation. considered: it "
                "accounts for it.",
                kind="choice",
                choices=("not_considered", "considered"),
            ),
            BASIS,
            Param(
                "flange_width",
                "Width of the column flange. Needed when deformation is considered.",
                unit="mm",
                symbol="b_cf",
                required=False,
                **_POS,
            ),
            Param(
                "flange_thickness",
                "Thickness of the column flange. Needed when deformation is considered.",
                unit="mm",
                symbol="t_cf",
                required=False,
                **_POS,
            ),
            Param(
                "beam_depth",
                "Depth of the beam. Needed when deformation is considered.",
                unit="mm",
                symbol="d_b",
                required=False,
                **_POS,
            ),
            REQUIRED,
        ),
        outputs=(
            Output("available_strength", "φ·R_n (LRFD) or R_n/Ω (ASD).", "kN", "R_c"),
            Output("nominal_strength", "Nominal panel-zone shear strength.", "kN", "R_n"),
            Output("utilization", "R_r/R_c, when the required shear is given.", "1"),
            Output("axial_ratio", "αP_r/P_y.", "1", "αP_r/P_y", intermediate=True),
            Output("axial_factor", "Reduction for axial force (1 below the threshold).", "1", intermediate=True),
            Output("flange_factor", "1 + 3b_cf·t_cf²/(d_b·d_c·t_w), or 1.", "1", intermediate=True),
            Output("yield_axial", "P_y = F_y·A_g.", "kN", "P_y", intermediate=True),
        ),
        formulas=(
            "Not considered, αP_r ≤ 0.4P_y: R_n = 0.60·F_y·d_c·t_w",
            "Not considered, αP_r > 0.4P_y: R_n = 0.60·F_y·d_c·t_w·(1.4 − αP_r/P_y)",
            "Considered, αP_r ≤ 0.75P_y: R_n = 0.60·F_y·d_c·t_w·(1 + 3b_cf·t_cf²/(d_b·d_c·t_w))",
            "Considered, αP_r > 0.75P_y: the above times (1.9 − 1.2·αP_r/P_y)",
            "α = 1.0 (LRFD), 1.6 (ASD); P_y = F_y·A_g",
            "R_c = 0.90·R_n (LRFD) or R_n/1.67 (ASD)",
        ),
        assumptions=(
            "The required panel-zone shear (from the beam flange forces less the column shear) is found "
            "separately and entered as R_r.",
        ),
        limitations=(
            "Doubler plates (section J10.9) and diagonal stiffeners are not designed here.",
            "Seismic panel-zone requirements of AISC 341 are not covered.",
        ),
        sources=(AISC_J10_6,),
        related=("mechanical/G-5202", "mechanical/G-5205"),
        formula=_formula,
    )
)

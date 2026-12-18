"""mechanical/G-4204 — equivalent moment factors β_mx and β_tx, GB 50017 clause 8.2.1."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4204"

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="8.2.1",
    note="Equivalent moment factors for members supported at both ends and columns of non-sway frames. "
    "End moments only: β_mx = 0.6 + 0.4·M_2/M_1, β_tx = 0.65 + 0.35·M_2/M_1. Transverse load only: "
    "β_mx = 1 − 0.36·N/N_cr (one concentrated load at midspan) or 1 − 0.18·N/N_cr (uniform load over the "
    "span), β_tx = 1.0. Method cited; text not reproduced. "
    "Checked against a public online copy of the text of GB 50017-2017 on 2026-12-18.",
)


def _formula(v, ctx):
    loading = v["loading"]
    if loading == "end_moments":
        ratio = v["end_moment_ratio"]
        if ratio is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID} needs end_moment_ratio (M_2/M_1) when loading is end_moments. No result is returned.",
                hint="Give M_2/M_1 between -1 (reverse curvature) and 1 (uniform moment).",
            )
        return {"beta_mx": 0.6 + 0.4 * ratio, "beta_tx": 0.65 + 0.35 * ratio}
    n, ncr = v["axial_force"], v["critical_force"]
    if n is None or ncr is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID} needs axial_force and critical_force when the member carries transverse load. "
            "No result is returned.",
            hint="N_cr = π²·E·I/(μ·l)² in the plane of bending.",
        )
    if n >= ncr:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the axial force ({n:g} kN) is not below the elastic "
            f"critical force ({ncr:g} kN). No result is returned.",
            hint="The member buckles elastically under this force; check N_cr.",
        )
    coefficient = 0.36 if loading == "point_load_midspan" else 0.18
    return {"beta_mx": 1.0 - coefficient * n / ncr, "beta_tx": 1.0}


register(
    Calculation(
        id=CALC_ID,
        name="Equivalent moment factors β_mx and β_tx (GB 50017 8.2.1)",
        version="1.0.0",
        summary=(
            "Equivalent moment factors for the beam-column stability checks of GB 50017 clause 8.2.1, for members "
            "supported at both ends and columns of non-sway frames. With end moments only: β_mx = 0.6 + 0.4·M_2/M_1 "
            "in the plane of bending and β_tx = 0.65 + 0.35·M_2/M_1 out of plane. With transverse load only: "
            "β_mx = 1 − 0.36·N/N_cr for one concentrated load at midspan or 1 − 0.18·N/N_cr for uniform load, "
            "and β_tx = 1.0."
        ),
        keywords=(
            "GB 50017",
            "equivalent moment factor",
            "beta mx",
            "beta tx",
            "beam-column",
            "国标",
            "等效弯矩系数",
            "压弯构件",
            "端弯矩比",
            "横向荷载",
        ),
        inputs=(
            Param(
                "loading",
                "end_moments: end moments without transverse load. point_load_midspan: one concentrated transverse "
                "load at midspan, no end moments. uniform_load: uniform transverse load over the span, no end moments.",
                kind="choice",
                choices=("end_moments", "point_load_midspan", "uniform_load"),
            ),
            Param(
                "end_moment_ratio",
                "M_2/M_1 with |M_1| ≥ |M_2|: positive when the member bends in single curvature, negative in "
                "reverse curvature. Needed for end_moments.",
                symbol="M_2/M_1",
                required=False,
                hard_min=-1.0,
                hard_max=1.0,
            ),
            Param(
                "axial_force",
                "Design axial compression. Needed with transverse load.",
                unit="kN",
                symbol="N",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "critical_force",
                "Elastic critical force N_cr = π²·E·I/(μ·l)² in the plane of bending. Needed with transverse load.",
                unit="kN",
                symbol="N_cr",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("beta_mx", "Equivalent moment factor for stability in the plane of bending.", "1", "β_mx"),
            Output("beta_tx", "Equivalent moment factor for stability out of the plane of bending.", "1", "β_tx"),
        ),
        formulas=(
            "end moments only: β_mx = 0.6 + 0.4·M_2/M_1,   β_tx = 0.65 + 0.35·M_2/M_1",
            "one concentrated load at midspan: β_mx = 1 − 0.36·N/N_cr,   β_tx = 1.0",
            "uniform load over the span: β_mx = 1 − 0.18·N/N_cr,   β_tx = 1.0",
        ),
        assumptions=(
            "Member supported at both ends against sway, or a column of a non-sway frame.",
            "For β_tx the moments are those within the segment between out-of-plane supports.",
        ),
        limitations=(
            "End moments acting together with transverse load are not covered: the standard then adds the two "
            "moment terms, each with its own factor.",
            "Sway-frame columns and cantilevers are not covered; the standard takes 1.0 for most of those cases.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-4202", "mechanical/G-4203", "mechanical/G-4108"),
        formula=_formula,
    )
)

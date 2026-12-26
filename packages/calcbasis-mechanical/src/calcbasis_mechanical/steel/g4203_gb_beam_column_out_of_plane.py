"""mechanical/G-4203 — out-of-plane stability of a solid-web beam-column, GB 50017 clause 8.2.1."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4203"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="8.2.1",
    note="Stability out of the plane of bending of a solid-web member in compression and bending, "
    "N/(φ_y·A·f) + η·β_tx·M_x/(φ_b·W_1x·f) ≤ 1.0, with η = 1.0 for open sections and 0.7 for closed sections. "
    "Method cited; text not reproduced. "
    "Checked against a public online copy of the text of GB 50017-2017 on 2026-12-18.",
)


def _formula(v, ctx):
    eta = 1.0 if v["section"] == "open" else 0.7
    f = v["design_strength"]
    axial_term = v["axial_force"] * 1000.0 / (v["stability_factor_y"] * v["area"] * f)
    bending_term = (
        eta * v["beta_tx"] * v["moment_x"] * 1.0e6 / (v["beam_stability_factor"] * v["section_modulus_1x"] * f)
    )
    out = {"utilization": axial_term + bending_term, "axial_term": axial_term, "bending_term": bending_term, "eta": eta}
    if v["section"] == "closed" and v["beam_stability_factor"] != 1.0:
        ctx.warn(
            "closed_section_factor",
            f"Clause 8.2.1 takes φ_b = 1.0 for closed sections; {v['beam_stability_factor']:g} was entered and used.",
        )
    if out["utilization"] > 1.0:
        ctx.warn("stability_exceeded", f"The out-of-plane stability check fails: utilization {out['utilization']:.2f}.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Out-of-plane stability of beam-columns (GB 50017 8.2.1)",
        version="1.0.1",
        summary=(
            "Stability check out of the plane of bending of a solid-web steel member under compression and bending "
            "about its x axis by GB 50017 clause 8.2.1: N/(φ_y·A·f) + η·β_tx·M_x/(φ_b·W_1x·f) ≤ 1.0. φ_y is the "
            "column stability factor about the y axis (G-2302), φ_b the beam overall stability factor (G-3205), "
            "β_tx the equivalent moment factor (G-4204) and η = 1.0 for open sections, 0.7 for closed sections."
        ),
        keywords=(
            "GB 50017",
            "beam-column stability",
            "out-of-plane stability",
            "lateral-torsional buckling",
            "beta tx",
            "国标",
            "压弯构件",
            "压弯构件稳定",
            "弯矩作用平面外稳定",
            "平面外稳定",
            "等效弯矩系数",
        ),
        inputs=(
            Param("axial_force", "Design axial compression.", unit="kN", symbol="N", **_POS),
            Param(
                "moment_x",
                "Largest design bending moment within the segment between out-of-plane supports, about the x axis.",
                unit="kN*m",
                symbol="M_x",
                hard_min=0.0,
            ),
            Param("area", "Gross cross-sectional area.", unit="mm**2", symbol="A", **_POS),
            Param(
                "stability_factor_y",
                "Stability factor φ_y of the axially compressed member out of the plane of bending (G-2302).",
                symbol="φ_y",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "beam_stability_factor",
                "Overall stability factor φ_b of the member in uniform bending (G-3205). Use 1.0 for closed sections.",
                symbol="φ_b",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "section_modulus_1x",
                "Gross section modulus about the x axis for the most compressed fibre.",
                unit="mm**3",
                symbol="W_1x",
                **_POS,
            ),
            Param(
                "design_strength",
                "Design strength f of the steel for the grade and thickness, for example 215 MPa for Q235 and "
                "305 MPa for Q355 up to 16 mm. No default: it depends on the steel.",
                unit="MPa",
                symbol="f",
                soft_min=150.0,
                soft_max=500.0,
                range_reason="Design strengths of the grades in GB 50017 (Q235 to Q460) lie in this range.",
                **_POS,
            ),
            Param(
                "section",
                "open: I, H, T and channel sections (η = 1.0). closed: box and tube sections (η = 0.7).",
                kind="choice",
                choices=("open", "closed"),
            ),
            Param(
                "beta_tx",
                "Equivalent moment factor β_tx for the segment between out-of-plane supports (G-4204).",
                symbol="β_tx",
                default=1.0,
                default_reason="uniform moment, the most severe case; smaller values need the moment diagram",
                hard_max=1.0,
                **_POS,
            ),
        ),
        outputs=(
            Output("utilization", "Sum of the axial and bending terms; at most 1.0 to pass.", "1"),
            Output("axial_term", "N/(φ_y·A·f).", "1", intermediate=True),
            Output("bending_term", "η·β_tx·M_x/(φ_b·W_1x·f).", "1", intermediate=True),
            Output("eta", "Section influence factor.", "1", "η", intermediate=True),
        ),
        formulas=(
            "N/(φ_y·A·f) + η·β_tx·M_x/(φ_b·W_1x·f) ≤ 1.0",
            "η = 1.0 for open sections, η = 0.7 for closed sections",
        ),
        assumptions=("Solid-web member bent about its x axis in a plane of symmetry.",),
        limitations=(
            "Stability in the plane of bending (G-4202) and section strength (G-4201) are separate checks.",
            "Biaxial bending (clause 8.2.5) is not covered.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-4202", "mechanical/G-4204", "mechanical/G-2302", "mechanical/G-3205"),
        formula=_formula,
    )
)

"""mechanical/G-3608 — deflection of a beam from shear deformation."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3608"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

MECHANICS = Source(
    title="Shear deflection of beams (Timoshenko beam theory; strength of materials)",
    license_status="public_domain",
    note="The slope added by shear is V/(G·A_v), so the shear deflection between a support and a point is the "
    "area of the shear diagram over G·A_v. For a simple span or a cantilever with loads in one direction that "
    "area equals the largest bending moment: δ_s = M_max/(G·A_v).",
)


def _formula(v, ctx):
    shear = v["max_moment"] * 1.0e6 / (v["shear_modulus"] * v["shear_area"])
    out = {"shear_deflection": shear}
    if v["bending_deflection"] is not None:
        out["total_deflection"] = shear + v["bending_deflection"]
        if v["bending_deflection"] > 0.0:
            out["shear_share"] = shear / out["total_deflection"]
            if out["shear_share"] > 0.10:
                ctx.warn(
                    "shear_deflection_significant",
                    f"Shear deformation is {100.0 * out['shear_share']:.0f} % of the total deflection and should "
                    "not be neglected.",
                )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Shear deflection of a beam",
        version="1.0.0",
        summary=(
            "The part of a beam's deflection that comes from shear deformation, which ordinary beam formulae "
            "leave out. It matters for short deep beams, castellated and cellular beams, trusses treated as "
            "beams and sandwich panels. For a simple span or a cantilever it is the largest moment divided by "
            "G times the shear area."
        ),
        keywords=(
            "shear deflection",
            "shear deformation",
            "Timoshenko beam",
            "deep beam deflection",
            "shear area",
            "castellated beam",
            "short beam",
            "GAv",
            "剪切变形",
            "剪切挠度",
            "短梁",
            "蜂窝梁",
            "挠度修正",
        ),
        inputs=(
            Param(
                "max_moment",
                "Largest bending moment in the simple span, or the fixed-end moment of the cantilever.",
                unit="kN*m",
                symbol="M_max",
                hard_min=0.0,
            ),
            Param(
                "shear_area",
                "Shear area: about the web area h·t_w for an I-section, A/1.2 for a solid rectangle.",
                unit="mm**2",
                symbol="A_v",
                **_POS,
            ),
            Param(
                "shear_modulus",
                "Shear modulus.",
                unit="MPa",
                symbol="G",
                default=81000.0,
                default_reason="about 81,000 MPa for steel as in EN 1993-1-1; AISC 360 uses 77,200 MPa and "
                "GB 50017 79,000 MPa",
                **_POS,
            ),
            Param(
                "bending_deflection",
                "Deflection from bending alone at the same point (G-3601). Optional.",
                unit="mm",
                symbol="δ_b",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("shear_deflection", "Deflection from shear deformation.", "mm", "δ_s"),
            Output("total_deflection", "Bending plus shear deflection (when the bending part is given).", "mm", "δ"),
            Output("shear_share", "δ_s/δ.", "1", intermediate=True),
        ),
        formulas=(
            "δ_s = M_max/(G·A_v)",
            "simple span, uniform load: δ_s = w·L²/(8·G·A_v)",
            "simple span, point load at midspan: δ_s = P·L/(4·G·A_v)",
            "cantilever, point load at the end: δ_s = P·L/(G·A_v)",
            "δ = δ_b + δ_s",
        ),
        assumptions=(
            "Simple span, or cantilever, with all loads acting in the same direction, so that the largest "
            "deflection and the largest moment occur where the shear changes sign or at the free end.",
            "Constant shear area along the beam.",
        ),
        limitations=(
            "Continuous and fixed-ended beams need the shear diagram integrated span by span; this shortcut "
            "does not apply.",
            "For beams with web openings an equivalent shear area must be worked out first.",
        ),
        sources=(MECHANICS,),
        related=("mechanical/G-3601", "mechanical/G-3606"),
        formula=_formula,
    )
)

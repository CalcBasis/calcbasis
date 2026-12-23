"""mechanical/G-7106 — cold-formed steel beam by the Direct Strength Method, AISI 2004 appendix 1."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._dsm import POS, SCHAFER, available, basis_params, distortional_strength, local_strength, warn_missing

CALC_ID = "mechanical/G-7106"

BASAGLIA = Source(
    title="C. Basaglia and D. Camotim, On the direct strength design of continuous cold-formed steel beams, 20th "
    "International Specialty Conference on Cold-Formed Steel Structures, St. Louis, 2010",
    publisher="Missouri University of Science and Technology",
    url="https://core.ac.uk/download/229101515.pdf",
    license_status="method_cited",
    section="equations (1) to (3)",
    note="Gives the curve for lateral-torsional buckling with the limits λ_e = 0.60 and 1.336, read as extracted text "
    "on 2026-12-22. The three branches meet at these limits, which confirms the reading. Method cited; text not "
    "reproduced.",
)


def global_moment(my: float, mcre: float) -> float:
    """Strength for lateral-torsional buckling; the limits are λ_e = 0.60 and 1.336."""
    ratio = my / mcre
    if ratio <= 0.36:
        return my
    if ratio <= 1.336**2:
        return min(my, 10.0 / 9.0 * (1.0 - 10.0 / 36.0 * ratio) * my)
    return mcre


def _formula(v, ctx):
    my = v["yield_strength"] * v["section_modulus"] / 1e6
    warn_missing(
        v,
        ctx,
        {
            "global_buckling_moment": ("global_not_checked", "No global buckling moment: the beam is taken as braced."),
            "distortional_buckling_moment": (
                "distortional_not_checked",
                "No distortional buckling moment: that mode is not checked. Leave it out only if the section has none.",
            ),
        },
    )
    out = {"yield_moment": my}
    mne = my
    if v["global_buckling_moment"] is not None:
        mne = global_moment(my, v["global_buckling_moment"])
        out["global_slenderness"] = math.sqrt(my / v["global_buckling_moment"])
    strengths = [mne, local_strength(mne, v["local_buckling_moment"])]
    out["global_strength"], out["local_strength"] = strengths
    out["local_slenderness"] = math.sqrt(mne / v["local_buckling_moment"])
    if v["distortional_buckling_moment"] is not None:
        mcrd = v["distortional_buckling_moment"]
        out["distortional_strength"] = distortional_strength(my, mcrd, limit=0.673, factor=0.22, power=0.5)
        out["distortional_slenderness"] = math.sqrt(my / mcrd)
        strengths.append(out["distortional_strength"])
    out["nominal_strength"] = min(strengths)
    out["available_strength"] = available(out["nominal_strength"], v["design_basis"], v["prequalified"], 0.90, 1.67)
    if v["moment"] is not None:
        out["utilization"] = v["moment"] / out["available_strength"]
        if out["utilization"] > 1.0:
            ctx.warn("strength_exceeded", "The moment is above the available strength.")
    return out


def _moment(name, text, symbol, **extra):
    return Param(name, text, unit="kN*m", symbol=symbol, **POS, **extra)


register(
    Calculation(
        id=CALC_ID,
        name="Cold-formed steel beam by the Direct Strength Method (AISI)",
        version="1.0.0",
        summary=(
            "Bending strength of a cold-formed steel beam from its elastic buckling moments by the Direct Strength "
            "Method of AISI: lateral-torsional, local with global interaction, and distortional buckling."
        ),
        keywords=(
            "direct strength method beam",
            "DSM cold-formed steel bending",
            "AISI S100 flexural strength",
            "distortional buckling moment strength",
            "lateral-torsional buckling cold-formed purlin",
            "CUFSM finite strip beam strength",
            "lipped channel joist bending",
            "冷弯薄壁 直接强度法 受弯",
            "畸变屈曲 弯矩 承载力",
        ),
        inputs=(
            Param(
                "section_modulus",
                "Gross elastic section modulus to the fibre that yields first.",
                unit="mm^3",
                symbol="S_f",
                **POS,
            ),
            Param(
                "yield_strength",
                "Yield stress.",
                unit="MPa",
                symbol="F_y",
                hard_min=150.0,
                hard_max=700.0,
            ),
            _moment("local_buckling_moment", "Elastic local buckling moment, from a finite strip analysis.", "M_crl"),
            _moment(
                "distortional_buckling_moment",
                "Elastic distortional buckling moment, from the same analysis.",
                "M_crd",
                required=False,
            ),
            _moment(
                "global_buckling_moment",
                "Elastic lateral-torsional buckling moment for the unbraced length. Leave out for a fully braced beam.",
                "M_cre",
                required=False,
            ),
            *basis_params("0.90", "1.67"),
            _moment("moment", "Required flexural strength M_u or M_a.", "M_r", required=False),
        ),
        outputs=(
            Output("available_strength", "Available flexural strength, φ·M_n or M_n/Ω.", "kN*m", "M_a"),
            Output("nominal_strength", "Least of the three strengths.", "kN*m", "M_n"),
            Output("global_strength", "Strength for lateral-torsional buckling.", "kN*m", "M_ne"),
            Output("local_strength", "Strength for local buckling, with global interaction.", "kN*m", "M_nl"),
            Output("distortional_strength", "Strength for distortional buckling.", "kN*m", "M_nd"),
            Output("utilization", "Required over available strength.", "1", "U"),
            Output("yield_moment", "Moment at first yield.", "kN*m", "M_y", intermediate=True),
            Output("global_slenderness", "Global slenderness.", "1", "λ_e", intermediate=True),
            Output("local_slenderness", "Local slenderness.", "1", "λ_l", intermediate=True),
            Output("distortional_slenderness", "Distortional slenderness.", "1", "λ_d", intermediate=True),
        ),
        formulas=(
            "M_y = S_f·F_y",
            "λ_e = √(M_y/M_cre), λ_l = √(M_ne/M_crl), λ_d = √(M_y/M_crd)",
            "0.60 < λ_e ≤ 1.336: M_ne = (10/9)·M_y·[1 − 10·M_y/(36·M_cre)]",
            "λ_e > 1.336: M_ne = M_cre",
            "λ_l > 0.776: M_nl = [1 − 0.15·(M_crl/M_ne)^0.4]·(M_crl/M_ne)^0.4·M_ne",
            "λ_d > 0.673: M_nd = [1 − 0.22·(M_crd/M_y)^0.5]·(M_crd/M_y)^0.5·M_y",
            "M_n = min(M_ne, M_nl, M_nd)",
        ),
        assumptions=(
            "Up to λ_e = 0.60, M_ne = M_y. Up to λ_l = 0.776, M_nl = M_ne. Up to λ_d = 0.673, M_nd = M_y.",
            "No strength above first yield is used.",
            "Distortional buckling does not interact with global buckling.",
        ),
        limitations=(
            "No holes and no perforations.",
            "The elastic buckling moments are inputs. They come from a finite strip program or from formulas.",
            "Shear, web crippling and their combination with bending are not covered.",
            "The curves are those of the 2004 appendix. AISI S100 was not read.",
        ),
        sources=(SCHAFER, BASAGLIA),
        related=("mechanical/G-7105", "mechanical/G-7104", "mechanical/G-7109"),
        formula=_formula,
    )
)

"""mechanical/G-7105 — cold-formed steel column by the Direct Strength Method, AISI 2004 appendix 1."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._dsm import POS, SCHAFER, available, basis_params, distortional_strength, local_strength, warn_missing

CALC_ID = "mechanical/G-7105"

CHEN = Source(
    title="H. Chen, Cold-formed steel design by the Direct Strength Method, STRUCTURE magazine, August 2007",
    publisher="NCSEA",
    url="https://www.structuremag.org/wp-content/uploads/2014/09/SF-CFS-Chen-Aug-071.pdf",
    license_status="method_cited",
    note="Worked example of a lipped channel in compression, used as a verification case.",
)


def _formula(v, ctx):
    squash = v["yield_strength"] * v["area"] / 1e3
    warn_missing(
        v,
        ctx,
        {
            "global_buckling_load": ("global_not_checked", "No global buckling load: the column is taken as braced."),
            "distortional_buckling_load": (
                "distortional_not_checked",
                "No distortional buckling load: that mode is not checked. Leave it out only if the section has none.",
            ),
        },
    )
    out = {"squash_load": squash}
    pne = squash
    if v["global_buckling_load"] is not None:
        lam = math.sqrt(squash / v["global_buckling_load"])
        pne = (0.658 ** (lam**2) if lam <= 1.5 else 0.877 / lam**2) * squash
        out["global_slenderness"] = lam
    strengths = [pne, local_strength(pne, v["local_buckling_load"])]
    out["global_strength"], out["local_strength"] = strengths
    out["local_slenderness"] = math.sqrt(pne / v["local_buckling_load"])
    if v["distortional_buckling_load"] is not None:
        pcrd = v["distortional_buckling_load"]
        out["distortional_strength"] = distortional_strength(squash, pcrd, limit=0.561, factor=0.25, power=0.6)
        out["distortional_slenderness"] = math.sqrt(squash / pcrd)
        strengths.append(out["distortional_strength"])
    out["nominal_strength"] = min(strengths)
    out["available_strength"] = available(out["nominal_strength"], v["design_basis"], v["prequalified"], 0.85, 1.80)
    if v["axial_force"] is not None:
        out["utilization"] = v["axial_force"] / out["available_strength"]
        if out["utilization"] > 1.0:
            ctx.warn("strength_exceeded", "The axial force is above the available strength.")
    return out


def _load(name, text, symbol, **extra):
    return Param(name, text, unit="kN", symbol=symbol, **POS, **extra)


register(
    Calculation(
        id=CALC_ID,
        name="Cold-formed steel column by the Direct Strength Method (AISI)",
        version="1.0.0",
        summary=(
            "Axial strength of a cold-formed steel column from its elastic buckling loads by the Direct Strength Method "
            "of AISI: global, local with global interaction, and distortional buckling, without effective widths."
        ),
        keywords=(
            "direct strength method column",
            "DSM cold-formed steel compression",
            "AISI S100 axial strength",
            "distortional buckling column strength",
            "local global interaction Pnl",
            "CUFSM finite strip column strength",
            "lipped channel stud compression",
            "冷弯薄壁 直接强度法 受压",
            "畸变屈曲 承载力 柱",
        ),
        inputs=(
            Param("area", "Gross cross-section area.", unit="mm^2", symbol="A_g", **POS),
            Param(
                "yield_strength",
                "Yield stress.",
                unit="MPa",
                symbol="F_y",
                hard_min=150.0,
                hard_max=700.0,
            ),
            _load("local_buckling_load", "Elastic local buckling load, from a finite strip analysis.", "P_crl"),
            _load(
                "distortional_buckling_load",
                "Elastic distortional buckling load, from the same analysis.",
                "P_crd",
                required=False,
            ),
            _load(
                "global_buckling_load",
                "Least elastic load for flexural, torsional or flexural-torsional buckling. Leave out for a fully "
                "braced column.",
                "P_cre",
                required=False,
            ),
            *basis_params("0.85", "1.80"),
            _load("axial_force", "Required axial strength P_u or P_a.", "P_r", required=False),
        ),
        outputs=(
            Output("available_strength", "Available axial strength, φ·P_n or P_n/Ω.", "kN", "P_a"),
            Output("nominal_strength", "Least of the three strengths.", "kN", "P_n"),
            Output("global_strength", "Strength for global buckling.", "kN", "P_ne"),
            Output("local_strength", "Strength for local buckling, with global interaction.", "kN", "P_nl"),
            Output("distortional_strength", "Strength for distortional buckling.", "kN", "P_nd"),
            Output("utilization", "Required over available strength.", "1", "U"),
            Output("squash_load", "Yield load of the section.", "kN", "P_y", intermediate=True),
            Output("global_slenderness", "Global slenderness.", "1", "λ_c", intermediate=True),
            Output("local_slenderness", "Local slenderness.", "1", "λ_l", intermediate=True),
            Output("distortional_slenderness", "Distortional slenderness.", "1", "λ_d", intermediate=True),
        ),
        formulas=(
            "P_y = A_g·F_y",
            "λ_c = √(P_y/P_cre), λ_l = √(P_ne/P_crl), λ_d = √(P_y/P_crd)",
            "λ_c ≤ 1.5: P_ne = 0.658^(λ_c²)·P_y; otherwise P_ne = 0.877·P_y/λ_c²",
            "λ_l > 0.776: P_nl = [1 − 0.15·(P_crl/P_ne)^0.4]·(P_crl/P_ne)^0.4·P_ne",
            "λ_d > 0.561: P_nd = [1 − 0.25·(P_crd/P_y)^0.6]·(P_crd/P_y)^0.6·P_y",
            "P_n = min(P_ne, P_nl, P_nd)",
        ),
        assumptions=(
            "Up to λ_l = 0.776, P_nl = P_ne. Up to λ_d = 0.561, P_nd = P_y.",
            "Distortional buckling does not interact with global buckling.",
            "The elastic loads are for the gross section with sharp or rounded corners as you analysed it.",
        ),
        limitations=(
            "No holes and no perforations.",
            "The elastic buckling loads are inputs. They come from a finite strip program or from formulas.",
            "Concentric load. Bending is in mechanical/G-7106; the combination is not covered.",
            "The curves are those of the 2004 appendix. AISI S100 was not read.",
        ),
        sources=(SCHAFER, CHEN),
        related=("mechanical/G-7106", "mechanical/G-7103", "mechanical/G-7101"),
        formula=_formula,
    )
)

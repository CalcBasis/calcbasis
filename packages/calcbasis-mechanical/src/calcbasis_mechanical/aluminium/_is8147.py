"""Shared parts of the calculations to IS 8147:1976 (permissible stresses). Formulas were read from the page images of a
public online copy. The curves of its figures 1 and 2 follow from the strengths by its appendix F."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import Param, Source

from ._en1999 import EPS, bad, positive

IS_NOTE = (
    "Follows IS 8147:1976 (reaffirmed in 2021), a code with permissible stresses for working loads. Do not mix its values "
    "with the partial factors of limit state codes."
)
HYPERBOLA = 3.4e5  # appendix F, N/mm2
FLAT = 8.0  # slenderness up to which the curves are flat
AXIAL, BENDING = 0.09, 0.14  # share of the tensile strength in the permissible stress


def is8147(section: str, note: str) -> Source:
    return Source(
        title="IS 8147:1976, Code of practice for use of aluminium alloys in structures",
        publisher="Bureau of Indian Standards",
        license_status="method_cited",
        section=section,
        note=f"{note} Method cited; text not reproduced. Read from the public copy at law.resource.org on 2026-12-23.",
    )


PROOF_T = positive("proof_tension", "0.2 % proof stress in tension, guaranteed or minimum value.", "MPa", "f_2t")
PROOF_C = positive(
    "proof_compression", "0.2 % proof stress in compression, guaranteed or minimum value.", "MPa", "f_2c"
)
ULT = positive("ultimate_strength", "Tensile strength, guaranteed or minimum value.", "MPa", "f_u")
WELDED = positive(
    "welded_stress", "Permissible axial stress in metal softened by welding, table 15 of the code.", "MPa", "p_wt"
)
MODULUS = positive(
    "modulus",
    "Modulus of elasticity.",
    "MPa",
    "E",
    default=68900.0,
    default_reason="Value of the code for its principal alloys.",
)


def no_buckling(proof, ultimate, share=AXIAL):
    """Permissible stress without buckling, F-2.1 and F-2.2."""
    if ultimate < proof * (1.0 - EPS):
        raise bad("The tensile strength is below the 0.2 % proof stress.", "Check the two strengths.")
    return 0.44 * proof + share * ultimate


def buckling(slenderness, proof, ultimate, share=AXIAL):
    """Permissible compressive stress of figures 1 and 2 as built in F-2.1, and the slenderness where the hyperbola starts."""
    cut = no_buckling(proof, ultimate, share)
    joint = 0.44 * proof - 0.02 * ultimate - 15.0
    if joint <= 0.0:
        raise bad("The proof stress is too low for the buckling curve of the code.", "Check proof_compression.")
    limit = sqrt(HYPERBOLA / joint)
    if slenderness <= FLAT:
        return cut, limit
    if slenderness < limit:
        return cut - (cut - joint) * (slenderness - FLAT) / (limit - FLAT), limit
    return HYPERBOLA / slenderness**2, limit


def haz_curve(slenderness, welded):
    """Permissible stress of struts made wholly of softened metal, 8.2.8(a)."""
    limit = sqrt(HYPERBOLA / (welded / 3.0))
    if slenderness <= FLAT:
        return welded
    if slenderness < limit:
        return welded - (welded - welded / 3.0) * (slenderness - FLAT) / (limit - FLAT)
    return HYPERBOLA / slenderness**2


def shear_buckling(depth, thickness, spacing, modulus):
    """Elastic shear buckling stress of a plate with simply supported edges: the curves of figure 7 (no spacing: long plate)."""
    long, short = (None, depth) if spacing is None else (max(spacing, depth), min(spacing, depth))
    ratio = None if long is None else long / short
    factor = 5.35 if ratio is None or ratio > 2.0 * (1.0 + EPS) else 5.35 + 4.0 / ratio**2
    return factor * pi**2 * modulus / (12.0 * (1.0 - 0.33**2)) * (thickness / short) ** 2


def compare(ctx, out, value, allowed, what="stress"):
    if value is not None:
        out["utilization"] = value / allowed
        if out["utilization"] > 1.0 + EPS:
            ctx.warn("limit_exceeded", f"The {what} is above the permissible value.")


STRESS = Param(
    "stress",
    "Calculated stress, to compare with the permissible one.",
    unit="MPa",
    symbol="f",
    hard_min=0.0,
    required=False,
)

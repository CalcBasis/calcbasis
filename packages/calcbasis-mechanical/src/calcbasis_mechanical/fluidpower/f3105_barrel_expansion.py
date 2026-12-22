"""mechanical/F-3105 — how far a cylinder barrel widens under pressure."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._common import BORE, pressure
from ._oil import positive

CALC_ID = "mechanical/F-3105"

LAME = Source(
    title="CalcBasis derivation from Lamé's stresses and Hooke's law",
    license_status="own_derivation",
    note="The radial displacement at the bore is r·(σ_t − ν·(σ_r + σ_z))/E.",
)


def _formula(v, ctx):
    d, t = v["bore_diameter"], v["wall_thickness"]
    p, e, nu = v["pressure"] / 10.0, v["elastic_modulus"], v["poisson_ratio"]
    k2 = ((d + 2.0 * t) / d) ** 2
    hoop = p * (k2 + 1.0) / (k2 - 1.0)
    axial = p / (k2 - 1.0) if v["axial_load"] == "in_barrel" else 0.0
    bore = d * (hoop - nu * (axial - p)) / e
    outer = (d + 2.0 * t) * (2.0 * p / (k2 - 1.0) - nu * axial) / e
    out = {
        "bore_growth": 1000.0 * bore,
        "outside_growth": 1000.0 * outer,
        "hoop_stress": hoop,
        "bore_growth_share": bore / d,
    }
    if v["diametral_gap"] is not None:
        out["gap_under_pressure"] = v["diametral_gap"] + bore
        if v["allowed_gap"] is not None and out["gap_under_pressure"] > v["allowed_gap"]:
            ctx.warn(
                "gap_too_large",
                f"Under pressure the gap grows to {out['gap_under_pressure']:.3g} mm, more than the "
                f"{v['allowed_gap']:.3g} mm the seal allows. Take a thicker wall or a back-up ring.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cylinder barrel expansion under pressure and the seal gap",
        version="1.0.0",
        summary=(
            "Growth of the bore of a hydraulic cylinder under pressure after Lamé, with and without the end load in the "
            "barrel, and the gap that is then left behind the piston seal."
        ),
        keywords=(
            "barrel expansion",
            "bore growth",
            "tube dilation",
            "breathing",
            "extrusion gap",
            "seal clearance",
            "缸筒膨胀",
            "缸筒径向变形",
            "密封间隙",
            "挤出间隙",
            "缸筒变形量",
        ),
        inputs=(
            BORE,
            positive("wall_thickness", "Wall of the barrel.", "mm", "t"),
            pressure("pressure", "Pressure in the barrel.", "p"),
            Param(
                "axial_load",
                "in_barrel: the barrel is welded or screwed to both ends and carries the end load. in_tie_rods: tie "
                "rods carry it.",
                kind="choice",
                choices=("in_barrel", "in_tie_rods"),
                required=False,
                default="in_tie_rods",
                default_reason="gives the larger growth",
            ),
            positive(
                "elastic_modulus",
                "Elastic modulus of the barrel.",
                "MPa",
                "E",
                required=False,
                default=210000.0,
                default_reason="steel",
            ),
            Param(
                "poisson_ratio",
                "Poisson's ratio of the barrel.",
                symbol="ν",
                required=False,
                default=0.3,
                default_reason="steel",
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param(
                "diametral_gap",
                "Bore less piston diameter without pressure.",
                unit="mm",
                symbol="g_0",
                required=False,
                hard_min=0.0,
            ),
            positive(
                "allowed_gap",
                "Largest diametral gap the seal allows at this pressure.",
                "mm",
                "g_all",
                required=False,
            ),
        ),
        outputs=(
            Output("bore_growth", "Growth of the bore diameter.", "um", "ΔD"),
            Output("outside_growth", "Growth of the outside diameter.", "um", "ΔD_o"),
            Output("gap_under_pressure", "Diametral gap under pressure.", "mm", "g"),
            Output("hoop_stress", "Hoop stress at the bore.", "MPa", "σ_t"),
            Output("bore_growth_share", "Growth over the bore.", "1", "ε", intermediate=True),
        ),
        formulas=(
            "k = (D + 2·t)/D",
            "σ_t = p·(k² + 1)/(k² − 1)",
            "σ_z = p/(k² − 1) in the barrel, 0 with tie rods",
            "ΔD = D·[σ_t − ν·(σ_z − p)]/E",
            "ΔD_o = (D + 2·t)·[2·p/(k² − 1) − ν·σ_z]/E",
            "g = g_0 + ΔD",
        ),
        assumptions=("Elastic, evenly thick tube, away from its ends.", "The piston itself keeps its diameter."),
        limitations=(
            "Side load moves the piston to one wall: the gap on the other side is then the whole diametral gap.",
            "Near a stiff end cap the barrel widens less.",
        ),
        sources=(LAME,),
        related=("mechanical/F-3102", "mechanical/P-209", "mechanical/F-1205"),
        formula=_formula,
    )
)

"""mechanical/G-7625 — chord splice through the gusset plates of a truss joint, AASHTO LRFD 6.14.2.8.6 after the FHWA superstructure manual."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7625"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    t, fy, e = v["plate_thickness"], v["yield_strength"], v["eccentricity"]
    ag, sg = v["gross_area"], v["gross_modulus"] * 1000.0
    gross = v["splice_factor"] * fy * ag * sg / (sg + e * ag) / 1000.0
    out = {"gross_resistance": gross, "slenderness": 0.5 * v["splice_length"] * sqrt(12.0) / t}
    if v["force_type"] == "compression":
        if out["slenderness"] >= 12.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the plate between the chord ends is too slender to reach yielding. No result is returned.",
                hint="Shorten the gap between the first fastener lines or use a thicker plate.",
            )
        resistance = gross
    else:
        an, sn, fu = v["net_area"], v["net_modulus"], v["tensile_strength"]
        if an is None or sn is None or fu is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a tension splice needs net_area, net_modulus and tensile_strength. No result is returned.",
                hint="Enter the net section on the spliced plane.",
            )
        if an > ag or sn * 1000.0 > sg:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the net section is larger than the gross section. No result is returned.",
                hint="Check net_area and net_modulus.",
            )
        net = v["splice_factor"] * fu * an * sn * 1000.0 / (sn * 1000.0 + e * an) / 1000.0
        out["net_resistance"] = net
        resistance = min(gross, net)
        ctx.warn("block_shear", "Check block shear of the splice as well.")
    out["resistance"] = resistance
    if v["splice_force"] is not None:
        out["utilization"] = v["splice_force"] / resistance
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Chord splice through the gusset plates of a truss bridge joint (AASHTO LRFD)",
        version="1.0.0",
        summary="Resistance of the gusset and splice plates that carry the chord force across the gap between two chord members at a truss joint, with the bending from the eccentric force.",
        keywords=(
            "AASHTO 6.14.2.8.6 chord splice gusset plate",
            "truss bridge chord splice eccentricity",
            "gusset plate as splice plate",
            "spliced section resistance truss joint",
            "桁架桥 弦杆拼接 节点板",
            "弦杆 拼接 偏心 钢桁梁",
            "节点板兼作拼接板 承载力",
        ),
        inputs=(
            Param("force_type", "Force in the chord.", kind="choice", choices=("compression", "tension")),
            Param(
                "gross_area", "Gross area of all plates cut by the spliced plane.", unit="mm^2", symbol="A_g", **_POS
            ),
            Param(
                "gross_modulus",
                "Gross section modulus of these plates about their common centroid.",
                unit="cm^3",
                symbol="S_g",
                **_POS,
            ),
            Param(
                "eccentricity",
                "Distance between the centroid of the plates and the resultant force.",
                unit="mm",
                symbol="e_p",
                hard_min=0.0,
            ),
            Param("plate_thickness", "Thickness of the gusset plate.", unit="mm", symbol="t_g", **_POS),
            Param(
                "splice_length",
                "Distance between the first fastener lines of the two chords.",
                unit="mm",
                symbol="L_s",
                **_POS,
            ),
            Param("yield_strength", "Yield strength of the gusset plate.", unit="MPa", symbol="F_y", **_POS),
            Param(
                "tensile_strength",
                "Tension: tensile strength of the gusset plate.",
                unit="MPa",
                symbol="F_u",
                required=False,
                **_POS,
            ),
            Param("net_area", "Tension: net area on the plane.", unit="mm^2", symbol="A_n", required=False, **_POS),
            Param("net_modulus", "Tension: net section modulus.", unit="cm^3", symbol="S_n", required=False, **_POS),
            Param(
                "splice_force",
                "Factored force across the splice: the larger of the two sides.",
                unit="kN",
                symbol="P_u",
                required=False,
                **_POS,
            ),
            Param(
                "splice_factor",
                "Resistance factor for gusset plate chord splices.",
                unit="1",
                symbol="φ_cs",
                default=0.65,
                default_reason="AASHTO LRFD value used in the examples.",
                hard_max=1.0,
                **_POS,
            ),
        ),
        outputs=(
            Output("resistance", "Design resistance of the splice.", "kN", "P_r"),
            Output("utilization", "Force over the resistance.", "1", "η"),
            Output("gross_resistance", "Resistance by yielding of the gross section.", "kN", "P_g", intermediate=True),
            Output("net_resistance", "Resistance by fracture of the net section.", "kN", "P_n", intermediate=True),
            Output(
                "slenderness", "Slenderness of the plate between the chord ends, below 12.", "1", "λ", intermediate=True
            ),
        ),
        formulas=(
            "P_g = φ_cs·F_y·A_g·S_g/(S_g + e_p·A_g)",
            "P_n = φ_cs·F_u·A_n·S_n/(S_n + e_p·A_n)",
            "Compression: P_r = P_g, when λ = 0.5·L_s·√12/t_g is below 12",
            "Tension: P_r = min(P_g, P_n)",
        ),
        assumptions=(
            "Gusset and splice plates act as one section with the strength of the gusset plate.",
            "The forces of all members at the joint are resolved into one force on each side of the splice.",
        ),
        limitations=(
            "Splices away from the gusset follow other rules.",
            "The number of fasteners must develop the force of each plate.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(fhwa("superstructures", "6.6.7.5 (pages 6.987 to 6.991)"),),
        related=(
            "mechanical/G-7624",
            "mechanical/G-7181",
        ),
        formula=_formula,
    )
)

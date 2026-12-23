"""mechanical/G-7672 — simply supported falsework beam of used steel of unknown grade, after FHWA-RD-93-032, 2.1.2.2 and 2.3.5."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7672"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

_PSI = 0.006894757293168
_E = 200000.0


def _formula(v, ctx):
    span, load, concrete = v["span"], v["total_load"], v["concrete_load"]
    if concrete > load:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: concrete_load is larger than total_load. No result is returned.",
            hint="total_load holds the concrete as well as forms, own weight and construction load.",
        )
    depth, web = v["depth"], v["web_thickness"]
    free = span if v["unbraced_length"] is None else v["unbraced_length"]
    moment, shear = load * span**2 / 8.0, load * span / 2.0
    bending = moment / v["section_modulus"]
    slender = free * depth / (v["flange_width"] * v["flange_thickness"])
    allowed = min(12.0e6 / slender, 22000.0) * _PSI
    shearing = shear / (depth * web)
    deflection = 5.0 * concrete * span**4 / (384.0 * _E * v["inertia"])
    uses = [bending / allowed, shearing / (14500.0 * _PSI), deflection / (span / 240.0)]
    out = {
        "bending_stress": bending,
        "allowable_bending_stress": allowed,
        "bending_use": uses[0],
        "shear_stress": shearing,
        "shear_use": uses[1],
        "deflection": deflection,
        "deflection_use": uses[2],
        "moment": moment / 1.0e6,
        "reaction": shear / 1000.0,
    }
    if v["web_bearing_length"] is not None:
        crippling = shear / (web * v["web_bearing_length"])
        uses.append(crippling / (16000.0 * _PSI))
        out |= {"crippling_stress": crippling, "crippling_use": uses[-1]}
    else:
        ctx.warn("web_crippling_open", "Web crippling at the supports is not checked. Give web_bearing_length.")
    out["governing_use"] = max(uses)
    if max(uses) > 1.0:
        ctx.warn("overstressed", "At least one check is above 1.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Steel falsework beam of unknown grade: allowable stresses and deflection",
        version="1.0.0",
        summary="Bending with lateral buckling, shear, web crippling and deflection of a simple beam of used steel whose grade is not known, as for bridge falsework.",
        keywords=(
            "falsework steel beam design",
            "salvaged used steel allowable stress unknown grade",
            "falsework stringer deflection L/240",
            "bridge temporary works beam",
            "支架 钢梁 旧钢材 容许应力",
            "桥梁 现浇支架 型钢 纵梁 计算",
            "临时结构 钢梁 挠度 L/240",
        ),
        inputs=(
            Param("span", "Span of the beam, simply supported.", unit="mm", symbol="L_s", **_POS),
            Param(
                "total_load",
                "Uniform load of concrete, forms, own weight and construction load.",
                unit="kN/m",
                symbol="w",
                **_POS,
            ),
            Param(
                "concrete_load",
                "Part of the load from the concrete alone, for the deflection.",
                unit="kN/m",
                symbol="w_c",
                hard_min=0.0,
            ),
            Param("depth", "Depth of the beam.", unit="mm", symbol="d", **_POS),
            Param("flange_width", "Width of the compression flange.", unit="mm", symbol="b", **_POS),
            Param("flange_thickness", "Thickness of the compression flange.", unit="mm", symbol="t", **_POS),
            Param("web_thickness", "Thickness of the web.", unit="mm", symbol="t_w", **_POS),
            Param("section_modulus", "Elastic section modulus.", unit="mm^3", symbol="S", **_POS),
            Param("inertia", "Second moment of area.", unit="mm^4", symbol="I", **_POS),
            Param(
                "unbraced_length",
                "Unsupported length of the compression flange. Left out: the span.",
                unit="mm",
                symbol="L",
                required=False,
                **_POS,
            ),
            Param(
                "web_bearing_length",
                "Length of web at the root of the fillet that carries the support reaction.",
                unit="mm",
                symbol="l_w",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("governing_use", "Largest ratio of the checks. At most 1.", "1", "η"),
            Output("bending_stress", "Bending stress.", "MPa", "f_b"),
            Output("allowable_bending_stress", "Allowable bending stress in compression.", "MPa", "F_b"),
            Output("bending_use", "Bending stress over the allowable one.", "1", "η_b"),
            Output("shear_stress", "Shear stress on the gross web, depth times thickness.", "MPa", "f_v"),
            Output("shear_use", "Shear stress over the allowable one.", "1", "η_v"),
            Output("crippling_stress", "Compression in the web at the support.", "MPa", "f_w"),
            Output("crippling_use", "Web compression over the allowable one.", "1", "η_w"),
            Output("deflection", "Deflection under the concrete alone.", "mm", "δ"),
            Output("deflection_use", "Deflection over 1/240 of the span.", "1", "η_δ"),
            Output("moment", "Bending moment.", "kN*m", "M", intermediate=True),
            Output("reaction", "Support reaction.", "kN", "V"),
        ),
        formulas=(
            "M = w·L_s²/8; V = w·L_s/2",
            "f_b = M/S",
            "F_b = 12,000,000 psi/(L·d/(b·t)) ≤ 22,000 psi (151.7 MPa)",
            "f_v = V/(d·t_w) ≤ 14,500 psi (100.0 MPa)",
            "f_w = V/(t_w·l_w) ≤ 16,000 psi (110.3 MPa)",
            "δ = 5·w_c·L_s⁴/(384·E·I) ≤ L_s/240, E = 200,000 MPa",
            "η = max(f_b/F_b; f_v/F_v; f_w/F_w; 240·δ/L_s)",
        ),
        assumptions=(
            "Simple supports and a uniform load.",
            "Rolled shape without holes, corrosion or damage beyond the limits of the mill standard.",
        ),
        limitations=(
            "For steel of a known grade the normal allowable stresses apply, which are often higher.",
            "The guide also asks for a total vertical load of at least 4.8 kPa (100 psf) and for extra load from prestressing. Include both in the load.",
            "Continuous beams, uplift, loads from the side and beams set out of plumb are not covered.",
            "The guide dates from 1993 and works with allowable stresses. Check the falsework rules of the road authority, which come first.",
        ),
        sources=(
            fhwa(
                "temporary_works",
                "2.1.2.2 and 2.3.5",
                "Allowable stresses for salvaged steel and the deflection limit. Moment, shear and deflection follow from statics.",
            ),
        ),
        related=(
            "mechanical/G-7673",
            "mechanical/G-7674",
        ),
        formula=_formula,
    )
)

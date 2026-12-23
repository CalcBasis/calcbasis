"""mechanical/G-7628 — steel-reinforced elastomeric bridge bearing, AASHTO LRFD 14.7.6 (Method A) after the FHWA superstructure manual."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7628"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

_KSI = 6.894757293168361


def _formula(v, ctx):
    length, width, inner, cover = v["pad_length"], v["pad_width"], v["layer_thickness"], v["cover_thickness"]
    layers, plate = v["layers"], v["plate_thickness"]
    if cover > 0.7 * inner:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a cover layer may be at most 70 % of an inner layer. No result is returned.",
            hint="Use thinner cover layers.",
        )
    area = length * width
    shape = area / (2.0 * inner * (length + width))
    count = layers + (1.0 if cover >= 0.5 * inner else 0.0)
    if shape**2 / count >= 22.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: S²/n is 22 or more, so Method A does not apply. No result is returned.",
            hint="Use fewer square or thicker layers, or design by Method B.",
        )
    total = v["total_load"] * 1000.0 / area
    live = v["live_load"] * 1000.0 / area
    limit = min(1.25 * v["shear_modulus"] * shape, 1.25 * _KSI)
    if v["shear_deformation"] == "prevented":
        limit *= 1.1
    rubber = layers * inner + 2.0 * cover
    height = rubber + (layers + 1.0) * plate
    needed = max(3.0 * inner * total / v["plate_yield_strength"], 2.0 * inner * live / v["fatigue_threshold"], 1.5875)
    ratios = {
        "stress_ratio": total / limit,
        "shear_ratio": 2.0 * v["movement"] / rubber,
        "stability_ratio": 3.0 * height / min(length, width),
        "plate_ratio": needed / plate,
    }
    out = ratios | {
        "compressive_stress": total,
        "stress_limit": limit,
        "shape_factor": shape,
        "method_parameter": shape**2 / count,
        "rubber_thickness": rubber,
        "total_height": height,
        "required_plate_thickness": needed,
        "shear_force": v["shear_modulus"] * area * v["movement"] / rubber / 1000.0,
    }
    strains = v["dead_strain"], v["live_strain"]
    if all(s is not None for s in strains):
        dead, active = strains
        out["live_deflection"] = active * rubber
        out["long_term_deflection"] = dead * rubber * (1.0 + v["creep_ratio"])
        out["strain_ratio"] = ratios["strain_ratio"] = (dead + active) / 0.09
    if max(ratios.values()) > 1.0:
        ctx.warn("not_satisfied", "At least one ratio is above 1: change the size or the layers of the bearing.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Steel-reinforced elastomeric bridge bearing: stress, shear, stability, plates (AASHTO LRFD Method A)",
        version="1.0.0",
        summary="Check of a rectangular elastomeric bearing with steel plates under a bridge girder: shape factor, compressive stress, shear movement, stability, thickness of the plates and deflection.",
        keywords=(
            "elastomeric bearing design AASHTO 14.7.6 Method A",
            "laminated rubber bearing bridge shape factor",
            "neoprene bearing pad compressive stress",
            "bearing pad shear deformation movement",
            "板式橡胶支座 设计 AASHTO",
            "加劲橡胶支座 形状系数 压应力",
            "桥梁 橡胶支座 剪切变形 稳定",
        ),
        inputs=(
            Param("pad_length", "Length of the pad along the bridge.", unit="mm", symbol="L", **_POS),
            Param("pad_width", "Width of the pad.", unit="mm", symbol="W", **_POS),
            Param("layer_thickness", "Thickness of one inner rubber layer.", unit="mm", symbol="h_ri", **_POS),
            Param(
                "layers",
                "Number of inner rubber layers. There is one steel plate more.",
                unit="1",
                symbol="n_i",
                whole=True,
                hard_max=60.0,
                **_POS,
            ),
            Param("cover_thickness", "Thickness of the top and bottom rubber layer.", unit="mm", symbol="h_rc", **_POS),
            Param("plate_thickness", "Thickness of one steel plate.", unit="mm", symbol="h_s", **_POS),
            Param(
                "total_load", "Service load on the bearing, with dynamic allowance.", unit="kN", symbol="P_s", **_POS
            ),
            Param("live_load", "Live load part of it, with dynamic allowance.", unit="kN", symbol="P_L", hard_min=0.0),
            Param(
                "movement",
                "Largest service movement of the girder against the pier.",
                unit="mm",
                symbol="Δ_s",
                hard_min=0.0,
            ),
            Param(
                "shear_modulus",
                "Shear modulus of the rubber, lowest value of the range.",
                unit="MPa",
                symbol="G",
                **_POS,
            ),
            Param("plate_yield_strength", "Yield strength of the steel plates.", unit="MPa", symbol="F_y", **_POS),
            Param(
                "fatigue_threshold",
                "Fatigue threshold of the plates.",
                unit="MPa",
                symbol="ΔF_TH",
                default=165.5,
                default_reason="24 ksi, detail category A.",
                **_POS,
            ),
            Param(
                "shear_deformation",
                "Can the bearing deform in shear? prevented: the stress limit rises by 10 %.",
                kind="choice",
                choices=("free", "prevented"),
                default="free",
                default_reason="Expansion bearing.",
            ),
            Param(
                "dead_strain",
                "Compressive strain under dead load, from the stress and strain chart of the rubber.",
                unit="1",
                symbol="ε_d",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "live_strain",
                "Compressive strain under live load without dynamic allowance.",
                unit="1",
                symbol="ε_L",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "creep_ratio",
                "Creep over the first deflection.",
                unit="1",
                symbol="α_cr",
                default=0.25,
                default_reason="Value for hardness 50 in the example.",
                hard_min=0.0,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("stress_ratio", "Compressive stress over its limit.", "1", "σ_s/σ_lim"),
            Output("shear_ratio", "Twice the movement over the rubber thickness.", "1", "2Δ_s/h_rt"),
            Output("stability_ratio", "Three times the height over the smaller side.", "1", "3h/B"),
            Output("plate_ratio", "Needed over chosen plate thickness.", "1", "h_req/h_s"),
            Output("strain_ratio", "Strain of an inner layer over 9 %.", "1", "ε/0.09"),
            Output("live_deflection", "Deflection under live load.", "mm", "δ_L"),
            Output("long_term_deflection", "Deflection under dead load with creep.", "mm", "δ_lt"),
            Output("shear_force", "Horizontal force from the movement.", "kN", "H"),
            Output("compressive_stress", "Average compressive stress.", "MPa", "σ_s", intermediate=True),
            Output("stress_limit", "Limit of that stress.", "MPa", "σ_lim", intermediate=True),
            Output("shape_factor", "Shape factor of an inner layer.", "1", "S", intermediate=True),
            Output("method_parameter", "Parameter that must stay below 22.", "1", "S²/n", intermediate=True),
            Output("rubber_thickness", "Total rubber thickness.", "mm", "h_rt", intermediate=True),
            Output("total_height", "Height of the bearing.", "mm", "h", intermediate=True),
            Output("required_plate_thickness", "Smallest plate thickness.", "mm", "h_req", intermediate=True),
        ),
        formulas=(
            "S = L·W/[2·h_ri·(L + W)], S²/n < 22, n = n_i + 1 for h_rc ≥ h_ri/2, else n_i",
            "σ_s = P_s/(L·W) ≤ σ_lim = min(1.25·G·S, 8.62 MPa), times 1.1 without shear",
            "h_rt = n_i·h_ri + 2·h_rc ≥ 2·Δ_s",
            "h = h_rt + (n_i + 1)·h_s ≤ min(L, W)/3",
            "h_req = max(3·h_ri·σ_s/F_y, 2·h_ri·σ_L/ΔF_TH, 1.59 mm), σ_L = P_L/(L·W)",
            "ε_d + ε_L ≤ 0.09",
            "δ_L = ε_L·h_rt, δ_lt = (1 + α_cr)·ε_d·h_rt",
            "H = G·L·W·Δ_s/h_rt",
        ),
        assumptions=(
            "Rectangular pad without holes, equal inner layers, main rotation about the transverse axis.",
            "The strain of the inner layers is used for the cover layers too, which is on the safe side.",
            "H follows from elastic shear of the rubber. It is not in the example.",
        ),
        limitations=(
            "Method A only. Method B allows higher stresses but needs more tests.",
            "Anchorage, seismic forces and the taper of the sole plate are not covered.",
            "Take the strains from the chart of the specification or from tests. They are not built in.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa(
                "superstructures",
                "8.2.4.1.2 (pages 8.23 to 8.31)",
                "The example gives S = 9.66, S²/n = 10.4, σ_s = 0.90 ksi, a limit of 1.15 ksi, h_rt = 3.50 in and a height of 4.58 in.",
            ),
        ),
        related=(
            "mechanical/G-7629",
            "mechanical/G-7630",
        ),
        formula=_formula,
    )
)

"""mechanical/V-6101 — skirt shell of a vertical vessel under weight and overturning moment."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-6101"
G = 9.80665

THEORY = Source(
    title="Thin cylindrical shell under axial load and bending moment (strength of materials), as used for "
    "skirt supports in the vessel design texts (Brownell and Young; Bednar; Moss) and in NB/T 47041",
    license_status="public_domain",
    note="A thin ring of mean diameter D and thickness t has the area π·D·t and the section modulus π·D²·t/4. "
    "Weight W and moment M give the longitudinal stresses −W/(π·D·t) ± 4·M/(π·D²·t): compression on the "
    "leeward side, tension (if the moment outweighs the weight) on the windward side. The design texts check "
    "the tension against the allowable stress times the efficiency of the skirt-to-vessel joint and the "
    "compression against the allowable buckling stress of the cylinder. This is elementary statics; the "
    "allowable stresses are code values and are inputs. The texts and NB/T 47041 were not read.",
)


def _stresses(weight: float, moment: float, mean: float, t: float) -> tuple[float, float]:
    """(tension, compression) in MPa for N, N·mm, mm."""
    axial = weight / (math.pi * mean * t)
    bending = 4.0 * moment / (math.pi * mean * mean * t)
    return bending - axial, bending + axial


def _formula(v, ctx):
    d_o = v["skirt_outside_diameter"]
    weight = v["mass"] * G
    moment = v["overturning_moment"] * 1e6
    s_t = v["allowable_tensile_stress"] * v["joint_efficiency"]
    s_c = v["allowable_compressive_stress"]
    # Required thickness: the mean diameter depends on it, so iterate from the outside diameter.
    required = 0.0
    for _ in range(50):
        mean = d_o - required
        line_axial = weight / (math.pi * mean)
        line_bending = 4.0 * moment / (math.pi * mean * mean)
        new = max((line_bending - line_axial) / s_t, (line_bending + line_axial) / s_c)
        if new >= d_o / 2.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: the loads need a wall of more than half the "
                "diameter, so the skirt is not a thin shell. No result is returned.",
                hint="Check the units of the mass and the moment, or use a larger skirt.",
            )
        if abs(new - required) <= 1e-12 * max(new, 1.0):
            required = new
            break
        required = new
    mean = d_o - required
    in_compression = 4.0 * moment / (math.pi * mean * mean) <= weight / (math.pi * mean)
    out = {
        "required_thickness": required,
        "axial_load_per_length": weight / (math.pi * mean),
        "bending_load_per_length": 4.0 * moment / (math.pi * mean * mean),
        "weight": weight / 1e3,
    }
    t = v["skirt_thickness"]
    if t is not None:
        if t >= d_o / 2.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a thickness of {t:g} mm leaves no bore in a skirt of {d_o:g} mm.",
                hint="skirt_thickness is the wall of the skirt shell.",
            )
        tension, compression = _stresses(weight, moment, d_o - t, t)
        out["tensile_stress"] = tension
        out["compressive_stress"] = compression
        out["tension_utilisation"] = max(tension, 0.0) / s_t
        out["compression_utilisation"] = compression / s_c
        if max(out["tension_utilisation"], out["compression_utilisation"]) > 1.0:
            ctx.warn(
                "skirt_overstressed",
                f"The skirt of {t:g} mm is overstressed: tension {tension:.4g} MPa against {s_t:.4g} MPa, "
                f"compression {compression:.4g} MPa against {s_c:.4g} MPa.",
            )
        if tension <= 0.0:
            ctx.warn("no_tension", "The weight outweighs the moment: the whole skirt section stays in compression.")
    elif in_compression:
        ctx.warn("no_tension", "The weight outweighs the moment: the whole skirt section stays in compression.")
    return out


def _stress(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="MPa", symbol=symbol, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Skirt shell thickness for weight and overturning moment",
        version="1.0.0",
        summary=(
            "Longitudinal tension and compression in the skirt of a vertical vessel or column from its weight "
            "and the wind or seismic moment, the thickness they require against the allowable tensile and "
            "compressive stresses, and the utilisation of a given skirt."
        ),
        keywords=(
            "skirt thickness",
            "skirt support",
            "skirt stress",
            "column skirt",
            "overturning moment",
            "axial and bending stress shell",
            "裙座厚度",
            "裙座壳体",
            "裙座应力校核",
            "塔器裙座",
            "倾覆力矩",
        ),
        inputs=(
            Param(
                "skirt_outside_diameter",
                "Outside diameter of the skirt at the section checked (base, or the joint to the vessel).",
                unit="mm",
                symbol="D_o",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "mass",
                "Mass carried by the section in the load case considered. Use the smallest mass (empty, "
                "erected) for the tension check and the largest (operating or full of water) for compression.",
                unit="kg",
                symbol="m",
                hard_min=0.0,
            ),
            Param(
                "overturning_moment",
                "Bending moment at the section from wind or earthquake, with any eccentric loads.",
                unit="kN*m",
                symbol="M",
                hard_min=0.0,
            ),
            _stress(
                "allowable_tensile_stress",
                "Allowable tensile stress of the skirt material for this load case, from the design code.",
                "S_t",
            ),
            Param(
                "joint_efficiency",
                "Efficiency of the weld at the section in tension (the skirt-to-head joint, or 1 away from it). "
                "No default: it depends on the joint type and the code.",
                unit="1",
                symbol="E",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            _stress(
                "allowable_compressive_stress",
                "Allowable longitudinal compressive stress of the skirt cylinder (buckling), from the design "
                "code. It depends on the thickness, so check it again for the thickness chosen.",
                "S_c",
            ),
            Param(
                "skirt_thickness",
                "Thickness of the skirt, corroded (optional; gives stresses and utilisation).",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("required_thickness", "Thickness that meets both stress limits.", "mm", "t_r"),
            Output("tensile_stress", "Longitudinal stress on the windward side (negative: compression).", "MPa", "σ_t"),
            Output("compressive_stress", "Longitudinal compressive stress on the leeward side.", "MPa", "σ_c"),
            Output("tension_utilisation", "Tensile stress over S_t·E.", "1", "σ_t/(S_t·E)"),
            Output("compression_utilisation", "Compressive stress over S_c.", "1", "σ_c/S_c"),
            Output("axial_load_per_length", "Weight per length of circumference.", "N/mm", "n_W", intermediate=True),
            Output(
                "bending_load_per_length",
                "Largest load per length of circumference from the moment.",
                "N/mm",
                "n_M",
                intermediate=True,
            ),
            Output("weight", "Weight of the mass.", "kN", "W", intermediate=True),
        ),
        formulas=(
            "σ_t = 4·M/(π·D²·t) − W/(π·D·t), σ_c = 4·M/(π·D²·t) + W/(π·D·t), D = D_o − t, W = m·g",
            "t_r = max[(n_M − n_W)/(S_t·E), (n_M + n_W)/S_c], n_M = 4·M/(π·D²), n_W = W/(π·D)",
        ),
        assumptions=(
            "Thin cylindrical skirt; plane sections remain plane; weight and moment act at the section checked.",
            "The allowable stresses already contain any increase the code allows for wind or earthquake.",
        ),
        limitations=(
            "No conical skirt (divide the meridional force by the cosine of the half angle), no access or "
            "pipe openings (the section is weakened there), no local stress at the base ring or lugs.",
            "The compressive allowable depends on thickness and is not computed here; the skirt-to-head weld "
            "and the base ring, anchor bolts and foundation need their own checks (mechanical/V-6104).",
        ),
        sources=(THEORY,),
        related=("mechanical/V-6104", "mechanical/V-6304", "mechanical/V-6305"),
        formula=_formula,
    )
)

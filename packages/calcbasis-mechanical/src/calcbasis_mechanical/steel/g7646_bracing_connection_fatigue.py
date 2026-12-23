"""mechanical/G-7646 — fatigue at the end connection of angle and tee bracing, after the FHWA superstructure manual 6.6.3.3.5."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7646"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

_KSI = 6.894757293168361  # MPa
# threshold in ksi and constant A in 1e8 ksi3 of the detail categories
_DETAIL = {
    "welded_category_e": (4.5, 11.0),
    "welded_category_e_prime": (2.6, 3.9),
    "bolted_drilled_holes": (16.0, 120.0),
    "bolted_punched_holes": (7.0, 22.0),
}


def _formula(v, ctx):
    if v["centroid_distance"] >= v["connection_length"]:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the connection is shorter than the eccentricity. No result is returned.",
            hint="The shear lag factor 1 − x/L needs a longer connection.",
        )
    lag = 1.0 - v["centroid_distance"] / v["connection_length"]
    stress = v["force_range"] * 1000.0 / (lag * v["area"])
    threshold, constant = _DETAIL[v["connection"]]
    limit = threshold * _KSI
    out = {
        "stress_range": stress,
        "infinite_life_ratio": 1.5 * stress / limit,
        "threshold": limit,
        "shear_lag_factor": lag,
        "allowed_force_range": limit / 1.5 * lag * v["area"] / 1000.0,
    }
    if stress > 0.0:
        out["finite_life_cycles"] = constant * 1.0e8 / (0.75 * stress / _KSI) ** 3
    if v["cycles"] is not None:
        resistance = (constant * 1.0e8 / v["cycles"]) ** (1.0 / 3.0) * _KSI
        out["finite_life_ratio"] = 0.75 * stress / resistance
    infinite = out["infinite_life_ratio"] <= 1.0
    if not infinite and out.get("finite_life_ratio", 2.0) > 1.0:
        ctx.warn("fatigue", "The connection fails the fatigue check. Use a longer connection or a larger member.")
    elif not infinite:
        ctx.warn("finite_life", "The life is finite. It is enough only for the cycles that were entered.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fatigue of angle or tee bracing at its welded or bolted end connection (AASHTO LRFD)",
        version="1.0.0",
        summary="Stress range in single-angle or tee cross-frame members at the gusset with the shear lag factor, checked against the detail category for infinite life and for a number of cycles.",
        keywords=(
            "fatigue single angle cross-frame weld gusset category E",
            "tee bracing end connection fatigue shear lag",
            "cross-frame member fatigue stress range bridge",
            "bolted bracing punched holes fatigue category D",
            "横联 角钢 焊接端部 疲劳",
            "支撑杆件 节点板 疲劳 剪力滞后",
            "钢桥 平联 横联 疲劳 应力幅",
        ),
        inputs=(
            Param(
                "force_range",
                "Range of the axial force from the fatigue truck, without load factor.",
                unit="kN",
                symbol="ΔP",
                hard_min=0.0,
            ),
            Param(
                "area",
                "Gross area of the member. Use the net area for bolts that are not slip-critical.",
                unit="mm^2",
                symbol="A_g",
                **_POS,
            ),
            Param(
                "centroid_distance",
                "Distance from the centroid of the member to the face of the gusset.",
                unit="mm",
                symbol="x_c",
                hard_min=0.0,
            ),
            Param(
                "connection_length",
                "Largest length of the welds along the member, or distance between the outer bolts.",
                unit="mm",
                symbol="L_c",
                **_POS,
            ),
            Param(
                "connection",
                "Connection and detail category. Holes: drilled or reamed full size (B), or punched full size (D).",
                kind="choice",
                choices=(
                    "welded_category_e",
                    "welded_category_e_prime",
                    "bolted_drilled_holes",
                    "bolted_punched_holes",
                ),
            ),
            Param(
                "cycles", "Number of stress cycles in the design life.", unit="1", symbol="N", required=False, **_POS
            ),
        ),
        outputs=(
            Output("infinite_life_ratio", "Use for infinite life, Fatigue I.", "1", "η_1"),
            Output("finite_life_ratio", "Use for the entered cycles, Fatigue II.", "1", "η_2"),
            Output("stress_range", "Stress range without load factor.", "MPa", "Δf"),
            Output("allowed_force_range", "Force range for infinite life, without load factor.", "kN", "P_max"),
            Output("finite_life_cycles", "Cycles to the end of life under Fatigue II.", "1", "N_max"),
            Output("threshold", "Constant-amplitude fatigue threshold.", "MPa", "F_th", intermediate=True),
            Output("shear_lag_factor", "Shear lag factor.", "1", "U", intermediate=True),
        ),
        formulas=(
            "U = 1 − x_c/L_c",
            "Δf = ΔP/(U·A_g)",
            "η_1 = 1.5·Δf/F_th",
            "η_2 = 0.75·Δf/(A/N)^(1/3)",
            "N_max = A/(0.75·Δf)³",
            "E: 4.5 ksi, 11·10⁸ ksi³; E′: 2.6 ksi, 3.9·10⁸ ksi³; B: 16 ksi, 120·10⁸; D: 7 ksi, 22·10⁸",
        ),
        assumptions=(
            "The member has net tension at some time in the stress cycle.",
            "Bending from the eccentric connection is covered by the shear lag factor and is not added.",
        ),
        limitations=(
            "Welded angles: category E was the rule in the manual. It says that full-scale tests point to category E′.",
            "The manual allows holes in cross-frames to be taken as drilled only if this is specified. Otherwise use punched holes.",
            "Fatigue of the gusset, the connection plate and the girder are separate checks.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa(
                "superstructures", "6.6.3.3.5 (pages 6.675 to 6.678) and tables 6.5.5.2.2.1.1-1 and 6.5.5.2.2.1.1-2", ""
            ),
        ),
        related=(
            "mechanical/G-7195",
            "mechanical/G-7182",
        ),
        formula=_formula,
    )
)

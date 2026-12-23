"""mechanical/G-7647 — fillet welds of a bridge girder, after the FHWA superstructure manual 6.6.4.3."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7647"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    size, count = v["weld_size"], v["weld_count"]
    thick, thin = v["thicker_part"], v["thinner_part"]
    if thin > thick:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the thinner part is thicker than the other one. No result is returned.",
            hint="Swap thicker_part and thinner_part.",
        )
    if v["force"] is not None and v["weld_length"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a force needs weld_length. No result is returned.",
            hint="Enter the length of one weld.",
        )
    stress = 0.6 * v["weld_factor"] * v["electrode_strength"]
    one = stress * 0.707 * size
    out = {
        "weld_resistance": one,
        "least_size": min(6.35 if thick <= 19.05 else 7.9375, thin),
        "least_length": max(4.0 * size, 38.1),
        "base_resistance": v["base_factor"] * 0.58 * v["base_strength"] * thin,
        "weld_stress_resistance": stress,
    }
    low = size < out["least_size"] * (1.0 - 1e-9)
    if low:
        ctx.warn("weld_too_small", "The weld is below the least size for the thicker part.")
    if v["edge_weld"] == "yes":
        out["largest_size"] = thin if thin < 6.35 else thin - 1.5875
        if size > out["largest_size"] * (1.0 + 1e-9):
            ctx.warn("weld_too_large", "The weld is too large for the edge of the plate.")
    needed = []
    flow = v["shear_flow"] or 0.0
    # kN·cm³/cm⁴ = 100 N/mm
    flow += sum(100.0 * row["shear"] * row["first_moment"] / row["inertia"] for row in v["stages"] or ())
    if flow > 0.0:
        out["total_shear_flow"] = flow
        out["flow_ratio"] = flow / (count * one)
        needed.append(out["flow_ratio"])
    if v["weld_length"] is not None:
        out["group_resistance"] = count * one * v["weld_length"] / 1000.0
        if v["weld_length"] < out["least_length"]:
            ctx.warn("weld_too_short", "The weld is shorter than 4 times its size or 38 mm (1.5 in).")
        if v["force"] is not None:
            out["force_ratio"] = v["force"] / out["group_resistance"]
            needed.append(out["force_ratio"])
    if needed:
        out["size_for_load"] = max(needed) * size
        if max(needed) > 1.0:
            ctx.warn("overstressed", "The welds do not carry the load. Use a larger or longer weld.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fillet welds of a steel bridge: flange-to-web shear flow, stiffener welds and size limits (AASHTO LRFD)",
        version="1.0.0",
        summary="Factored resistance of fillet welds, shear flow between flange and web summed over the construction stages, the weld size the load needs, and the least and largest size.",
        keywords=(
            "AASHTO LRFD fillet weld resistance 0.6 Fexx",
            "flange-to-web weld shear flow VQ/I composite bridge girder",
            "minimum fillet weld size bridge 5/16",
            "bearing stiffener to web weld bridge girder",
            "钢桥 角焊缝 翼缘与腹板 剪力流",
            "桥梁 角焊缝 最小焊脚 AASHTO",
            "加劲肋 腹板 角焊缝 钢桥",
        ),
        inputs=(
            Param("weld_size", "Leg size of the weld.", unit="mm", symbol="a", **_POS),
            Param(
                "weld_count",
                "Number of parallel welds that share the load.",
                unit="1",
                symbol="n_w",
                whole=True,
                hard_min=1,
                hard_max=8,
                default=2,
                default_reason="One weld on each side of the plate.",
            ),
            Param(
                "electrode_strength",
                "Classification strength of the weld metal.",
                unit="MPa",
                symbol="F_exx",
                default=482.6,
                default_reason="E70 electrodes, 70 ksi.",
                **_POS,
            ),
            Param("thicker_part", "Thickness of the thicker part joined.", unit="mm", symbol="T", **_POS),
            Param("thinner_part", "Thickness of the thinner part joined.", unit="mm", symbol="t", **_POS),
            Param("base_strength", "Tensile strength of the thinner part.", unit="MPa", symbol="F_u", **_POS),
            Param(
                "edge_weld",
                "Whether the weld runs along the edge of the thinner part, as in a lap joint.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="Tee joint.",
            ),
            Param(
                "stages",
                "Load stages for the shear flow: one row for bare steel, one for the 3n section and one for the n section.",
                kind="table",
                symbol="S",
                fields=(
                    Param("shear", "Factored shear of the stage.", unit="kN", symbol="V", hard_min=0.0),
                    Param(
                        "first_moment",
                        "First moment of the area outside the weld, transformed to steel.",
                        unit="cm^3",
                        symbol="Q",
                        hard_min=0.0,
                    ),
                    Param(
                        "inertia", "Moment of inertia of the section for the stage.", unit="cm^4", symbol="I", **_POS
                    ),
                ),
                min_rows=0,
                max_rows=12,
                required=False,
            ),
            Param(
                "shear_flow",
                "Other factored shear flow on all welds together, added to the stages.",
                unit="N/mm",
                symbol="s_o",
                required=False,
                hard_min=0.0,
            ),
            Param("weld_length", "Length of one weld.", unit="mm", symbol="L_w", required=False, **_POS),
            Param(
                "force", "Factored force on all welds together.", unit="kN", symbol="P_u", required=False, hard_min=0.0
            ),
            Param(
                "weld_factor",
                "Resistance factor for shear on the throat of a fillet weld.",
                unit="1",
                symbol="φ_e2",
                default=0.8,
                default_reason="AASHTO LRFD value used in the examples.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "base_factor",
                "Resistance factor for shear rupture of the base metal.",
                unit="1",
                symbol="φ_vu",
                default=0.8,
                default_reason="AASHTO LRFD value used in the examples.",
                hard_max=1.0,
                **_POS,
            ),
        ),
        outputs=(
            Output("weld_resistance", "Factored resistance of one weld per unit length.", "N/mm", "V_r"),
            Output("size_for_load", "Weld size that the load needs.", "mm", "a_u"),
            Output("least_size", "Least weld size for the thicker part.", "mm", "a_min"),
            Output("largest_size", "Largest weld size along an edge.", "mm", "a_max"),
            Output("total_shear_flow", "Factored shear flow on all welds.", "N/mm", "s_u"),
            Output("flow_ratio", "Use for the shear flow.", "1", "η_s"),
            Output("group_resistance", "Factored resistance of all welds.", "kN", "R_g"),
            Output("force_ratio", "Use for the force.", "1", "η_P"),
            Output("least_length", "Least effective length of a weld.", "mm", "L_min"),
            Output("base_resistance", "Shear rupture resistance of the thinner part per unit length.", "N/mm", "V_b"),
            Output("weld_stress_resistance", "Factored resistance of the throat.", "MPa", "R_r", intermediate=True),
        ),
        formulas=(
            "R_r = 0.6·φ_e2·F_exx",
            "V_r = 0.707·a·R_r",
            "s_u = Σ(V·Q/I) + s_o, η_s = s_u/(n_w·V_r)",
            "R_g = n_w·V_r·L_w",
            "a_min = 6.35 mm (1/4 in) for T ≤ 19.05 mm (3/4 in), else 7.94 mm (5/16 in), not above t",
            "a_max = t for t < 6.35 mm, else t − 1.59 mm (1/16 in)",
            "L_min = max(4·a, 38.1 mm)",
            "V_b = 0.58·φ_vu·F_u·t",
        ),
        assumptions=(
            "Equal legs, so the throat is 0.707 times the leg.",
            "The parallel welds share the load evenly. The gain of welds across the force is ignored.",
        ),
        limitations=(
            "Shear rupture of the base metal governs only for overmatched weld metal or very convex welds. Compare base_resistance with the load that one face of the part takes.",
            "Fatigue is a separate check: category B along flange-to-web welds, C′ at stiffener welds, E at the ends of longitudinal lap welds.",
            "Eccentric weld groups are not covered.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa(
                "superstructures",
                "6.6.4.3.3.3 and 6.6.4.3.7.2 (pages 6.826 to 6.847), equation 6.6.4.2.5.6.2-2",
                "The examples give 5.95 kip/in for a 1/4 in weld, and 5.02 and 3.86 kip/in for the shear flow.",
            ),
        ),
        related=(
            "mechanical/G-7644",
            "mechanical/G-7646",
        ),
        formula=_formula,
    )
)

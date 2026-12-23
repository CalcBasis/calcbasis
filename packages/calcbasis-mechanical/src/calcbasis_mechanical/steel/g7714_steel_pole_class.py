"""mechanical/G-7714 — standard class of a direct-embedded steel transmission pole, after USDA RUS Bulletin 1724E-214."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7714"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

FOOT = 0.3048  # m


def _formula(v, ctx):
    length = v["pole_length"]
    depth = v["embedment"] if v["embedment"] is not None else 0.10 * length + 2.0 * FOOT
    tip = 2.0 * FOOT
    ground, fixed = length - depth, 0.93 * length
    if ground <= 5.0 * FOOT or ground > fixed:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the embedment does not fit the pole. No result is returned.",
            hint="The ground line lies above the point of fixity, which is 7 % of the length above the butt.",
        )
    loads = v["loads"] or ()
    if not loads and v["wood_tip_load"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: there is no load. No result is returned.",
            hint="Enter the wire loads, or the tip load of the wood pole that the steel pole replaces.",
        )
    if any(row["distance"] >= ground for row in loads):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a load sits at or below the ground line. No result is returned.",
            hint="Enter each distance from the pole top down to the load.",
        )
    if v["pole_wind"] > 0.0 and v["pole_wind_distance"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the wind on the pole needs its distance from the top. No result is returned.",
            hint="Enter pole_wind_distance. For a slender pole it is near half of the height above ground.",
        )

    def wires(x):
        return sum(row["force"] * max(0.0, x - row["distance"]) for row in loads)

    grow = 1.0 + v["second_order_share"]
    second = v["second_order_share"] * wires(ground)

    def whole(x):
        wind = v["pole_wind"] * (x - v["pole_wind_distance"]) if v["pole_wind"] > 0.0 else 0.0
        return wires(x) + wind + v["extra_moment"] + second

    out = {"deflection_limit": 0.15 * fixed, "embedment_used": depth, "needed_tip_load": 0.0}
    top = 0.0
    if loads:
        # The strength of a standard pole grows in a straight line from the tip load point
        spots = [grow * wires(x) / (x - tip) for x in (row["distance"] for row in loads) if x > 5.0 * FOOT]
        out["needed_tip_load"] = max([whole(ground) / (ground - tip), whole(fixed) / (fixed - tip), *spots])
        top = grow * wires(5.0 * FOOT)
        out["ground_moment"], out["fixity_moment"], out["top_moment"] = whole(ground), whole(fixed), top
    if v["wood_tip_load"] is not None:
        out["replacement_tip_load"] = v["wood_tip_load"] * v["wood_strength_factor"]
        out["needed_tip_load"] = max(out["needed_tip_load"], out["replacement_tip_load"])
    if v["class_tip_load"] is not None:
        out["use"] = out["needed_tip_load"] / v["class_tip_load"]
    if v["class_moment"] is not None and loads:
        out["top_use"] = top / v["class_moment"]
    if max(out.get("use", 0.0), out.get("top_use", 0.0)) > 1.0:
        ctx.warn(
            "class_too_weak", "The chosen class is too weak. Take a stronger class, guys, two poles or shorter spans."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Standard class of a steel transmission pole: needed tip load and check of the class, USDA RUS",
        version="1.0.0",
        summary="Strength class of a direct-embedded tubular steel pole for a power line from the factored wire and wind loads, or as a replacement for a wood pole, with the ground line moment, the embedment and the deflection limit.",
        keywords=(
            "steel transmission pole class",
            "RUS Bulletin 1724E-214 standard class steel pole",
            "tip load steel utility pole",
            "wood pole equivalent steel pole class",
            "输电线路 钢管杆 等级 选型",
            "钢电杆 梢部荷载 等级",
            "木杆 替换 钢杆 等效",
            "steel power pole ground line moment",
        ),
        inputs=(
            Param("pole_length", "Whole length of the pole with the part in the ground.", unit="m", symbol="L", **_POS),
            Param(
                "embedment",
                "Depth in the ground. Left out: 10 % of the length plus 0.61 m.",
                unit="m",
                symbol="d_e",
                required=False,
                **_POS,
            ),
            Param(
                "loads",
                "Sideways loads of the wires, with their load factors. Leave out for a plain wood pole replacement.",
                kind="table",
                symbol="F",
                fields=(
                    Param(
                        "distance", "Distance from the pole top down to the load.", unit="m", symbol="x", hard_min=0.0
                    ),
                    Param("force", "Factored sideways force.", unit="kN", symbol="F", **_POS),
                ),
                min_rows=0,
                max_rows=20,
                required=False,
            ),
            Param(
                "pole_wind",
                "Factored wind force on the pole itself.",
                unit="kN",
                symbol="W_p",
                default=0.0,
                default_reason="Wind on the pole not entered.",
                hard_min=0.0,
            ),
            Param(
                "pole_wind_distance",
                "Distance from the pole top down to this force.",
                unit="m",
                symbol="x_p",
                required=False,
                **_POS,
            ),
            Param(
                "extra_moment",
                "Factored moment of vertical loads that hang on one side.",
                unit="kN*m",
                symbol="M_v",
                default=0.0,
                default_reason="Vertical loads balanced.",
                hard_min=0.0,
            ),
            Param(
                "second_order_share",
                "Second-order moment as a share of the wire moment at the ground line.",
                unit="1",
                symbol="p",
                default=0.15,
                default_reason="Value of the example in the bulletin.",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "wood_tip_load",
                "Tip load of the wood pole class that the steel pole replaces.",
                unit="kN",
                symbol="P_w",
                required=False,
                **_POS,
            ),
            Param(
                "wood_strength_factor",
                "Strength factor of wood over that of steel: 0.65 for the district loads, 0.75 for extreme wind and ice.",
                unit="1",
                symbol="k_w",
                default=0.75,
                default_reason="Larger of the two values in the bulletin.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "class_tip_load",
                "Tip load of the chosen class, from Table 1 of the bulletin.",
                unit="kN",
                symbol="P_S",
                required=False,
                **_POS,
            ),
            Param(
                "class_moment",
                "Least moment strength of the class 1.52 m below the top, from the same table.",
                unit="kN*m",
                symbol="M_S",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("needed_tip_load", "Tip load that the pole needs, 0.61 m below the top.", "kN", "P_r"),
            Output("use", "Needed tip load over that of the class.", "1", "η"),
            Output("top_use", "Moment near the top over that of the class.", "1", "η_t"),
            Output("ground_moment", "Moment at the ground line.", "kN*m", "M_g"),
            Output("fixity_moment", "Moment at the point of fixity.", "kN*m", "M_f"),
            Output("top_moment", "Moment 1.52 m below the top.", "kN*m", "M_t"),
            Output("replacement_tip_load", "Tip load that matches the wood pole.", "kN", "P_e"),
            Output("deflection_limit", "Greatest deflection of the tip under the tip load of the class.", "m", "δ_a"),
            Output("embedment_used", "Depth in the ground.", "m", "d"),
        ),
        formulas=(
            "d = d_e, or 0.1·L + 0.61 m; x_g = L − d; x_f = 0.93·L",
            "M_w(x) = Σ F_i·(x − x_i), for loads above x",
            "M(x) = M_w(x) + W_p·(x − x_p) + M_v + p·M_w(x_g)",
            "P_r = max(M(x)/(x − 0.61 m)) at x_g and x_f",
            "loads below 1.52 m: P_r ≥ (1 + p)·M_w(x_i)/(x_i − 0.61 m)",
            "M_t = (1 + p)·M_w(1.52 m); P_e = k_w·P_w; P_r ≥ P_e",
            "η = P_r/P_S ≤ 1; η_t = M_t/M_S ≤ 1",
            "δ_a = 0.15·x_f",
        ),
        assumptions=(
            "The pole stands without guys and is loaded in one direction.",
            "The strength of a standard pole grows in a straight line from its tip load to the point of fixity.",
        ),
        limitations=(
            "Do this for each load case with its own load factors. The strongest class counts.",
            "Guyed poles are outside the standard classes, because thin walls buckle under the vertical part of the guy force.",
            "Between the wires and the ground line, the wind on the pole and one-sided vertical loads are left out of the check of the upper sections.",
            "The embedment rule is only a first value. Soft ground needs a deeper hole.",
            "The second-order share is a first value. Check it with an analysis of the bent pole.",
            "The pole maker designs the shaft after ASCE 48. This page only picks the strength class to order.",
        ),
        sources=(
            Source(
                title="Bulletin 1724E-214, Guide Specification for Standard Class Steel Transmission Poles",
                publisher="US Department of Agriculture, Rural Utilities Service",
                url="https://www.rd.usda.gov/files/UEP_Bulletin_1724E-214.pdf",
                license_status="public_domain",
                section="Section 5 with Table 1, pages 5 to 7; Appendix A, Tables A-1 and A-2; Appendix C, examples 1 and 2",
                note="Publication of the US federal government without a copyright notice. Read on 2026-12-23.",
            ),
        ),
        related=(
            "mechanical/G-7686",
            "mechanical/G-9407",
        ),
        formula=_formula,
    )
)

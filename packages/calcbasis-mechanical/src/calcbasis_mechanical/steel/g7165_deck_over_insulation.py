"""mechanical/G-7165 — metal panel screwed to steel supports through insulation: diaphragm shear, AISI S310-20 D1.3.1."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_deck import s310

CALC_ID = "mechanical/G-7165"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
GAP_LIMIT = 9.53


def _formula(v, ctx):
    small = v["gap"] <= GAP_LIMIT
    factor = 0.95 if v["load_type"] == "wind" else 0.80
    interior = factor if small else 0.0
    out = {"interior_factor": interior, "interior_strength": interior * v["screw_strength"]}
    if v["lap"] == "down":
        exterior = factor if small else 1.0
        out |= {"sidelap_factor": exterior, "sidelap_strength": exterior * v["screw_strength"]}
    given = (v["sidelap_connections"], v["stitch_strength"], v["panel_length"])
    only_sidelaps = v["lap"] == "up" and not small
    if only_sidelaps:
        if any(x is None for x in given):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: sidelap_connections, stitch_strength and panel_length are needed. No result is returned.",
                hint="With this gap and a lap above the support, only the side lap screws carry shear.",
            )
        out["sidelap_only_strength"] = given[0] * given[1] / given[2]
    elif any(x is not None for x in given):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the side lap inputs apply only to lap up with a gap above {GAP_LIMIT} mm. No result is returned.",
            hint="Leave them out and use the reduced screw strengths in mechanical/G-7131.",
        )
    if not small:
        ctx.warn(
            "gap",
            "The gap is above 9.53 mm. Interior screws count for nothing, and the shear at the edge line needs a detail that "
            "does not pass through the insulation.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Metal panel over insulation on steel supports: screw strength for diaphragm shear (AISI S310)",
        version="1.0.0",
        summary=(
            "Reduced shear strength of screws that hold a metal roof or wall panel to steel purlins through insulation, and "
            "the diaphragm shear when only the side lap screws are left."
        ),
        keywords=(
            "metal roof panel over insulation diaphragm",
            "screw through fiberglass insulation shear reduction",
            "metal building roof diaphragm insulation gap",
            "AISI S310 D1.3 insulation",
            "屋面板 保温棉 自攻螺钉 抗剪 折减",
            "压型钢板 隔热层 横隔板 蒙皮 强度",
            "轻钢屋面 保温层 间隙 AISI S310",
        ),
        inputs=(
            Param(
                "screw_strength",
                "Nominal shear strength of a support screw without insulation, from mechanical/G-7120.",
                unit="kN",
                symbol="P_nf",
                **_POS,
            ),
            Param(
                "gap",
                "Gap between panel and support, the thickness of the compressed insulation.",
                unit="mm",
                symbol="g",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=82.6,
            ),
            Param(
                "load_type",
                "Wind, or earthquake and all other loads.",
                kind="choice",
                choices=("wind", "other"),
            ),
            Param(
                "lap",
                "Lap down: the support screw at the side lap goes through both sheets in the valley. Lap up: the side lap is "
                "above the support and its screws do not reach it.",
                kind="choice",
                choices=("down", "up"),
            ),
            Param(
                "sidelap_connections",
                "Number of side lap screws along the panel length.",
                symbol="n_s",
                required=False,
                whole=True,
                hard_min=1.0,
                hard_max=1000.0,
            ),
            Param(
                "stitch_strength",
                "Nominal shear strength of one side lap screw.",
                unit="kN",
                symbol="P_ns",
                required=False,
                **_POS,
            ),
            Param("panel_length", "Total length of the panel.", unit="m", symbol="L", required=False, **_POS),
        ),
        outputs=(
            Output("interior_strength", "Nominal strength of a screw inside the panel width.", "kN", "P_i"),
            Output("sidelap_strength", "Nominal strength of a support screw through a lap down side lap.", "kN", "P_e"),
            Output("sidelap_only_strength", "Nominal diaphragm shear from the side lap screws.", "kN/m", "S_nf"),
            Output("interior_factor", "Reduction factor inside the panel width.", "1", "R_i"),
            Output("sidelap_factor", "Reduction factor at the side lap.", "1", "R_e"),
        ),
        formulas=(
            "P_i = R_i·P_nf, P_e = R_e·P_nf",
            "g ≤ 9.53 mm: R_i = R_e = 0.95 (wind), 0.80 (other)",
            "g > 9.53 mm: R_i = 0, R_e = 1",
            "Lap up and g > 9.53 mm: S_nf = n_s·P_ns/L",
        ),
        assumptions=(
            "Screws of 4.17 to 6.35 mm through the bottom flat into steel at least 1.09 mm thick.",
            "Panel 12 to 102 mm deep, 0.356 to 1.91 mm thick, with flutes at most 305 mm apart.",
            "Glass fibre up to 152 mm, or foam boards up to 82.6 mm thick.",
        ),
        limitations=(
            "Not for wood supports or for screws through the top flat.",
            "Buckling of the panel, the edge lines and the safety or resistance factors need mechanical/G-7131.",
        ),
        sources=(s310("D1.3 and D1.3.1"),),
        related=("mechanical/G-7131", "mechanical/G-7120", "mechanical/G-7167"),
        formula=_formula,
    )
)

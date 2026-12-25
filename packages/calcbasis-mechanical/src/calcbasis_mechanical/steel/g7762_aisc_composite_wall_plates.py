"""mechanical/G-7762 — plates and tie bars of composite plate shear walls, AISC 341-22 sections H7 and H8."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7762"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    t, fy, wall, tie = v["plate_thickness"], v["yield_strength"], v["wall_thickness"], v["tie_diameter"]
    high, wide, ends = v["vertical_spacing"], v["horizontal_spacing"], v["wall"]
    if wall <= 2.0 * t:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the wall is not thicker than its two plates. No result is returned.",
            hint="Check the thicknesses in mm.",
        )
    far = max(high, wide)
    out = {}
    if ends == "round_ends":
        if v["tube_diameter"] is None or v["tube_thickness"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: round ends need the diameter and thickness of the tube. No result is returned.",
                hint="Enter tube_diameter and tube_thickness.",
            )
        limit = 1.8 * t * sqrt(2e5 / fy)
        out["tube_use"] = v["tube_diameter"] / v["tube_thickness"] / (0.044 * 2e5 / fy)
        hinge = 2.0 * wide / high * t**2 * fy
        split = t * fy * wall / 4.0 * wide / high * 6.0 / (18.0 * (wall / min(high, wide)) ** 2 + 1.0)
        out |= {"tie_force": (hinge + split) / 1e3, "hinge_force": hinge / 1e3, "splitting_force": split / 1e3}
        out["tie_use"] = (hinge + split) / (pi * tie**2 / 4.0 * v["tie_yield_strength"])
    else:
        out["greatest_plate_length"] = 1.05 * t * sqrt(2e5 / (v["ry"] * fy))
        out["plate_use"] = (v["plate_length"] or far) / out["greatest_plate_length"]
        flexible = 1.7 * (wall / t - 2.0) * (t / tie) ** 4
        limit = 0.38 * t * sqrt(2e5 / (2.0 * flexible + 1.0))
        out["flexibility"] = flexible
    out |= {"greatest_tie_spacing": min(limit, wall), "tie_spacing_use": far / min(limit, wall)}
    if max(out[name] for name in ("tube_use", "tie_use", "plate_use", "tie_spacing_use") if name in out) > 1.0 + 1e-9:
        ctx.warn("limit_exceeded", "A slenderness, spacing or tie bar limit is not met.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Composite plate shear wall filled with concrete: steel plates and tie bars (AISC 341-22)",
        version="1.0.0",
        summary="Plate slenderness, tie bar spacing and tie bar force of steel plate walls filled with concrete, with flange plates or round ends, alone or coupled by beams.",
        keywords=(
            "AISC 341",
            "seismic provisions",
            "抗震 美标 AISC 341",
            "composite plate shear wall concrete filled",
            "C-PSW/CF",
            "SpeedCore wall",
            "tie bar spacing",
            "tie bar force",
            "steel plate slenderness composite wall",
            "双钢板混凝土剪力墙",
            "组合钢板剪力墙 拉杆 间距",
            "钢板混凝土组合剪力墙 抗震",
            "AISC 341 H7",
        ),
        inputs=(
            Param(
                "wall",
                "flange_plates: wall alone, with flange or closure plates. round_ends: wall alone, with half-round or round tubes at the ends. coupled: walls joined by coupling beams.",
                kind="choice",
                choices=("flange_plates", "round_ends", "coupled"),
            ),
            Param("plate_thickness", "Thickness of one steel plate.", unit="mm", symbol="t", **_POS),
            Param("yield_strength", "Specified minimum yield stress of the plates.", unit="MPa", symbol="F_y", **_POS),
            Param(
                "ry",
                "Expected over specified minimum yield stress, from Table A3.2 of AISC 341.",
                unit="1",
                symbol="R_y",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param("wall_thickness", "Total thickness of the wall.", unit="mm", symbol="t_sc", **_POS),
            Param(
                "vertical_spacing",
                "Vertical spacing of the tie bars, from centre to centre.",
                unit="mm",
                symbol="w_1",
                **_POS,
            ),
            Param(
                "horizontal_spacing",
                "Horizontal spacing of the tie bars, from centre to centre.",
                unit="mm",
                symbol="w_2",
                **_POS,
            ),
            Param("tie_diameter", "Effective diameter of the tie bars.", unit="mm", symbol="d_tie", **_POS),
            Param(
                "tie_yield_strength",
                "Specified minimum yield stress of the tie bars. It only counts for round ends.",
                unit="MPa",
                symbol="F_yt",
                default=345.0,
                default_reason="Common bar steel.",
                **_POS,
            ),
            Param(
                "plate_length",
                "Largest free length of the plate between ties or studs. Leave out to use the larger tie spacing.",
                unit="mm",
                symbol="b",
                required=False,
                **_POS,
            ),
            Param(
                "tube_diameter",
                "Outside diameter of the round end, only for round_ends.",
                unit="mm",
                symbol="D",
                required=False,
                **_POS,
            ),
            Param(
                "tube_thickness",
                "Design wall thickness of the round end.",
                unit="mm",
                symbol="t_h",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("plate_use", "Free length of the plate over its limit.", "1", "U_p"),
            Output("greatest_plate_length", "Largest free length of the plate.", "mm", "b_max"),
            Output("tie_spacing_use", "Largest tie bar spacing over its limit.", "1", "U_s"),
            Output("greatest_tie_spacing", "Largest tie bar spacing.", "mm", "w_max"),
            Output("tube_use", "Slenderness of the round end over its limit.", "1", "U_D"),
            Output("tie_use", "Tie bar force over the yield force of the bar.", "1", "U_t"),
            Output("tie_force", "Tension of a tie bar.", "kN", "T_req"),
            Output("hinge_force", "Part from the buckled plates.", "kN", "T_1", intermediate=True),
            Output("splitting_force", "Part that stops the concrete from splitting.", "kN", "T_2", intermediate=True),
            Output("flexibility", "Factor for the flexibility of the empty steel module.", "1", "α", intermediate=True),
        ),
        formulas=(
            "flange plates, coupled: b_max = 1.05·t·√(E/(R_y·F_y)), U_p = b/b_max",
            "flange plates, coupled: w_max = 0.38·t·√(E/(2·α + 1)) ≤ t_sc",
            "α = 1.7·(t_sc/t − 2)·(t/d_tie)⁴",
            "round ends: w_max = 1.8·t·√(E/F_y) ≤ t_sc",
            "round ends: U_D = (D/t_h)/(0.044·E/F_y)",
            "round ends: T_1 = 2·(w_2/w_1)·t²·F_y",
            "T_2 = t·F_y·t_sc/4·(w_2/w_1)·6/(18·(t_sc/w_min)² + 1)",
            "T_req = T_1 + T_2, U_t = T_req/(F_yt·π·d_tie²/4)",
        ),
        assumptions=(
            "Tie bars and plates run over the whole wall in the same pattern.",
            "The larger of the two spacings is compared with the limits.",
        ),
        limitations=(
            "The joint of a tie bar to the plate must develop the bar. That is not checked.",
            "The steel must be 1 % to 10 % of the wall area, see mechanical/G-7763.",
            "Wind and gravity design follows the milder limits of AISC 360.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 341-22, Seismic Provisions for Structural Steel Buildings, September 26, 2022",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Sections H7.4, H7.5, H8.4b and H8.4c, equations H7-1 to H7-8 and H8-1 to H8-3",
                note="Plate slenderness, tie bar spacing and tie bar force. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
            Source(
                title="ANSI/AISC 360-22, Specification for Structural Steel Buildings (August 1, 2022, as revised in January 2025)",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Section I1.6b",
                note="Tie bar spacing not above the wall thickness. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
        ),
        related=(
            "mechanical/G-7763",
            "mechanical/G-7764",
            "mechanical/G-7766",
        ),
        formula=_formula,
    )
)

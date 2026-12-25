"""mechanical/G-7732 — stainless steel tension member, AISC 370-25 chapter D."""

from __future__ import annotations

from math import pi, sin

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7732"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _lag(v):
    kind, x, length = v["connection"], v["eccentricity"], v["connection_length"]

    def need(*names):
        missing = [n for n in names if v[n] is None]
        if missing:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: this connection needs {', '.join(missing)}. No result is returned.",
                hint="Enter the values, or choose another connection.",
            )

    if kind == "all_parts_connected":
        return 1.0, None
    if kind == "entered_factor":
        need("shear_lag_factor")
        return v["shear_lag_factor"], None
    if kind == "some_parts_connected":
        need("eccentricity", "connection_length")
        return 1.0 - x / length, x
    if kind == "longitudinal_welds":
        need("connection_length", "part_width")
        x = x or 0.0
        return 3.0 * length**2 / (3.0 * length**2 + v["part_width"] ** 2) * (1.0 - x / length), x
    if kind == "slotted_round_tube":
        need("connection_length", "outside_width", "gusset_thickness")
        radius = v["outside_width"] / 2.0
        angle = pi / 2.0 if v["slot_half_angle"] is None else v["slot_half_angle"] * pi / 180.0
        x = radius * sin(angle) / angle - v["gusset_thickness"] / 2.0
        return (1.0 + (max(x, 0.0) / length) ** 3.2) ** -10, x
    if kind == "slotted_rectangular_tube":
        need("connection_length", "outside_width", "outside_height", "wall_thickness", "gusset_thickness")
        b, t, high = (v["outside_width"] - v["gusset_thickness"]) / 2.0, v["wall_thickness"], v["outside_height"]
        x = b - (2.0 * b**2 + t * high - 2.0 * t**2) / (2.0 * high + 4.0 * b - 4.0 * t)
        return 1.0 - x / length, x
    need("connection_length", "outside_width", "outside_height")
    wide, high, square = v["outside_width"], v["outside_height"], 3.0 * length**2
    return (wide * square / (square + wide**2) + high * square / (square + high**2)) / (wide + high), None


def _formula(v, ctx):
    gross = v["yield_strength"] * v["gross_area"] * 1e2 / 1e3
    if v["steel"] == "precipitation_hardening_rod":
        ctx.warn(
            "threads_not_checked",
            "Only yielding of the unthreaded rod is checked. Check the threaded ends as a threaded part.",
        )
        out = {"design_strength": 0.80 * gross, "allowable_strength": gross / 1.88, "yield_strength_force": gross}
    else:
        if v["tensile_strength"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the tensile strength is missing. No result is returned.",
                hint="Enter the specified minimum tensile strength.",
            )
        net = v["gross_area"] if v["net_area"] is None else v["net_area"]
        if net > v["gross_area"]:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the net area is above the gross area. No result is returned.",
                hint="Check the two areas.",
            )
        factor, x = _lag(v)
        if factor <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the connection is too short for its eccentricity. No result is returned.",
                hint="Use a longer connection.",
            )
        if v["connected_area"] is not None:
            if "tube" in v["connection"]:
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: the least factor from the connected area is only for open sections. No result is returned.",
                    hint="Leave out connected_area.",
                )
            factor = max(factor, min(v["connected_area"] / v["gross_area"], 1.0))
        effective = net * factor
        rupture = v["tensile_strength"] * effective * 1e2 / 1e3
        out = {
            "design_strength": min(0.90 * gross, 0.75 * rupture),
            "allowable_strength": min(gross / 1.67, rupture / 2.0),
            "yield_strength_force": gross,
            "rupture_strength_force": rupture,
            "shear_lag": factor,
            "effective_net_area": effective,
        }
        if x is not None:
            out["eccentricity_used"] = x
        if 0.75 * rupture < 0.90 * gross:
            ctx.warn(
                "rupture_governs",
                "Rupture at the connection governs. The member does not yield along its length before it breaks.",
            )
    if v["tension"] is not None:
        out["use"] = v["tension"] / out["design_strength"]
        if out["use"] > 1.0:
            ctx.warn("strength_exceeded", "The factored tension is above the design strength.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stainless steel tension member: yielding, rupture and shear lag (AISC 370-25)",
        version="1.0.0",
        summary="Tensile strength of a stainless steel member from yielding of the gross section and rupture of the net section, with the shear lag factor of bolted, welded and slotted tube connections, ANSI/AISC 370-25 chapter D.",
        keywords=(
            "AISC 370",
            "stainless steel member",
            "不锈钢结构 美标",
            "stainless tension member",
            "stainless tensile strength",
            "stainless shear lag factor",
            "slotted HSS gusset stainless",
            "AISC 370 chapter D",
            "stainless tie rod yielding",
            "不锈钢 受拉构件",
            "不锈钢 净截面断裂",
            "不锈钢拉杆",
        ),
        inputs=(
            Param(
                "steel",
                "austenitic_or_duplex: normal members. precipitation_hardening_rod: unthreaded part of a high-strength rod.",
                kind="choice",
                choices=("austenitic_or_duplex", "precipitation_hardening_rod"),
                default="austenitic_or_duplex",
                default_reason="Normal members.",
            ),
            Param("yield_strength", "Specified minimum yield stress.", unit="MPa", symbol="F_y", **_POS),
            Param(
                "tensile_strength",
                "Specified minimum tensile strength.",
                unit="MPa",
                symbol="F_u",
                required=False,
                **_POS,
            ),
            Param("gross_area", "Gross area.", unit="cm^2", symbol="A_g", **_POS),
            Param(
                "net_area",
                "Net area at the connection, holes deducted. Leave out for a welded end without holes. For a joint with transverse welds only, the area of the connected parts.",
                unit="cm^2",
                symbol="A_n",
                required=False,
                **_POS,
            ),
            Param(
                "connection",
                "all_parts_connected: every part of the section is connected, or only transverse welds. some_parts_connected: bolts, or longitudinal and transverse welds, on some parts. longitudinal_welds: plates, angles, channels, tees and I-shapes with longitudinal welds only. slotted_round_tube, slotted_rectangular_tube: one gusset through slots. side_plates_rectangular_tube: two gussets on the sides. entered_factor: your own factor, for example from cases 7 and 8 of Table D3.1.",
                kind="choice",
                choices=(
                    "all_parts_connected",
                    "some_parts_connected",
                    "longitudinal_welds",
                    "slotted_round_tube",
                    "slotted_rectangular_tube",
                    "side_plates_rectangular_tube",
                    "entered_factor",
                ),
                default="all_parts_connected",
                default_reason="No shear lag.",
            ),
            Param(
                "connection_length",
                "Length of the connection along the force. For two welds of different length their mean.",
                unit="mm",
                symbol="l",
                required=False,
                **_POS,
            ),
            Param(
                "eccentricity",
                "Distance from the connected face to the centroid of the part of the section that it holds.",
                unit="mm",
                symbol="x̄",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "part_width",
                "Width of the connected plate or part between the longitudinal welds.",
                unit="mm",
                symbol="w",
                required=False,
                **_POS,
            ),
            Param(
                "outside_width",
                "Outside diameter of a round tube, or outside width of a rectangular tube across the plane of the gusset.",
                unit="mm",
                symbol="B",
                required=False,
                **_POS,
            ),
            Param(
                "outside_height",
                "Outside height of a rectangular tube in the plane of the gusset.",
                unit="mm",
                symbol="H",
                required=False,
                **_POS,
            ),
            Param(
                "wall_thickness", "Design wall thickness of the tube.", unit="mm", symbol="t", required=False, **_POS
            ),
            Param(
                "gusset_thickness",
                "Thickness of the gusset in the slot.",
                unit="mm",
                symbol="t_p",
                required=False,
                **_POS,
            ),
            Param(
                "slot_half_angle",
                "Half of the arc of the tube on one side of the gusset. Leave out for a gusset through the middle, 90 degrees.",
                unit="deg",
                symbol="θ",
                required=False,
                hard_max=90.0,
                **_POS,
            ),
            Param(
                "connected_area",
                "Gross area of the connected parts of an open section. The factor is then at least this area over the gross area.",
                unit="cm^2",
                symbol="A_con",
                required=False,
                **_POS,
            ),
            Param(
                "shear_lag_factor",
                "Your own shear lag factor.",
                unit="1",
                symbol="U_in",
                required=False,
                hard_max=1.0,
                **_POS,
            ),
            Param("tension", "Factored tension (LRFD).", unit="kN", symbol="P_u", required=False, hard_min=0.0),
        ),
        outputs=(
            Output("design_strength", "Design tensile strength, LRFD.", "kN", "φ·P_n"),
            Output("allowable_strength", "Allowable tensile strength, ASD.", "kN", "P_n/Ω"),
            Output("use", "Tension over design strength.", "1", "U"),
            Output("yield_strength_force", "Nominal strength for yielding of the gross section.", "kN", "P_ny"),
            Output("rupture_strength_force", "Nominal strength for rupture of the net section.", "kN", "P_nu"),
            Output("shear_lag", "Shear lag factor.", "1", "U_lag"),
            Output("effective_net_area", "Effective net area.", "cm^2", "A_e"),
            Output("eccentricity_used", "Eccentricity in the shear lag factor.", "mm", "x_u", intermediate=True),
        ),
        formulas=(
            "P_ny = F_y·A_g, φ = 0.90, Ω = 1.67 (rods of precipitation hardening steel: 0.80, 1.88)",
            "P_nu = F_u·A_e, A_e = A_n·U_lag, φ = 0.75, Ω = 2.00",
            "some parts connected: U_lag = 1 − x̄/l",
            "longitudinal welds: U_lag = 3·l²/(3·l² + w²)·(1 − x̄/l)",
            "round tube: x_u = R·sin θ/θ − t_p/2, R = B/2, U_lag = (1 + (x_u/l)^3.2)^(−10)",
            "rectangular tube: x_u = b − (2·b² + t·H − 2·t²)/(2·H + 4·b − 4·t), U_lag = 1 − x_u/l",
            "b = (B − t_p)/2",
            "side plates: U_lag = (B·U_B + H·U_H)/(B + H)",
            "U_B = 3·l²/(3·l² + B²), U_H = 3·l²/(3·l² + H²)",
            "open sections: U_lag ≥ A_con/A_g",
        ),
        assumptions=(
            "Yielding and rupture are checked at the same factored tension.",
            "In a slotted rectangular tube the gusset is in the middle of the width B.",
        ),
        limitations=(
            "Block shear and the bolts or welds need their own checks.",
            "Stainless steel stretches a lot before it breaks. Limit the stress in the net section where that matters.",
            "Pin-connected members are not covered.",
            "Each longitudinal weld must be at least four times as long as its leg size.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 370-25, Specification for Structural Stainless Steel Buildings, December 8, 2025",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Sections D2 and D3, equations D2-1, D2-2 and D3-1, Table D3.1",
                note="Yielding, rupture and the shear lag factors. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
        ),
        related=(
            "mechanical/G-7737",
            "mechanical/G-7405",
            "mechanical/G-2001",
        ),
        formula=_formula,
    )
)

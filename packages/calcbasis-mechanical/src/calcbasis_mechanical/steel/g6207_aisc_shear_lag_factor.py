"""mechanical/G-6207 — shear lag factor U and effective net area of tension members, AISC 360 section D3, Table D3.1."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g5201_aisc_flange_local_bending import available

CALC_ID = "mechanical/G-6207"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
CASES = (
    "case_1",
    "case_2",
    "case_3",
    "case_4",
    "case_5_round",
    "case_5_rectangular",
    "case_6",
    "case_7_flange",
    "case_7_web",
    "case_8",
)
OPEN_CASES = ("case_2", "case_4", "case_7_flange", "case_7_web", "case_8")

AISC_D3 = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, chapter D, sections D2(b) and D3, "
    "Table D3.1",
    publisher="AISC",
    license_status="method_cited",
    section="D3, equation D3-1 and Table D3.1 cases 1 to 8 with note [a]; D2(b), equation D2-2",
    note="A_e = A_n·U. Case 1: U = 1.0. Case 2: U = 1 − x̄/l. Case 3: U = 1.0 with A_n the area of the "
    "directly connected elements. Case 4: U = 3l²/(3l² + w²)·(1 − x̄/l), l = (l_1 + l_2)/2, l_1 and l_2 "
    "not less than 4 times the weld size. Case 5 (HSS with a single concentric gusset through slots): "
    "round, U = [1 + (x̄/l)^3.2]^(−10), x̄ = R·sinθ/θ − t_p/2, with R the outside radius and 2θ the "
    "angle of the wall on one side of the gusset (figure), so cosθ = t_p/(2R); rectangular, U = 1 − "
    "x̄/l, x̄ = b − (2b² + tH − 2t²)/(2H + 4b − 4t), with b the wall height on one side of the gusset "
    "(figure), b = (B − t_p)/2. Case 6 (rectangular HSS with two side gussets): U = (B·U_B + H·U_H)/(H "
    "+ B), U_B = 3l²/(3l² + B²), U_H = 3l²/(3l² + H²). Case 7 (W, M, S, HP and tees cut from them): "
    "flange with three or more fasteners per line, U = 0.90 if b_f ≥ 2d/3, otherwise 0.85; web with "
    "four or more fasteners per line, U = 0.70. Case 8 (single and double angles): four or more "
    "fasteners per line U = 0.80, three U = 0.60, fewer use case 2. For cases 7 and 8 the larger case 2 "
    "value may be used. For open sections U need not be less than the connected gross area over the "
    "member gross area. Tensile rupture P_n = F_u·A_e, φ_t = 0.75, Ω_t = 2.00. Method cited; text not "
    "reproduced. Checked against the text of ANSI/AISC 360-22 (August 1, 2022, as revised in January "
    "2025) on 2026-12-25.",
)


def _need(v, names, case):
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: {case} needs {', '.join(missing)}. No result is returned.",
            hint="Give the dimensions listed for this case in Table D3.1.",
        )


def case_two(xbar: float, length: float) -> float:
    """U = 1 − x̄/l, refusing a non-positive result."""
    u = 1.0 - xbar / length
    if u <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: x̄/l = {xbar / length:.3f} gives U ≤ 0. No result is returned.",
            hint="The connection is much too short for its eccentricity; lengthen it.",
        )
    return u


def round_eccentricity(d: float, tp: float) -> float:
    """x̄ of a slotted round HSS from the gusset face: the centroid of the arc on one side of the gusset."""
    theta = math.acos(tp / d)
    return d / 2.0 * math.sin(theta) / theta - tp / 2.0


def shear_lag(v, ctx) -> tuple[float, dict]:
    """(U, intermediate values) for the case in v."""
    case = v["case"]
    extra: dict = {}
    if case in ("case_1", "case_3"):
        return 1.0, extra
    if case == "case_2":
        _need(v, ("eccentricity", "connection_length"), case)
        return case_two(v["eccentricity"], v["connection_length"]), extra
    if case == "case_4":
        _need(v, ("eccentricity", "weld_length_1", "weld_length_2", "plate_width"), case)
        l1, l2 = v["weld_length_1"], v["weld_length_2"]
        if v["weld_size"] is not None and min(l1, l2) < 4.0 * v["weld_size"] - 1e-9:
            ctx.warn(
                "weld_short", f"l_1 and l_2 should not be less than 4 times the weld size, {4 * v['weld_size']:g} mm."
            )
        length = (l1 + l2) / 2.0
        extra["connection_length_used"] = length
        w = v["plate_width"]
        return 3.0 * length**2 / (3.0 * length**2 + w**2) * case_two(v["eccentricity"], length), extra
    if case == "case_5_round":
        _need(v, ("diameter", "gusset_thickness", "connection_length"), case)
        d, tp, length = v["diameter"], v["gusset_thickness"], v["connection_length"]
        if tp >= d:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the gusset thickness must be smaller than D. No result is returned.",
                hint="gusset_thickness is the plate thickness, not its width.",
            )
        xbar = round_eccentricity(d, tp)
        extra["eccentricity_used"] = xbar
        return (1.0 + (xbar / length) ** 3.2) ** -10.0, extra
    if case == "case_5_rectangular":
        _need(v, ("width", "height", "wall_thickness", "gusset_thickness", "connection_length"), case)
        b, h, t = v["width"], v["height"], v["wall_thickness"]
        leg = (b - v["gusset_thickness"]) / 2.0
        if leg <= t or h <= 2.0 * t:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the wall and gusset thicknesses do not fit in B = {b:g} mm and H = {h:g} mm. No result "
                "is returned.",
                hint="B is measured across the gusset, H along it.",
            )
        xbar = leg - (2.0 * leg**2 + t * h - 2.0 * t**2) / (2.0 * h + 4.0 * leg - 4.0 * t)
        extra["eccentricity_used"] = xbar
        return case_two(xbar, v["connection_length"]), extra
    if case == "case_6":
        _need(v, ("width", "height", "connection_length"), case)
        b, h, length = v["width"], v["height"], v["connection_length"]
        side = 3.0 * length**2
        return (b * side / (side + b**2) + h * side / (side + h**2)) / (b + h), extra
    _need(v, ("fasteners_per_line",), case)
    n = v["fasteners_per_line"]
    if case == "case_7_flange":
        _need(v, ("flange_width", "depth"), case)
        if n < 3:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: case 7 (flange) needs three or more fasteners per line. No result is returned.",
                hint="Use case_2.",
            )
        u = 0.90 if v["flange_width"] >= 2.0 * v["depth"] / 3.0 - 1e-9 else 0.85
    elif case == "case_7_web":
        if n < 4:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: case 7 (web) needs four or more fasteners per line. No result is returned.",
                hint="Use case_2.",
            )
        u = 0.70
    else:
        if n < 3:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: case 8 needs at least three fasteners per line; with "
                "fewer, Table D3.1 sends angles to case 2. No result is returned.",
                hint="Use case_2.",
            )
        u = 0.80 if n >= 4 else 0.60
    if v["eccentricity"] is not None and v["connection_length"] is not None:
        alt = case_two(v["eccentricity"], v["connection_length"])
        extra["case_2_value"] = alt
        if alt > u:
            ctx.warn("case_2_used", f"Case 2 gives U = {alt:.3f}, larger than {u:.2f}; the larger value is used.")
            u = alt
    return u, extra


def _formula(v, ctx):
    u, extra = shear_lag(v, ctx)
    out = {"table_value": u, **extra}
    ag, ac = v["gross_area"], v["connected_area"]
    if ag is not None and ac is not None:
        if v["case"] in OPEN_CASES:
            floor = ac / ag
            out["area_ratio"] = floor
            if floor > u:
                ctx.warn("area_ratio_used", f"U is raised to A_conn/A_g = {floor:.3f} (open section, D3).")
                u = floor
        else:
            ctx.warn("area_ratio_ignored", "The A_conn/A_g lower bound is for open sections only; it is not used here.")
    out["shear_lag_factor"] = u
    out["effective_net_area"] = v["net_area"] * u
    if v["tensile_strength"] is not None:
        if v["design_basis"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the rupture strength needs design_basis. No result is returned.",
                hint="Give LRFD or ASD.",
            )
        out["rupture_strength"] = v["tensile_strength"] * out["effective_net_area"] / 1000.0
        out["available_rupture_strength"] = available(out["rupture_strength"], v["design_basis"], 0.75, 2.00)
    return out


def _p(name, description, unit, symbol, **k):
    return Param(name, description, unit=unit, symbol=symbol, **_POS, **k)


register(
    Calculation(
        id=CALC_ID,
        name="Shear lag factor and effective net area (AISC 360 D3, Table D3.1)",
        version="2.0.0",
        summary=(
            "Shear lag factor U and effective net area A_e = A_n·U of a tension member end connection by "
            "AISC 360 section D3 and Table D3.1, cases 1 to 8: partial connections, plates welded along the "
            "edges, slotted round HSS, rectangular HSS with one or two gussets, bolted W and tee flanges or "
            "webs, and bolted angles. Optionally the tensile rupture strength by D2(b)."
        ),
        keywords=(
            "AISC 360",
            "D3",
            "Table D3.1",
            "shear lag factor",
            "effective net area",
            "slotted HSS gusset",
            "angle tension connection",
            "tensile rupture",
            "LRFD",
            "ASD",
            "美标",
            "剪力滞系数",
            "有效净截面",
            "开槽圆管 节点板",
        ),
        inputs=(
            Param(
                "case",
                "Table D3.1 case: case_1 load to every element; case_2 some elements, U = 1 − x̄/l; case_3 "
                "transverse welds to some elements; case_4 plate or element with longitudinal welds only; "
                "case_5_round, case_5_rectangular HSS with one concentric gusset through slots; case_6 "
                "rectangular HSS with two side gussets; case_7_flange, case_7_web bolted W, M, S, HP or tee; "
                "case_8 bolted angles.",
                kind="choice",
                choices=CASES,
            ),
            _p("net_area", "Net area A_n (case 3: area of the directly connected elements).", "mm**2", "A_n"),
            _p(
                "eccentricity",
                "Connection eccentricity x̄ (cases 2 and 4; optional for 7 and 8).",
                "mm",
                "x̄",
                required=False,
            ),
            _p(
                "connection_length",
                "Length of the connection l (cases 2, 5, 6; optional for 7 and 8).",
                "mm",
                "l",
                required=False,
            ),
            _p("weld_length_1", "Length l_1 of one longitudinal weld (case 4).", "mm", "l_1", required=False),
            _p("weld_length_2", "Length l_2 of the other longitudinal weld (case 4).", "mm", "l_2", required=False),
            _p("plate_width", "Width w of the plate or connected element (case 4).", "mm", "w", required=False),
            _p(
                "weld_size",
                "Fillet weld size, to check l_1, l_2 ≥ 4 × size (case 4). Optional.",
                "mm",
                "a",
                required=False,
            ),
            _p("diameter", "Outside diameter D of the round HSS (case 5, round).", "mm", "D", required=False),
            _p(
                "width",
                "Width B of the rectangular HSS, measured 90° to the plane of the connection (case 5 "
                "rectangular, case 6).",
                "mm",
                "B",
                required=False,
            ),
            _p(
                "height",
                "Height H of the rectangular HSS, in the plane of the connection (case 5 rectangular, case 6).",
                "mm",
                "H",
                required=False,
            ),
            _p(
                "wall_thickness",
                "Design wall thickness t of the rectangular HSS (case 5, rectangular).",
                "mm",
                "t",
                required=False,
            ),
            _p(
                "gusset_thickness",
                "Thickness t_p of the gusset through the slots (case 5).",
                "mm",
                "t_p",
                required=False,
            ),
            _p("flange_width", "Flange width b_f (case 7, flange).", "mm", "b_f", required=False),
            _p(
                "depth",
                "Section depth d; for tees, the depth of the section the tee was cut from (case 7, flange).",
                "mm",
                "d",
                required=False,
            ),
            Param(
                "fasteners_per_line",
                "Fasteners per line in the direction of loading (cases 7 and 8).",
                unit="1",
                symbol="n",
                hard_min=1.0,
                whole=True,
                required=False,
            ),
            _p(
                "gross_area",
                "Member gross area A_g, for the open-section lower bound. Optional.",
                "mm**2",
                "A_g",
                required=False,
            ),
            _p(
                "connected_area",
                "Gross area of the connected elements, for the open-section lower bound. Optional.",
                "mm**2",
                "A_conn",
                required=False,
            ),
            _p(
                "tensile_strength",
                "Specified minimum tensile strength F_u, for the rupture strength. Optional.",
                "MPa",
                "F_u",
                required=False,
            ),
            Param(
                "design_basis",
                "LRFD or ASD, needed with F_u.",
                kind="choice",
                choices=("LRFD", "ASD"),
                required=False,
            ),
        ),
        outputs=(
            Output("shear_lag_factor", "Shear lag factor used.", "1", "U"),
            Output("effective_net_area", "A_e = A_n·U.", "mm**2", "A_e"),
            Output("available_rupture_strength", "φ_t·F_u·A_e (LRFD) or F_u·A_e/Ω_t (ASD).", "kN", "P_c"),
            Output("rupture_strength", "Nominal tensile rupture strength F_u·A_e.", "kN", "P_n", intermediate=True),
            Output(
                "table_value",
                "U from the case chosen, before the open-section lower bound.",
                "1",
                "U_table",
                intermediate=True,
            ),
            Output("eccentricity_used", "x̄ of case 5, from the face of the gusset.", "mm", "x̄", intermediate=True),
            Output("connection_length_used", "l = (l_1 + l_2)/2 of case 4.", "mm", "l", intermediate=True),
            Output("case_2_value", "1 − x̄/l when given for cases 7 and 8.", "1", "U_2", intermediate=True),
            Output("area_ratio", "A_conn/A_g.", "1", intermediate=True),
        ),
        formulas=(
            "A_e = A_n·U",
            "case 1, case 3: U = 1.0",
            "case 2: U = 1 − x̄/l",
            "case 4: U = 3l²/(3l² + w²)·(1 − x̄/l), l = (l_1 + l_2)/2",
            "case 5, round: U = [1 + (x̄/l)^3.2]^(−10), x̄ = (D/2)·sinθ/θ − t_p/2, cosθ = t_p/D",
            "case 5, rectangular: U = 1 − x̄/l, x̄ = b − (2b² + tH − 2t²)/(2H + 4b − 4t), b = (B − t_p)/2",
            "case 6: U = (B·U_B + H·U_H)/(B + H), U_B = 3l²/(3l² + B²), U_H = 3l²/(3l² + H²)",
            "case 7 flange, n ≥ 3: U = 0.90 (b_f ≥ 2d/3), 0.85 otherwise",
            "case 7 web, n ≥ 4: U = 0.70",
            "case 8: U = 0.80 (n ≥ 4), 0.60 (n = 3)",
            "cases 7, 8: the larger of the table value and case 2 may be used",
            "open sections: U ≥ A_conn/A_g",
            "P_n = F_u·A_e, φ_t = 0.75, Ω_t = 2.00",
        ),
        assumptions=(
            "The net area A_n (with any staggered-hole allowance, B4.3) is an input.",
            "x̄ and l for cases 2 and 4 are inputs; see the Table D3.1 sketches and the Commentary for how to take "
            "them.",
        ),
        limitations=(
            "The net area of a slotted HSS must leave out the slot where the weld does not go around the end "
            "of the gusset (B4.3); A_n is an input.",
            "Block shear (J4.3) and gross section yielding (D2(a)) are not computed here.",
            "An HSS welded all around its end has no shear lag; use case_1 for it.",
        ),
        sources=(AISC_D3,),
        related=("mechanical/G-4004", "mechanical/G-2007"),
        formula=_formula,
    )
)

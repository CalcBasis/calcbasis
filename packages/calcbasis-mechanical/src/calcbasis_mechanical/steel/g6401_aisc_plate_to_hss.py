"""mechanical/G-6401 — plate-to-HSS connections, AISC 360 sections K1.2a (effective width) and K2.2 (Table K2.1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g5201_aisc_flange_local_bending import available

CALC_ID = "mechanical/G-6401"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_K = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, chapter K, sections K1 and K2, "
    "Tables K2.1 and K2.1A",
    publisher="AISC",
    license_status="method_cited",
    section="K1.1; K1.2a, equations K1-1 and K1-2; K1.3, equations K1-3 and K1-6; K1.4, equation K1-8; K2.2, "
    "Table K2.1 (equations K2-1a to K2-2b) and Table K2.1A",
    note="Effective width of a plate or branch on a rectangular HSS face: B_e = "
    "(10/(B/t))·(F_y·t/(F_yb·t_b))·B_b ≤ B_b for local yielding of the plate, B_ep = (10/(B/t))·B_b ≤ "
    "B_b for punching shear. Round HSS, transverse plate T- and cross-connections, HSS local yielding: "
    "R_n·sinθ = F_y·t²·(5.5/(1 − 0.81·B_b/D))·Q_f; out-of-plane bending M_n = 0.5·B_b·R_n. Longitudinal "
    "plate T-, Y- and cross-connections, HSS plastification: R_n·sinθ = 5.5·F_y·t²·(1 + "
    "0.25·l_b/D)·Q_f; in-plane bending M_n = 0.8·l_b·R_n. φ = 0.90, Ω = 1.67. Q_f = 1 for the HSS "
    "connecting surface in tension, 1.0 − 0.3U(1 + U) in compression, U = |P_ro/(F_c·A_g) + "
    "M_ro/(F_c·S)| ≤ 1.0, F_c = F_y (LRFD) or 0.60F_y (ASD). End distance of at least D·(1.25 − "
    "(B_b/D)/2) on both sides, otherwise the available strength is halved. Limits (Table K2.1A): D/t ≤ "
    "50 (T) or 40 (cross); 0.2 < B_b/D ≤ 1.0 for transverse plates; F_y ≤ 360 MPa; F_y/F_u ≤ 0.8. "
    "Method cited; text not reproduced. Checked against the text of ANSI/AISC 360-22 (August 1, 2022, "
    "as revised in January 2025) on 2026-12-25.",
)


def effective_width(b: float, t: float, fy: float, bb: float, tb: float, fyb: float) -> float:
    """B_e of equation K1-1."""
    return min(10.0 / (b / t) * (fy * t) / (fyb * tb) * bb, bb)


def chord_factor(v, basis: str) -> tuple[float, float]:
    """(Q_f, U) of equations K1-3 and K1-6."""
    if v["chord_face"] == "tension":
        return 1.0, 0.0
    names = ("chord_axial_force", "chord_area")
    if any(v[n] is None for n in names):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: an HSS in compression needs chord_axial_force (P_ro) and chord_area (A_g) for Q_f. No "
            "result is returned.",
            hint="Take P_ro and M_ro on the side of the joint with the lower compression stress.",
        )
    fc = v["yield_strength"] if basis == "LRFD" else 0.60 * v["yield_strength"]
    u = v["chord_axial_force"] * 1000.0 / (fc * v["chord_area"])
    if v["chord_moment"] is not None:
        if v["chord_modulus"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: chord_moment needs chord_modulus (S). No result is returned.",
                hint="Give the elastic section modulus of the HSS.",
            )
        u += v["chord_moment"] * 1e6 / (fc * v["chord_modulus"])
    u = abs(u)
    if u > 1.0 + 1e-9:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: U = {u:.3f} is above 1.0, the limit of equation K1-6. No result is returned.",
            hint="The HSS is loaded beyond its own strength; use a larger section.",
        )
    return 1.0 - 0.3 * u * (1.0 + u), u


def _refuse(msg: str, hint: str):
    raise CalcError("out_of_scope", f"{CALC_ID}: {msg} No result is returned.", hint=hint)


def _round(v, ctx, out):
    d, t, fy, basis = v["diameter"], v["wall_thickness"], v["yield_strength"], v["design_basis"]
    plate = v["plate_orientation"]
    if fy > 360.0 + 1e-9:
        _refuse(
            f"F_y = {fy:g} MPa is above 360 MPa, the Table K2.1A limit.", "Outside the limits use rational analysis."
        )
    if v["tensile_strength"] is not None and fy / v["tensile_strength"] > 0.8 + 1e-9:
        _refuse("F_y/F_u is above 0.8, the Table K2.1A ductility limit.", "Use a more ductile HSS material.")
    limit = 50.0 if v["joint"] == "T" else 40.0
    if d / t > limit + 1e-9:
        _refuse(
            f"D/t = {d / t:.1f} is above {limit:g}, the Table K2.1A limit for {v['joint']}-connections.",
            "Use a thicker wall.",
        )
    theta = math.radians(v["angle"])
    qf, u = chord_factor(v, basis)
    out.update({"chord_factor": qf, "chord_utilization": u, "slenderness": d / t})
    if plate == "transverse":
        bb = v["plate_width"]
        if bb is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a transverse plate needs plate_width (B_b). No result is returned.",
                hint="Give the plate width across the HSS.",
            )
        beta = bb / d
        if not 0.2 < beta <= 1.0 + 1e-9:
            _refuse(f"B_b/D = {beta:.3f} is outside 0.2 < B_b/D ≤ 1.0 (Table K2.1A).", "Change the plate width.")
        rn = fy * t**2 * 5.5 / (1.0 - 0.81 * beta) * qf / math.sin(theta) / 1000.0
        mn = 0.5 * bb * rn / 1000.0
        end_min = d * (1.25 - beta / 2.0)
        out["width_ratio"] = beta
    else:
        lb = v["bearing_length"]
        if lb is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a longitudinal plate needs bearing_length (l_b). No result is returned.",
                hint="Give the plate length along the HSS.",
            )
        rn = 5.5 * fy * t**2 * (1.0 + 0.25 * lb / d) * qf / math.sin(theta) / 1000.0
        mn = 0.8 * lb * rn / 1000.0
        end_min = d * 1.25
        if v["plate_width"] is not None:
            end_min = d * (1.25 - v["plate_width"] / d / 2.0)
    share = 1.0
    if v["end_distance"] is not None and v["end_distance"] < end_min - 1e-9:
        share = 0.5
        ctx.warn(
            "short_end_distance",
            f"l_end = {v['end_distance']:g} mm is less than D·(1.25 − (B_b/D)/2) = {end_min:.1f} mm: the available "
            "strength is halved (K1.4). It applies to an unreinforced end.",
        )
    out["minimum_end_distance"] = end_min
    out["nominal_strength"] = rn
    out["available_strength"] = share * available(rn, basis, 0.90, 1.67)
    out["nominal_moment"] = mn
    out["available_moment"] = share * available(mn, basis, 0.90, 1.67)
    ratios = []
    if v["required_force"] is not None:
        out["utilization"] = v["required_force"] / out["available_strength"]
        ratios.append(out["utilization"])
    if v["required_moment"] is not None:
        out["moment_utilization"] = v["required_moment"] / out["available_moment"]
        ratios.append(out["moment_utilization"])
    if any(r > 1.0 for r in ratios):
        ctx.warn("strength_exceeded", "A required strength exceeds the available strength of the HSS wall.")


def _formula(v, ctx):
    out: dict = {}
    if v["shape"] == "rectangular":
        names = ("width", "wall_thickness", "plate_width", "plate_thickness", "plate_yield_strength")
        missing = [n for n in names if v[n] is None]
        if missing:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the rectangular HSS effective width needs {', '.join(missing)}. No result is returned.",
                hint="Give B and t of the HSS and B_b, t_b and F_yb of the plate or branch.",
            )
        be = effective_width(
            v["width"],
            v["wall_thickness"],
            v["yield_strength"],
            v["plate_width"],
            v["plate_thickness"],
            v["plate_yield_strength"],
        )
        out["effective_width"] = be
        out["effective_ratio"] = be / v["plate_width"]
        out["punching_width"] = min(10.0 / (v["width"] / v["wall_thickness"]), 1.0) * v["plate_width"]
        ctx.warn(
            "chapter_j_limit_states",
            "For rectangular HSS, K2.3 sends concentrated loads to the limit states of "
            "chapter J; only the effective widths are computed here.",
        )
        return out
    names = ("diameter", "wall_thickness", "plate_orientation", "design_basis")
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a round HSS connection needs {', '.join(missing)}. No result is returned.",
            hint="Give D, t, the plate orientation and the design basis.",
        )
    _round(v, ctx, out)
    return out


def _p(name, description, unit, symbol, **k):
    return Param(name, description, unit=unit, symbol=symbol, **_POS, **k)


register(
    Calculation(
        id=CALC_ID,
        name="Plate-to-HSS connections: round HSS wall strength and rectangular HSS effective width (AISC 360 K1, K2)",
        version="2.0.0",
        summary=(
            "Strength of a round HSS wall loaded by a welded plate, by AISC 360 Table K2.1: transverse "
            "plates (HSS local yielding, with out-of-plane bending) and longitudinal plates (HSS "
            "plastification, with in-plane bending), with the chord stress factor Q_f the end distance rule "
            "of K1.4 and the Table K2.1A limits. For rectangular HSS it gives the effective widths B_e and "
            "B_ep of a plate or branch by K1.2a."
        ),
        keywords=(
            "AISC 360",
            "Table K2.1",
            "plate to round HSS",
            "transverse plate HSS",
            "longitudinal plate HSS",
            "HSS local yielding",
            "HSS plastification",
            "effective width K1-1",
            "Qf chord stress",
            "美标",
            "圆管 节点板",
            "钢管 横向板 纵向板",
            "矩形管 有效宽度",
        ),
        inputs=(
            Param(
                "shape",
                "round: round HSS wall strength (Table K2.1). rectangular: effective width B_e (K1-1).",
                kind="choice",
                choices=("round", "rectangular"),
            ),
            _p("wall_thickness", "Design wall thickness t of the HSS.", "mm", "t"),
            _p("yield_strength", "Specified minimum yield stress F_y of the HSS. No default.", "MPa", "F_y"),
            Param(
                "plate_orientation",
                "Round HSS: transverse (plate across the HSS) or longitudinal (plate along the HSS axis).",
                kind="choice",
                choices=("transverse", "longitudinal"),
                required=False,
            ),
            Param(
                "joint",
                "Round HSS: T (one plate) or cross (plates on opposite sides).",
                kind="choice",
                choices=("T", "cross"),
                default="T",
                default_reason="a single plate is the common case; choose cross for plates on both sides",
            ),
            Param(
                "design_basis",
                "LRFD or ASD (round HSS; also sets F_c in Q_f).",
                kind="choice",
                choices=("LRFD", "ASD"),
                required=False,
            ),
            _p("diameter", "Outside diameter D of the round HSS.", "mm", "D", required=False),
            _p(
                "plate_width",
                "Plate width B_b across the HSS (transverse plate; rectangular HSS: plate or branch width).",
                "mm",
                "B_b",
                required=False,
            ),
            _p("bearing_length", "Plate length l_b along the HSS (longitudinal plate).", "mm", "l_b", required=False),
            Param(
                "angle",
                "Angle θ between the plate force and the HSS axis.",
                unit="deg",
                symbol="θ",
                hard_min=30.0,
                hard_max=90.0,
                default=90.0,
                default_reason="a force perpendicular to the HSS is the usual case",
            ),
            Param(
                "chord_face",
                "Round HSS: tension or compression in the HSS connecting surface (sets Q_f).",
                kind="choice",
                choices=("tension", "compression"),
                default="compression",
                default_reason="compression gives Q_f ≤ 1, the conservative side when unsure",
            ),
            _p(
                "chord_axial_force",
                "P_ro in the HSS, on the side of the joint with the lower compression stress.",
                "kN",
                "P_ro",
                required=False,
            ),
            Param("chord_moment", "M_ro in the HSS, same side. Optional.", unit="kN*m", symbol="M_ro", required=False),
            _p("chord_area", "Gross area A_g of the HSS.", "mm**2", "A_g", required=False),
            _p("chord_modulus", "Elastic section modulus S of the HSS.", "mm**3", "S", required=False),
            _p("tensile_strength", "F_u of the HSS, to check F_y/F_u ≤ 0.8. Optional.", "MPa", "F_u", required=False),
            _p(
                "end_distance",
                "Distance l_end from the near side of the plate to an open HSS end; a short distance halves "
                "the strength (K1.4). Optional.",
                "mm",
                "l_end",
                required=False,
            ),
            _p(
                "required_force",
                "Required plate axial force, on the design basis chosen. Optional.",
                "kN",
                "P_r",
                required=False,
            ),
            Param(
                "required_moment",
                "Required plate bending moment, on the design basis chosen. Optional.",
                unit="kN*m",
                symbol="M_r",
                required=False,
                **_POS,
            ),
            _p(
                "width",
                "Width B of the rectangular HSS, measured 90° to the plane of the connection.",
                "mm",
                "B",
                required=False,
            ),
            _p(
                "plate_thickness",
                "Thickness t_b of the plate or branch wall (rectangular HSS).",
                "mm",
                "t_b",
                required=False,
            ),
            _p("plate_yield_strength", "F_yb of the plate or branch (rectangular HSS).", "MPa", "F_yb", required=False),
        ),
        outputs=(
            Output("available_strength", "φ·R_n or R_n/Ω for the plate axial force (round HSS).", "kN", "R_c"),
            Output("utilization", "P_r/R_c.", "1"),
            Output("available_moment", "φ·M_n or M_n/Ω for plate bending (round HSS).", "kN*m", "M_c"),
            Output("moment_utilization", "M_r/M_c.", "1"),
            Output(
                "effective_width",
                "Effective width B_e for local yielding of the plate or branch (rectangular HSS).",
                "mm",
                "B_e",
            ),
            Output("punching_width", "Effective width B_ep for punching shear (rectangular HSS).", "mm", "B_ep"),
            Output(
                "minimum_end_distance",
                "D·(1.25 − (B_b/D)/2), the end distance for the full strength.",
                "mm",
                "l_end,min",
                intermediate=True,
            ),
            Output("nominal_strength", "R_n.", "kN", "R_n", intermediate=True),
            Output(
                "nominal_moment",
                "M_n (transverse: out-of-plane; longitudinal: in-plane).",
                "kN*m",
                "M_n",
                intermediate=True,
            ),
            Output("chord_factor", "Q_f.", "1", "Q_f", intermediate=True),
            Output("chord_utilization", "U = |P_ro/(F_c·A_g) + M_ro/(F_c·S)|.", "1", "U", intermediate=True),
            Output("width_ratio", "B_b/D.", "1", intermediate=True),
            Output("slenderness", "D/t.", "1", "D/t", intermediate=True),
            Output("effective_ratio", "B_e/B_b.", "1", intermediate=True),
        ),
        formulas=(
            "transverse plate: R_n·sinθ = F_y·t²·5.5/(1 − 0.81·B_b/D)·Q_f",
            "transverse plate, out-of-plane bending: M_n = 0.5·B_b·R_n",
            "longitudinal plate: R_n·sinθ = 5.5·F_y·t²·(1 + 0.25·l_b/D)·Q_f",
            "longitudinal plate, in-plane bending: M_n = 0.8·l_b·R_n",
            "φ = 0.90, Ω = 1.67",
            "Q_f = 1 (HSS face in tension); Q_f = 1.0 − 0.3U(1 + U) (compression)",
            "U = |P_ro/(F_c·A_g) + M_ro/(F_c·S)| ≤ 1.0, F_c = F_y (LRFD), 0.60F_y (ASD)",
            "D/t ≤ 50 (T), 40 (cross); 0.2 < B_b/D ≤ 1.0; F_y ≤ 360 MPa; F_y/F_u ≤ 0.8",
            "l_end < D·(1.25 − (B_b/D)/2): R_c and M_c are halved",
            "rectangular HSS: B_e = (10/(B/t))·(F_y·t/(F_yb·t_b))·B_b ≤ B_b; punching B_ep = (10/(B/t))·B_b ≤ B_b",
        ),
        assumptions=(
            "Plate and HSS centerlines lie in one plane (K1).",
            "For a longitudinal plate, B_b in the end-distance rule is the plate's width measured 90° to the plane "
            "of the connection, that is its thickness; give it as plate_width, otherwise B_b/D = 0 is taken, which "
            "is conservative.",
            "Outside the Table K2.1A limits the Specification asks for rational analysis; such cases are refused.",
        ),
        limitations=(
            "Cap plates have no equations in Table K2.1 and are not covered.",
            "Rectangular HSS: only B_e and B_ep are computed; the chapter J limit states (J10) must be "
            "checked separately.",
            "The weld of the plate to the HSS is not designed here.",
            "An end that is capped or stiffened does not need the end distance; leave end_distance out for it.",
        ),
        sources=(AISC_K,),
        related=("mechanical/G-6406", "mechanical/G-3404"),
        formula=_formula,
    )
)

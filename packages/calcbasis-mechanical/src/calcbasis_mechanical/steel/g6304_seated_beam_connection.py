"""mechanical/G-6304 — seated beam connection, welded: angle seat or stiffened seat, AISC 360-22 and statics."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g5201_aisc_flange_local_bending import available
from .g5209_aisc_beam_end_bearing import cripple_bearing_length, needed_nominal, yield_bearing_length

CALC_ID = "mechanical/G-6304"
E = 200000.0
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

A360 = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings",
    publisher="American Institute of Steel Construction",
    license_status="method_cited",
    section="J10.2 (J10-3); J10.3 (J10-5a, J10-5b); F11.1 (F11-1); J4.2 (J4-3); J4.4 (J4-6); J2.4 (J2-4) "
    "with k_ds = 1.0, Table J2.5; Table B4.1a case 1",
    note="Checked against the text of ANSI/AISC 360-22 (August 1, 2022, as revised in January 2025) on "
    "2026-12-25. The bearing length on the seat uses the functions of G-5209. Method cited; text not "
    "reproduced. The seat tables of the AISC manual were not read and are not used.",
)
STATICS = Source(
    title="Statics of a seat: reaction in the middle of the needed bearing length, elastic stress in the weld group",
    publisher="CalcBasis",
    license_status="own_derivation",
    note="Weld group as lines: q = √((R/L_w)² + (R·e·y/I_w)²) with y from the centroid of the lines to the far end.",
)


def weld_flow(reaction, arm, vertical, horizontal):
    """Largest force per length (N/mm) of two T- or L-shaped line groups: vertical lines and top horizontal lines."""
    length = 2.0 * (vertical + horizontal)
    top = vertical**2 / length  # centroid below the top line: 2·v·(v/2)/length
    inertia = 2.0 * (vertical**3 / 12.0 + vertical * (vertical / 2.0 - top) ** 2 + horizontal * top**2)
    bend = reaction * arm / inertia
    return math.hypot(reaction / length, bend * max(top, vertical - top)), length, inertia


def _formula(v, ctx):
    basis, r = v["design_basis"], v["reaction"] * 1e3
    d, tw, tf, k, fyb = (
        v["beam_depth"],
        v["beam_web_thickness"],
        v["beam_flange_thickness"],
        v["beam_k"],
        v["beam_yield_strength"],
    )
    if k < tf or k >= d / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: beam_k must lie between the flange thickness and half the depth. No result is returned.",
            hint="k is the flange thickness plus the fillet, from the section table.",
        )
    lb = max(
        k,
        yield_bearing_length(needed_nominal(r, basis, 1.00, 1.50), fyb, tw, k),
        cripple_bearing_length(needed_nominal(r, basis, 0.75, 2.00), tw, tf, d, fyb, E),
    )
    gap, out_leg, t, fy = v["end_gap"], v["seat_width"], v["seat_thickness"], v["seat_yield_strength"]
    seat = v["seat_type"]
    if gap + lb > out_leg + 1e-9:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the beam web needs {lb:.0f} mm of bearing behind a gap of {gap:.0f} mm, but the seat is only "
            f"{out_leg:.0f} mm wide. No result is returned.",
            hint="Use a wider seat or bearing stiffeners in the beam.",
        )
    # the soft seat angle carries near the support, the stiff bracket near its tip
    arm = gap + lb / 2.0 if seat == "angle" else out_leg - lb / 2.0
    out = {"bearing_length": lb, "reaction_arm": arm}
    uses = {}
    length = v["seat_length"]
    horizontal = 0.0
    if seat == "angle":
        if v["angle_k"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: an angle seat needs angle_k. No result is returned.",
                hint="Give the distance from the back of the angle to the toe of its fillet.",
            )
        lever = max(arm - v["angle_k"], 0.0)
        moment = available(fy * length * t**2 / 4.0, basis, 0.90, 1.67)
        shear = available(0.60 * fy * length * t, basis, 1.00, 1.50)
        uses[1] = out["bending_utilization"] = r * lever / moment
        uses[2] = out["shear_utilization"] = r / shear
        out["seat_moment"] = r * lever / 1e6
    else:
        ts, height = v["stiffener_thickness"], v["weld_length"]
        if ts is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a stiffened seat needs stiffener_thickness. No result is returned.",
                hint="Give the thickness of the vertical plate under the seat.",
            )
        limit = 0.56 * math.sqrt(E / fy)
        if out_leg / ts > limit:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the stiffener has a width-to-thickness ratio of {out_leg / ts:.1f}, above {limit:.1f}. No "
                "result is returned.",
                hint="Use a thicker stiffener.",
            )
        offset = arm - out_leg / 2.0
        edge = r / (out_leg * ts) * (1.0 + 6.0 * abs(offset) / out_leg)
        uses[3] = out["stiffener_utilization"] = edge / available(fy, basis, 0.90, 1.67)
        shear = available(0.60 * fy * height * ts, basis, 1.00, 1.50)
        uses[2] = out["shear_utilization"] = r / shear
        out["stiffener_stress"] = edge
        horizontal = v["top_weld_length"]
    q, total, inertia = weld_flow(r, arm, v["weld_length"], horizontal)
    strength = available(0.60 * v["electrode_strength"] / math.sqrt(2.0), basis, 0.75, 2.00)  # N/mm per mm of leg
    uses[4] = q / (strength * v["weld_leg"])
    worst = max(uses, key=uses.get)
    if uses[worst] > 1.0 + 1e-9:
        ctx.warn("strength_exceeded", f"The seat is used to {uses[worst]:.2f} of its strength.")
    return out | {
        "utilization": uses[worst],
        "governing_check": float(worst),
        "weld_utilization": uses[4],
        "weld_leg_needed": q / strength,
        "weld_flow": q,
        "weld_length_total": total,
        "weld_inertia": inertia,
    }


def _mm(name, text, symbol, **extra):
    return Param(name, text, unit="mm", symbol=symbol, **_POS, **extra)


register(
    Calculation(
        id=CALC_ID,
        name="Seated beam connection: angle seat and stiffened seat (AISC 360-22)",
        version="1.1.0",
        summary=(
            "Welded seat under the end of a beam, plain angle or stiffened bracket: bearing length that the beam web needs, "
            "bending and shear of the seat, stiffener stress and weld size, LRFD or ASD."
        ),
        keywords=(
            "seated beam connection",
            "unstiffened seat angle",
            "stiffened seat",
            "beam seat bracket",
            "seat angle thickness",
            "支托 连接",
            "承托 角钢",
            "加劲支托 牛腿",
        ),
        inputs=(
            Param(
                "design_basis",
                "LRFD for factored loads, ASD for service loads. No default: it must match the reaction.",
                kind="choice",
                choices=("LRFD", "ASD"),
            ),
            Param(
                "seat_type",
                "Plain angle, or a seat plate on a vertical stiffener.",
                kind="choice",
                choices=("angle", "stiffened"),
            ),
            Param("reaction", "Reaction of the beam.", unit="kN", symbol="R", **_POS),
            _mm("beam_depth", "Depth of the beam.", "d"),
            _mm("beam_web_thickness", "Web thickness of the beam.", "t_w"),
            _mm("beam_flange_thickness", "Flange thickness of the beam.", "t_f"),
            _mm("beam_k", "Outer face of the flange to the web toe of the fillet.", "k"),
            Param("beam_yield_strength", "Yield stress of the beam.", unit="MPa", symbol="F_yb", **_POS),
            Param("end_gap", "Gap between the beam end and the support.", unit="mm", symbol="c", hard_min=0.0),
            _mm("seat_width", "Outstanding leg of the angle, or width of the stiffened seat.", "W"),
            _mm("seat_length", "Length of the seat along the support.", "L"),
            _mm("seat_thickness", "Thickness of the angle or the seat plate.", "t"),
            _mm("angle_k", "Back of the angle to the toe of its fillet.", "k_a", required=False),
            _mm("stiffener_thickness", "Thickness of the vertical stiffener.", "t_s", required=False),
            Param("seat_yield_strength", "Yield stress of the seat.", unit="MPa", symbol="F_y", **_POS),
            _mm(
                "weld_length",
                "Length of each vertical weld: along the angle leg or both sides of the stiffener.",
                "l_v",
            ),
            Param(
                "top_weld_length",
                "Length of the horizontal weld under the seat plate on each side of the stiffener.",
                unit="mm",
                symbol="l_h",
                default=0.0,
                default_reason="Only the vertical welds are counted.",
                hard_min=0.0,
            ),
            _mm("weld_leg", "Leg of the fillet welds.", "w"),
            Param(
                "electrode_strength",
                "Classification strength of the filler metal.",
                unit="MPa",
                symbol="F_EXX",
                default=482.0,
                default_reason="70 ksi filler metal (E70).",
                **_POS,
            ),
        ),
        outputs=(
            Output("utilization", "Largest utilization.", "1", "U"),
            Output("governing_check", "1 bending of the angle, 2 shear, 3 stiffener, 4 weld.", "1"),
            Output("bearing_length", "Bearing length that the beam web needs.", "mm", "l_b"),
            Output("weld_leg_needed", "Weld leg for full use.", "mm", "w_r"),
            Output("bending_utilization", "Bending of the outstanding leg.", "1", "U_m"),
            Output("shear_utilization", "Shear of the outstanding leg or of the stiffener.", "1", "U_v"),
            Output("stiffener_utilization", "Edge stress of the stiffener.", "1", "U_s"),
            Output("weld_utilization", "Weld to the support.", "1", "U_w"),
            Output("reaction_arm", "Distance of the reaction from the support.", "mm", "e", intermediate=True),
            Output("seat_moment", "Moment at the toe of the angle fillet.", "kN*m", "M", intermediate=True),
            Output("stiffener_stress", "Largest stress in the stiffener.", "MPa", "f_s", intermediate=True),
            Output("weld_flow", "Largest force per length of weld.", "N/mm", "q", intermediate=True),
            Output("weld_length_total", "Length of all weld lines.", "mm", "L_w", intermediate=True),
            Output("weld_inertia", "Second moment of the weld lines.", "mm^3", "I_w", intermediate=True),
        ),
        formulas=(
            "l_b = max(k, R/(φ·F_yb·t_w) − 2.5·k, l_b from web crippling)",
            "e = c + l_b/2 (angle);  e = W − l_b/2 (stiffened)",
            "U_m = R·(e − k_a)/(φ·F_y·L·t²/4)",
            "f_s = R/(W·t_s)·(1 + 6·|e − W/2|/W)",
            "q = √((R/L_w)² + (R·e·y/I_w)²)",
        ),
        assumptions=(
            "The reaction sits in the middle of the needed bearing length: next to the gap on an angle, at "
            "the tip on a stiffened seat. The bearing length is taken as at least k, a practical minimum "
            "that the 2022 edition no longer states.",
            "The weld group is elastic, and contact between seat and support is not counted.",
            "The support is stiff and strong enough. Check a column web or girder web apart.",
        ),
        limitations=(
            "Welded seats only. The beam also needs a top or side angle to hold it upright.",
            "The AISC manual uses its own tables for seats, which may give other values.",
            "No horizontal force and no torsion.",
        ),
        sources=(A360, STATICS),
        related=("mechanical/G-5209", "mechanical/G-5202", "mechanical/G-6314", "mechanical/G-6315"),
        formula=_formula,
    )
)

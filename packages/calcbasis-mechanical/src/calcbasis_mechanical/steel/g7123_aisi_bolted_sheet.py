"""mechanical/G-7123 — bolted connection of thin sheet: bearing, tear-out and net section, AISI S100-16 J3 and J6."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import available, basis_param, s100

CALC_ID = "mechanical/G-7123"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
BEARING = (0.60, 2.50, 0.50)
DEFORMATION = (0.65, 2.22, 0.55)
RUPTURE = (0.65, 2.22, 0.75)
HOLES = ("standard", "oversized", "short_slot_parallel", "short_slot_perpendicular")


def bearing_factor(ratio: float, standard: bool) -> float:
    """C of table J3.3.1-1 for d/t."""
    if standard:
        return 3.0 if ratio < 10.0 else (4.0 - 0.1 * ratio if ratio <= 22.0 else 1.8)
    return 3.0 if ratio < 7.0 else (1.0 + 14.0 / ratio if ratio <= 18.0 else 1.8)


def position_factor(position: str, hole: str, washers: str) -> float:
    """m_f of table J3.3.1-2."""
    if position == "inside_sheet":
        return {"standard": 1.33, "short_slot_perpendicular": 0.90}.get(hole, 1.10)
    if hole == "standard":
        return 1.0 if washers == "both_sides" else 0.75
    return 0.55 if hole == "short_slot_perpendicular" else 0.70


def standard_hole(d: float) -> float:
    if d < 12.0:
        return d + 1.0
    return d + 2.0 if d < 24.0 else d + 3.0


def _holes(v):
    d, dh = v["bolt_diameter"], v["hole_width"]
    if dh is None:
        if v["hole"] != "standard":
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: hole_width is needed for this hole. No result is returned.",
                hint="Enter the size across the load, and hole_length for a slot along it.",
            )
        dh = standard_hole(d)
    along = v["hole_length"] or dh
    if min(dh, along) < d:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the hole is smaller than the bolt. No result is returned.",
            hint="Check bolt_diameter, hole_width and hole_length.",
        )
    if max(dh, along) > 2.5 * d:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: long slots and larger holes are not covered. No result is returned.",
            hint="Use a hole of table J3-1 other than a long slot.",
        )
    return dh, along


def _tear_out(v, along):
    """Least clear distance in the direction of the load."""
    e, d = v["end_distance"], v["bolt_diameter"]
    clear = e - along / 2.0
    if e < 1.5 * d or (v["hole"] != "standard" and clear < d):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the end distance is below the least value of section J3.2. No result is returned.",
            hint="Use at least 1.5·d, and a clear distance of d at oversized and slotted holes.",
        )
    if v["rows"] == 1.0:
        return clear
    if v["row_spacing"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: row_spacing is needed for more than one row. No result is returned.",
            hint="Enter the distance between the rows along the load.",
        )
    if v["row_spacing"] < 3.0 * d or (v["hole"] != "standard" and v["row_spacing"] - along < 2.0 * d):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: row_spacing is below the least value of section J3.1. No result is returned.",
            hint="Use at least 3·d, and a clear distance of 2·d between oversized and slotted holes.",
        )
    return min(clear, v["row_spacing"] - along)


def _formula(v, ctx):
    d, t, fu, basis = v["bolt_diameter"], v["thickness"], v["tensile_strength"], v["design_basis"]
    hole, across, rows = v["hole"], v["bolts_across"], v["rows"]
    dh, along = _holes(v)
    count = across * rows
    c = bearing_factor(d / t, hole == "standard")
    mf = position_factor(v["position"], hole, v["washers"])
    bearing = c * mf * d * t * fu
    per_bolt = [available(bearing, basis, BEARING)]
    out = {"bearing_factor": c, "position_factor": mf, "bearing_per_bolt": bearing / 1e3}
    if v["hole_deformation"] == "limited":
        if hole == "short_slot_parallel":
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: with limited deformation, slots must lie across the load. No result is returned.",
                hint="Use hole_deformation accepted, or turn the slot.",
            )
        limited = (4.64 * 0.0394 * t + 1.53) * d * t * fu
        per_bolt.append(available(limited, basis, DEFORMATION))
        out["deformation_bearing_per_bolt"] = limited / 1e3
    clear = _tear_out(v, along)
    tear = 0.6 * fu * 2.0 * t * clear
    per_bolt.append(available(tear, basis, RUPTURE))
    out |= {"tear_out_per_bolt": tear / 1e3, "clear_distance": clear}
    if v["bolt_shear_stress"] is not None:
        if basis == "LSD":
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the bolt strength of section J3.4a is for LRFD and ASD only. No result is returned.",
                hint="Leave bolt_shear_stress out and check the bolt by CSA S16.",
            )
        planes = 2.0 if v["position"] == "inside_sheet" else 1.0
        bolt = v["bolt_shear_stress"] * math.pi / 4.0 * d**2 * planes
        out["bolt_shear"] = bolt / 1e3
        per_bolt.append(0.75 * bolt if basis == "LRFD" else bolt / 2.0)
    else:
        ctx.warn("bolt_not_checked", "The shear strength of the bolt is not given, so it is not in the result.")
    strength = min(per_bolt) * count
    if v["sheet_width"] is not None:
        width = v["sheet_width"]
        if width / across < 3.0 * d:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the bolts are closer than 3·d across the sheet. No result is returned.",
                hint="Use a wider sheet or fewer bolts across.",
            )
        lag = 0.9 + 0.1 * d * across / width
        net = lag * (width - across * dh) * t * fu
        out |= {"net_section": net / 1e3, "shear_lag_factor": lag}
        strength = min(strength, available(net, basis, RUPTURE))
    out["available_strength"] = strength / 1e3
    use = v["force"] * 1e3 / strength
    out["utilisation"] = use
    if use > 1.0 and not math.isclose(use, 1.0, rel_tol=1e-9):
        ctx.warn("strength_exceeded", f"The utilisation is {use:.2f}. The connection is not strong enough.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bolted connection of thin steel sheet (AISI S100)",
        version="1.0.0",
        summary=(
            "Strength of a bolted connection in sheet up to 4.76 mm by AISI S100-16: bearing with or without hole "
            "deformation, tear-out, net section and bolt shear."
        ),
        keywords=(
            "AISI S100 bolted connection",
            "cold-formed steel bolt bearing strength",
            "bearing factor C modification factor mf",
            "thin sheet bolt tear-out",
            "purlin lap bolt bearing",
            "shear lag flat sheet 0.9 + 0.1 d/s",
            "美标冷弯型钢 螺栓连接 承压",
            "薄板 螺栓 孔壁承压 AISI S100",
            "冷弯薄壁 螺栓 端部撕裂 净截面",
        ),
        inputs=(
            basis_param(),
            Param(
                "bolt_diameter",
                "Nominal bolt diameter.",
                unit="mm",
                symbol="d",
                hard_min=5.0,
                hard_max=40.0,
                metric_thread=True,
            ),
            Param(
                "thickness",
                "Thickness of the sheet without coating.",
                unit="mm",
                symbol="t",
                hard_min=0.61,
                hard_max=4.75,
            ),
            Param(
                "tensile_strength", "Tensile strength of the sheet.", unit="MPa", symbol="F_u", hard_max=830.0, **_POS
            ),
            Param(
                "position",
                "Sheet in single shear or outside in double shear, or the inside sheet of double shear.",
                kind="choice",
                choices=("single_or_outside", "inside_sheet"),
            ),
            Param(
                "hole",
                "Hole type. A slot lies along the load (parallel) or across it (perpendicular).",
                kind="choice",
                choices=HOLES,
                default="standard",
                default_reason="The usual hole.",
            ),
            Param(
                "washers",
                "Washers under the head and the nut.",
                kind="choice",
                choices=("both_sides", "none_or_one"),
                default="none_or_one",
                default_reason="Lower strength, on the safe side.",
            ),
            Param(
                "hole_deformation",
                "Whether the deformation of the holes at service load is accepted or limited.",
                kind="choice",
                choices=("accepted", "limited"),
                default="limited",
                default_reason="Lower strength, on the safe side.",
            ),
            Param(
                "hole_width",
                "Size of the hole across the load. The standard hole if left out.",
                unit="mm",
                symbol="d_h",
                required=False,
                **_POS,
            ),
            Param(
                "hole_length",
                "Size of the hole along the load, if it differs.",
                unit="mm",
                symbol="l_h",
                required=False,
                **_POS,
            ),
            Param("bolts_across", "Bolts side by side across the load.", symbol="n_b", whole=True, hard_min=1.0),
            Param(
                "rows",
                "Rows of bolts along the load.",
                symbol="n_r",
                default=1.0,
                default_reason="One row.",
                whole=True,
                hard_min=1.0,
            ),
            Param(
                "end_distance", "Distance from the last bolt to the sheet end, along the load.", unit="mm", symbol="e"
            ),
            Param(
                "row_spacing",
                "Distance between rows along the load.",
                unit="mm",
                symbol="p",
                required=False,
                **_POS,
            ),
            Param(
                "sheet_width",
                "Width of a flat sheet in tension, for its net section.",
                unit="mm",
                symbol="W",
                required=False,
                **_POS,
            ),
            Param(
                "bolt_shear_stress",
                "Nominal shear strength of the bolt on its gross area, from table J3.4-1 or AISC 360.",
                unit="MPa",
                symbol="F_nv",
                required=False,
                **_POS,
            ),
            Param(
                "force",
                "Required force of the connection.",
                unit="kN",
                symbol="P",
                default=0.0,
                default_reason="Only the strength is asked for.",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("available_strength", "Available strength of the connection.", "kN", "P_a"),
            Output("utilisation", "Force over the available strength.", "1", "U"),
            Output("bearing_per_bolt", "Nominal bearing strength per bolt.", "kN", "P_nb"),
            Output("deformation_bearing_per_bolt", "Nominal bearing with limited deformation.", "kN", "P_nb2"),
            Output("tear_out_per_bolt", "Nominal tear-out strength per bolt.", "kN", "P_nv"),
            Output("bolt_shear", "Nominal shear strength per bolt.", "kN", "P_nbolt"),
            Output("net_section", "Nominal strength of the net section of the sheet.", "kN", "P_nt"),
            Output("bearing_factor", "Bearing factor.", "1", "C", intermediate=True),
            Output("position_factor", "Factor for the type of connection.", "1", "m_f", intermediate=True),
            Output("clear_distance", "Clear distance in front of a hole.", "mm", "e_net", intermediate=True),
            Output("shear_lag_factor", "Shear lag factor of the sheet.", "1", "U_sl", intermediate=True),
        ),
        formulas=(
            "P_nb = C·m_f·d·t·F_u, φ = 0.60, 0.50, Ω = 2.50",
            "C = 3 for d/t < 10, 4 − 0.1·d/t up to 22, 1.8 above (standard holes)",
            "C = 3 for d/t < 7, 1 + 14/(d/t) up to 18, 1.8 above (other holes)",
            "P_nb2 = (0.1828·t + 1.53)·d·t·F_u, t in mm, φ = 0.65, 0.55, Ω = 2.22",
            "P_nv = 0.6·F_u·2·t·e_net, φ = 0.65, 0.75, Ω = 2.22",
            "e_net = min(e − l_h/2, p − l_h)",
            "P_nt = U_sl·(W − n_b·d_h)·t·F_u, U_sl = 0.9 + 0.1·d·n_b/W",
            "P_nbolt = F_nv·π·d²/4 (two shear planes for an inside sheet), φ = 0.75, Ω = 2.00",
            "P_a = min(n_b·n_r·min(per bolt), net section)",
        ),
        assumptions=(
            "The two φ values are for LRFD and LSD.",
            "The bolts share the force evenly, and the lowest strength per bolt is used for all of them.",
            "A standard hole is 1 mm wider than the bolt below 12 mm, 2 mm below 24 mm and 3 mm from 24 mm.",
            "Washers on both sides of oversized or slotted holes give no higher m_f, as the table has none.",
            "The rows are not staggered.",
        ),
        limitations=(
            "Block shear (J6.3), shear lag of angles and channels, and tension in the bolts are not covered.",
            "Check each sheet of the connection on its own.",
            "For sheets of 4.76 mm and more use AISC 360.",
        ),
        sources=(s100("J3, J3.1 to J3.4, tables J3-1M, J3.3.1-1 and J3.3.1-2, J6.1, J6.2, appendix A J3.4"),),
        related=("mechanical/G-7120", "mechanical/G-7122", "mechanical/G-7121", "mechanical/G-7117"),
        formula=_formula,
    )
)

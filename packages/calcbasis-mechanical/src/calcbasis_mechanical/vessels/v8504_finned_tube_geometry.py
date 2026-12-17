"""mechanical/V-8504 — surface areas of a tube with annular (helical or plate-type circular) fins."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-8504"

GEOMETRY = Source(
    title="Geometry of a round tube with annular fins of uniform thickness",
    license_status="public_domain",
    note="Per metre of tube with n fins of thickness t and outside diameter d_f on a root diameter d_r: fin "
    "surface A_f = n·[π·(d_f² − d_r²)/2 + π·d_f·t] (both sides and the tip), bare root surface between the fins "
    "A_r = π·d_r·(1 − n·t), total A = A_f + A_r. The free-flow fraction of the face is the gap between "
    "neighbouring tubes less the projected fin area: σ = [S_T − d_r − n·t·(d_f − d_r)]/S_T. Plain mensuration; "
    "the terms used by air-cooler specifications such as API 661 (finned-area ratio, face area) follow from "
    "it. The standard was not read.",
)


def _formula(v, ctx):
    d_r, d_f, t = v["root_diameter"] / 1e3, v["fin_outside_diameter"] / 1e3, v["fin_thickness"] / 1e3
    n = v["fins_per_metre"]
    if d_f <= d_r:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the fin outside diameter ({d_f * 1e3:g} mm) must be larger than the root diameter "
            f"({d_r * 1e3:g} mm).",
            hint="fin_outside_diameter is measured over the fin tips.",
        )
    if n * t >= 1.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: {n:g} fins per metre of {t * 1e3:g} mm thickness leave no gap between the fins.",
            hint="fins_per_metre times fin_thickness must be below one metre per metre.",
        )
    fin = n * (math.pi * (d_f**2 - d_r**2) / 2.0 + math.pi * d_f * t)
    root = math.pi * d_r * (1.0 - n * t)
    total = fin + root
    bare = math.pi * d_r
    out = {
        "total_area_per_length": total,
        "fin_area_per_length": fin,
        "root_area_per_length": root,
        "area_ratio": total / bare,
        "fin_area_fraction": fin / total,
        "fin_height": (d_f - d_r) / 2.0 * 1e3,
        "fin_spacing": (1.0 / n - t) * 1e3,
        "bare_area_per_length": bare,
    }
    if v["tube_inside_diameter"] is not None:
        d_i = v["tube_inside_diameter"] / 1e3
        if d_i >= d_r:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the inside diameter ({d_i * 1e3:g} mm) must be smaller than the root diameter "
                f"({d_r * 1e3:g} mm).",
                hint="root_diameter is the outside diameter of the tube under the fins.",
            )
        out["outside_to_inside_area_ratio"] = total / (math.pi * d_i)
    pitch = v["transverse_pitch"]
    if pitch is not None:
        s_t = pitch / 1e3
        if s_t < d_f:
            ctx.warn(
                "fins_interlock",
                f"The transverse pitch ({pitch:g} mm) is less than the fin diameter: the fins of neighbouring "
                "tubes would overlap.",
            )
        free = (s_t - d_r - n * t * (d_f - d_r)) / s_t
        if free <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: with a transverse pitch of {pitch:g} mm no free flow area is left.",
                hint="transverse_pitch is the centre-to-centre spacing of the tubes in a row.",
            )
        out["free_flow_fraction"] = free
    bundle = (v["tube_length"], v["tubes_per_row"], v["tube_rows"])
    if any(x is not None for x in bundle):
        if any(x is None for x in bundle) or pitch is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the bundle areas need tube_length, tubes_per_row, tube_rows and transverse_pitch "
                "together.",
                hint="Leave all of them out to get the areas per metre of tube only.",
            )
        length, per_row, rows = bundle
        out["bundle_area"] = total * length * per_row * rows
        out["face_area"] = per_row * pitch / 1e3 * length
    return out


def _opt(name: str, text: str, unit: str, symbol: str, whole: bool = False) -> Param:
    if whole:
        return Param(name, text, unit=unit, symbol=symbol, required=False, whole=True, hard_min=1.0)
    return Param(name, text, unit=unit, symbol=symbol, required=False, hard_min=0.0, hard_min_exclusive=True)


def _mm(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="mm", symbol=symbol, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Finned tube geometry: fin area, area ratio and face area",
        version="1.0.0",
        summary=(
            "Fin, root and total outside surface per metre of a tube with annular fins, the finned-area "
            "ratio, the share of fin area, and for a bundle the total surface, the face area and the "
            "free-flow fraction."
        ),
        keywords=(
            "finned tube area",
            "fin area ratio",
            "extended surface area",
            "air cooler bundle",
            "face area",
            "fins per metre",
            "翅片管",
            "翅化比",
            "翅片面积",
            "迎风面积",
            "空冷器管束",
            "肋化系数",
        ),
        inputs=(
            _mm("root_diameter", "Outside diameter of the tube under the fins (root diameter).", "d_r"),
            _mm("fin_outside_diameter", "Diameter over the fin tips.", "d_f"),
            _mm("fin_thickness", "Thickness of a fin (mean, if it tapers).", "t"),
            Param(
                "fins_per_metre",
                "Number of fins per metre of tube (fins per inch times 39.37).",
                unit="1/m",
                symbol="n",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=100.0,
                soft_max=1500.0,
                range_reason="Finned tubes for gases usually have about 200 to 450 fins per metre; low-fin "
                "tubes up to about 1500.",
            ),
            _opt(
                "tube_inside_diameter",
                "Inside diameter of the tube (optional; gives the area ratio to the inside surface).",
                "mm",
                "d_i",
            ),
            _opt("transverse_pitch", "Centre-to-centre spacing of the tubes in a row (optional).", "mm", "S_T"),
            _opt("tube_length", "Finned length of a tube (optional; with tubes_per_row and tube_rows).", "m", "L"),
            _opt("tubes_per_row", "Tubes in one row across the flow (optional).", "1", "N_w", whole=True),
            _opt("tube_rows", "Number of rows along the flow (optional).", "1", "N_L", whole=True),
        ),
        outputs=(
            Output("total_area_per_length", "Outside surface per metre of tube, fins and root.", "m**2/m", "A"),
            Output("fin_area_per_length", "Fin surface per metre of tube.", "m**2/m", "A_f"),
            Output("root_area_per_length", "Bare tube surface between the fins per metre.", "m**2/m", "A_r"),
            Output("area_ratio", "Total outside surface over the surface of the bare tube.", "1", "β"),
            Output("fin_area_fraction", "Share of the fins in the total outside surface.", "1", "A_f/A"),
            Output(
                "outside_to_inside_area_ratio",
                "Total outside surface over the inside surface (with the inside diameter).",
                "1",
                "A/A_i",
            ),
            Output("bundle_area", "Total outside surface of the bundle.", "m**2", "A_b"),
            Output("face_area", "Face area of the bundle, width times length.", "m**2", "A_fr"),
            Output("free_flow_fraction", "Smallest free-flow area over the face area.", "1", "σ"),
            Output("fin_height", "Height of the fins.", "mm", "h_f", intermediate=True),
            Output("fin_spacing", "Clear gap between fins.", "mm", "s_f", intermediate=True),
            Output("bare_area_per_length", "Surface of the bare tube per metre.", "m**2/m", "A_0", intermediate=True),
        ),
        formulas=(
            "A_f = n·[π·(d_f² − d_r²)/2 + π·d_f·t]",
            "A_r = π·d_r·(1 − n·t), A = A_f + A_r",
            "β = A/(π·d_r)",
            "σ = [S_T − d_r − n·t·(d_f − d_r)]/S_T",
            "A_b = A·L·N_w·N_L, A_fr = N_w·S_T·L",
        ),
        assumptions=(
            "Annular fins of constant thickness at right angles to the tube; a helical fin is treated as "
            "separate discs.",
            "The face width is taken as the number of tubes in a row times the pitch.",
        ),
        limitations=(
            "Not for plate fins common to several tubes, longitudinal fins or studs.",
            "Geometry only: the fin efficiency is in mechanical/V-9402, which takes the share of fin area from here.",
        ),
        sources=(GEOMETRY,),
        related=("mechanical/V-9402", "mechanical/V-9203", "mechanical/V-9008"),
        formula=_formula,
    )
)

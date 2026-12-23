"""mechanical/G-7122 — fillet, flare groove and resistance welds of thin sheet, AISI S100-16 J2.5 to J2.7."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import available, basis_param, s100

CALC_ID = "mechanical/G-7122"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
WELD = (0.60, 2.55, 0.50)
THICK = 2.54  # mm, 0.10 in
THROAT = {  # filled flush: bevel, V
    "SMAW": (5 / 16, 5 / 8),
    "FCAW-S": (5 / 16, 5 / 8),
    "GMAW": (5 / 8, 3 / 4),
    "FCAW-G": (5 / 8, 3 / 4),
    "SAW": (5 / 16, 1 / 2),
}
KINDS = (
    "fillet_longitudinal",
    "fillet_transverse",
    "flare_bevel_transverse",
    "flare_bevel_longitudinal",
    "flare_v_longitudinal",
    "resistance_spot",
)


def _need(v, *names):
    for name in names:
        if v[name] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: {name} is needed for this weld. No result is returned.",
                hint=f"Enter {name}.",
            )


def _fillet(v):
    _need(v, "length", "sheet_strength", "other_thickness", "other_strength")
    length = v["length"]
    parts = ((v["thickness"], v["sheet_strength"]), (v["other_thickness"], v["other_strength"]))
    if v["weld"] == "fillet_transverse":
        return min(t * length * fu for t, fu in parts), (0.65, 2.35, 0.60)
    if length / min(t for t, _ in parts) < 25.0:
        return min((1.0 - 0.01 * length / t) * length * t * fu for t, fu in parts), (0.60, 2.55, 0.50)
    return min(0.75 * t * length * fu for t, fu in parts), (0.50, 3.05, 0.40)


def _flare_throat(v):
    if v["throat"] is not None:
        return v["throat"]
    _need(v, "bend_radius", "process")
    return THROAT[v["process"]][1 if v["weld"] == "flare_v_longitudinal" else 0] * v["bend_radius"]


def _flare(v, throat):
    _need(v, "length", "sheet_strength")
    t, length, fu = v["thickness"], v["length"], v["sheet_strength"]
    if v["weld"] == "flare_bevel_transverse":
        return 0.833 * t * length * fu, (0.60, 2.55, 0.50)
    if throat < t:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the throat of {throat:.2f} mm is below the sheet thickness, which section J2.6 does not cover. "
            "No result is returned.",
            hint="Use a weld with a larger throat.",
        )
    lip = v["lip_height"]
    double = throat >= 2.0 * t and lip is not None and lip >= length
    return (1.5 if double else 0.75) * t * length * fu, (0.55, 2.80, 0.45)


def resistance_spot(t: float) -> float:
    """P_nv of Eq. J2.7-3 and J2.7-4 in N for t in mm."""
    return 1e3 * (5.51 * t**1.47 if t < 3.56 else 7.6 * t + 8.57)


def _formula(v, ctx):
    kind, t, basis = v["weld"], v["thickness"], v["design_basis"]
    out = {}
    if kind == "resistance_spot":
        if not 0.25 <= t <= 4.57:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: section J2.7 covers sheets from 0.25 to 4.57 mm. No result is returned.",
                hint="Enter the thinnest outside sheet.",
            )
        nominal, factors = resistance_spot(t), (0.65, 2.35, 0.55)
    elif kind.startswith("fillet"):
        nominal, factors = _fillet(v)
    else:
        throat = _flare_throat(v)
        out["effective_throat"] = throat
        nominal, factors = _flare(v, throat)
    strength = available(nominal, basis, factors)
    out["sheet_strength_nominal"] = nominal / 1e3
    thinner = min(t, v["other_thickness"]) if kind.startswith("fillet") else t
    if kind != "resistance_spot" and thinner > THICK:
        _need(v, "electrode_strength")
        if kind.startswith("fillet"):
            _need(v, "leg")
            out["effective_throat"] = 0.707 * v["leg"]
        weld = 0.75 * out["effective_throat"] * v["length"] * v["electrode_strength"]
        out["weld_strength_nominal"] = weld / 1e3
        strength = min(strength, available(weld, basis, WELD))
    out["available_strength"] = strength / 1e3
    if v["length"] is not None and kind != "resistance_spot":
        out["strength_per_length"] = strength / v["length"]
    use = v["force"] * 1e3 / strength
    out["utilisation"] = use
    if use > 1.0 and not math.isclose(use, 1.0, rel_tol=1e-9):
        ctx.warn("strength_exceeded", f"The utilisation is {use:.2f}. The weld is not strong enough.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fillet, flare groove and resistance spot weld of thin sheet (AISI S100)",
        version="1.0.0",
        summary=(
            "Shear strength of a fillet, flare bevel, flare V or resistance spot weld between thin sheets by AISI "
            "S100-16 J2.5 to J2.7."
        ),
        keywords=(
            "thin sheet fillet weld AISI S100",
            "flare bevel groove weld cold-formed",
            "flare V groove weld sheet steel",
            "resistance spot weld shear strength",
            "sheet tearing beside weld 0.75 t L Fu",
            "薄板 角焊缝 美标 AISI S100",
            "喇叭形焊缝 冷弯型钢",
            "电阻点焊 抗剪承载力",
        ),
        inputs=(
            basis_param(),
            Param(
                "weld",
                "Weld type and direction of the load along (longitudinal) or across (transverse) the weld.",
                kind="choice",
                choices=KINDS,
            ),
            Param(
                "thickness",
                "Thickness of the sheet. For a resistance weld, of the thinnest outside sheet.",
                unit="mm",
                symbol="t_1",
                hard_max=4.76,
                **_POS,
            ),
            Param(
                "sheet_strength",
                "Tensile strength of the sheet. Not needed for a resistance weld.",
                unit="MPa",
                symbol="F_u1",
                required=False,
                **_POS,
            ),
            Param(
                "other_thickness",
                "Thickness of the other part of a fillet weld.",
                unit="mm",
                symbol="t_2",
                required=False,
                **_POS,
            ),
            Param(
                "other_strength",
                "Tensile strength of the other part of a fillet weld.",
                unit="MPa",
                symbol="F_u2",
                required=False,
                **_POS,
            ),
            Param("length", "Length of the weld.", unit="mm", symbol="L", required=False, **_POS),
            Param(
                "electrode_strength",
                "Tensile strength of the electrode. Needed above 2.54 mm thickness.",
                unit="MPa",
                symbol="F_xx",
                required=False,
                **_POS,
            ),
            Param(
                "leg",
                "Smaller leg of a fillet weld. Needed above 2.54 mm thickness.",
                unit="mm",
                symbol="w",
                required=False,
                **_POS,
            ),
            Param(
                "bend_radius",
                "Outside bend radius at a flare weld, the smaller one of two.",
                unit="mm",
                symbol="R",
                required=False,
                **_POS,
            ),
            Param(
                "process",
                "Welding process of a flare weld, for its throat.",
                kind="choice",
                choices=tuple(THROAT),
                required=False,
            ),
            Param(
                "throat",
                "Throat of a flare weld from measurements, or when it is not filled flush. It replaces the table value.",
                unit="mm",
                symbol="t_w",
                required=False,
                **_POS,
            ),
            Param(
                "lip_height",
                "Height of the lip beside a flare weld. It gives the double strength only if it reaches the weld length.",
                unit="mm",
                symbol="h",
                required=False,
                **_POS,
            ),
            Param(
                "force",
                "Required shear of the weld.",
                unit="kN",
                symbol="V",
                default=0.0,
                default_reason="Only the strength is asked for.",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("available_strength", "Available strength of the weld.", "kN", "P_av"),
            Output("strength_per_length", "Available strength per length.", "N/mm", "p_av"),
            Output("utilisation", "Force over the available strength.", "1", "U"),
            Output(
                "sheet_strength_nominal", "Nominal strength of the sheet at the weld, or of the spot.", "kN", "P_nv"
            ),
            Output("weld_strength_nominal", "Nominal strength of the weld throat.", "kN", "P_n"),
            Output("effective_throat", "Effective throat of the weld.", "mm", "t_w", intermediate=True),
        ),
        formulas=(
            "P_nv = (1 − 0.01·L/t)·L·t·F_u for L/t < 25, φ = 0.60, 0.50, Ω = 2.55 (fillet, along)",
            "P_nv = 0.75·t·L·F_u for L/t ≥ 25, φ = 0.50, 0.40, Ω = 3.05 (fillet, along)",
            "P_nv = t·L·F_u, φ = 0.65, 0.60, Ω = 2.35 (fillet, across)",
            "P_nv = 0.833·t·L·F_u, φ = 0.60, 0.50, Ω = 2.55 (flare bevel, across)",
            "P_nv = 0.75·t·L·F_u, φ = 0.55, 0.45, Ω = 2.80 (flare, along)",
            "P_nv = 1.50·t·L·F_u for t_w ≥ 2·t and h ≥ L (flare, along)",
            "P_nv = 5.51·t^1.47 kN below 3.56 mm, 7.6·t + 8.57 kN above (resistance spot, t in mm)",
            "P_n = 0.75·t_w·L·F_xx, φ = 0.60, 0.50, Ω = 2.55 (t above 2.54 mm)",
            "t_w = 0.707·w (fillet); 5/16·R, 5/8·R (flare bevel); 5/8·R, 3/4·R, 1/2·R (flare V)",
        ),
        assumptions=(
            "The two φ values are for LRFD and LSD. A fillet weld takes the lesser value of both parts.",
            "Flare welds are filled flush with the outside of the bend, unless a throat is given.",
            "Throats: SMAW and FCAW-S 5/16 R (bevel), 5/8 R (V). GMAW and FCAW-G 5/8 R, 3/4 R. SAW 5/16 R, 1/2 R.",
            "In lap joints the leg is not larger than the sheet thickness.",
            "A resistance spot weld has φ = 0.65 (LRFD), 0.55 (LSD) and Ω = 2.35.",
        ),
        limitations=(
            "For parts above 4.76 mm use AISC 360, for example mechanical/W-25.",
            "The rupture of the connected part (J6) is a separate check.",
        ),
        sources=(s100("J2.5, J2.6, J2.7, tables J2.6-1 and J2.6-2"),),
        related=("mechanical/G-7121", "mechanical/W-25", "mechanical/G-7120", "mechanical/G-7123"),
        formula=_formula,
    )
)

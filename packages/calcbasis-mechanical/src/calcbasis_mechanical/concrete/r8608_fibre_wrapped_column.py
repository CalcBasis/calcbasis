"""mechanical/R-8608 — Column wrapped with carbon fibre (GB 50367)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._prestress import interpolate
from ._strengthen import (
    OLD_CONCRETE,
    OLD_STEEL,
    SCOPE_STRENGTHEN,
    SPARE,
    gb50367,
)

CALC_ID = "mechanical/R-8608"
PRESSED = (0.1, 0.3, 0.5, 0.7, 0.9)
RING = {"high": (0.95, 0.84, 0.72, 0.62, 0.51), "low": (0.90, 0.72, 0.54, 0.34, 0.16)}  # table 10.5.2


def _formula(v, ctx):
    fc, fy, bars = v["old_concrete_strength"], v["old_steel_strength"], v["bars"]
    b = v["width"]
    layers = v["layers"] * v["layer_thickness"]
    if v["shape"] == "circle":
        if v["height"] is not None or v["corner_radius"] is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a round column has no height and no corners.",
                hint="Give its diameter as width.",
            )
        h, core, share, longest = b, math.pi * b**2 / 4.0, 0.95, 12.0
        ratio = 4.0 * layers / b
        ductile = 0.90
    else:
        if v["height"] is None or v["corner_radius"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a rectangular column needs height and corner_radius.",
                hint="The corners must be rounded before the sheet goes on.",
            )
        h, r, longest = v["height"], v["corner_radius"], 14.0
        if 2.0 * r > min(b, h):
            raise CalcError("invalid_value", f"{CALC_ID}: the corner radius is too large.", hint="All sizes are in mm.")
        if max(b, h) / min(b, h) > 1.5 * (1.0 + 1e-9) or max(b, h) > 600.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the rule holds up to h/b = 1.5 and h = 600 mm.",
                hint="Use steel angles (R-8505) or a concrete jacket (R-8503).",
            )
        core = b * h - (4.0 - math.pi) * r**2
        share = 1.0 - ((b - 2.0 * r) ** 2 + (h - 2.0 * r) ** 2) / (3.0 * core * (1.0 - bars / core))
        ratio = 2.0 * layers * (b + h) / core
        ductile = 0.66 if b == h else 0.42
    slender = 1000.0 * v["free_length"] / min(b, h)
    if slender > longest * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the slenderness {slender:.3g} is above {longest:.0f}.",
            hint="Wrapping does not help slender columns.",
        )
    strain = 0.0035 if v["important"] == "yes" else 0.0045
    held = 0.5 * share * ratio * v["fibre_modulus"] * strain
    strength = 0.9 * ((fc + 4.0 * held) * core + fy * bars) / 1e3
    before = 0.9 * (fc * core + fy * bars) / 1e3
    result = {
        "utilization": 100.0 * v["force"] / strength,
        "strength": strength,
        "strength_without": before,
        "side_pressure": held,
        "fibre_ratio": 100.0 * ratio,
        "confinement_factor": share,
        "core_area": core,
    }
    if v["force"] > strength * (1.0 + 1e-9):
        ctx.warn("too_weak", "The wrapped column is still too weak under the axial force.")
    wide = 1.0
    if (v["strip_width"] is None) != (v["strip_spacing"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: strips need strip_width and strip_spacing.",
            hint="Leave both out for a sheet without gaps.",
        )
    if v["strip_width"] is not None:
        wide = v["strip_width"] / v["strip_spacing"]
        if wide > 1.0:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: the strips overlap.", hint="strip_spacing goes from centre to centre."
            )
    if v["shear"] is not None:
        if v["old_shear_strength"] is None or v["shear_ratio"] is None or v["fibre_strength"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the shear check needs old_shear_strength, shear_ratio and fibre_strength.",
                hint="Leave shear out if you do not want this check.",
            )
        pressed = 1e3 * v["force"] / (fc * b * h if v["shape"] == "rectangle" else fc * core)
        place = min(max(pressed, 0.1), 0.9)
        high, low = (interpolate(tuple(zip(PRESSED, RING[name], strict=True)), place) for name in ("high", "low"))
        factor = low + (high - low) * (min(max(v["shear_ratio"], 1.0), 3.0) - 1.0) / 2.0
        added = factor * 0.5 * v["fibre_strength"] * 2.0 * layers * wide * h / 1e3
        cutting = v["old_shear_strength"] + added
        result.update(
            {
                "shear_strength": cutting,
                "fibre_shear": added,
                "shear_factor": factor,
                "axial_ratio": pressed,
                "shear_utilization": 100.0 * v["shear"] / cutting,
            }
        )
        if pressed > 0.9:
            ctx.warn(
                "high_axial_ratio",
                "The axial force ratio is above 0.9, where the table ends. The value at 0.9 is used.",
            )
        if v["shear"] > cutting * (1.0 + 1e-9):
            ctx.warn("shear_too_weak", "The wrapped column is still too weak in shear.")
    if v["old_stirrup_ratio"] is not None:
        if v["fibre_strength"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the stirrup ratio needs fibre_strength.",
                hint="Take it from tables 4.3.4 of the code.",
            )
        more = 100.0 * ductile * ratio * wide * v["fibre_strength"] / v["old_stirrup_strength"]
        result.update({"added_stirrup_ratio": more, "stirrup_ratio": v["old_stirrup_ratio"] + more})
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Column wrapped with carbon fibre (GB 50367)",
        version="1.0.0",
        summary="Axial strength of a round or rectangular column wrapped with fibre sheets, the shear strength that fibre rings add, and the stirrup ratio they replace for ductility, to GB 50367.",
        keywords=(
            "strengthening",
            "carbon fibre",
            "CFRP",
            "FRP confinement",
            "column wrapping",
            "ductility",
            "shear strength",
            "碳纤维加固",
            "环向围束",
            "轴心受压",
            "纤维布",
            "体积配箍率",
            "抗震加固",
            "GB 50367",
        ),
        inputs=(
            Param("shape", "Shape of the column.", kind="choice", choices=("circle", "rectangle")),
            positive("force", "Design axial force after the work.", "kN", "N"),
            positive("width", "Diameter of a round column, or width of a rectangular one.", "mm", "b"),
            positive("height", "Height of the section, in the direction of the shear force.", "mm", "h", False),
            positive("corner_radius", "Radius of the rounded corners.", "mm", "r", False),
            positive("free_length", "Buckling length of the column.", "m", "l_0"),
            OLD_CONCRETE,
            positive("bars", "All bars along the column.", "mm**2", "A_s0"),
            OLD_STEEL,
            Param("layers", "Number of layers.", whole=True, unit="1", symbol="n_f", hard_min=1),
            positive("layer_thickness", "Thickness of the fibre in one layer.", "mm", "t_f"),
            positive("fibre_modulus", "Elastic modulus of the fibre.", "MPa", "E_f"),
            Param(
                "important",
                "The column is an important member.",
                kind="choice",
                choices=("no", "yes"),
                default="yes",
                default_reason="safe choice",
            ),
            positive(
                "fibre_strength",
                "Design strength of the fibre from tables 4.3.4 of the code, for shear and ductility.",
                "MPa",
                "f_f0",
                False,
            ),
            positive(
                "strip_width",
                "Width of one ring, if there are gaps between the rings for shear and ductility.",
                "mm",
                "b_f",
                False,
            ),
            positive("strip_spacing", "Spacing of the rings, from centre to centre.", "mm", "s_f", False),
            positive("shear", "Design shear force after the work.", "kN", "V", False),
            positive(
                "old_shear_strength", "Shear strength of the old column (mechanical/R-4201).", "kN", "V_c0", False
            ),
            positive(
                "shear_ratio",
                "Shear span ratio, H_n/(2·h_0) for a frame column. Enter 3 for an even load.",
                "1",
                "λ_c",
                False,
            ),
            positive("old_stirrup_ratio", "Volume ratio of the old stirrups, for ductility.", "percent", "ρ_v0", False),
            Param(
                "old_stirrup_strength",
                "Design strength of the old stirrups.",
                unit="MPa",
                symbol="f_yv0",
                default=210.0,
                default_reason="old plain bars",
                hard_min=100.0,
                hard_max=360.0,
            ),
        ),
        outputs=(
            Output("utilization", "Axial force against the strength.", "percent", "η"),
            Output("strength", "Axial strength after the work.", "kN", "N_u"),
            Output("strength_without", "The same without the sheet.", "kN", "N_0"),
            Output("side_pressure", "Side pressure of the sheet on the concrete.", "MPa", "σ_l"),
            Output("fibre_ratio", "Volume ratio of the fibre.", "percent", "ρ_f"),
            Output("confinement_factor", "Share of the section that is held.", "1", "k_c"),
            Output("core_area", "Concrete inside the sheet.", "mm**2", "A_cor"),
            Output("shear_utilization", "Shear force against the strength.", "percent", "η_V"),
            Output("shear_strength", "Shear strength after the work.", "kN", "V_u"),
            Output("fibre_shear", "Part of the fibre rings.", "kN", "V_cf"),
            Output("shear_factor", "Factor of the rings in shear.", "1", "ψ_vc"),
            Output("axial_ratio", "Axial force ratio.", "1", "n"),
            Output("stirrup_ratio", "Volume ratio of stirrups and fibre for ductility.", "percent", "ρ_v"),
            Output("added_stirrup_ratio", "Part of the fibre.", "percent", "ρ_vf"),
        ),
        formulas=(
            "N_u = 0.9·[(f_c0 + 4·σ_l)·A_cor + f_y0·A_s0]",
            "σ_l = 0.5·k_c·ρ_f·E_f·ε_fe, ε_fe = 0.0035 for important members, otherwise 0.0045",
            "Round: k_c = 0.95, ρ_f = 4·n_f·t_f/b, A_cor = π·b²/4",
            "Rectangle: k_c = 1 − [(b − 2·r)² + (h − 2·r)²]/[3·A_cor·(1 − ρ_s)], ρ_f = 2·n_f·t_f·(b + h)/A_cor, A_cor = b·h − (4 − π)·r²",
            "V_u = V_c0 + V_cf, V_cf = ψ_vc·0.5·f_f0·2·n_f·t_f·b_f/s_f·h",
            "ψ_vc from table 10.5.2 for n and λ_c, n = N/(f_c0·A)",
            "ρ_v = ρ_v0 + ρ_vf, ρ_vf = k·ρ_f·b_f·f_f0/(s_f·f_yv0), k = 0.90 round, 0.66 square, 0.42 rectangle",
        ),
        assumptions=(
            "ρ_s = A_s0/A_cor.",
            "For the axial strength the sheet covers the whole length of the column without gaps.",
            "The axial force ratio of the shear check uses the whole section and the design strength of the old concrete.",
        ),
        limitations=(
            SCOPE_STRENGTHEN,
            SPARE,
            "The old concrete goes up to C50, so β_c = 1.",
            "Slenderness at most 12 for round and 14 for rectangular columns; rectangles up to h/b = 1.5 and 600 mm (10.4.2).",
            "The largest shear force of the section is a separate check (R-4201).",
            "The gain in axial strength holds for a central force only.",
        ),
        sources=(gb50367("10.4.2 to 10.4.4, 10.5.2, 10.8.2", "Wrapped columns: axial strength, shear and ductility."),),
        related=(
            "mechanical/R-8505",
            "mechanical/R-8607",
            "mechanical/R-8503",
            "mechanical/R-4306",
        ),
        formula=_formula,
    )
)

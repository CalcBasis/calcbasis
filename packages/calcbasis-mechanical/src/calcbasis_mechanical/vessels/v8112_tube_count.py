"""mechanical/V-8112 — tube count and bundle diameter of a shell-and-tube exchanger."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .v9102_tube_side_coefficient import TUBE_OD
from .v9201_kern_shell_coefficient import LAYOUT, TUBE_PITCH

CALC_ID = "mechanical/V-8112"

# (K_1, n_1) of N_t = K_1·(D_b/d_o)^n_1 for a pitch of 1.25·d_o, by layout and number of tube passes.
CONSTANTS = {
    "triangular": {1: (0.319, 2.142), 2: (0.249, 2.207), 4: (0.175, 2.285), 6: (0.0743, 2.499), 8: (0.0365, 2.675)},
    "square": {1: (0.215, 2.207), 2: (0.156, 2.291), 4: (0.158, 2.263), 6: (0.0402, 2.617), 8: (0.0331, 2.643)},
}

POWER_LAW = Source(
    title="Tube count against bundle diameter, N_t = K_1·(D_b/d_o)^n_1: Sinnott, R. K., Chemical Engineering "
    "Design (Coulson and Richardson's Chemical Engineering, volume 6), chapter 12, table of constants for "
    "triangular and square pitch of 1.25 d_o",
    license_status="method_cited",
    note="An empirical fit to standard tube layouts that includes the lanes for the pass partitions. Six of the ten "
    "pairs of constants (triangular 1, 2 and 4 passes; square 1, 2 and 6 passes) were confirmed on 2026-12-17 "
    "on public formula pages that restate the table (formuladen.com); all ten, including the other four "
    "(triangular 6 and 8 passes; square 4 and 8 passes), were confirmed on 2026-12-22 in table 1.5 of the "
    "NPTEL course Process Design of Heat Exchanger (module 1). For another pitch the count is scaled with "
    "(1.25·d_o/P_t)², which is this tool's approximation, not part of the table. The book was not read.",
    url="https://www.formuladen.com/en/number-of-tubes-in-one-pass-square-pitch-given-bundle-diameter-formula/Formula-42895",
)
GEOMETRIC = Source(
    title="Geometric tube count for a single pass: Heat Exchanger Design Handbook (Schlünder, ed., 1983), as "
    "implemented in the open-source ht library (Ntubes_HEDH)",
    license_status="method_cited",
    note="N = 0.78·(D_b − d_o)²/(C_1·P_t²) with C_1 = 0.866 for triangular (30° and 60°) and 1 for square (45° "
    "and 90°) layouts: the circle through the outermost tube centres divided by the area of one tube cell. "
    "The formula was read in the source code of the ht library on 2026-12-17 (which writes C_1 as 13/15); the "
    "handbook was not read. It has no pass lanes and is given as the upper limit.",
    url="https://ht.readthedocs.io/en/release/ht.hx.html",
)


def _formula(v, ctx):
    d_o, pitch = v["tube_outside_diameter"], v["tube_pitch"]
    if pitch <= d_o:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the pitch of {pitch:g} mm leaves no gap between tubes of {d_o:g} mm.",
            hint="tube_pitch is the centre-to-centre distance, usually 1.25 to 1.5 tube diameters.",
        )
    passes = int(v["tube_passes"])
    layout = v["tube_layout"]
    if passes not in CONSTANTS[layout]:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the tube count constants are tabulated for 1, 2, 4, 6 "
            f"and 8 tube passes, not for {passes}. No result is returned.",
            hint="Use the nearest tabulated number of passes, or a tube layout drawing.",
        )
    bundle, count = v["bundle_diameter"], v["tube_count"]
    if (bundle is None) == (count is None):
        raise CalcError(
            "missing_input" if bundle is None else "invalid_value",
            f"{CALC_ID}: give either bundle_diameter (to count the tubes) or tube_count (to size the bundle).",
            hint="One of the two is the question, the other the answer.",
        )
    k1, n1 = CONSTANTS[layout][passes]
    scale = (1.25 * d_o / pitch) ** 2
    if bundle is None:
        bundle = d_o * (count / (k1 * scale)) ** (1.0 / n1)
    else:
        if bundle <= 2.0 * pitch:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a bundle of {bundle:g} mm does not hold a tube layout at a pitch of {pitch:g} mm.",
                hint="bundle_diameter is the circle around the outermost tubes.",
            )
        count = math.floor(k1 * (bundle / d_o) ** n1 * scale + 1e-9)
    cell = math.sqrt(3.0) / 2.0 if layout == "triangular" else 1.0
    limit = math.floor(0.78 * (bundle - d_o) ** 2 / (cell * pitch * pitch) + 1e-9)
    ratio = pitch / d_o
    if abs(ratio - 1.25) > 0.0125:
        ctx.warn(
            "pitch_scaled",
            f"The pitch is {ratio:.3g} tube diameters; the constants are for 1.25 and the count is scaled with "
            "the square of the pitch, which is approximate.",
        )
    if ratio < 1.25 - 0.0125:
        ctx.warn("pitch_below_minimum", "TEMA asks for a pitch of at least 1.25 tube diameters (from memory).")
    if count < 20:
        ctx.warn("few_tubes", f"About {count:g} tubes: the fit is poor for small bundles; draw the layout.")
    out = {
        "tube_count": float(count),
        "bundle_diameter": bundle,
        "single_pass_limit": float(limit),
        "tubes_in_centre_row": bundle / pitch,
        "pitch_ratio": ratio,
    }
    if v["shell_clearance"] is not None:
        out["shell_inside_diameter"] = bundle + v["shell_clearance"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tube count and bundle diameter of a shell-and-tube exchanger",
        version="1.0.0",
        summary=(
            "Number of tubes that fit a bundle diameter, or the bundle diameter for a number of tubes, for "
            "triangular and square layouts with 1, 2, 4, 6 or 8 tube passes; with the single-pass geometric "
            "limit, the tubes in the centre row and the shell diameter for a given clearance."
        ),
        keywords=(
            "tube count",
            "number of tubes",
            "bundle diameter",
            "tube layout",
            "shell diameter estimate",
            "outer tube limit",
            "triangular pitch",
            "square pitch",
            "布管",
            "管数",
            "排管数",
            "管束直径",
            "布管限定圆",
            "壳体直径",
        ),
        inputs=(
            TUBE_OD,
            TUBE_PITCH,
            LAYOUT,
            Param(
                "tube_passes",
                "Number of tube passes: 1, 2, 4, 6 or 8. No default.",
                unit="1",
                symbol="N_p",
                whole=True,
                hard_min=1.0,
                hard_max=16.0,
            ),
            Param(
                "bundle_diameter",
                "Diameter of the circle around the outermost tubes (give this or tube_count).",
                unit="mm",
                symbol="D_b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tube_count",
                "Number of tubes wanted (give this or bundle_diameter).",
                unit="1",
                symbol="N_t",
                whole=True,
                required=False,
                hard_min=1.0,
            ),
            Param(
                "shell_clearance",
                "Diametral clearance between bundle and shell (optional). It depends on the head type: about "
                "10 to 20 mm for fixed tubesheets and U-tubes, 50 to 100 mm for pull-through floating heads.",
                unit="mm",
                symbol="c",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("tube_count", "Number of tubes, rounded down when found from the bundle diameter.", "1", "N_t"),
            Output("bundle_diameter", "Diameter of the circle around the outermost tubes.", "mm", "D_b"),
            Output("shell_inside_diameter", "Bundle diameter plus clearance.", "mm", "D_s"),
            Output(
                "single_pass_limit",
                "Geometric count without pass lanes, the upper limit.",
                "1",
                "N_max",
            ),
            Output("tubes_in_centre_row", "Tubes across the bundle diameter, D_b/P_t.", "1", "N_r"),
            Output("pitch_ratio", "Pitch over tube diameter.", "1", "P_t/d_o", intermediate=True),
        ),
        formulas=(
            "N_t = K_1·(D_b/d_o)^n_1·(1.25·d_o/P_t)²,   D_b = d_o·[N_t/(K_1·(1.25·d_o/P_t)²)]^(1/n_1)",
            "N_max = 0.78·(D_b − d_o)²/(C_1·P_t²), C_1 = 0.866 (triangular) or 1 (square)",
            "N_r = D_b/P_t, D_s = D_b + c",
        ),
        assumptions=(
            "Standard layouts with the usual pass partition lanes and no tubes removed for impingement "
            "plates, tie rods or a large inlet nozzle.",
            "Rotated layouts (60° triangular, 45° square) hold the same number of tubes as the unrotated ones.",
        ),
        limitations=(
            "An estimate for sizing, within a few per cent of a tube count table for bundles of some hundred "
            "tubes; the final count comes from the tube layout drawing.",
            "U-tube bundles lose the tubes inside the smallest bend radius, which is not deducted.",
        ),
        sources=(POWER_LAW, GEOMETRIC),
        related=("mechanical/V-9013", "mechanical/V-9101", "mechanical/V-9201", "mechanical/V-8504"),
        formula=_formula,
    )
)

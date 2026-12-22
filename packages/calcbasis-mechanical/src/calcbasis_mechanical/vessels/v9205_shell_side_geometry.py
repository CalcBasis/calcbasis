"""mechanical/V-9205 — shell-side flow areas and row counts of a segmentally baffled tube bundle."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-9205"

TABOREK = Source(
    title="Auxiliary shell-side geometry of the Bell-Delaware method (J. Taborek, Heat Exchanger Design "
    "Handbook, section 3.3.5; also in Shah and Sekulic, Fundamentals of Heat Exchanger Design, chapter 8)",
    license_status="method_cited",
    note="The crossflow area at the shell centre line, the two baffle leakage areas, the bypass area, the window "
    "area and the fraction of tubes in crossflow follow from the bundle dimensions by plane geometry (circle "
    "segments and annuli); the unit test checks the segment results by numerical integration. The crossflow "
    "area uses the smallest gap in a tube row: the transverse gap, or twice the diagonal gap where that is "
    "smaller, which gives Taborek's effective pitch for the 30°, 90° and 45° layouts. The row counts (rows "
    "between baffle tips, and 0.8 of the rows in the window height as effective) are his conventions; on "
    "2026-12-22 they were compared with Gonçalves and others (2019, University of Oklahoma copy), which prints "
    "the same areas, fractions and row counts (one division by two in the window row count was not legible in "
    "that copy and follows from the geometry). The handbook was not read.",
)

# layout: (transverse pitch, row spacing along the flow), both as multiples of the tube pitch
LAYOUTS = {
    "triangular_30": (1.0, math.sqrt(3.0) / 2.0),
    "rotated_triangular_60": (math.sqrt(3.0), 0.5),
    "square_90": (1.0, 1.0),
    "rotated_square_45": (math.sqrt(2.0), math.sqrt(2.0) / 2.0),
}
STAGGERED = {"triangular_30", "rotated_triangular_60", "rotated_square_45"}


def segment_fraction(angle: float) -> float:
    """Area of a circle segment with the central angle given, over the circle area."""
    return (angle - math.sin(angle)) / (2.0 * math.pi)


def _reject(message: str, hint: str):
    return CalcError("out_of_scope", f"{CALC_ID} does not apply to these inputs: {message}", hint=hint)


def _formula(v, ctx):
    ds, dotl, dt, pitch = v["shell_diameter"], v["bundle_diameter"], v["tube_od"], v["tube_pitch"]
    cut, spacing, tubes = v["baffle_cut"], v["baffle_spacing"], v["tube_count"]
    if dotl >= ds:
        raise _reject(
            f"the bundle diameter ({dotl:g} mm) is not smaller than the shell ({ds:g} mm).",
            "bundle_diameter is the outer tube limit.",
        )
    if dt >= pitch:
        raise _reject(f"the tube pitch ({pitch:g} mm) is not larger than the tube ({dt:g} mm).", "Check the pitch.")
    dctl = dotl - dt
    if dctl <= 0.0:
        raise _reject("the bundle is smaller than one tube.", "Check bundle_diameter and tube_od.")
    reach = ds * (1.0 - 2.0 * cut) / dctl
    if reach >= 1.0:
        raise _reject(
            "the baffle cut does not reach the tube field, so there are no tubes in the window.",
            "No-tubes-in-window bundles are outside this method.",
        )
    transverse, along = (x * pitch for x in LAYOUTS[v["layout"]])
    gap = transverse - dt
    if v["layout"] in STAGGERED:
        gap = min(gap, 2.0 * (pitch - dt))
    crossflow = spacing * ((ds - dotl) + dctl / transverse * gap)
    theta_ds = 2.0 * math.acos(1.0 - 2.0 * cut)
    theta_ctl = 2.0 * math.acos(reach)
    window_fraction = segment_fraction(theta_ctl)
    tube_leak = math.pi / 4.0 * ((dt + v["tube_hole_clearance"]) ** 2 - dt * dt) * tubes * (1.0 - window_fraction)
    shell_leak = math.pi * ds * v["shell_baffle_clearance"] / 2.0 * (1.0 - theta_ds / (2.0 * math.pi))
    bypass = spacing * ((ds - dotl) + v["pass_lane_width"])
    window_gross = math.pi / 4.0 * ds * ds * segment_fraction(theta_ds)
    window_tubes = tubes * window_fraction * math.pi / 4.0 * dt * dt
    window = window_gross - window_tubes
    if window <= 0.0:
        raise _reject("the tubes fill the whole window.", "Check tube_count against the bundle size.")
    rows_window = 0.8 / along * (ds * cut - (ds - dctl) / 2.0)
    return {
        "crossflow_area": crossflow,
        "crossflow_tube_fraction": 1.0 - 2.0 * window_fraction,
        "tube_baffle_leakage_area": tube_leak,
        "shell_baffle_leakage_area": shell_leak,
        "bypass_area_fraction": bypass / crossflow,
        "window_flow_area": window,
        "crossflow_rows": ds * (1.0 - 2.0 * cut) / along,
        "window_rows": rows_window,
        "window_tube_fraction": window_fraction,
        "baffle_cut_angle": math.degrees(theta_ds),
        "tube_field_cut_angle": math.degrees(theta_ctl),
    }


def _length(name: str, text: str, symbol: str, zero: bool = False) -> Param:
    return Param(name, text, unit="mm", symbol=symbol, hard_min=0.0, hard_min_exclusive=not zero)


register(
    Calculation(
        id=CALC_ID,
        name="Shell-side flow areas and tube rows of a baffled bundle",
        version="1.0.0",
        summary=(
            "Crossflow area, baffle leakage areas, bypass fraction, window flow area, fraction of tubes in "
            "crossflow and the tube rows crossed, from the bundle and baffle dimensions: the geometry the "
            "Bell-Delaware factors (V-9207) and pressure drop (V-9208) need."
        ),
        keywords=(
            "shell side geometry",
            "crossflow area",
            "window area",
            "baffle leakage area",
            "bypass area",
            "Bell-Delaware",
            "壳程几何",
            "横流面积",
            "窗口面积",
            "泄漏面积",
            "旁路面积",
            "横流管排数",
        ),
        inputs=(
            _length("shell_diameter", "Shell inside diameter.", "D_s"),
            _length("bundle_diameter", "Outer tube limit: diameter of the circle enclosing the tubes.", "D_otl"),
            _length("tube_od", "Tube outside diameter.", "D_t"),
            _length("tube_pitch", "Tube centre distance.", "L_tp"),
            Param("layout", "Tube layout angle seen by the crossflow.", kind="choice", choices=tuple(LAYOUTS)),
            Param(
                "baffle_cut",
                "Baffle cut height over the shell diameter (0.25 for a 25 % cut).",
                unit="1",
                symbol="B_c",
                hard_min=0.1,
                hard_max=0.49,
                soft_min=0.15,
                soft_max=0.45,
                range_reason="segmental baffle cuts are normally between 15 % and 45 % of the shell diameter.",
            ),
            _length("baffle_spacing", "Central baffle spacing.", "L_bc"),
            Param(
                "tube_count", "Number of tubes (holes in the baffle).", unit="1", symbol="N_t", whole=True, hard_min=1.0
            ),
            _length("shell_baffle_clearance", "Diametral clearance between shell and baffle.", "L_sb", zero=True),
            _length("tube_hole_clearance", "Diametral clearance between tube and baffle hole.", "L_tb", zero=True),
            _length(
                "pass_lane_width",
                "Width of pass partition lanes parallel to the flow that are not blocked (0 if none).",
                "L_pl",
                zero=True,
            ),
        ),
        outputs=(
            Output("crossflow_area", "Crossflow area at the centre line of one baffle space.", "mm**2", "S_m"),
            Output("crossflow_tube_fraction", "Fraction of tubes between the baffle tips.", "1", "F_c"),
            Output("tube_baffle_leakage_area", "Tube-to-baffle leakage area of one baffle.", "mm**2", "S_tb"),
            Output("shell_baffle_leakage_area", "Shell-to-baffle leakage area of one baffle.", "mm**2", "S_sb"),
            Output("bypass_area_fraction", "Bypass area over the crossflow area.", "1", "F_sbp"),
            Output("window_flow_area", "Net flow area of one baffle window.", "mm**2", "S_w"),
            Output("crossflow_rows", "Tube rows crossed between the baffle tips.", "1", "N_c"),
            Output("window_rows", "Effective tube rows crossed in one window.", "1", "N_cw"),
            Output("window_tube_fraction", "Fraction of tubes in one window.", "1", "F_w", intermediate=True),
            Output("baffle_cut_angle", "Central angle of the baffle cut.", "deg", "θ_ds", intermediate=True),
            Output(
                "tube_field_cut_angle",
                "Central angle of the cut on the tube-centre circle.",
                "deg",
                "θ_ctl",
                intermediate=True,
            ),
        ),
        formulas=(
            "D_ctl = D_otl − D_t, θ_ds = 2·arccos(1 − 2·B_c), θ_ctl = 2·arccos[D_s·(1 − 2·B_c)/D_ctl]",
            "S_m = L_bc·[(D_s − D_otl) + (D_ctl/X_t)·g], g = smallest gap in a row (X_t − D_t, or 2·(L_tp − D_t) if smaller)",
            "F_w = (θ_ctl − sin θ_ctl)/(2π), F_c = 1 − 2·F_w",
            "S_tb = (π/4)·[(D_t + L_tb)² − D_t²]·N_t·(1 − F_w), S_sb = π·D_s·(L_sb/2)·(1 − θ_ds/2π)",
            "F_sbp = L_bc·[(D_s − D_otl) + L_pl]/S_m",
            "S_w = (π/4)·D_s²·(θ_ds − sin θ_ds)/(2π) − N_t·F_w·(π/4)·D_t²",
            "N_c = D_s·(1 − 2·B_c)/X_l, N_cw = (0.8/X_l)·[D_s·B_c − (D_s − D_ctl)/2]",
        ),
        assumptions=(
            "Single segmental baffles with tubes in the windows; tubes spread evenly over the bundle circle.",
            "X_t and X_l are the transverse pitch and the row spacing of the layout: 1 and 0.866 (30°), 1.732 "
            "and 0.5 (60°), 1 and 1 (90°), 1.414 and 0.707 (45°) times the tube pitch.",
        ),
        limitations=(
            "The tube count is an input (V-8112 estimates it).",
            "Not for no-tubes-in-window, double segmental, rod or helical baffles.",
        ),
        sources=(TABOREK,),
        related=("mechanical/V-9207", "mechanical/V-8112", "mechanical/V-9203"),
        formula=_formula,
    )
)

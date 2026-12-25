"""mechanical/G-2502 — effective length factor K from the alignment chart equations."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-2502"

AISC_COMM = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, commentary to appendix 7 "
    "(alignment charts for effective length of columns in sidesway-inhibited and sidesway-uninhibited "
    "frames)",
    publisher="AISC",
    license_status="method_cited",
    note="The alignment charts plot the solutions of two transcendental equations in π/K with the joint "
    "stiffness ratios G_A and G_B = Σ(EI/L)_columns/Σ(EI/L)_girders. The commentary recommends G = 10 "
    "for a pinned base and G = 1.0 for a fixed base. Equations cited. Checked against the text of "
    "ANSI/AISC 360-22 (August 1, 2022, as revised in January 2025), equations C-A-7-1 and C-A-7-2, on "
    "2026-12-25.",
)

DUMONTEIL = Source(
    title="Dumonteil, P., Simple Equations for Effective Length Factors, Engineering Journal, AISC, third quarter "
    "1992, pp. 111-115",
    publisher="AISC",
    license_status="method_cited",
    note="Closed-form approximations of the two chart equations, from the French design rules, used for the "
    "output approximate_k. The paper states an accuracy of -0.5 % to +1.5 % for braced frames and within 2 % for "
    "sway frames. The braced-frame equation was read in the paper; the sway-frame equation is illegible in the "
    "scan that could be read, and was checked on 2026-12-18 by comparing it with the exact chart solution for G "
    "from 0 to 50, where it stays within 2 %.",
)

FRAMES = ("sway_inhibited", "sway_uninhibited")


def _braced(x, ga, gb):
    return ga * gb / 4.0 * x * x + (ga + gb) / 2.0 * (1.0 - x / math.tan(x)) + 2.0 * math.tan(x / 2.0) / x - 1.0


def _sway(x, ga, gb):
    return (ga * gb * x * x - 36.0) / (6.0 * (ga + gb)) - x / math.tan(x)


def k_factor(frame, ga, gb):
    """Solve the alignment chart equation for K by bisection on x = π/K."""
    if frame == "sway_inhibited":
        if ga == 0.0 and gb == 0.0:
            return 0.5
        lo, hi, fn = math.pi + 1e-9, 2.0 * math.pi - 1e-9, _braced
        # K between 0.5 and 1.0: x between π and 2π; the function falls from +∞ side to −∞ side
    elif frame == "sway_uninhibited":
        if ga == 0.0 and gb == 0.0:
            return 1.0
        lo, hi, fn = 1e-9, math.pi - 1e-9, _sway
    else:
        raise CalcError("invalid_value", f"Unknown frame {frame!r}.", hint="Use one of: " + ", ".join(FRAMES) + ".")
    f_lo = fn(lo, ga, gb)
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        f_mid = fn(mid, ga, gb)
        if (f_mid > 0.0) == (f_lo > 0.0):
            lo, f_lo = mid, f_mid
        else:
            hi = mid
    return math.pi / (0.5 * (lo + hi))


def _formula(v, ctx):
    ga, gb = v["g_top"], v["g_bottom"]
    k = k_factor(v["frame"], ga, gb)
    out = {"k_factor": k}
    if v["frame"] == "sway_inhibited":
        out["approximate_k"] = (3.0 * ga * gb + 1.4 * (ga + gb) + 0.64) / (3.0 * ga * gb + 2.0 * (ga + gb) + 1.28)
    else:
        out["approximate_k"] = math.sqrt((1.6 * ga * gb + 4.0 * (ga + gb) + 7.5) / (ga + gb + 7.5))
    if v["length"] is not None:
        out["effective_length"] = k * v["length"]
    if max(ga, gb) > 50.0:
        ctx.warn(
            "nearly_pinned_end",
            "A stiffness ratio above 50 means the end is practically pinned; the commentary recommends G = 10 "
            "for a real pinned base because some restraint always exists.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Effective length factor K from the alignment chart equations",
        version="1.1.0",
        summary=(
            "Effective length factor of a column in a frame from the joint stiffness ratios at its two ends, "
            "by solving the equations behind the AISC alignment charts (nomographs) for frames with sidesway "
            "inhibited or uninhibited. The widely used closed-form approximations are returned for comparison."
        ),
        keywords=(
            "alignment chart",
            "nomograph",
            "effective length factor",
            "K factor",
            "G factor",
            "sidesway",
            "column in frame",
            "AISC commentary",
            "计算长度系数",
            "诺模图",
            "框架柱",
            "有侧移",
            "无侧移",
        ),
        inputs=(
            Param(
                "frame",
                "sway_inhibited (braced frame) or sway_uninhibited (moment frame).",
                kind="choice",
                choices=FRAMES,
            ),
            Param(
                "g_top",
                "Stiffness ratio at one end: Σ(EI/L) of the columns over Σ(EI/L) of the girders at the joint.",
                unit="1",
                symbol="G_A",
                hard_min=0.0,
                hard_max=1000.0,
            ),
            Param(
                "g_bottom",
                "Stiffness ratio at the other end; 10 for a pinned base and 1.0 for a fixed base are customary.",
                unit="1",
                symbol="G_B",
                hard_min=0.0,
                hard_max=1000.0,
            ),
            Param(
                "length",
                "Column length, to get the effective length. Optional.",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("k_factor", "Effective length factor from the exact chart equation.", "1", "K"),
            Output("effective_length", "K·L, when the length is given.", "m", "L_c"),
            Output("approximate_k", "Closed-form approximation of the chart, for comparison.", "1", intermediate=True),
        ),
        formulas=(
            "sidesway inhibited: G_A·G_B/4·(π/K)² + (G_A + G_B)/2·(1 − (π/K)/tan(π/K)) + 2·tan(π/(2K))/(π/K) = 1",
            "sidesway uninhibited: (G_A·G_B·(π/K)² − 36)/(6·(G_A + G_B)) = (π/K)/tan(π/K)",
            "G = Σ(E·I/L)_columns / Σ(E·I/L)_girders",
        ),
        assumptions=(
            "The chart assumptions: elastic behaviour, prismatic members, rigid joints, all columns of a story "
            "buckling together, and girders bent in single curvature (inhibited) or reverse curvature (uninhibited).",
            "Girder stiffness is adjusted beforehand for far ends that are pinned or fixed, and for girder axial load.",
        ),
        limitations=(
            "Leaning columns and inelastic stiffness reduction need separate corrections.",
            "The approximations are within about 2 % of the chart; the exact solution is the reported K.",
        ),
        sources=(AISC_COMM, DUMONTEIL),
        related=("mechanical/G-2101", "mechanical/G-4302", "mechanical/G-4303"),
        formula=_formula,
    )
)

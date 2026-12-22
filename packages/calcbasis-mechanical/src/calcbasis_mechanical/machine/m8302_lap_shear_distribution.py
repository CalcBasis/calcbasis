"""mechanical/M-8302 — shear stress along a bonded lap joint (Volkersen)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import bisect, optional

CALC_ID = "mechanical/M-8302"
SHEAR_LAG = Source(
    title="Shear lag in a bonded lap joint (Volkersen's model)",
    license_status="own_derivation",
    note="The sheets stretch, the glue only shears. Equilibrium of a sheet element and the shear strain of the glue give "
    "τ'' = ω²·τ with ω² = G/s·(1/(E_1·t_1) + 1/(E_2·t_2)). The slopes at the ends follow from the sheet that is fully loaded "
    "there. A double lap joint is cut along the middle of the inner sheet. Volkersen's paper was not read.",
)


def _formula(v, ctx):
    double = v["joint"] == "double_lap"
    first = v["first_modulus"] * v["first_thickness"] / (2.0 if double else 1.0)
    second = v["second_modulus"] * v["second_thickness"]
    line = v["force"] * 1e3 / v["width"] / (2.0 if double else 1.0)  # N/mm for one glue line
    spring = v["glue_shear_modulus"] / v["glue_thickness"]
    omega = math.sqrt(spring * (1.0 / first + 1.0 / second))
    length = v["overlap"]
    x = omega * length
    mean = line / length

    def ends(arg: float) -> tuple[float, float]:
        """Stress at both ends over the line load times omega."""
        cosh_term, sinh_term = 1.0 / math.tanh(arg), (1.0 / math.sinh(arg) if arg < 700.0 else 0.0)
        a, b = second / (first + second), first / (first + second)
        return a * cosh_term + b * sinh_term, b * cosh_term + a * sinh_term

    start, end = ends(x)
    tau_start, tau_end = line * omega * start, line * omega * end
    peak = max(tau_start, tau_end)
    # Lowest stress: τ = C·cosh(ω(x − x0)); if x0 is outside the overlap, the lower end counts.
    if min(tau_start, tau_end) * math.cosh(min(x, 650.0)) <= peak:
        lowest = min(tau_start, tau_end)
    else:
        lowest = _valley(tau_start, tau_end, x) if x < 700.0 else 0.0
    out = {
        "peak_stress": peak,
        "mean_stress": mean,
        "peak_factor": peak / mean,
        "start_stress": tau_start,
        "end_stress": tau_end,
        "lowest_stress": lowest,
        "transfer_length": 1.0 / omega,
        "endless_peak_stress": line * omega * max(first, second) / (first + second),
    }
    limit = v["allowable_shear_stress"]
    if limit is not None:
        out["allowable_force"] = v["force"] * limit / peak
        out["endless_force"] = v["force"] * limit / out["endless_peak_stress"]
        if out["endless_force"] > v["force"]:

            def surplus(arg: float) -> float:
                return line * omega * max(ends(arg)) - limit

            out["required_overlap"] = bisect(surplus, 1e-9, 700.0) / omega
        if peak > limit * (1.0 + 1e-9):
            ctx.warn("overloaded", "The peak stress is above the allowable value.")
            if out["endless_force"] <= v["force"]:
                ctx.warn(
                    "overlap_does_not_help",
                    "Even a very long overlap cannot carry this force; use thicker sheets or a softer glue line.",
                )
    if x > 5.0:
        ctx.warn(
            "middle_idle", "The middle of the overlap hardly carries; more overlap brings almost no more strength."
        )
    return out


def _valley(start: float, end: float, x: float) -> float:
    """Lowest value of a curve A·cosh + B·sinh between two ends."""
    slope = (end - start * math.cosh(x)) / math.sinh(x)
    return math.sqrt(max(start**2 - slope**2, 0.0))


register(
    Calculation(
        id=CALC_ID,
        name="Shear stress along a bonded lap joint",
        version="1.0.0",
        summary="Peak and lowest shear stress along the overlap of a bonded single or double lap joint with stretching sheets, and the "
        "overlap beyond which more length does not help.",
        keywords=(
            "volkersen",
            "shear lag",
            "adhesive stress distribution",
            "bonded joint peak stress",
            "lap joint stress concentration",
            "胶接应力分布",
            "胶层剪应力峰值",
            "剪滞",
            "搭接胶接应力集中",
        ),
        inputs=(
            Param(
                "joint",
                "single_lap: one glue line. double_lap: the first sheet lies between two second sheets.",
                kind="choice",
                choices=("single_lap", "double_lap"),
                default="single_lap",
                default_reason="the most common joint",
            ),
            positive("force", "Force on the joint.", "kN", "F"),
            positive("width", "Width of the joint.", "mm", "b"),
            positive("overlap", "Length of the overlap.", "mm", "l"),
            positive("first_thickness", "Thickness of the first sheet; in a double lap the middle one.", "mm", "t_1"),
            positive("second_thickness", "Thickness of the second sheet; in a double lap each outer one.", "mm", "t_2"),
            positive("first_modulus", "Modulus of elasticity of the first sheet.", "MPa", "E_1"),
            positive("second_modulus", "Modulus of elasticity of the second sheet.", "MPa", "E_2"),
            positive("glue_shear_modulus", "Shear modulus of the adhesive.", "MPa", "G"),
            positive("glue_thickness", "Thickness of the glue line.", "mm", "s"),
            optional("allowable_shear_stress", "Allowable peak shear stress of the adhesive.", "MPa", "τ_zul"),
        ),
        outputs=(
            Output("peak_stress", "Largest shear stress, at one end of the overlap.", "MPa", "τ_max"),
            Output("mean_stress", "Mean shear stress.", "MPa", "τ_m"),
            Output("peak_factor", "Peak stress over mean stress.", "1", "n_τ"),
            Output("start_stress", "Shear stress where the first sheet comes in.", "MPa", "τ_1"),
            Output("end_stress", "Shear stress where the second sheet goes out.", "MPa", "τ_2"),
            Output("lowest_stress", "Lowest shear stress inside the overlap.", "MPa", "τ_min"),
            Output("transfer_length", "Length over which the stress falls to about a third.", "mm", "l_c"),
            Output("allowable_force", "Force for the allowable peak stress.", "kN", "F_zul"),
            Output("required_overlap", "Overlap for the force and the allowable stress.", "mm", "l_req"),
            Output("endless_peak_stress", "Peak stress with a very long overlap.", "MPa", "τ_∞"),
            Output("endless_force", "Largest force with a very long overlap.", "kN", "F_∞"),
        ),
        formulas=(
            "K_1 = E_1·t_1, K_2 = E_2·t_2, F_L = F/b",
            "double lap: K_1 = E_1·t_1/2, F_L = F/(2·b)",
            "ω = √(G/s·(1/K_1 + 1/K_2)), l_c = 1/ω, τ_m = F_L/l",
            "τ_1 = F_L·ω·(K_2·coth(ω·l) + K_1/sinh(ω·l))/(K_1 + K_2)",
            "τ_2 = F_L·ω·(K_1·coth(ω·l) + K_2/sinh(ω·l))/(K_1 + K_2)",
            "τ(x) = τ_1·cosh(ω·x) + B·sinh(ω·x), B = (τ_2 − τ_1·cosh(ω·l))/sinh(ω·l)",
            "τ_min = √(τ_1² − B²) if it lies inside the overlap",
            "τ_∞ = F_L·ω·max(K_1, K_2)/(K_1 + K_2), F_∞ = F·τ_zul/τ_∞",
        ),
        assumptions=(
            "Sheets and glue stay elastic; the sheets carry only tension, the glue only shear.",
            "The sheets stay straight.",
        ),
        limitations=(
            "The bending of a single lap joint and the peel stress at its ends are not included.",
            "Tough adhesives yield at the ends and carry more than this elastic peak suggests.",
            "The stress is really zero at the free edge of the glue; the peak lies a little inside.",
        ),
        sources=(SHEAR_LAG,),
        related=("mechanical/M-8301", "mechanical/M-1113"),
        formula=_formula,
    )
)

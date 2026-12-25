"""mechanical/A-4503 — overstrength and rotation capacity of H-shaped aluminium beams (Pisapia, Nastri, Piluso, et al. 2021)."""

from __future__ import annotations

from math import exp, log, sqrt

from calcbasis import Calculation, Output, Source, register

from ._en1999 import EPS, YOUNG, outside, passes, positive

CALC_ID = "mechanical/A-4503"
# table 3 of the paper: regression coefficients for the moment, the stable and the total rotation capacity
MOMENT = (0.001, -0.377, 1.498, -0.015, 0.0002, -0.068, 0.084, -0.472)
STABLE = (82.831, -0.166, 1.942, -0.287, 1.789, 0.166, 0.254)
TOTAL = (222129.692, -0.891, -1.645, -0.775, -0.004, -0.0005, 4.560)
MODEL = {"moment": 1.0250, "stable": 1.2166, "total": 1.2128}
RANGES = {
    "flange slenderness λ": (0.52, 1.24),
    "flange-to-web ratio α": (0.20, 0.50),
    "shear length over flange width": (6.25, 18.75),
    "exponent n": (8.0, 55.0),
}


def _fit(lam, alpha, span, n):
    c = MOMENT
    ratio = (c[0] * span + c[1]) * alpha + c[2] * n ** c[3] * span ** (c[4] * n + c[5])
    ratio *= lam ** (c[6] * log(n) + c[7])
    c = STABLE
    stable = (
        c[0] * span ** c[1] * exp(alpha * c[2] * span ** c[3] - alpha * lam - lam * c[4] * n ** c[5] * span ** c[6])
    )
    c = TOTAL
    total = (
        sqrt(alpha) * c[0] * n ** c[1] * span ** c[2] * exp(c[3] * alpha - (c[4] * span + c[5] * log(n) + c[6]) * lam)
    )
    return ratio, stable, total


def _formula(v, ctx):
    width, flange, web, height = v["flange_width"], v["flange_thickness"], v["web_thickness"], v["height"]
    if height <= flange:
        raise outside(CALC_ID, "the depth must be above one flange thickness.", "Check the sizes.")
    middle = height - flange
    proof, n, length = v["proof_strength"], v["exponent"], v["shear_length"]
    lam = 0.807 * width / flange * sqrt(proof / YOUNG)
    alpha = width * web / (2.0 * middle * flange)
    span = length / width
    for (name, (low, high)), value in zip(RANGES.items(), (lam, alpha, span, n), strict=True):
        if not low * (1.0 - 1.0e-3) <= value <= high * (1.0 + 1.0e-3):
            raise outside(
                CALC_ID,
                f"the {name} is {value:.3g}. The study covers {low:g} to {high:g}.",
                "Use a section inside this range, or A-4502.",
            )
    ratio, stable, total = _fit(lam, alpha, span, n)
    ratio, stable, total = ratio / MODEL["moment"], stable / MODEL["stable"], total / MODEL["total"]
    elastic = (width * flange * middle + web * middle**2 / 6.0) * proof / 1.0e6
    yielding = proof * length / (YOUNG * middle)
    out = {
        "flange_slenderness": lam,
        "web_ratio": alpha,
        "span_ratio": span,
        "elastic_moment": elastic,
        "moment_ratio": ratio,
        "maximum_moment": ratio * elastic,
        "stable_capacity": stable,
        "total_capacity": total,
        "elastic_rotation": yielding,
        "peak_rotation": (stable + 1.0) * yielding,
        "ultimate_rotation": (total + 1.0) * yielding,
    }
    if ratio < 1.0 - EPS:
        ctx.warn("below_elastic", "Local buckling comes before the elastic limit moment.")
    if total < stable:
        ctx.warn("fit_crossing", "The fit gives a total capacity below the stable one. Use the smaller value.")
    if v["needed_capacity"] is not None:
        out["utilization"] = v["needed_capacity"] / min(stable, total)
        passes(ctx, out["utilization"], "The needed rotation")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Overstrength and rotation capacity of H-shaped aluminium beams",
        version="1.0.0",
        summary=(
            "Largest moment, and how far a beam turns before and after its flange buckles, for an H-shaped aluminium beam with "
            "a moment that falls off along its length. The formulas are a fit to finite element results."
        ),
        keywords=(
            "aluminium H beam rotation capacity R R0",
            "aluminium beam flexural overstrength local buckling",
            "Ramberg-Osgood exponent moment rotation aluminium beam",
            "Eurocode 9 2023 annex L moment rotation",
            "铝合金 H 形梁 转动能力",
            "铝合金梁 超强系数 局部屈曲 弯矩转角",
        ),
        inputs=(
            positive("flange_width", "Full width of a flange.", "mm", "b_f"),
            positive("flange_thickness", "Flange thickness.", "mm", "t_f"),
            positive("web_thickness", "Web thickness.", "mm", "t_w"),
            positive("height", "Depth of the section from outside to outside.", "mm", "H"),
            positive(
                "shear_length",
                "Distance from the largest moment to the point of zero moment: half the span for a load at midspan.",
                "mm",
                "L_s",
            ),
            positive("proof_strength", "0.2 % proof strength.", "MPa", "f_02"),
            positive(
                "exponent",
                "Ramberg-Osgood exponent, n_p in the material tables of EN 1999-1-1 (A-1101).",
                "1",
                "n",
            ),
            positive(
                "needed_capacity",
                "Rotation capacity that the plastic analysis asks for.",
                "1",
                "R_req",
                required=False,
            ),
        ),
        outputs=(
            Output("moment_ratio", "Largest moment over elastic limit moment.", "1", "m"),
            Output("maximum_moment", "Largest moment.", "kN*m", "M_max"),
            Output("stable_capacity", "Rotation capacity up to the largest moment.", "1", "R_0"),
            Output("total_capacity", "Rotation capacity until the moment falls to the elastic limit.", "1", "R"),
            Output("peak_rotation", "Rotation at the largest moment.", "rad", "θ_m"),
            Output("ultimate_rotation", "Rotation where the moment is back at the elastic limit.", "rad", "θ_u"),
            Output("utilization", "Needed over available capacity, the smaller of the two.", "1", "U"),
            Output("elastic_moment", "Elastic limit moment.", "kN*m", "M_02", intermediate=True),
            Output("elastic_rotation", "Rotation at the elastic limit moment.", "rad", "θ_02", intermediate=True),
            Output("flange_slenderness", "Flange slenderness.", "1", "λ", intermediate=True),
            Output("web_ratio", "Flange-to-web slenderness ratio.", "1", "α", intermediate=True),
            Output("span_ratio", "Shear length over flange width.", "1", "s", intermediate=True),
        ),
        formulas=(
            "h = H − t_f, λ = 0.807·(b_f/t_f)·√(f_02/E), α = b_f·t_w/(2·h·t_f), s = L_s/b_f",
            "M_02 = (b_f·t_f·h + t_w·h²/6)·f_02, θ_02 = f_02·L_s/(E·h)",
            "m = [(0.001·s − 0.377)·α + 1.498·n^(−0.015)·s^(0.0002·n − 0.068)]·λ^(0.084·ln(n) − 0.472)/1.025",
            "R_0 = 82.831·s^(−0.166)·exp(1.942·α·s^(−0.287) − α·λ − 1.789·λ·n^0.166·s^0.254)/1.2166",
            "R = √α·222129.692·n^(−0.891)·s^(−1.645)·exp(−0.775·α − (4.56 − 0.004·s − 0.0005·ln(n))·λ)/1.2128",
            "M_max = m·M_02, θ_m = (R_0 + 1)·θ_02, θ_u = (R + 1)·θ_02",
            "U = R_req/min(R_0, R)",
        ),
        assumptions=(
            "The divisors 1.025, 1.2166 and 1.2128 are the model factors of the paper. They lower the mean fit to a safe value.",
            "The beam is held against lateral buckling. The section has equal flanges.",
            "E = 70 000 MPa.",
        ),
        limitations=(
            "Only for extruded 6000 alloys without welds. The authors expect the fit to serve for 7020 as well.",
            "The study covers λ 0.52 to 1.24, α 0.2 to 0.5, L_s/b_f 6.25 to 18.75 and n 8 to 55.",
            "The fit is not a code rule. A similar rule stands in annex L of EN 1999-1-1:2023, whose text was not available.",
        ),
        sources=(
            Source(
                title="The Influence of the Material Properties on the Ultimate Behaviour of Aluminium H-shaped Beams",
                publisher="The Open Construction and Building Technology Journal, volume 15 (2021), page 176",
                url="https://openconstructionbuildingtechnologyjournal.com/VOLUME/15/PAGE/176/",
                license_status="method_cited",
                section="Equations 3 to 14, table 3",
                note="Method cited; text not reproduced. Read online on 2026-12-25.",
            ),
        ),
        related=("mechanical/A-1401", "mechanical/A-3001", "mechanical/A-1101"),
        formula=_formula,
    )
)

"""mechanical/W-605 — DNV-RP-C203 S-N curve data (air, seawater with cathodic protection, free corrosion)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/W-605"

DNV = Source(
    title="DNV-RP-C203 Fatigue design of offshore steel structures, S-N curves in air, in seawater with "
    "cathodic protection and for free corrosion",
    publisher="DNV",
    year=2021,
    license_status="method_cited",
    note="Curve constants entered as data in our own layout. Compared with public sources: curves C1 and D in "
    "all three environments with Della Santa et al., Wind 2024 (MDPI), which quotes the 2021 edition; B1 in air "
    "with the SIMA user documentation of SINTEF; W3 in air with a University of Stavanger master thesis. The "
    "other values have not been compared with a public source; each curve was checked for internal "
    "consistency (both segments meet at the knee).",
)

# curve: (m1, log a1 air, log a2 air and seawater, log a1 seawater with cathodic protection,
#         log a free corrosion, thickness exponent k)
CURVES: dict[str, tuple[float, float, float, float, float, float]] = {
    "B1": (4.0, 15.117, 17.146, 14.917, 12.436, 0.0),
    "B2": (4.0, 14.885, 16.856, 14.685, 12.262, 0.0),
    "C": (3.0, 12.592, 16.320, 12.192, 12.115, 0.05),
    "C1": (3.0, 12.449, 16.081, 12.049, 11.972, 0.10),
    "C2": (3.0, 12.301, 15.835, 11.901, 11.824, 0.15),
    "D": (3.0, 12.164, 15.606, 11.764, 11.687, 0.20),
    "E": (3.0, 12.010, 15.350, 11.610, 11.533, 0.20),
    "F": (3.0, 11.855, 15.091, 11.455, 11.378, 0.25),
    "F1": (3.0, 11.699, 14.832, 11.299, 11.222, 0.25),
    "F3": (3.0, 11.546, 14.576, 11.146, 11.068, 0.25),
    "G": (3.0, 11.398, 14.330, 10.998, 10.921, 0.25),
    "W1": (3.0, 11.261, 14.101, 10.861, 10.784, 0.25),
    "W2": (3.0, 11.107, 13.845, 10.707, 10.630, 0.25),
    "W3": (3.0, 10.970, 13.617, 10.570, 10.493, 0.25),
}
# (curve, environment) pairs compared with a public source
CHECKED = {
    ("B1", "air"),
    ("W3", "air"),
    *((c, e) for c in ("C1", "D") for e in ("air", "seawater_cp", "free_corrosion")),
}
ENVIRONMENTS = ("air", "seawater_cp", "free_corrosion")
KNEE = {"air": 1.0e7, "seawater_cp": 1.0e6}
M2 = 5.0
REFERENCE_THICKNESS = 25.0  # mm, welded connections other than tubular joints


def curve(name: str, environment: str) -> tuple[float, float, float, float, float | None]:
    """(m1, log a1, m2, log a2, knee cycles or None for a single slope)."""
    m1, a1_air, a2, a1_cp, a_fc, _ = CURVES[name]
    if environment == "air":
        return m1, a1_air, M2, a2, KNEE["air"]
    if environment == "seawater_cp":
        return m1, a1_cp, M2, a2, KNEE["seawater_cp"]
    return 3.0, a_fc, 3.0, a_fc, None


def stress_at(cycles: float, m1: float, a1: float, m2: float, a2: float, knee: float | None) -> float:
    """Stress range (MPa) of the bilinear curve log N = log a - m log S at N cycles."""
    if knee is None or cycles <= knee:
        return 10.0 ** ((a1 - math.log10(cycles)) / m1)
    return 10.0 ** ((a2 - math.log10(cycles)) / m2)


def _formula(v, ctx):
    name, env = v["curve"], v["environment"]
    m1, a1, m2, a2, knee = curve(name, env)
    k = CURVES[name][5]
    if (name, env) not in CHECKED:
        ctx.warn(
            "not_compared_with_source",
            f"Curve {name} ({env}) has not been compared with DNV-RP-C203 or another public source yet; only its "
            "internal consistency was checked. Check it against your copy of the recommended practice.",
        )
    out = {
        "slope_1": m1,
        "log_a1": a1,
        "slope_2": m2,
        "log_a2": a2,
        "thickness_exponent": k,
        "stress_range_2e6": stress_at(2.0e6, m1, a1, m2, a2, knee),
    }
    if knee is not None:
        out["knee_cycles"] = knee
        out["stress_range_knee"] = stress_at(knee, m1, a1, m2, a2, knee)
        out["stress_range_1e7"] = stress_at(1.0e7, m1, a1, m2, a2, knee)
    else:
        ctx.warn("single_slope", "For free corrosion the curve has one slope (m = 3) and no fatigue limit.")
    n = v["cycles"]
    if n is not None:
        out["stress_range_at_n"] = stress_at(n, m1, a1, m2, a2, knee)
    t = v["thickness"]
    if t is not None:
        out["thickness_factor"] = max(1.0, (t / REFERENCE_THICKNESS) ** k)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="DNV-RP-C203 S-N curves",
        version="1.0.0",
        summary=(
            "Gives the constants of a DNV-RP-C203 S-N curve (B1 to W3) in air, in seawater with cathodic "
            "protection, or for free corrosion: slopes m1 and m2, log a1 and log a2, the knee at 10^7 cycles "
            "(air) or 10^6 cycles (cathodic protection), the thickness exponent k, and the stress range at two "
            "million cycles, at the knee and, if you give it, at a number of cycles. With a thickness it gives "
            "the thickness factor (t/25)^k. These are the data of a DNV fatigue check such as mechanical/W-601."
        ),
        keywords=(
            "DNV-RP-C203",
            "S-N curve",
            "offshore fatigue",
            "cathodic protection",
            "free corrosion",
            "log a",
            "thickness exponent",
            "疲劳",
            "S-N 曲线",
            "海洋结构",
        ),
        inputs=(
            Param(
                "curve",
                "DNV S-N curve. The curve follows from the detail category of the joint; choosing it is part "
                "of the design.",
                kind="choice",
                choices=tuple(CURVES),
            ),
            Param(
                "environment",
                "air: in air; seawater_cp: in seawater with cathodic protection; free_corrosion: in seawater "
                "without protection.",
                kind="choice",
                choices=ENVIRONMENTS,
            ),
            Param(
                "cycles",
                "Number of cycles at which the stress range is wanted. Optional.",
                symbol="N",
                required=False,
                hard_min=1.0e3,
                hard_max=1.0e10,
            ),
            Param(
                "thickness",
                "Plate thickness through which a crack would grow, for the thickness factor. Optional.",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("slope_1", "Slope m1 up to the knee.", "1", "m_1"),
            Output("log_a1", "log10 of the intercept a1 of the first segment (stress range in MPa).", "1", "log a_1"),
            Output("slope_2", "Slope m2 beyond the knee.", "1", "m_2"),
            Output("log_a2", "log10 of the intercept a2 of the second segment.", "1", "log a_2"),
            Output("thickness_exponent", "Thickness exponent k of the curve.", "1", "k"),
            Output("knee_cycles", "Number of cycles at the knee of the curve.", "1", "N_k"),
            Output("stress_range_knee", "Stress range at the knee (fatigue limit in air).", "MPa", "S_k"),
            Output("stress_range_2e6", "Stress range at 2·10^6 cycles.", "MPa", "S_{2e6}"),
            Output("stress_range_1e7", "Stress range at 10^7 cycles.", "MPa", "S_{1e7}"),
            Output("stress_range_at_n", "Stress range at N cycles.", "MPa", "S_N"),
            Output(
                "thickness_factor",
                "Factor on the stress range for the thickness: (t/25)^k, not below 1.",
                "1",
                "f_t",
            ),
        ),
        formulas=(
            "N <= N_k: log N = log a1 - m1 log S",
            "N > N_k: log N = log a2 - m2 log S, m2 = 5",
            "free corrosion: log N = log a - 3 log S",
            "f_t = (t / 25)^k for t > 25 mm",
        ),
        assumptions=(
            "Steel with yield strength up to about 500 MPa; welded details graded to the DNV detail categories.",
            "Reference thickness 25 mm for welded connections other than tubular joints.",
        ),
        limitations=(
            "Tubular joints (curve T, reference thickness 32 mm), bolts, high strength steel and improved "
            "welds are not covered.",
            "Values were compared with public sources for B1 and W3 in air and C1 and D in all environments; "
            "the calculation warns for the others.",
            "Editions differ in some values; this follows the 2021 edition as quoted by the public sources.",
        ),
        sources=(DNV,),
        related=("mechanical/W-601", "mechanical/W-23", "mechanical/W-604", "mechanical/W-606"),
        formula=_formula,
    )
)

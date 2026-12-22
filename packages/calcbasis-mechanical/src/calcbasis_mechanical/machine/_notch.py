"""Stress concentration at a shoulder fillet and at a groove of a round bar: finite element results and their interpolation."""

from __future__ import annotations

import math

from calcbasis import CalcError, Param, Source

from ._strength import optional

RADII = (0.01, 0.015, 0.02, 0.03, 0.05, 0.075, 0.1, 0.15, 0.2, 0.3, 0.5)  # r/d
DEPTHS = (0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0)  # (D - d)/(2·d)
# Largest elastic stress over the nominal stress in the bar of diameter d; one row per r/d, one column per depth.
FACTORS = {
    ("step", "tension"): (
        (1.8087, 2.1311, 2.7359, 3.3542, 4.0756, 5.0434, 5.5830, 5.8739),
        (1.6618, 1.9215, 2.4135, 2.9138, 3.5015, 4.2760, 4.7046, 4.9427),
        (1.5722, 1.7994, 2.2235, 2.6466, 3.1539, 3.8143, 4.1770, 4.3724),
        (1.4638, 1.6481, 1.9902, 2.3302, 2.7371, 3.2572, 3.5446, 3.6915),
        (1.3557, 1.5013, 1.7533, 2.0124, 2.3118, 2.6959, 2.8995, 3.0005),
        (1.2894, 1.4000, 1.6102, 1.8163, 2.0480, 2.3340, 2.4809, 2.5521),
        (1.2484, 1.3453, 1.5192, 1.6935, 1.8823, 2.1174, 2.2312, 2.2857),
        (1.1998, 1.2802, 1.4177, 1.5474, 1.6938, 1.8597, 1.9361, 1.9640),
        (1.1719, 1.2416, 1.3550, 1.4654, 1.5768, 1.7030, 1.7565, 1.7725),
        (1.1371, 1.1867, 1.2838, 1.3637, 1.4450, 1.5265, 1.5456, 1.5543),
        (1.1025, 1.1399, 1.2074, 1.2613, 1.3109, 1.3491, 1.3504, 1.3437),
    ),
    ("step", "bending"): (
        (1.7943, 2.1004, 2.6475, 3.1640, 3.6961, 4.2436, 4.4332, 4.4897),
        (1.6484, 1.8928, 2.3334, 2.7450, 3.1685, 3.5969, 3.7439, 3.7861),
        (1.5595, 1.7726, 2.1494, 2.4928, 2.8530, 3.2099, 3.3274, 3.3641),
        (1.4521, 1.6225, 1.9223, 2.1944, 2.4741, 2.7415, 2.8299, 2.8575),
        (1.3444, 1.4782, 1.6937, 1.8925, 2.0900, 2.2753, 2.3294, 2.3452),
        (1.2787, 1.3779, 1.5544, 1.7086, 1.8531, 1.9798, 2.0119, 2.0215),
        (1.2381, 1.3241, 1.4671, 1.5939, 1.7064, 1.8004, 1.8241, 1.8333),
        (1.1896, 1.2603, 1.3697, 1.4578, 1.5393, 1.5975, 1.6069, 1.6104),
        (1.1620, 1.2225, 1.3093, 1.3820, 1.4395, 1.4800, 1.4819, 1.4811),
        (1.1276, 1.1682, 1.2418, 1.2887, 1.3261, 1.3406, 1.3412, 1.3423),
        (1.0938, 1.1225, 1.1699, 1.1984, 1.2152, 1.2166, 1.2156, 1.2144),
    ),
    ("step", "torsion"): (
        (1.3958, 1.5507, 1.8336, 2.0969, 2.3560, 2.5890, 2.6561, 2.6720),
        (1.3198, 1.4431, 1.6669, 1.8767, 2.0870, 2.2786, 2.3345, 2.3477),
        (1.2749, 1.3801, 1.5676, 1.7445, 1.9223, 2.0872, 2.1350, 2.1462),
        (1.2216, 1.3044, 1.4521, 1.5880, 1.7250, 1.8534, 1.8915, 1.9003),
        (1.1682, 1.2307, 1.3372, 1.4327, 1.5275, 1.6159, 1.6416, 1.6478),
        (1.1352, 1.1836, 1.2653, 1.3368, 1.4050, 1.4666, 1.4848, 1.4890),
        (1.1153, 1.1564, 1.2233, 1.2803, 1.3331, 1.3796, 1.3930, 1.3959),
        (1.0935, 1.1234, 1.1739, 1.2148, 1.2510, 1.2799, 1.2881, 1.2897),
        (1.0797, 1.1040, 1.1452, 1.1767, 1.2034, 1.2233, 1.2284, 1.2297),
        (1.0626, 1.0821, 1.1107, 1.1322, 1.1501, 1.1607, 1.1633, 1.1635),
        (1.0439, 1.0589, 1.0785, 1.0903, 1.0984, 1.1028, 1.1039, 1.1040),
    ),
    ("groove", "tension"): (
        (2.3856, 2.9719, 4.0578, 5.0832, 6.1250, 7.1369, 7.5011, 7.6264),
        (2.1126, 2.5791, 3.4442, 4.2608, 5.0882, 5.8880, 6.1710, 6.2641),
        (1.9508, 2.3480, 3.0825, 3.7739, 4.4728, 5.1449, 5.3782, 5.4516),
        (1.7630, 2.0793, 2.6581, 3.2013, 3.7482, 4.2663, 4.4394, 4.4887),
        (1.5776, 1.8128, 2.2404, 2.6359, 3.0283, 3.3891, 3.4996, 3.5241),
        (1.4633, 1.6482, 1.9827, 2.2853, 2.5811, 2.8406, 2.9106, 2.9188),
        (1.3960, 1.5530, 1.8299, 2.0793, 2.3175, 2.5173, 2.5628, 2.5614),
        (1.3155, 1.4393, 1.6527, 1.8399, 2.0101, 2.1399, 2.1571, 2.1450),
        (1.2721, 1.3747, 1.5484, 1.6979, 1.8299, 1.9200, 1.9220, 1.9048),
        (1.2137, 1.2933, 1.4263, 1.5342, 1.6218, 1.6674, 1.6552, 1.6348),
        (1.1624, 1.2156, 1.3069, 1.3728, 1.4193, 1.4293, 1.4112, 1.3936),
    ),
    ("groove", "bending"): (
        (2.3456, 2.8792, 3.7888, 4.5385, 5.1755, 5.6370, 5.7372, 5.7534),
        (2.0769, 2.4981, 3.2154, 3.8042, 4.3003, 4.6536, 4.7268, 4.7371),
        (1.9177, 2.2741, 2.8776, 3.3701, 3.7818, 4.0705, 4.1273, 4.1341),
        (1.7330, 2.0137, 2.4818, 2.8604, 3.1731, 3.3843, 3.4218, 3.4246),
        (1.5508, 1.7557, 2.0929, 2.3588, 2.5716, 2.7056, 2.7241, 2.7232),
        (1.4385, 1.5966, 1.8537, 2.0494, 2.2011, 2.2871, 2.2944, 2.2916),
        (1.3724, 1.5047, 1.7124, 1.8686, 1.9847, 2.0440, 2.0453, 2.0416),
        (1.2936, 1.3954, 1.5493, 1.6601, 1.7353, 1.7655, 1.7611, 1.7569),
        (1.2511, 1.3334, 1.4540, 1.5377, 1.5914, 1.6072, 1.6007, 1.5966),
        (1.1942, 1.2558, 1.3435, 1.3988, 1.4289, 1.4305, 1.4233, 1.4200),
        (1.1437, 1.1824, 1.2373, 1.2655, 1.2768, 1.2713, 1.2661, 1.2641),
    ),
    ("groove", "torsion"): (
        (1.6473, 1.9098, 2.3907, 2.8353, 3.2694, 3.6536, 3.7625, 3.7879),
        (1.5173, 1.7218, 2.0911, 2.4317, 2.7654, 3.0619, 3.1462, 3.1659),
        (1.4415, 1.6123, 1.9178, 2.1972, 2.4711, 2.7149, 2.7844, 2.8007),
        (1.3531, 1.4857, 1.7185, 1.9271, 2.1305, 2.3117, 2.3635, 2.3756),
        (1.2656, 1.3621, 1.5258, 1.6678, 1.8026, 1.9216, 1.9555, 1.9635),
        (1.2114, 1.2857, 1.4089, 1.5118, 1.6059, 1.6872, 1.7101, 1.7155),
        (1.1796, 1.2410, 1.3411, 1.4219, 1.4940, 1.5539, 1.5705, 1.5744),
        (1.1422, 1.1890, 1.2627, 1.3192, 1.3672, 1.4043, 1.4141, 1.4164),
        (1.1203, 1.1586, 1.2168, 1.2604, 1.2953, 1.3209, 1.3271, 1.3286),
        (1.0946, 1.1229, 1.1645, 1.1934, 1.2149, 1.2291, 1.2322, 1.2328),
        (1.0699, 1.0881, 1.1140, 1.1304, 1.1413, 1.1471, 1.1482, 1.1484),
    ),
}
FE_MODEL = Source(
    title="Finite element analysis of a round bar with a shoulder fillet or a groove",
    license_status="own_derivation",
    note="Axisymmetric elements with six nodes, Poisson's ratio 0.3, 30 elements along the quarter circle; bending as the first "
    "harmonic around the bar. 88 shapes for each kind of notch. The interpolation meets 21 further shapes within 0.4 %, and a "
    "shallow half-round groove gives the known limits 3.06 (tension) and 2 (torsion) times the ratio of the sections.",
)


def _spline(x: list[float], y: list[float], at: float) -> float:
    """Natural cubic spline through the points."""
    n = len(x)
    h = [x[i + 1] - x[i] for i in range(n - 1)]
    slope = [(y[i + 1] - y[i]) / h[i] for i in range(n - 1)]
    upper, right = [0.0] * n, [0.0] * n
    for i in range(1, n - 1):
        pivot = 2.0 * (h[i - 1] + h[i]) - h[i - 1] * upper[i - 1]
        upper[i] = h[i] / pivot
        right[i] = (6.0 * (slope[i] - slope[i - 1]) - h[i - 1] * right[i - 1]) / pivot
    second = [0.0] * n
    for i in range(n - 2, 0, -1):
        second[i] = right[i] - upper[i] * second[i + 1]
    k = 0
    while k < n - 2 and at > x[k + 1]:
        k += 1
    a, b = x[k + 1] - at, at - x[k]
    curved = (second[k] * a**3 + second[k + 1] * b**3) / (6.0 * h[k])
    return curved + (y[k] / h[k] - second[k] * h[k] / 6.0) * a + (y[k + 1] / h[k] - second[k + 1] * h[k] / 6.0) * b


def factor(kind: str, case: str, radius: float, depth: float) -> float:
    """Stress concentration factor for r/d and (D - d)/(2·d) inside the range of the table."""
    across, along = [math.log(t) for t in DEPTHS], [math.log(r) for r in RADII]
    column = [_spline(across, [math.log(k - 1.0) for k in row], math.log(depth)) for row in FACTORS[kind, case]]
    return 1.0 + math.exp(_spline(along, column, math.log(radius)))


LOADS = (
    Param("axial_force", "Pull along the bar; negative for a push.", unit="kN", symbol="F", required=False),
    Param("bending_moment", "Bending moment at the notch.", unit="N*m", symbol="M", required=False, hard_min=0.0),
    Param("torque", "Torque at the notch.", unit="N*m", symbol="T", required=False, hard_min=0.0),
    optional("yield_strength", "Yield strength.", "MPa", "R_e"),
)


def notch(calc_id: str, v, ctx, kind: str) -> dict:
    """Factors, nominal and largest stresses of a shoulder ("step") or a groove."""
    d, big, r = v["small_diameter"], v["large_diameter"], v["notch_radius"]
    if big <= d:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the large diameter of {big:g} mm is not above the small one of {d:g} mm.",
            hint="Give the full diameter of the bar as large_diameter and the diameter at the notch as small_diameter.",
        )
    radius, depth = r / d, (big - d) / (2.0 * d)
    slack = 1e-9
    if not RADII[0] * (1.0 - slack) <= radius <= RADII[-1] * (1.0 + slack):
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: r/d is {radius:.4g}; the results cover {RADII[0]:g} to {RADII[-1]:g}.",
            hint="For a sharper corner use the fatigue notch factor of tests or fracture mechanics; for a larger radius there is "
            "hardly any stress concentration.",
        )
    if depth < DEPTHS[0] * (1.0 - slack):
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: D/d is {big / d:.4g}; the results start at {1.0 + 2.0 * DEPTHS[0]:g}.",
            hint="Such a small step is of the size of a surface defect; treat it as roughness.",
        )
    if depth > DEPTHS[-1] * (1.0 + slack):
        ctx.warn(
            "deep_notch", f"D/d is {big / d:.3g}. The factors for D/d = 3 are used; they hardly change beyond that."
        )
    radius = min(max(radius, RADII[0]), RADII[-1])
    depth = min(max(depth, DEPTHS[0]), DEPTHS[-1])
    pull, bend, twist = (factor(kind, case, radius, depth) for case in ("tension", "bending", "torsion"))
    out = {
        "tension_factor": pull,
        "bending_factor": bend,
        "torsion_factor": twist,
        "radius_ratio": r / d,
        "diameter_ratio": big / d,
    }
    direct = shear = 0.0
    if v["axial_force"] is not None:
        out["tension_stress"] = 4e3 * v["axial_force"] / (math.pi * d**2)
        out["tension_peak"] = pull * out["tension_stress"]
        direct += abs(out["tension_peak"])
    if v["bending_moment"] is not None:
        out["bending_stress"] = 32e3 * v["bending_moment"] / (math.pi * d**3)
        out["bending_peak"] = bend * out["bending_stress"]
        direct += out["bending_peak"]
    if v["torque"] is not None:
        out["torsion_stress"] = 16e3 * v["torque"] / (math.pi * d**3)
        out["torsion_peak"] = twist * out["torsion_stress"]
        shear = out["torsion_peak"]
    peak = math.sqrt(direct**2 + 3.0 * shear**2)
    if peak > 0.0:
        out["equivalent_peak"] = peak
        if v["yield_strength"] is not None:
            out["yield_safety"] = v["yield_strength"] / peak
            if peak > v["yield_strength"]:
                ctx.warn(
                    "yields_at_notch",
                    "The highest stress is above the yield strength. Under steady load a tough material yields a little at the "
                    "notch and carries on; under changing load check the fatigue strength.",
                )
    return out

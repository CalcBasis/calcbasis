"""mechanical/L-4301 — wind load on a rectangular building, National Building Code of Canada 2025, 4.1.7."""

from __future__ import annotations

from math import exp, log, pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._nbc_canada import CATEGORY, IMPORTANCE, LIMIT_STATE, SERVICE, nbc, warn_edition

CALC_ID = "mechanical/L-4301"
AIR = 1.2929  # kg/m³
# reference height (m), factor, exponent, least and largest value of C_e
STATIC = {"open": (10.0, 1.0, 0.2, 0.9, None), "rough": (12.0, 0.7, 0.3, 0.7, None)}
DYNAMIC = {"open": (10.0, 1.0, 0.28, 1.0, 2.5), "rough": (12.7, 0.5, 0.5, 0.5, 2.5)}
TURBULENCE = {"open": 0.08, "rough": 0.10}
HILLS = {  # speed-up factor, α, k upwind and k downwind (Table 4.1.7.4.)
    "ridge_2d": (2.2, 3.0, 1.5, 1.5),
    "escarpment_2d": (1.3, 2.5, 1.5, 4.0),
    "hill_3d": (1.6, 4.0, 1.5, 1.5),
}
OPENINGS = {"small_uniform": (-0.15, 0.0), "not_uniform": (-0.45, 0.30), "large_open": (-0.70, 0.70)}
DAMPING = {"steel": 0.01, "concrete": 0.02, "composite": 0.015}


def exposure_factor(curve, height: float) -> float:
    base, factor, power, low, high = curve
    value = max(factor * (height / base) ** power, low)
    return value if high is None else min(value, high)


def _kinks(curve) -> list[float]:
    base, factor, power, low, high = curve
    return [base * (x / factor) ** (1.0 / power) for x in (low, high) if x is not None]


def simpson(f, a: float, b: float, n: int = 200) -> float:
    h = (b - a) / n
    return h / 3.0 * (f(a) + f(b) + sum((4.0 if i % 2 else 2.0) * f(a + i * h) for i in range(1, n)))


def background_factor(height: float, width: float) -> float:
    """B of Figure 4.1.7.8. from its integral, with x = e^t − 1."""

    def integrand(t):
        x = exp(t) - 1.0
        return x / (1.0 + x * height / 457.0) / (1.0 + x * width / 122.0) / (1.0 + x * x) ** (4.0 / 3.0) * (1.0 + x)

    return 4.0 / 3.0 * simpson(integrand, 0.0, log(1.0 + 914.0 / height), 600)


def windward_leeward(ratio: float) -> tuple[float, float]:
    if ratio < 0.25:
        return 0.6, -0.3
    if ratio < 1.0:
        return 0.27 * (ratio + 2.0), -0.27 * (ratio + 0.88)
    return 0.8, -0.5


def _need(v, *names: str) -> None:
    for name in names:
        if v[name] is None:
            raise CalcError("missing_input", f"{CALC_ID}: {name} is missing for this choice.", hint="Give " + " and ".join(names) + ".")  # fmt: skip


def _topography(v, gust: float):
    """C_t as a function of the height above the ground."""
    if v["hill"] == "none":
        return lambda z: 1.0
    _need(v, "hill_height", "hill_half_length")
    rise, x = v["hill_height"], v["hill_distance"]
    length = max(v["hill_half_length"], 2.0 * rise)
    if rise / (2.0 * length) <= 0.1:
        return lambda z: 1.0
    peak, alpha, up, down = HILLS[v["hill"]]
    most = peak * rise / length * max(1.0 - abs(x) / ((up if x < 0.0 else down) * length), 0.0)

    def factor(z):
        speed_up = most * exp(-alpha * z / length)
        return (1.0 + speed_up / gust) * (1.0 + speed_up)

    return factor


def _gust(v, top_exposure: float, importance: float) -> dict:
    """C_g of 4.1.7.8.(4)."""
    _need(v, "natural_frequency")
    height, width = v["building_height"], v["width"]
    along = v["along_wind_frequency"] or v["natural_frequency"]
    if along < v["natural_frequency"]:
        raise CalcError("conflicting_inputs", f"{CALC_ID}: the along-wind frequency is below the lowest frequency.", hint="natural_frequency is the lowest one of the building.")  # fmt: skip
    damping = v["damping_ratio"] or DAMPING[v["structure"]]
    speed = sqrt(2.0 * importance * 1000.0 * v["reference_pressure"] / AIR * top_exposure)
    size = pi / 3.0 / (1.0 + 8.0 * along * height / (3.0 * speed)) / (1.0 + 10.0 * along * width / speed)
    x0 = 1220.0 * along / speed
    energy = x0**2 / (1.0 + x0**2) ** (4.0 / 3.0)
    background = background_factor(height, width)
    resonant = size * energy / damping
    variation = sqrt(TURBULENCE[v["terrain"]] / top_exposure * (background + resonant))
    rate = along * sqrt(size * energy / (size * energy + damping * background))
    if rate * 3600.0 < 10.0:
        raise CalcError("out_of_scope", f"{CALC_ID}: the frequency {along:.3g} Hz is too low for the peak factor of the code.", hint="Check natural_frequency; so soft a building needs a wind tunnel test.")  # fmt: skip
    root = sqrt(2.0 * log(rate * 3600.0))
    peak = root + 0.577 / root
    return {
        "gust_factor": 1.0 + peak * variation,
        "peak_factor": peak,
        "background_factor": background,
        "size_reduction_factor": size,
        "gust_energy_ratio": energy,
        "coefficient_of_variation": variation,
        "top_wind_speed": speed,
    }


def _classify(v, ctx) -> None:
    height, slender = v["building_height"], v["building_height"] / min(v["width"], v["depth"])
    f = v["natural_frequency"]
    if slender > 6.0 or (f is not None and f <= 0.25):
        ctx.warn(
            "wind_tunnel_required",
            "The building is very dynamically sensitive (frequency up to 0.25 Hz or, with human occupancy, height above 6 widths): 4.1.7.1 asks for the wind tunnel procedure.",
        )
    elif v["procedure"] == "static" and (height > 60.0 or slender > 4.0 or (f is not None and f < 1.0)):
        ctx.warn(
            "dynamic_procedure_required",
            "The building is dynamically sensitive (frequency below 1 Hz, height above 60 m or above 4 widths): 4.1.7.1 asks for the dynamic or the wind tunnel procedure.",
        )


def _formula(v, ctx):
    height, width, depth = v["building_height"], v["width"], v["depth"]
    importance = SERVICE if v["limit_state"] == "serviceability" else IMPORTANCE[v["importance_category"]]
    dynamic = v["procedure"] == "dynamic"
    curve = (DYNAMIC if dynamic else STATIC)[v["terrain"]]
    _classify(v, ctx)
    details = _gust(v, exposure_factor(curve, height), importance) if dynamic else {"gust_factor": 2.0}
    gust = details["gust_factor"]
    topography = _topography(v, gust)
    low = height <= 20.0 and height < min(width, depth)
    single = max(height, 6.0) if low else None  # reference height of 4.1.7.3.(6)(a)
    base = importance * v["reference_pressure"]

    def velocity(z):
        h = single or z
        return base * exposure_factor(curve, h) * topography(h)

    cpw, cpl = windward_leeward(height / depth)
    leeward = velocity(height / 2.0) * gust * cpl
    top = velocity(height)
    points = [0.0, *sorted(z for z in _kinks(curve) if 0.0 < z < height), height]

    def total(arm: int) -> float:
        windward = sum(
            simpson(lambda z: velocity(z) * z**arm, a, b) for a, b in zip(points[:-1], points[1:], strict=True)
        )
        return width * (windward * gust * cpw - leeward * height ** (arm + 1) / (arm + 1))

    opening = v["opening_height"]
    if opening is not None and opening > height:
        raise CalcError("invalid_value", f"{CALC_ID}: opening_height is above the building.", hint="It is the mid-height of the opening above the ground.")  # fmt: skip
    inside = opening if opening is not None and height > 20.0 else max(height / 2.0, 6.0)
    internal_gust = 2.0
    if v["internal_volume"] is not None or v["opening_area"] is not None:
        _need(v, "internal_volume", "opening_area")
        internal_gust = 1.0 + 1.0 / sqrt(1.0 + v["internal_volume"] / (6950.0 * v["opening_area"]))
    internal = base * exposure_factor(curve, inside) * topography(inside) * internal_gust
    cpi = OPENINGS[v["openings"]]
    shear = total(0)
    warn_edition(ctx)
    level = v["height"] if v["height"] is not None else height
    if level > height:
        raise CalcError("invalid_value", f"{CALC_ID}: height is above the building.", hint="height is the point on the windward wall.")  # fmt: skip
    out = {
        "base_shear": shear,
        "base_moment": total(1),
        "windward_pressure": velocity(level) * gust * cpw,
        "leeward_pressure": leeward,
        "side_pressure": -0.7 * gust * top,
        "roof_pressure": -1.0 * gust * top,
        "internal_pressure": internal * cpi[1],
        "internal_suction": internal * cpi[0],
        "windward_coefficient": cpw,
        "leeward_coefficient": cpl,
        "exposure_factor": exposure_factor(curve, single or level),
        "topographic_factor": topography(single or level),
        "internal_gust_factor": internal_gust,
        "importance_factor": importance,
        **details,
    }
    if height < depth:
        out["roof_pressure_far"] = -0.5 * gust * top
    return out


def _optional(name: str, text: str, symbol: str, unit: str = "m", **more) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, required=False, hard_min=0.0, hard_min_exclusive=True, **more)


register(
    Calculation(
        id=CALC_ID,
        name="Wind load on a building (NBC Canada 2025)",
        version="1.0.0",
        summary="Wind pressures, base shear and overturning moment of a rectangular building in Canada by the static or the dynamic procedure of the National Building Code 2025, with exposure, gust, topographic and internal pressure factors.",
        keywords=(
            "NBCC 2025 wind load",
            "National Building Code of Canada wind",
            "p = Iw q Ce Ct Cg Cp",
            "static procedure wind Canada",
            "dynamic procedure gust effect factor Cg",
            "background turbulence factor B",
            "exposure factor Ce",
            "加拿大规范风荷载",
            "加拿大风荷载",
            "阵风影响系数 Cg",
        ),
        inputs=(
            Param(
                "reference_pressure",
                "1-in-500-year hourly wind pressure q of the place, from Table C-2 of the code.",
                unit="kPa",
                symbol="q",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=3.0,
            ),
            Param(
                "building_height",
                "Height of the building, with a flat roof.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=400.0,
            ),  # fmt: skip
            Param("width", "Width across the wind.", unit="m", symbol="w", hard_min=0.0, hard_min_exclusive=True),
            Param("depth", "Depth along the wind.", unit="m", symbol="D", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "terrain",
                "Terrain upwind: open, or rough (suburban, urban or wooded for at least 1 km or 20 building heights).",
                kind="choice",
                choices=("open", "rough"),
            ),
            Param(
                "procedure",
                "Procedure: static, or dynamic for buildings that respond to gusts.",
                kind="choice",
                choices=("static", "dynamic"),
                default="static",
                default_reason="Stiff buildings up to 60 m.",
            ),
            CATEGORY,
            LIMIT_STATE,
            _optional("natural_frequency", "Lowest natural frequency; needed for the dynamic procedure.", "f_n", "Hz"),
            _optional(
                "along_wind_frequency",
                "Natural frequency in the wind direction, if it is not the lowest.",
                "f_nD",
                "Hz",
            ),  # fmt: skip
            Param(
                "structure",
                "Structure, for the damping ratio of the code: 0.01 steel, 0.02 concrete, 0.015 composite.",
                kind="choice",
                choices=tuple(DAMPING),
                default="steel",
                default_reason="Least damping, safe side.",
            ),
            _optional("damping_ratio", "Damping ratio, if known.", "β", "1", hard_max=0.2),
            Param(
                "openings",
                "Openings: small and even (below 0.1 % of the surface); not uniform, or large but closed in storms; large ones that stay open.",
                kind="choice",
                choices=tuple(OPENINGS),
                default="not_uniform",
                default_reason="Usual buildings.",
            ),
            _optional("opening_height", "Mid-height of a dominant opening, for buildings above 20 m.", "h_o"),
            _optional(
                "internal_volume",
                "Volume of a single large hall without partitions, to reduce the internal gust factor.",
                "V_0",
                "m^3",
            ),  # fmt: skip
            _optional("opening_area", "Total area of the openings of that hall.", "A", "m^2"),
            Param(
                "hill",
                "Hill or escarpment under the building.",
                kind="choice",
                choices=("none", *HILLS),
                default="none",
                default_reason="Level ground.",
            ),
            _optional("hill_height", "Height of the hill or escarpment.", "H_h"),
            _optional("hill_half_length", "Distance upwind from the peak to half the height.", "L_h"),
            Param(
                "hill_distance",
                "Distance of the building from the peak, negative on the upwind side.",
                unit="m",
                symbol="x",
                default=0.0,
                default_reason="At the peak.",
            ),
            _optional("height", "Height of a point on the windward wall. Left out, the top.", "z"),
        ),
        outputs=(
            Output("base_shear", "Wind force on the building along the wind.", "kN", "F"),
            Output("base_moment", "Overturning moment at the ground.", "kN*m", "M"),
            Output("windward_pressure", "Pressure on the windward wall at the chosen height.", "kPa", "p_w"),
            Output("leeward_pressure", "Pressure on the leeward wall.", "kPa", "p_l"),
            Output("side_pressure", "Pressure on the walls parallel to the wind.", "kPa", "p_s"),
            Output("roof_pressure", "Pressure on the roof, up to H from the upwind edge.", "kPa", "p_r"),
            Output("roof_pressure_far", "Pressure on the roof beyond H, where H is below D.", "kPa", "p_r2"),
            Output("internal_pressure", "Largest internal pressure.", "kPa", "p_i+"),
            Output("internal_suction", "Largest internal suction.", "kPa", "p_i-"),
            Output("gust_factor", "Gust effect factor.", "1", "C_g"),
            Output("exposure_factor", "Exposure factor at the chosen height.", "1", "C_e"),
            Output("topographic_factor", "Topographic factor at the chosen height.", "1", "C_t"),
            Output("windward_coefficient", "External pressure coefficient of the windward wall.", "1", "C_pw"),
            Output("leeward_coefficient", "External pressure coefficient of the leeward wall.", "1", "C_pl"),
            Output("importance_factor", "Importance factor.", "1", "I_W"),
            Output("internal_gust_factor", "Internal gust effect factor.", "1", "C_gi", True),
            Output("peak_factor", "Peak factor of the dynamic procedure.", "1", "g_p", True),
            Output("background_factor", "Background turbulence factor.", "1", "B", True),
            Output("size_reduction_factor", "Size reduction factor.", "1", "s", True),
            Output("gust_energy_ratio", "Gust energy ratio.", "1", "F_g", True),
            Output("coefficient_of_variation", "Coefficient of variation of the response.", "1", "σ/μ", True),
            Output("top_wind_speed", "Mean wind speed at the top.", "m/s", "V_H", True),
        ),
        formulas=(
            "p = I_W q C_e C_t C_g C_p, p_i = I_W q C_ei C_t C_gi C_pi",
            "static: C_e = (h/10)^0.2 ≥ 0.9 (open), 0.7 (h/12)^0.3 ≥ 0.7 (rough), C_g = 2.0",
            "dynamic: C_e = (h/10)^0.28, 1.0 to 2.5 (open), 0.5 (h/12.7)^0.5, 0.5 to 2.5 (rough)",
            "C_g = 1 + g_p σ/μ, σ/μ = √[(K/C_eH) (B + s F_g/β)], g_p = √(2 ln νT) + 0.577/√(2 ln νT)",
            "s = (π/3) / [(1 + 8 f_nD H/(3 V_H)) (1 + 10 f_nD w/V_H)], F_g = x_0²/(1 + x_0²)^(4/3), x_0 = 1220 f_nD/V_H",
            "ν = f_nD √[s F_g/(s F_g + β B)], V_H = √(2 I_W q C_eH/ρ), T = 3600 s",
            "C_t = (1 + ΔS/C_g) (1 + ΔS), ΔS = ΔS_max (1 − |x|/(k L_h)) exp(−α z/L_h)",
            "F = w ∫ (p_w − p_l) dz, M = w ∫ (p_w − p_l) z dz",
        ),
        assumptions=(
            "Rectangular plan, constant width and a flat roof, so the mid-height of the roof is H.",
            "Buildings up to 20 m and lower than the smaller plan dimension use one height, H but at least 6 m, for all surfaces. Others use z on the windward wall, H/2 on the leeward wall and H on the side walls and the roof.",
            "The background turbulence factor B is integrated from the expression printed in Figure 4.1.7.8.",
            "In the dynamic procedure the internal pressure uses the same exposure curve as the external one.",
        ),
        limitations=(
            "The combined coefficients C_p·C_g for low buildings and for cladding (4.1.7.6) are in mechanical/L-4311 and L-4312.",
            "The partial loading cases of 4.1.7.9 have to be formed from these pressures.",
            "Terrain that changes near the building needs an interpolation between open and rough.",
            "The place values q are not included; the 1-in-50-year values of older editions are lower and need other load factors.",
        ),
        sources=(
            nbc(
                "4.1.7.1 to 4.1.7.5, 4.1.7.7, 4.1.7.8, Notes A-4.1.7.5.(2) and (3)",
                "Procedures, exposure, gust, topographic and pressure coefficients.",
            ),  # fmt: skip
        ),
        related=(
            "mechanical/L-5211",
            "mechanical/L-4311",
            "mechanical/L-4312",
            "mechanical/L-4303",
            "mechanical/L-3005",
        ),
        formula=_formula,
    )
)

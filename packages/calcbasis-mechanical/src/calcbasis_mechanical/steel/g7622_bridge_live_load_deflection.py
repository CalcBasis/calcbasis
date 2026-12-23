"""mechanical/G-7622 — optional live load deflection check of a steel girder bridge, AASHTO LRFD 2.5.2.6.2 after design example 1 of the FHWA handbook."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7622"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

_KIP, _FT = 4.4482216152605, 0.3048
_TRUCK = ((8.0 * _KIP, 0.0), (32.0 * _KIP, 14.0 * _FT), (32.0 * _KIP, 28.0 * _FT))
_LANE = 0.64 * _KIP / _FT
_PRESENCE = {1: 1.2, 2: 1.0, 3: 0.85}


def _truck_deflection(span):
    """Largest mid-span deflection times EI for the truck, kN·m³. The influence line is concave, so each group of
    axles on the span has one best place, found by halving on the slope."""

    def line(x):
        near = min(x, span - x)
        return near * (3.0 * span**2 - 4.0 * near**2) / 48.0

    def slope(x):
        near = min(x, span - x)
        return (3.0 * span**2 - 12.0 * near**2) / 48.0 * (1.0 if x < 0.5 * span else -1.0)

    best = 0.0
    for first in range(3):
        for last in range(first, 3):
            group = [(p, o - _TRUCK[first][1]) for p, o in _TRUCK[first : last + 1]]
            low, high = 0.0, span - group[-1][1]
            if high < 0.0:
                continue
            for _ in range(80):
                middle = 0.5 * (low + high)
                if sum(p * slope(middle + o) for p, o in group) > 0.0:
                    low = middle
                else:
                    high = middle
            best = max(best, sum(p * line(low + o) for p, o in group))
    return best


def _formula(v, ctx):
    span = v["span"]
    truck, lane = v["truck_deflection"], v["lane_deflection"]
    out = {}
    if truck is None and lane is None:
        inertia, lanes, girders = v["girder_inertia"], v["lanes"], v["girders"]
        if inertia is None or lanes is None or girders is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a simple span needs girder_inertia, lanes and girders. No result is returned.",
                hint="Enter them, or enter truck_deflection and lane_deflection from an analysis.",
            )
        presence = v["presence_factor"] or _PRESENCE.get(int(lanes), 0.65)
        share = presence * lanes / girders
        rigidity = v["elastic_modulus"] * inertia * 1e-5  # kN·m²
        truck = share * (1.0 + v["dynamic_allowance"]) * _truck_deflection(span) / rigidity * 1000.0
        lane = share * 5.0 * _LANE * span**4 / (384.0 * rigidity) * 1000.0
        out["distribution_factor"] = share
    elif truck is None or lane is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: both truck_deflection and lane_deflection are needed. No result is returned.",
            hint="Enter the deflection of the truck with impact and that of the lane load.",
        )
    combined = lane + 0.25 * truck
    limit = span * 1000.0 / v["limit_divisor"]
    deflection = max(truck, combined)
    if deflection > limit:
        ctx.warn("limit", "The deflection is above the optional limit.")
    return out | {
        "deflection": deflection,
        "deflection_limit": limit,
        "deflection_ratio": deflection / limit,
        "truck_only": truck,
        "lane_and_truck": combined,
        "lane_only": lane,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Live load deflection of a steel girder bridge: truck, or lane plus 25 % truck (AASHTO LRFD)",
        version="1.0.0",
        summary="Live load deflection of a girder bridge for the optional check against span/800: the design truck alone, or the lane load with a quarter of the truck. Simple spans from the stiffness, continuous spans from given deflections.",
        keywords=(
            "AASHTO 2.5.2.6.2 live load deflection L/800",
            "bridge girder deflection HL-93 truck",
            "25 percent truck plus lane load deflection",
            "deflection distribution factor lanes over girders",
            "optional deflection criteria highway bridge",
            "桥梁 活载挠度 L/800 AASHTO",
            "钢桥 主梁 活载 挠度 验算",
            "车道荷载 25% 卡车 挠度",
        ),
        inputs=(
            Param("span", "Span.", unit="m", symbol="L", **_POS),
            Param(
                "girder_inertia",
                "Short-term composite moment of inertia per girder: that of the whole cross-section over the number of girders. Simple span only.",
                unit="cm^4",
                symbol="I",
                required=False,
                **_POS,
            ),
            Param(
                "lanes",
                "Number of design lanes. Simple span only.",
                unit="1",
                symbol="N_L",
                required=False,
                whole=True,
                hard_min=1.0,
                hard_max=12.0,
            ),
            Param(
                "girders",
                "Number of girders. Simple span only.",
                unit="1",
                symbol="N_b",
                required=False,
                whole=True,
                hard_min=1.0,
                hard_max=30.0,
            ),
            Param(
                "truck_deflection",
                "Deflection of a girder by the truck with impact, from an analysis with the distribution factor below.",
                unit="mm",
                symbol="Δ_t",
                required=False,
                **_POS,
            ),
            Param(
                "lane_deflection",
                "Deflection of the same girder by the lane load.",
                unit="mm",
                symbol="Δ_l",
                required=False,
                **_POS,
            ),
            Param(
                "presence_factor",
                "Multiple presence factor. Left out: 1.2, 1.0, 0.85 or 0.65 for one, two, three or more lanes.",
                unit="1",
                symbol="m",
                required=False,
                **_POS,
            ),
            Param(
                "dynamic_allowance",
                "Dynamic load allowance on the truck.",
                unit="1",
                symbol="IM",
                default=0.33,
                default_reason="AASHTO value for this check.",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "limit_divisor",
                "Divisor of the deflection limit.",
                unit="1",
                symbol="n_Δ",
                default=800.0,
                default_reason="Suggested limit for vehicular load.",
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=200000.0,
                default_reason="Steel, 29,000 ksi rounded.",
                **_POS,
            ),
        ),
        outputs=(
            Output("deflection", "Governing live load deflection.", "mm", "Δ"),
            Output("deflection_limit", "Suggested limit.", "mm", "Δ_lim"),
            Output("deflection_ratio", "Deflection over the limit.", "1", "Δ/Δ_lim"),
            Output("truck_only", "Deflection by the truck alone.", "mm", "Δ_1"),
            Output("lane_and_truck", "Deflection by the lane load and a quarter of the truck.", "mm", "Δ_2"),
            Output("lane_only", "Deflection by the lane load alone.", "mm", "Δ_L", intermediate=True),
            Output("distribution_factor", "Share of a lane carried by one girder.", "1", "DF", intermediate=True),
        ),
        formulas=(
            "DF = m·N_L/N_b, m = 1.2, 1.0, 0.85, 0.65 for 1, 2, 3, more lanes",
            "Δ_1 = DF·(1 + IM)·ΣP_i·a_i·(3L² − 4a_i²)/(48·E·I), largest for any truck position",
            "a_i = distance from axle i to the nearer support",
            "Δ_2 = DF·5·w·L⁴/(384·E·I) + 0.25·Δ_1",
            "Δ = max(Δ_1, Δ_2) ≤ Δ_lim = L/800",
        ),
        assumptions=(
            "Load factor 1.0 (Service I). The truck has axles of 35.6, 142.3 and 142.3 kN at 4.27 m, and the lane load is 9.34 kN/m.",
            "All lanes are loaded and all girders deflect equally, so the bridge is straight or nearly so.",
            "The deflection is taken at mid-span of a simple span with constant stiffness.",
        ),
        limitations=(
            "The check is optional in AASHTO LRFD. The owner decides on the limit, and a stricter one may apply with sidewalks.",
            "For continuous spans take both deflections from an analysis, with the factor DF in them.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa(
                "i_girder",
                "6.2.2, 7.2.1.4, 8.2 and 10.2.2.1",
                "The example gives 0.91 in for the truck and 0.60 in for the lane load in the end span, 0.83 in for the second case, and a limit of 2.10 in.",
            ),
            fhwa("analysis", "2.4", "Presence factors."),
        ),
        related=(
            "mechanical/G-7613",
            "mechanical/G-7611",
            "mechanical/G-7194",
        ),
        formula=_formula,
    )
)

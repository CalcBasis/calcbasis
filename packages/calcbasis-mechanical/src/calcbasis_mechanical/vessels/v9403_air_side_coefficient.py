"""mechanical/V-9403 — air-side film coefficient of a bank of high-fin tubes (Briggs and Young)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .v9402_fin_efficiency import schmidt_annular

CALC_ID = "mechanical/V-9403"

BRIGGS_YOUNG = Source(
    title="Briggs, D. E., and Young, E. H., Convection heat transfer and pressure drop of air flowing across "
    "triangular pitch banks of finned tubes, Chemical Engineering Progress Symposium Series 59(41) (1963), 1-10",
    license_status="method_cited",
    note="Nu = 0.134·Re^0.681·Pr^(1/3)·(s/h_f)^0.2·(s/t_f)^0.1134, with Nu and Re on the root diameter of the "
    "tube, the velocity in the smallest flow area, the gap s between fins, the fin height h_f and the fin "
    "thickness t_f. The paper was not read; the equation is as coded in the open-source ht library "
    "(C. Bell, h_Briggs_Young), which states the range 1000 < Re < 8000 (other texts quote up to 18 000). "
    "The geometry (surface per bare tube surface, smallest flow area through the transverse or the diagonal "
    "gaps, with the fins as blockage) follows the definitions of the fluids library class "
    "AirCooledExchanger. With ht's documented example bundle (25.4 mm tubes, 15.9 mm fins of 0.406 mm at "
    "2.309 mm pitch, 60.33 mm transverse pitch, aluminium fins) this calculation gives a bare-tube-basis "
    "coefficient within 3 % of ht's 1422.9 W/(m²·K); the difference is the fin efficiency, here by Schmidt's "
    "approximation (mechanical/V-9402), there by Bessel functions.",
)


def bank_geometry(v, calc_id: str) -> dict:
    """Surface ratio, contraction ratio and maximum velocity of a staggered bank of round high-fin tubes."""
    d, h_f, t_f, p_f = v["root_diameter"], v["fin_height"], v["fin_thickness"], v["fin_pitch"]
    p_t, p_l = v["transverse_pitch"], v["longitudinal_pitch"]
    if t_f >= p_f:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the fin thickness {t_f:g} mm is not below the fin pitch {p_f:g} mm.",
            hint="The fin pitch is the distance from fin to fin, 25.4 mm divided by the fins per inch.",
        )
    d_f = d + 2.0 * h_f
    if p_t <= d_f:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the transverse pitch {p_t:g} mm does not clear the fin diameter {d_f:g} mm.",
            hint="Check the pitch and the fin height.",
        )
    if math.hypot(p_l, p_t / 2.0) <= d_f:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the fins of neighbouring rows would touch (diagonal pitch "
            f"{math.hypot(p_l, p_t / 2.0):.4g} mm, fin diameter {d_f:g} mm).",
            hint="Check the longitudinal pitch: 0.866 of the transverse pitch for an equilateral layout.",
        )
    blocked = d + 2.0 * h_f * t_f / p_f  # width blocked per tube, fins smeared over the length
    normal = p_t - blocked
    diagonal = 2.0 * (math.hypot(p_l, p_t / 2.0) - blocked)
    opening = min(normal, diagonal)
    if opening <= 0.0:
        raise CalcError("invalid_value", f"{calc_id}: the tubes leave no flow area.", hint="Check the two pitches.")
    contraction = opening / p_t
    fin_area = (2.0 * math.pi / 4.0 * (d_f**2 - d**2) + math.pi * d_f * t_f) / p_f  # per unit length
    showing = math.pi * d * (1.0 - t_f / p_f)
    bare = math.pi * d
    v_max = v["face_velocity"] / contraction
    reynolds = v["air_density"] * v_max * d / 1e3 / (v["air_viscosity"] / 1e3)
    return {
        "fin_diameter": d_f,
        "gap": p_f - t_f,
        "contraction": contraction,
        "fin_area": fin_area,
        "showing": showing,
        "area_ratio": (fin_area + showing) / bare,
        "v_max": v_max,
        "reynolds": reynolds,
    }


def _positive(name, text, unit, symbol, **kw):
    return Param(name, text, unit=unit, symbol=symbol, hard_min=0.0, hard_min_exclusive=True, **kw)


GEOMETRY_INPUTS = (
    _positive(
        "face_velocity",
        "Air velocity approaching the bundle, on the face area (typically 2.5 to 4 m/s for air coolers).",
        "m/s",
        "V_f",
    ),
    _positive("root_diameter", "Outside diameter of the tube at the root of the fins.", "mm", "d_r"),
    _positive("fin_height", "Height of the fins above the root.", "mm", "h_f"),
    _positive("fin_thickness", "Mean thickness of a fin.", "mm", "t_f"),
    _positive("fin_pitch", "Distance from fin to fin (25.4 mm over the fins per inch).", "mm", "p_f"),
    _positive("transverse_pitch", "Tube pitch across the air flow.", "mm", "P_t"),
    _positive(
        "longitudinal_pitch",
        "Distance between tube rows along the air flow (0.866 of the transverse pitch for an equilateral "
        "triangular layout).",
        "mm",
        "P_l",
    ),
    _positive("air_density", "Density of the air at its mean temperature.", "kg/m**3", "ρ"),
    _positive("air_viscosity", "Dynamic viscosity of the air (about 0.0185 mPa·s at 30 °C).", "mPa*s", "μ"),
)


def _formula(v, ctx):
    geo = bank_geometry(v, CALC_ID)
    k, cp = v["air_conductivity"], v["air_specific_heat"]
    prandtl = cp * v["air_viscosity"] / 1e3 / k
    s = geo["gap"]
    nu = 0.134 * geo["reynolds"] ** 0.681 * prandtl ** (1.0 / 3.0) * (s / v["fin_height"]) ** 0.2
    nu *= (s / v["fin_thickness"]) ** 0.1134
    h = nu * k / (v["root_diameter"] / 1e3)
    out = {
        "heat_transfer_coefficient": h,
        "nusselt_number": nu,
        "reynolds_number": geo["reynolds"],
        "maximum_velocity": geo["v_max"],
        "area_ratio": geo["area_ratio"],
        "prandtl_number": prandtl,
    }
    if not 1000.0 <= geo["reynolds"] <= 18000.0:
        ctx.warn(
            "outside_correlation_range",
            f"Re = {geo['reynolds']:.4g} is outside about 1000 to 18 000, the range of the data.",
        )
    k_fin = v["fin_conductivity"]
    if k_fin is not None:
        eta, _, _ = schmidt_annular(
            h,
            k_fin,
            v["fin_thickness"] / 1e3,
            v["root_diameter"] / 2e3,
            geo["fin_diameter"] / 2e3 - v["fin_thickness"] / 2e3,
        )
        total = geo["fin_area"] + geo["showing"]
        out["fin_efficiency"] = eta
        out["bare_tube_coefficient"] = h * (eta * geo["fin_area"] + geo["showing"]) / total * geo["area_ratio"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Air-side film coefficient of high-fin tube banks (Briggs-Young)",
        version="1.0.0",
        summary=(
            "Air-side heat transfer coefficient of a staggered bank of round tubes with high circular fins, "
            "as in air-cooled heat exchangers, by the Briggs-Young correlation, with the surface ratio and, "
            "when the fin conductivity is given, the fin efficiency and the coefficient referred to the "
            "bare tube surface."
        ),
        keywords=(
            "air cooler",
            "air cooled heat exchanger",
            "finned tube bank",
            "air side coefficient",
            "Briggs Young",
            "high fin tubes",
            "fin fan cooler",
            "空冷器",
            "空气侧膜系数",
            "翅片管束",
            "高翅片管",
            "空冷器传热系数",
        ),
        inputs=(
            *GEOMETRY_INPUTS,
            _positive("air_conductivity", "Thermal conductivity of the air (about 0.026 W/(m·K)).", "W/(m*K)", "k"),
            _positive("air_specific_heat", "Specific heat of the air (about 1007 J/(kg·K)).", "J/(kg*K)", "c_p"),
            _positive(
                "fin_conductivity",
                "Thermal conductivity of the fins (optional; aluminium about 200 W/(m·K)). Gives the fin "
                "efficiency and the coefficient on the bare tube surface.",
                "W/(m*K)",
                "k_f",
                required=False,
            ),
        ),
        outputs=(
            Output("heat_transfer_coefficient", "Air film coefficient on the finned surface.", "W/(m**2*K)", "h"),
            Output(
                "bare_tube_coefficient",
                "Effective coefficient referred to the bare tube surface, with fin efficiency.",
                "W/(m**2*K)",
                "h_o",
            ),
            Output("fin_efficiency", "Fin efficiency (Schmidt).", "", "η_f"),
            Output("area_ratio", "Finned surface over bare tube surface.", "", "A/A_o"),
            Output("maximum_velocity", "Air velocity in the smallest flow area.", "m/s", "V_max"),
            Output("reynolds_number", "Reynolds number ρ·V_max·d_r/μ.", "", "Re"),
            Output("nusselt_number", "Nusselt number h·d_r/k.", "", "Nu", intermediate=True),
            Output("prandtl_number", "Prandtl number of the air.", "", "Pr", intermediate=True),
        ),
        formulas=(
            "V_max = V_f·P_t/min[P_t − d_r − 2·h_f·t_f/p_f,  2·(√(P_l² + P_t²/4) − d_r − 2·h_f·t_f/p_f)]",
            "Nu = 0.134·Re^0.681·Pr^(1/3)·(s/h_f)^0.2·(s/t_f)^0.1134;  s = p_f − t_f",
            "h = Nu·k/d_r",
            "h_o = h·(η_f·A_f + A_r)/A_o",
        ),
        assumptions=(
            "Staggered (triangular) bank of round tubes with plain circular fins, four or more rows deep.",
            "Air properties at the mean air temperature; perfect contact between fin and tube.",
        ),
        limitations=(
            "Not for in-line banks, serrated or plate fins, or fewer than about four rows (the coefficient "
            "is then lower).",
            "Bond resistance between fin and tube, which matters for tension-wound fins at high temperature, "
            "is not included.",
        ),
        sources=(BRIGGS_YOUNG,),
        related=("mechanical/V-9404", "mechanical/V-9402", "mechanical/V-8504"),
        formula=_formula,
    )
)

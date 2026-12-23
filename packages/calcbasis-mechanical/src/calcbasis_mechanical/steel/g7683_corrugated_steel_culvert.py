"""mechanical/G-7683 — wall of a buried corrugated steel pipe, after FHWA-IP-83-6, Appendix A."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7683"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

# Greatest flexibility factor in mm/N, from in/lb
_FLEXIBILITY = {
    name: value * 25.4 / 4.4482216152605
    for name, value in (("pipe_13mm", 0.043), ("pipe_25mm", 0.033), ("plate_pipe", 0.020), ("plate_arch", 0.030))
}


def _formula(v, ctx):
    span, area, radius = v["span"] * 1000.0, v["wall_area"], v["gyration_radius"]
    fy, fu, modulus = v["yield_strength"], v["tensile_strength"], v["elastic_modulus"]
    bend = 2000.0 * v["top_radius"] if v["top_radius"] is not None else span
    thrust = v["pressure"] * v["span"] / 2.0
    service = v["method"] == "service_load"
    factor = 1.0 if v["seam"] == "helical" and v["corrugation"].startswith("pipe") else 0.67
    slender = 0.22 * bend / radius
    if slender < sqrt(24.0 * modulus / fu):
        critical = fu - (fu * slender) ** 2 / (48.0 * modulus)
    else:
        critical = 12.0 * modulus / slender**2
    stress = min(fy, critical) / 2.0 if service else factor * min(fy, critical)
    needed = thrust / stress * 1000.0
    flexibility = bend**2 / (modulus * v["wall_inertia"])
    limit = _FLEXIBILITY[v["corrugation"]]
    cover = max(v["span"] / 8.0, 0.305)
    out = {
        "thrust": thrust,
        "area_needed": needed,
        "area_use": needed / area,
        "wall_stress": thrust * 1000.0 / area,
        "allowable_stress": stress,
        "buckling_stress": critical,
        "flexibility_factor": flexibility,
        "flexibility_use": flexibility / limit,
        "least_cover": cover,
        "least_spacing": 0.610 if v["span"] <= 1.219 else min(v["span"] / 2.0, 0.914),
    }
    if needed > area:
        ctx.warn("wall_too_thin", "The wall area is too small for the thrust. Use a thicker wall.")
    if flexibility > limit:
        ctx.warn(
            "too_flexible",
            "The flexibility factor is above the limit for handling and backfilling. Use a deeper or thicker corrugation.",
        )
    if critical < fy:
        ctx.warn("buckling_governs", "Buckling of the wall governs, not yield.")
    if v["seam"] == "longitudinal":
        seam = thrust * 3.0 if service else thrust / factor
        out["seam_strength_needed"] = seam
        if v["seam_strength"] is None:
            ctx.warn("seam_not_checked", "Compare the needed seam strength with the tested strength of the seam.")
        else:
            out["seam_use"] = seam / v["seam_strength"]
            if seam > v["seam_strength"]:
                ctx.warn("seam_too_weak", "The longitudinal seam is weaker than needed.")
    if v["cover"] is not None and v["cover"] < cover:
        ctx.warn("cover_too_small", "The cover is below one eighth of the span or below 305 mm.")
    if v["corner_radius"] is not None:
        out["corner_pressure"] = thrust / v["corner_radius"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Buried corrugated steel pipe or culvert: wall, buckling, seam and flexibility",
        version="1.0.0",
        summary="Wall thrust of a buried corrugated steel pipe under soil and traffic, with the wall area, buckling, seam and handling checks and the least cover.",
        keywords=(
            "corrugated steel pipe culvert design",
            "corrugated metal culvert wall thrust",
            "flexibility factor handling buried steel pipe",
            "structural plate pipe seam strength",
            "culvert minimum cover ring compression",
            "波纹钢管 涵洞 设计",
            "埋地波纹钢管 管壁 压力 屈曲",
            "波纹钢板 涵 接缝强度 柔度",
        ),
        inputs=(
            Param(
                "method",
                "Service load design with unfactored pressure, or load factor design with factored pressure.",
                kind="choice",
                choices=("service_load", "load_factor"),
                default="service_load",
                default_reason="Method of the example in the manual.",
            ),
            Param(
                "pressure",
                "Vertical design pressure at the crown: soil and live load. Factored for load factor design.",
                unit="kPa",
                symbol="P",
                **_POS,
            ),
            Param("span", "Diameter or span.", unit="m", symbol="S", hard_max=10.0, **_POS),
            Param("wall_area", "Wall area per metre of pipe.", unit="mm^2/m", symbol="A", **_POS),
            Param(
                "wall_inertia", "Moment of inertia of the wall per millimetre of pipe.", unit="mm^3", symbol="I", **_POS
            ),
            Param("gyration_radius", "Radius of gyration of the corrugation.", unit="mm", symbol="r", **_POS),
            Param(
                "corrugation",
                "Pipe with corrugations of 6 to 13 mm or of 25 mm depth, or structural plate with 152 by 51 mm corrugations as a pipe or as an arch or pipe arch.",
                kind="choice",
                choices=("pipe_13mm", "pipe_25mm", "plate_pipe", "plate_arch"),
            ),
            Param(
                "seam",
                "Helical pipe with a lock seam or a full weld, or a riveted, spot welded or bolted longitudinal seam.",
                kind="choice",
                choices=("helical", "longitudinal"),
            ),
            Param(
                "seam_strength",
                "Tested strength of the longitudinal seam.",
                unit="kN/m",
                symbol="S_s",
                required=False,
                **_POS,
            ),
            Param(
                "top_radius",
                "Radius of the crown of a pipe that is not round. Twice this value replaces the span for buckling and flexibility.",
                unit="m",
                symbol="r_t",
                required=False,
                **_POS,
            ),
            Param(
                "corner_radius", "Radius at the corner of a pipe arch.", unit="m", symbol="r_c", required=False, **_POS
            ),
            Param(
                "cover",
                "Cover from the top of the pipe to the bottom of a flexible or the top of a rigid pavement.",
                unit="m",
                symbol="H",
                required=False,
                **_POS,
            ),
            Param(
                "yield_strength",
                "Yield stress of the steel.",
                unit="MPa",
                symbol="f_y",
                default=227.5,
                default_reason="33 ksi, corrugated steel pipe.",
                **_POS,
            ),
            Param(
                "tensile_strength",
                "Tensile strength of the steel.",
                unit="MPa",
                symbol="f_u",
                default=310.3,
                default_reason="45 ksi, corrugated steel pipe.",
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Elastic modulus of the steel.",
                unit="MPa",
                symbol="E",
                default=200000.0,
                default_reason="Structural steel.",
                **_POS,
            ),
        ),
        outputs=(
            Output("thrust", "Thrust in the wall.", "kN/m", "T"),
            Output("area_use", "Needed over provided wall area. At most 1.", "1", "η_A"),
            Output("area_needed", "Needed wall area.", "mm^2/m", "A_req"),
            Output("wall_stress", "Stress in the wall.", "MPa", "f"),
            Output("allowable_stress", "Greatest stress, from yield or buckling.", "MPa", "f_a"),
            Output("buckling_stress", "Critical buckling stress.", "MPa", "f_cr"),
            Output("flexibility_factor", "Flexibility factor.", "mm/N", "F_F"),
            Output("flexibility_use", "Flexibility factor over its limit. At most 1.", "1", "η_F"),
            Output("seam_strength_needed", "Needed strength of a longitudinal seam.", "kN/m", "S_req"),
            Output("seam_use", "Needed over tested seam strength. At most 1.", "1", "η_s"),
            Output("least_cover", "Least cover.", "m", "H_min"),
            Output("least_spacing", "Least clear distance between parallel pipes.", "m", "a_min"),
            Output("corner_pressure", "Pressure on the soil at the corner of a pipe arch.", "kPa", "P_c"),
        ),
        formulas=(
            "T = P·S/2",
            "K = 0.22·S_b/r; S_b = S, or 2·r_t for a pipe that is not round",
            "K < √(24·E/f_u): f_cr = f_u − f_u²·K²/(48·E); otherwise f_cr = 12·E/K²",
            "Service load: f_a = min(f_y; f_cr)/2; S_req = 3·T",
            "Load factor: f_a = φ_m·min(f_y; f_cr); S_req = T/φ_m; φ_m = 1.0 helical, 0.67 other",
            "A_req = T/f_a",
            "F_F = S_b²/(E·I) ≤ limit of the corrugation",
            "H_min = max(S/8; 0.305 m)",
            "a_min = 0.61 m up to S = 1.219 m; above, min(S/2; 0.914 m)",
            "P_c = T/r_c",
        ),
        assumptions=(
            "Compacted granular backfill, at least 90 % of standard density, surrounds the pipe. The soil stiffness factor is 0.22.",
            "The soil and the wall act together, so the wall carries thrust without bending.",
        ),
        limitations=(
            "Limits of the flexibility factor: 0.043 in/lb (13 mm corrugations), 0.033 (25 mm), 0.020 (plate pipe) and 0.030 (plate arch and pipe arch).",
            "Steel only. The manual has other limits for aluminium.",
            "Find the pressure from soil and wheels first. Some tests show up to 1.3 times the weight of the soil above.",
            "Long spans with special features, corrosion loss, footings of arches, joints, uplift and end walls are not covered.",
            "The method is the AASHTO one of 1981 for buried metal pipes, printed in the manual. Later AASHTO LRFD editions use other load and resistance factors.",
        ),
        sources=(
            fhwa(
                "culverts",
                "Appendix A, 1.9.1 to 1.9.5, and Example D.3",
                "Reprint of the AASHTO rules of 1981, and the side tapered corrugated inlet.",
            ),
        ),
        related=("mechanical/G-7674",),
        formula=_formula,
    )
)

"""mechanical/G-7686 — wind loads for fatigue of a high-mast lighting tower."""

from __future__ import annotations

from math import pi

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import state_report

CALC_ID = "mechanical/G-7686"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

_PSF = 0.04788025898033584
_MPH = 0.44704
_BOLT_THRESHOLD = 7.0 * 6.894757293168361


def _formula(v, ctx):
    height, base, wall, z = v["height"], v["base_diameter"], v["wall_thickness"], v["section_height"]
    top = base - v["taper"] * height
    if top <= 2.0 * wall:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the taper leaves no tube at the top of the pole. No result is returned.",
            hint="Enter the loss of diameter in millimetres per metre of height, for example 11.7.",
        )
    if z >= height:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the section lies above the top of the pole. No result is returned.",
            hint="Enter the height of the section above the base plate. Leave it out for the base.",
        )
    high = v["road_distance"] <= height
    wind = v["mean_wind"] / _MPH
    if wind > 11.0 * (1.0 + 1e-9):
        pressure = 7.2
    elif high or wind > 9.0 * (1.0 + 1e-9):
        pressure = 6.5
    else:
        pressure = 5.8
    pressure *= _PSF

    def loads(level):
        # Force and moment of the lamps and of the tapered pole above the level
        low, rest = (base - v["taper"] * level) / 1000.0, height - level
        lamps = pressure * v["luminaire_area"]
        pole = pressure * v["drag"] * rest * (low + top / 1000.0) / 2.0
        arm = rest / 3.0 * (low + 2.0 * top / 1000.0) / (low + top / 1000.0)
        return lamps, pole, lamps * rest + pole * arm

    lamps, pole, moment = loads(0.0)

    def stress(level, bending):
        outer = base - v["taper"] * level
        inner = outer - 2.0 * wall
        return bending * 1.0e6 / (pi * (outer**4 - inner**4) / (32.0 * outer))

    out = {
        "pressure_range": pressure,
        "luminaire_force": lamps,
        "pole_force": pole,
        "base_shear": lamps + pole,
        "base_moment": moment,
        "base_stress": stress(0.0, moment),
    }
    peak = out["base_stress"]
    if z > 0.0:
        local = loads(z)[2]
        out["section_moment"] = local
        out["section_stress"] = stress(z, local)
    if v["threshold"] is not None:
        out["fatigue_use"] = peak / v["threshold"]
        if peak > v["threshold"]:
            ctx.warn("above_threshold", "The stress range at the base is above the threshold of the weld detail.")
    bolts = (v["bolt_count"], v["bolt_circle"], v["bolt_area"])
    if all(b is not None for b in bolts):
        count, circle, area = bolts
        rod = 4.0 * moment * 1.0e6 / (count * circle * area)
        out["bolt_stress"] = rod
        out["bolt_use"] = rod / _BOLT_THRESHOLD
        if rod > _BOLT_THRESHOLD:
            ctx.warn("bolts_above_threshold", "The stress range in the anchor rods is above 48 MPa.")
    elif any(b is not None for b in bolts):
        ctx.warn("bolts_not_checked", "Enter the number, circle and area of the anchor rods to check them.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fatigue wind load on a high-mast lighting tower",
        version="1.0.0",
        summary="Equivalent static wind range on a tapered high-mast light pole, with the base moment and the stress ranges in the tube and the anchor rods.",
        keywords=(
            "high mast light tower fatigue",
            "high-mast lighting pole combined wind effect",
            "light pole base plate stress range fatigue",
            "HMLT anchor bolt stress range",
            "高杆灯 疲劳 风荷载",
            "高杆灯 灯杆 底部 应力幅",
            "高杆灯 地脚螺栓 疲劳",
        ),
        inputs=(
            Param("height", "Height of the pole and the lamps above the base plate.", unit="m", symbol="H", **_POS),
            Param("road_distance", "Distance from the pole to the roadway.", unit="m", symbol="L_r", **_POS),
            Param("mean_wind", "Yearly mean wind speed.", unit="m/s", symbol="V_m", **_POS),
            Param("base_diameter", "Outside diameter of the tube at the base.", unit="mm", symbol="D", **_POS),
            Param("wall_thickness", "Wall thickness of the tube.", unit="mm", symbol="t", **_POS),
            Param(
                "taper",
                "Loss of diameter per metre of height.",
                unit="mm/m",
                symbol="k",
                default=0.0,
                default_reason="Tube of constant diameter.",
                hard_min=0.0,
            ),
            Param(
                "drag",
                "Drag coefficient of the pole.",
                unit="1",
                symbol="C_d",
                default=1.1,
                default_reason="Value that gives the pole force of the published example.",
                **_POS,
            ),
            Param(
                "luminaire_area",
                "Effective projected area of the lamps, drag included.",
                unit="m^2",
                symbol="A_E",
                hard_min=0.0,
            ),
            Param(
                "section_height",
                "Height of another section to check, such as the top of the handhole.",
                unit="m",
                symbol="z",
                default=0.0,
                default_reason="Base only.",
                hard_min=0.0,
            ),
            Param(
                "threshold",
                "Fatigue threshold of the weld at the base for infinite life.",
                unit="MPa",
                symbol="F_TH",
                required=False,
                **_POS,
            ),
            Param(
                "bolt_count",
                "Number of anchor rods.",
                unit="1",
                symbol="n",
                required=False,
                whole=True,
                hard_max=60.0,
                hard_min=3.0,
            ),
            Param("bolt_circle", "Diameter of the bolt circle.", unit="mm", symbol="D_b", required=False, **_POS),
            Param("bolt_area", "Tensile area of one anchor rod.", unit="mm^2", symbol="A_t", required=False, **_POS),
        ),
        outputs=(
            Output("base_moment", "Moment range at the base.", "kN*m", "M"),
            Output("base_shear", "Shear range at the base.", "kN", "V"),
            Output("luminaire_force", "Force range on the lamps.", "kN", "F_L"),
            Output("pole_force", "Force range on the pole.", "kN", "F_P"),
            Output("base_stress", "Stress range in the tube at the base.", "MPa", "f_r"),
            Output("fatigue_use", "Stress range at the base over the threshold. At most 1.", "1", "η"),
            Output("bolt_stress", "Stress range in the outermost anchor rod.", "MPa", "f_b"),
            Output("bolt_use", "Anchor rod stress range over 48 MPa. At most 1.", "1", "η_b"),
            Output("section_moment", "Moment range at the other section.", "kN*m", "M_z"),
            Output("section_stress", "Stress range in the full tube at the other section.", "MPa", "f_z"),
            Output("pressure_range", "Pressure range, before the drag coefficient.", "kPa", "P_F", intermediate=True),
        ),
        formulas=(
            "V_m ≤ 9 mph: P_F = 6.5 psf if L_r ≤ H, otherwise 5.8 psf",
            "9 mph < V_m ≤ 11 mph: P_F = 6.5 psf; above 11 mph: P_F = 7.2 psf",
            "D_t = D − k·H; F_L = P_F·A_E; F_P = P_F·C_d·H·(D + D_t)/2",
            "y = H/3·(D + 2·D_t)/(D + D_t)",
            "M = F_L·H + F_P·y; f_r = M/S",
            "S = π·(D⁴ − (D − 2·t)⁴)/(32·D)",
            "f_b = 4·M/(n·D_b·A_t) ≤ 7 ksi (48.3 MPa)",
        ),
        assumptions=(
            "One pressure range covers vortex shedding and natural gusts together. It acts alone.",
            "The lamps sit at the top of the pole. The outermost rods lie on the axis of the wind.",
            "Tubes with 12 sides or more are treated as round.",
        ),
        limitations=(
            "The stress at the other section is that of the full tube. A handhole and its frame need the net section and their own threshold.",
            "Take the threshold from the fatigue table of your code for the actual weld, plate and tube sizes.",
            "Bending of the rods below the plate is not included. It matters when the gap to the concrete is larger than the rod diameter.",
            "Strength under full wind, deflection and the foundation need their own checks.",
            "The reports quote the AASHTO specifications for structural supports of 2013 and 2015. Check the edition that your project uses.",
        ),
        sources=(
            state_report("sign_lrfd", "Tables 7-1 and 7-2, page 37, and Example C4, pages 60 to 65"),
            state_report("signal_fatigue", "Section 4.3.2: threshold of anchor bolts"),
        ),
        related=(
            "mechanical/G-7685",
            "mechanical/G-7687",
        ),
        formula=_formula,
    )
)

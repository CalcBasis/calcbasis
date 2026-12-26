"""mechanical/L-4309 — wind on highway signs, luminaire poles and traffic signals, AASHTO LRFDLTS-1 (2015)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-4309"
ROUND = ("cylinder", "octagon", "dodecagon", "hexadecagon")
FIXED = {"flat_member": 1.7, "message_sign": 1.7, "traffic_signal": 1.2, "square_luminaire": 1.2}
# drag of a sign panel by ratio of the longer to the shorter side
PANEL = ((1.0, 1.12), (2.0, 1.19), (5.0, 1.20), (10.0, 1.23), (15.0, 1.30))


def _tube(shape, vd, rc):
    low, high = vd <= 39.0, vd >= 78.0
    if shape == "octagon":
        return 1.2
    if shape == "cylinder":
        return 1.10 if low else 0.45 if high else 129.0 / vd**1.3
    if shape == "dodecagon":
        return 1.20 if low else 0.79 if high else 10.8 / vd**0.6
    if rc >= 0.26:
        return 1.10 if low else 0.55 if high else 0.55 + (78.2 - vd) / 71.0
    return 1.10 if low else 0.83 - 1.08 * rc if high else 1.37 + 1.08 * rc - vd / 145.0 - vd * rc / 36.0


def _drag(v, ctx, out):
    shape = v["shape"]
    if shape in FIXED:
        return FIXED[shape]
    if v["width"] is None:
        raise CalcError(
            "missing_input",
            "The drag coefficient of this shape needs its width.",
            hint="Give width: the diameter or depth of a tube, or the shorter side of a sign panel.",
        )
    if shape in ROUND:
        vd = v["speed_factor"] * v["wind_speed"] * v["width"]
        out["speed_diameter"] = vd
        return _tube(shape, vd, v["corner_ratio"])
    if v["length"] is None:
        raise CalcError(
            "missing_input", "A sign panel needs both of its sides.", hint="Give length, the longer side of the panel."
        )
    ratio = max(v["length"], v["width"]) / min(v["length"], v["width"])
    out["side_ratio"] = ratio
    if ratio > 15.0:
        ctx.warn("long_panel", "The table ends at a ratio of 15; its last value is used.")
        return PANEL[-1][1]
    for (x0, y0), (x1, y1) in zip(PANEL, PANEL[1:], strict=False):
        if ratio <= x1:
            return y0 + (y1 - y0) * (ratio - x0) / (x1 - x0)


def _formula(v, ctx):
    out = {}
    z = max(v["height"], 15.0)
    if v["height"] < z:
        ctx.warn("low_height", "Below 15 ft the exposure factor at 15 ft is used, as in ASCE 7.")
    if z > 900.0:
        raise CalcError(
            "out_of_scope", "The height is above the boundary layer of 900 ft.", hint="Give a lower height."
        )
    kz = 2.0 * (z / (900.0)) ** (2.0 / 9.5)
    cd = v["drag_coefficient"] or _drag(v, ctx, out)
    velocity = 0.00256 * kz * v["directionality"] * v["gust_factor"] * v["wind_speed"] ** 2
    area = v["area"]
    if area is None and v["width"] is not None and v["length"] is not None:
        area = v["width"] * v["length"]
    out |= {"wind_pressure": velocity * cd, "drag_coefficient": cd, "exposure_factor": kz}
    if area is not None:
        out["wind_force"] = velocity * cd * area
        out["base_moment"] = velocity * cd * area * v["height"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wind on highway signs, light poles and traffic signals (AASHTO)",
        version="1.0.0",
        summary="Wind pressure, drag coefficient and force on sign panels, message signs, luminaire poles, mast arms and traffic signals to the American highway specification LRFDLTS-1.",
        keywords=(
            "highway sign wind load",
            "AASHTO LTS wind pressure",
            "light pole wind load",
            "luminaire pole drag coefficient",
            "traffic signal wind load",
            "mast arm wind force",
            "sign panel drag coefficient",
            "公路标志牌 风荷载",
            "灯杆 风荷载",
            "信号灯 悬臂杆 风荷载",
            "AASHTO 标志 灯杆",
            "多边形杆 阻力系数",
        ),
        inputs=(
            Param(
                "wind_speed",
                "Basic wind speed (3-second gust) for the recurrence interval of the support and the limit state.",
                unit="mph",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=250.0,
            ),
            Param(
                "height",
                "Height of the part above the ground.",
                unit="ft",
                symbol="z",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shape",
                "Part: round or polygonal tube (8, 12 or 16 sides), flat member, sign panel, variable message sign, traffic signal, or luminaire with flat sides.",
                kind="choice",
                choices=(*ROUND, "flat_member", "sign_panel", "message_sign", "traffic_signal", "square_luminaire"),
            ),
            Param(
                "width",
                "Diameter or depth of a tube, or the shorter side of a panel.",
                unit="ft",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length",
                "Length of the member, or the longer side of a panel.",
                unit="ft",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "area",
                "Area against the wind, when it is not width times length.",
                unit="ft^2",
                symbol="A",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "speed_factor",
                "Factor on the speed for the drag of tubes: 0.8 for the extreme limit state, 1.0 for all others.",
                symbol="C_v",
                default=0.8,
                default_reason="Extreme limit state, which governs the strength for wind.",
                hard_min=0.5,
                hard_max=1.0,
            ),
            Param(
                "corner_ratio",
                "Corner radius of a 16-sided tube divided by the radius of its inscribed circle.",
                symbol="r_c",
                default=0.0,
                default_reason="Sharp corners, which give the highest drag.",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "directionality",
                "Directionality factor: 0.85 for signs, arms and trusses, 0.95 for posts.",
                symbol="K_d",
                default=0.95,
                default_reason="The higher of the two values.",
                hard_min=0.8,
                hard_max=1.0,
            ),
            Param(
                "gust_factor",
                "Gust effect factor.",
                symbol="G",
                default=1.14,
                default_reason="Value of the specification for these supports.",
                hard_min=1.0,
                hard_max=2.5,
            ),
            Param(
                "drag_coefficient",
                "Drag coefficient, in place of the table.",
                symbol="C_d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=3.0,
            ),
        ),
        outputs=(
            Output("wind_pressure", "Wind pressure on the part.", "psf", "P_z"),
            Output("wind_force", "Wind force on the part.", "lbf", "F_w"),
            Output("base_moment", "Moment of that force about the ground.", "lbf*ft", "M"),
            Output("drag_coefficient", "Drag coefficient used.", "1", "C_d"),
            Output("exposure_factor", "Height and exposure factor.", "1", "K_z", True),
            Output("speed_diameter", "Speed times diameter for the drag of a tube, in mph·ft.", "1", "C_v V d", True),
            Output("side_ratio", "Longer side of the panel divided by the shorter one.", "1", "L/d", True),
        ),
        formulas=(
            "P_z = 0.00256 K_z K_d G V² C_d, in lb/ft² with V in mph",
            "K_z = 2.0 (z/900 ft)^(2/9.5), z ≥ 15 ft",
            "round: C_d = 1.10 up to C_v V d = 39 mph·ft, 129/(C_v V d)^1.3, 0.45 from 78",
            "12 sides: C_d = 1.20, 10.8/(C_v V d)^0.6, 0.79; 8 sides: 1.2",
            "16 sides, r_c < 0.26: C_d = 1.10, 1.37 + 1.08 r_c − C_v V d/145 − C_v V d r_c/36, 0.83 − 1.08 r_c",
            "16 sides, r_c ≥ 0.26: C_d = 1.10, 0.55 + (78.2 − C_v V d)/71, 0.55",
            "panel: C_d = 1.12, 1.19, 1.20, 1.23, 1.30 for L/W = 1, 2, 5, 10, 15; F_w = P_z A",
        ),
        assumptions=("The ground is open country (exposure C).",),
        limitations=(
            "Fatigue loads from galloping, gusts and trucks, and vortex shedding need their own checks.",
            "Ice on signs is not included.",
            "The basic wind speed comes from the maps for the recurrence interval of the support.",
        ),
        sources=(
            Source(
                title="User's Manual for LRFD Sign Structure Analysis (SNLRFD), version 1.0.0.0",
                publisher="Pennsylvania Department of Transportation",
                license_status="method_cited",
                year=2025,
                section="Wind pressure and Table 3.4-1",
                note="Equations 3.8.1-1 and 3.8.4-1, directionality, C_v and the drag coefficients of AASHTO LRFDLTS-1 (2015, with the 2017 interim revisions). The specification itself was not read. The formulas of each tube shape meet at 39 and 78 mph·ft.",
            ),
            Source(
                title="Wind Drag Coefficients for Highway Signs and Support Structures, appendix B",
                publisher="National Academies Press",
                license_status="method_cited",
                year=2023,
                section="Design examples",
                note="Gust effect factor of 1.14 and drag coefficients in worked examples, used as a check.",
            ),
            Source(
                title="Structures Research Report BDV31-977-59",
                publisher="University of Florida for the Florida Department of Transportation",
                license_status="method_cited",
                year=2018,
                note="Drag coefficient of 1.2 for traffic signals and K_z of 0.94 at 24.4 ft.",
            ),
        ),
        related=("mechanical/G-9407", "mechanical/L-4308", "mechanical/L-2004"),
        formula=_formula,
    )
)

"""mechanical/L-4308 — wind force on a section of a telecommunication tower or pole, ANSI/TIA-222-G 2.6."""

from __future__ import annotations

from math import exp, sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-4308"
FT, MPH, PSF = 0.3048, 0.44704, 0.04788025898  # m, m/s, kPa
EXPOSURE = {"B": (1200.0, 7.0, 0.70, 0.90), "C": (900.0, 9.5, 0.85, 1.00), "D": (700.0, 11.5, 1.03, 1.10)}
TOPOGRAPHY = {"escarpment": (0.43, 1.25), "hill": (0.53, 2.00), "ridge": (0.72, 1.50)}
IMPORTANCE = {"I": (0.87, None), "II": (1.0, 1.0), "III": (1.15, 1.25)}  # wind without ice, ice thickness
POLES = {
    "pole_round": (38.4, 1.0, 0.60),
    "pole_18_sides": (25.8, 0.885, 0.65),
    "pole_16_sides": (12.6, 0.678, 0.75),
    "pole_12_sides": (2.99, 0.263, 1.0),
    "pole_8_sides": (1.2, 0.0, 1.2),
}
DIRECTIONS = {
    "lattice_square": ("normal", "diagonal"),
    "lattice_triangular": ("normal", "apex_60", "parallel_90"),
}


def _round_factor(e: float, c: float, iced: bool) -> float:
    low = min(0.57 - 0.14 * e + 0.86 * e**2 - 0.24 * e**3, 1.0)
    high = 0.36 + 0.26 * e + 0.97 * e**2 - 0.63 * e**3
    if iced or c <= 32.0:
        return low
    return high if c >= 64.0 else low + (high - low) * (c - 32.0) / 32.0


def _pole_factor(shape: str, c: float, iced: bool) -> float:
    a, n, high = POLES[shape]
    if iced or c < 32.0:
        return 1.2
    return high if c > 64.0 else a / c**n


def _topographic(v, ctx, ke: float, z: float) -> float:
    if v["topography"] == "flat":
        return 1.0
    if v["crest_height"] is None:
        raise CalcError("missing_input", f"{CALC_ID}: the topographic factor needs crest_height.", hint="Height of the crest above the terrain around it.")  # fmt: skip
    kt, f = TOPOGRAPHY[v["topography"]]
    return (1.0 + ke * kt / exp(f * z / v["crest_height"])) ** 2


def _lattice_area(v, ctx, c: float, iced: bool):
    flat, tube, gross = v["flat_area"], v["round_area"], v["gross_area"]
    if flat is None or tube is None or gross is None:
        raise CalcError("missing_input", f"{CALC_ID}: a lattice section needs flat_area, round_area and gross_area.", hint="Areas of one face; 0 when there are no such members.")  # fmt: skip
    e = (flat + tube) / gross
    if not 0.0 < e <= 1.0:
        raise CalcError("invalid_value", f"{CALC_ID}: the solidity ratio is {e:.3g}.", hint="Members of one face must cover more than 0 and at most the gross area.")  # fmt: skip
    allowed = DIRECTIONS[v["structure"]]
    if v["wind_direction"] not in allowed:
        raise CalcError("conflicting_inputs", f"{CALC_ID}: wind_direction for this section is one of {', '.join(allowed)}.", hint="Diagonal is for square, apex_60 and parallel_90 for triangular sections.")  # fmt: skip
    if v["structure"] == "lattice_square":
        cf = 4.0 * e**2 - 5.9 * e + 4.0
        df = dr = 1.0 if v["wind_direction"] == "normal" else min(1.0 + 0.75 * e, 1.2)
    else:
        cf = 3.4 * e**2 - 4.7 * e + 3.4
        df = {"normal": 1.0, "apex_60": 0.80, "parallel_90": 0.85}[v["wind_direction"]]
        dr = 1.0
    rr = _round_factor(e, c, iced)
    return cf * (df * flat + dr * tube * rr), {"force_coefficient": cf, "solidity_ratio": e, "round_member_factor": rr}


def _formula(v, ctx):
    shape, z = v["structure"], v["height"]
    pole = shape in POLES
    zg, alpha, least, ke = EXPOSURE[v["exposure"]]
    kz = min(max(2.01 * (z / FT / zg) ** (2.0 / alpha), least), 2.01)
    kzt = _topographic(v, ctx, ke, z)
    wind, ice = IMPORTANCE[v["structure_class"]]
    iced = v["ice"] == "yes"
    if iced:
        if ice is None:
            raise CalcError("out_of_scope", f"{CALC_ID}: ice loads do not apply to structures of class I.", hint="Set ice to no.")  # fmt: skip
        factor = 1.0
    else:
        factor = wind
    kd = 0.95 if pole else 0.85
    if pole:
        gust = 1.10
    elif v["support"] == "guyed":
        gust = 0.85
    else:
        if v["structure_height"] is None:
            raise CalcError("missing_input", f"{CALC_ID}: a self-supporting lattice tower needs structure_height.", hint="Total height; it sets the gust factor.")  # fmt: skip
        gust = min(max(0.85 + 0.15 * (v["structure_height"] / FT / 150.0 - 3.0), 0.85), 1.0)
    pressure = 0.00256 * kz * kzt * kd * (v["wind_speed"] / MPH) ** 2 * factor * PSF
    c = 0.0 if v["member_diameter"] is None else sqrt(factor * kz * kzt) * v["wind_speed"] / MPH * v["member_diameter"] / FT  # fmt: skip
    if pole:
        if v["projected_area"] is None or v["member_diameter"] is None:
            raise CalcError("missing_input", f"{CALC_ID}: a pole needs projected_area and member_diameter.", hint="The diameter is the outside, or point-to-point, diameter.")  # fmt: skip
        cf = _pole_factor(shape, c, iced)
        area, extra = cf * v["projected_area"], {"force_coefficient": cf}
    else:
        area, extra = _lattice_area(v, ctx, c, iced)
        if v["member_diameter"] is None and v["round_area"] and not iced:
            ctx.warn("subcritical_flow", "Without member_diameter the round members count as subcritical, which is on the safe side.")  # fmt: skip
    out = {
        "wind_force": pressure * gust * area,
        "velocity_pressure": pressure,
        "effective_area": area,
        "gust_factor": gust,
        "height_coefficient": kz,
        "topographic_factor": kzt,
        **extra,
    }
    if v["member_diameter"] is not None:
        out["flow_parameter"] = c * MPH * FT
    if v["ice_thickness"] is not None and ice is not None:
        kiz = min((z / FT / 33.0) ** 0.10, 1.4)
        out["factored_ice_thickness"] = 2.0 * v["ice_thickness"] * ice * kiz * kzt**0.35
    return out


def _area(name, text, symbol, **extra):
    return Param(name, text, unit="m^2", symbol=symbol, required=False, hard_min=0.0, **extra)


register(
    Calculation(
        id=CALC_ID,
        name="Wind force on telecommunication towers and poles (TIA-222-G)",
        version="1.0.0",
        summary="Velocity pressure, gust factor, effective projected area and wind force on one section of a lattice tower, guyed mast or pole for antennas, with the ice thickness at that height, to ANSI/TIA-222-G.",
        keywords=(
            "TIA-222-G",
            "TIA 222 tower wind load",
            "antenna tower wind",
            "monopole wind force",
            "effective projected area EPA",
            "lattice tower solidity ratio",
            "guyed mast wind",
            "通信塔风荷载",
            "天线塔 风荷载",
            "单管塔 风荷载",
            "TIA-222 有效投影面积",
        ),
        inputs=(
            Param(
                "structure",
                "Section: square or triangular lattice, or a pole that is round or has 18, 16, 12 or 8 sides.",
                kind="choice",
                choices=("lattice_square", "lattice_triangular", *POLES),
            ),
            Param(
                "wind_speed",
                "Basic wind speed, 3 s gust at 10 m, 50 years; with ice the lower speed for that case.",
                unit="m/s",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=120.0,
            ),
            Param(
                "height",
                "Height of the middle of the section above the ground.",
                unit="m",
                symbol="z",
                hard_min=0.0,
                hard_max=700.0,
            ),
            Param(
                "exposure",
                "Exposure: B suburbs and woods, C open country, D flat shores.",
                kind="choice",
                choices=tuple(EXPOSURE),
                default="C",
                default_reason="Open terrain.",
            ),
            Param(
                "structure_class",
                "Class of the structure: I low hazard, II substantial hazard, III essential communications.",
                kind="choice",
                choices=tuple(IMPORTANCE),
                default="II",
                default_reason="Commercial communications.",
            ),
            Param(
                "topography",
                "Flat or rolling ground, or a site near the crest of an escarpment, hill or ridge.",
                kind="choice",
                choices=("flat", *TOPOGRAPHY),
                default="flat",
                default_reason="No abrupt change of the ground.",
            ),
            Param(
                "crest_height",
                "Height of the crest above the terrain around it.",
                unit="m",
                symbol="H",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "support",
                "Lattice sections: self-supporting tower or guyed mast.",
                kind="choice",
                choices=("self_supporting", "guyed"),
                default="self_supporting",
                default_reason="The gust factor is then the same or larger.",
            ),
            Param(
                "structure_height",
                "Total height of a self-supporting lattice tower.",
                unit="m",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            _area("flat_area", "Lattice: projected area of the flat members of one face, with gusset plates.", "A_f"),
            _area(
                "round_area",
                "Lattice: projected area of the round members of one face, and of the ice on all members.",
                "A_r",
            ),
            _area("gross_area", "Lattice: area of the face as if it were solid.", "A_g", hard_min_exclusive=True),
            _area(
                "projected_area",
                "Pole: outside width times length of the section, with ice.",
                "A_p",
                hard_min_exclusive=True,
            ),
            Param(
                "member_diameter",
                "Outside diameter of the pole, or of the round members of the lattice, without ice.",
                unit="m",
                symbol="D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wind_direction",
                "Wind on a lattice: normal to a face; diagonal at 45° (square); apex_60 or parallel_90 (triangular).",
                kind="choice",
                choices=("normal", "diagonal", "apex_60", "parallel_90"),
                default="normal",
                default_reason="Check the other directions too.",
            ),
            Param(
                "ice",
                "Load case with ice.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="Largest wind without ice.",
            ),
            Param(
                "ice_thickness",
                "Design ice thickness of the site, to get its value at this height.",
                unit="mm",
                symbol="t_i",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("wind_force", "Wind force on the section, before the load factor.", "kN", "F_ST"),
            Output("velocity_pressure", "Velocity pressure.", "kPa", "q_z"),
            Output("effective_area", "Effective projected area.", "m^2", "A_e"),
            Output("force_coefficient", "Force coefficient.", "1", "C_f"),
            Output("gust_factor", "Gust effect factor.", "1", "G_h"),
            Output("height_coefficient", "Velocity pressure coefficient.", "1", "K_z", True),
            Output("topographic_factor", "Topographic factor.", "1", "K_zt", True),
            Output("solidity_ratio", "Solidity ratio of the face.", "1", "ε", True),
            Output("round_member_factor", "Reduction factor of round members.", "1", "R_r", True),
            Output("flow_parameter", "Flow parameter of the round members or the pole.", "m^2/s", "C", True),
            Output("factored_ice_thickness", "Factored ice thickness at this height.", "mm", "t_iz"),
        ),
        formulas=(
            "q_z = 0.00256 K_z K_zt K_d V² I (lb/ft², V in mph)",
            "K_z = 2.01 (z/z_g)^(2/α), K_zmin ≤ K_z ≤ 2.01",
            "K_zt = [1 + K_e K_t/K_h]², K_h = e^(f z/H)",
            "F_ST = q_z G_h A_e",
            "lattice: A_e = C_f (D_f A_f + D_r A_r R_r), ε = (A_f + A_r)/A_g",
            "C_f = 4.0 ε² − 5.9 ε + 4.0 (square), 3.4 ε² − 4.7 ε + 3.4 (triangular)",
            "pole: A_e = C_f A_p, C = √(I K_z K_zt) V D",
            "G_h = 0.85 + 0.15 (h/150 ft − 3.0) within 0.85 and 1.00; guyed 0.85; pole 1.10",
            "t_iz = 2.0 t_i I K_iz K_zt^0.35, K_iz = (z/33 ft)^0.10 ≤ 1.4",
        ),
        assumptions=(
            "Pressure is uniform over the section: at most 18 m high for lattices and 6 m for poles.",
            "Attachments cover at most a tenth of the members they sit on.",
        ),
        limitations=(
            "Antennas, mounts, lines, guys and shielding are separate forces.",
            "Load factors, and masts that stand on buildings or other towers, are not included.",
            "The next editions use other wind maps and factors; do not mix their wind speeds with this one.",
        ),
        sources=(
            Source(
                title="ANSI/TIA-222-G Structural Standard for Antenna Supporting Structures and Antennas",
                publisher="Telecommunications Industry Association",
                license_status="method_cited",
                year=2005,
                section="2.6.5 to 2.6.9.6, Tables 2-2 to 2-7",
                note="Velocity pressure, topography, gust factor, ice thickness, force coefficients and effective projected areas.",
            ),
        ),
        related=("mechanical/L-4409", "mechanical/L-5301", "mechanical/L-5302"),
        formula=_formula,
    )
)

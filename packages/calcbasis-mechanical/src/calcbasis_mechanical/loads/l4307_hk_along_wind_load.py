"""mechanical/L-4307 — along-wind load on buildings, Hong Kong Code of Practice on Wind Effects 2019."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-4307"

NODES = (  # 5-point Gauss-Legendre rule
    (0.0, 128.0 / 225.0),
    (math.sqrt(5.0 - 2.0 * math.sqrt(10.0 / 7.0)) / 3.0, (322.0 + 13.0 * math.sqrt(70.0)) / 900.0),
    (-math.sqrt(5.0 - 2.0 * math.sqrt(10.0 / 7.0)) / 3.0, (322.0 + 13.0 * math.sqrt(70.0)) / 900.0),
    (math.sqrt(5.0 + 2.0 * math.sqrt(10.0 / 7.0)) / 3.0, (322.0 - 13.0 * math.sqrt(70.0)) / 900.0),
    (-math.sqrt(5.0 + 2.0 * math.sqrt(10.0 / 7.0)) / 3.0, (322.0 - 13.0 * math.sqrt(70.0)) / 900.0),
)


def reference_pressure(ze):
    """Equation 3-2 in kPa, constant below 2.5 m."""
    return 3.7 * (max(ze, 2.5) / 500.0) ** 0.16


def size_factor(half_perimeter):
    """Equation C1-1a, for overall wind loads."""
    return math.exp(0.17 - 0.07 * half_perimeter**0.32)


def force_coefficient(he, b, d):
    """Equation 4-1."""
    r = he / d
    x = abs(math.log(0.6 * b / d * (1.0 - 0.011 * r)))
    return 1.1 + 0.055 * r / math.exp(x ** (1.7 - 0.0013 * r**2))


def integrate(f, points):
    total = 0.0
    for a, c in zip(points, points[1:], strict=False):
        n = 8
        step = (c - a) / n
        for i in range(n):
            mid = a + (i + 0.5) * step
            total += step / 2.0 * sum(w * f(mid + t * step / 2.0) for t, w in NODES)
    return total


def _formula(v, ctx):
    height, b, d, hd = v["building_height"], v["breadth"], v["depth"], v["height_reduction"]
    if hd > 0.75 * height:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the height reduction is more than 0.75 H.",
            hint="Appendix A2 limits H_d to 0.75 H.",
        )

    def effective(z):
        return max(z - hd, 0.25 * z)

    he = effective(height)
    if v["plan_shape"] == "circular":
        if height / b > 6.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the force coefficient 0.75 holds up to a height of six diameters.",
                hint="Use wind tunnel data for a more slender circular building.",
            )
        cf, direction = 0.75, 1.0
    else:
        if d is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a rectangular plan needs depth.",
                hint="Give the plan depth D along the wind.",
            )
        if he / d > 12.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: H_e/D = {he / d:g} is above 12.",
                hint="Equation 4-1 ends at H_e/D = 12; wind tunnel tests are needed.",
            )
        cf, direction = force_coefficient(he, b, d), v["direction_factor"]
    frequency = v["natural_frequency"]
    if height < 50.0 and v["damping_ratio"] is None:
        top = 1.1 * size_factor(height / 1.5 + 2.0 * b)
        slope = 0.0
    else:
        if v["damping_ratio"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a building of 50 m or more needs damping_ratio.",
                hint="Take the damping ratio for structural loads from Appendix C2 of the code.",
            )
        if frequency is None:
            if height >= 100.0:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: a building of 100 m or more needs natural_frequency.",
                    hint="Take the frequency of the along-wind mode from a modal analysis.",
                )
            frequency = 46.0 / height
        ss = size_factor(b)
        top = 0.5 + math.sqrt((ss - 0.5) ** 2 + 0.25 / (math.sqrt(b) * height * frequency**2 * v["damping_ratio"]))
        slope = 1.2 * (top - (10.0 / height) ** 0.14)
    common = v["topography_multiplier"] * direction

    def line_load(z):
        return common * reference_pressure(effective(z)) * cf * (top - slope * (1.0 - z / height)) * b

    kinks = {0.0, height}
    kinks.update(z for z in (4.0 / 3.0 * hd, 2.5 + hd, 2.5, 10.0) if 0.0 < z < height)
    points = sorted(kinks)
    z = height if v["check_height"] is None else v["check_height"]
    if z > height:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: check_height is above the building.", hint="Give a height up to H."
        )
    out = {
        "line_load": line_load(z),
        "base_shear": integrate(line_load, points),
        "base_moment": integrate(lambda t: t * line_load(t), points),
        "wind_pressure": common * reference_pressure(effective(z)),
        "force_coefficient": cf,
        "size_dynamic_factor": top - slope * (1.0 - z / height),
        "effective_height": effective(z),
    }
    if frequency is not None:
        out["frequency_used"] = frequency
    if v["plan_shape"] == "rectangular":
        if b / d <= 6.0:
            e = b * (0.05 + 0.15 * max(b / d - 1.0, 0.0) / 5.0)
            out["torsion_eccentricity"] = e
            out["torsion_load"] = e * out["line_load"]
        else:
            ctx.warn("no_torsion", "B/D is above 6; the code asks for wind tunnel data for the torsional load.")
        if height >= 100.0 or height / min(b, d) >= 5.0 or (frequency is not None and frequency <= 0.5):
            ctx.warn("across_wind", "Check the across-wind base moment too (clause 2.2.3).")
    if height > 200.0:
        ctx.warn("wind_tunnel", "Above 200 m the code asks for wind tunnel tests (Figure 2-1).")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Along-wind load on a building (Hong Kong wind code 2019)",
        version="1.0.0",
        summary="Wind pressure, force coefficient, size and dynamic factor, load per metre of height, base shear, base moment and torsional load of a building by the Standard Method of the Hong Kong Code of Practice on Wind Effects 2019.",
        keywords=(
            "Hong Kong",
            "Code of Practice on Wind Effects",
            "HK wind code 2019",
            "wind reference pressure",
            "size and dynamic factor",
            "along-wind force",
            "base shear",
            "香港风力效应作业守则",
            "香港风荷载",
            "香港规范",
        ),
        inputs=(
            Param(
                "building_height",
                "Height of the building above ground.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=500.0,
            ),
            Param(
                "breadth",
                "Plan breadth across the wind, or the diameter of a circular plan.",
                unit="m",
                symbol="B",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "depth",
                "Plan depth along the wind, for a rectangular plan.",
                unit="m",
                symbol="D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "plan_shape",
                "Shape of the plan.",
                kind="choice",
                choices=("rectangular", "circular"),
                default="rectangular",
                default_reason="The usual case.",
            ),
            Param(
                "height_reduction",
                "Height reduction H_d for shelter by surrounding buildings (Appendix A2).",
                unit="m",
                symbol="H_d",
                default=0.0,
                default_reason="No shelter, on the safe side.",
                hard_min=0.0,
            ),
            Param(
                "topography_multiplier",
                "Topographic multiplier (Appendix A3).",
                symbol="S_t",
                hard_min=1.0,
                default=1.0,
                default_reason="Flat ground.",
            ),
            Param(
                "direction_factor",
                "Directionality factor: the largest of Table A1-1 in the 90° sector.",
                symbol="S_θ",
                hard_min=0.8,
                hard_max=1.0,
                default=1.0,
                default_reason="No reduction, on the safe side.",
            ),
            Param(
                "damping_ratio",
                "Damping ratio for structural loads (Appendix C2); needed from 50 m height.",
                symbol="ξ_x",
                required=False,
                hard_min=0.001,
                hard_max=0.1,
            ),
            Param(
                "natural_frequency",
                "Frequency of the along-wind mode. Below 100 m the default is 46/H.",
                unit="Hz",
                symbol="N_x",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "check_height",
                "Height for the load per metre. Default: the top.",
                unit="m",
                symbol="Z",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("line_load", "Along-wind load per metre of height at Z.", "kN/m", "W_z"),
            Output("base_shear", "Along-wind base shear.", "kN", "V_b"),
            Output("base_moment", "Along-wind base moment.", "kN*m", "M_b"),
            Output("wind_pressure", "Wind reference pressure at Z.", "kN/m^2", "Q_z"),
            Output("force_coefficient", "Force coefficient.", "1", "C_f"),
            Output("size_dynamic_factor", "Size and dynamic factor at Z.", "1", "S_q,z"),
            Output("effective_height", "Effective height at Z.", "m", "Z_e"),
            Output("frequency_used", "Natural frequency used.", "Hz", "N_x,used"),
            Output("torsion_eccentricity", "Offset of the load for torsion, to either side.", "m", "e"),
            Output("torsion_load", "Torsional load per metre of height at Z.", "kN", "ΔT_z"),
        ),
        formulas=(
            "Q_z = S_t S_θ 3.7 (Z_e/500)^0.16, Z_e = max(Z − H_d, 0.25 Z) ≥ 2.5 m",
            "C_f = 1.1 + 0.055 (H_e/D)/exp(|ln[0.6 (B/D)(1 − 0.011 H_e/D)]|^(1.7 − 0.0013 (H_e/D)²)); circular plan: 0.75",
            "S_s(L) = exp(0.17 − 0.07 L^0.32)",
            "H < 50 m: S_q = 1.1 S_s(H/1.5 + 2 B)",
            "S_q,h = 0.5 + √[(S_s(B) − 0.5)² + 0.25/(B^0.5 H N_x² ξ_x)], S_q,z = S_q,h − 1.2 [S_q,h − (10/H)^0.14] (1 − Z/H)",
            "W_z = Q_z C_f S_q,z B, V_b = ∫ W_z dZ, M_b = ∫ W_z Z dZ",
            "ΔT_z = e W_z, e = 0.05 B (B/D ≤ 1) to 0.20 B (B/D = 6)",
        ),
        assumptions=(
            "The plan is the same over the full height.",
            "Below 50 m the simplified factor of Equation 5-3 is used, unless a damping ratio is given.",
        ),
        limitations=(
            "Loads are characteristic; the code uses a load factor of 1.4.",
            "Combine the two directions and torsion with the factors 1.00, 0.55 and 0.55 in turn (Table 2-1).",
            "The across-wind base moment, accelerations and cladding pressures are not covered.",
            "Shelter: the code allows a height reduction only with two or more obstructing buildings, and keeps at least 80 % of the unsheltered load in its rules for wind tunnel results.",
        ),
        sources=(
            Source(
                title="Code of Practice on Wind Effects in Hong Kong 2019, with the amendments of December 2023",
                publisher="Buildings Department, Hong Kong",
                license_status="method_cited",
                section="2.2, 3.1 to 3.3, 4.2, 5.2, Appendices A1, A2 and C1; Equations 2-1, 3-1, 3-2, 4-1, 5-1 to 5-3, C1-1a",
                note="Read from the PDF published by the Buildings Department; equations checked on the page images. The text is not reproduced.",
            ),
        ),
        related=(
            "mechanical/L-4005",
            "mechanical/L-3005",
        ),
        formula=_formula,
    )
)

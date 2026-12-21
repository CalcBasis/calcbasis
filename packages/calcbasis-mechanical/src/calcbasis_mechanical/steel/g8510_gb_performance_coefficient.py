"""mechanical/G-8510 — performance-based seismic design of steel structures, GB 50017 chapter 17: minimum performance
coefficients, actual performance coefficient of the plastic energy-dissipating zone, overstrength and the lowest
ductility class."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8510"

# Table 17.2.2-1: minimum performance coefficient of the plastic zone of regular structures.
MINIMUM = {1: 1.10, 2: 0.9, 3: 0.70, 4: 0.55, 5: 0.45, 6: 0.35, 7: 0.28}
# Table 17.1.4-2: lowest ductility class (1 = class I ... 5 = class V); missing entries are not permitted.
DUCTILITY = {
    "D": {4: 5, 5: 4, 6: 3, 7: 2},
    "C": {3: 5, 4: 4, 5: 3, 6: 2, 7: 1},
    "B": {2: 5, 3: 4, 4: 3, 5: 2, 6: 1},
    "A": {1: 5, 2: 4, 3: 3, 4: 2, 5: 1},
}
# Table 17.1.4-1 (standard category): highest level of the recommended range "level n to 7".
REFERENCE = {
    "6": (3, 4, 5),
    "7": (3, 5, 6),
    "7_015g": (4, 5, 6),
    "8": (4, 6, 7),
}
# Table 17.2.2-3: overstrength factor η_y by (elastic-zone steel, plastic-zone steel).
OVERSTRENGTH = {("Q235", "Q235"): 1.15, ("Q235", "Q345"): 1.05, ("Q345", "Q235"): 1.2, ("Q345", "Q345"): 1.1}
ROMAN = {1: "I", 2: "II", 3: "III", 4: "IV", 5: "V"}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="17.1.1, 17.1.4 (tables 17.1.4-1 and 17.1.4-2), 17.2.2 (expressions (17.2.2-1) to (17.2.2-10), "
    "tables 17.2.2-1 to 17.2.2-3) and 17.2.3",
    note="Scope 17.1.1: intensity up to 8 (0.20 g), height up to 100 m. Minimum performance coefficient of the "
    "plastic zone of regular structures, performance 1 to 7: 1.10, 0.9, 0.70, 0.55, 0.45, 0.35, 0.28; irregular "
    "structures 15 % to 50 % higher. Ω_i ≥ β_e·Ω_i,min. Actual coefficient: frame Ω_0 = (W_E·f_y − M_GE − "
    "0.4M_Evk2)/M_Ehk2; braced (N'_br − N'_GE − 0.4N'_Evk2)/((1 + 0.7β_i)·N'_Ehk2); eccentric braced, with "
    "N_p,l = N_GE + 0.28N_Ehk2 + 0.4N_Evk2, the lesser of (W_p,l·f_y − M_GE − 0.4M_Evk2)/M_Ehk2 and (V_l − V_GE − "
    "0.4V_Evk2)/V_Ehk2 when N_p,l ≤ 0.15A·f_y, otherwise (1.2W_p,l·f_y[1 − N_p,l/(A·f_y)] − M_GE − "
    "0.4M_Evk2)/M_Ehk2 and (V_lc − V_GE − 0.4V_Evk2)/V_Ehk2. W_E by width-to-thickness class: S1, S2 W_p; S3 γ_x·W; "
    "S4 W; S5 effective. η_y: plastic zone Q235 with elastic zone Q235 1.15, Q345 and higher 1.2; plastic zone "
    "Q345/Q345GJ with elastic Q235 1.05, Q345 and higher 1.1; tubes ×1.1. β_e = 1.0 for the plastic zone, at least "
    "1.1η_y elsewhere, β_br,ei = 1.1η_y(1 + 0.7β_i) for the brace system, β_i ≤ 0.714. Lowest ductility class by "
    "category and lowest performance level (table 17.1.4-2). Method cited; text not reproduced. Formula and table "
    "images checked against a public online copy of GB 50017-2017 on 2026-12-21.",
)


def _formula(v, ctx):
    level = int(v["performance_level"])
    if v["height"] is not None and v["height"] > 100.0:
        raise CalcError(
            "out_of_scope",
            "Chapter 17 applies to structures up to 100 m high (17.1.1).",
            hint="Use the seismic design of GB 50011 for taller structures.",
        )
    minimum = MINIMUM[level] * (1.0 + v["irregularity_increase"])
    if 0.0 < v["irregularity_increase"] < 0.15:
        ctx.warn("irregular_increase", "For an irregular structure the minimum should be raised by 15 % to 50 %.")
    elastic = "Q235" if v["elastic_zone_steel"] == "Q235" else "Q345"
    plastic = "Q235" if v["plastic_zone_steel"] == "Q235" else "Q345"
    eta = OVERSTRENGTH[(elastic, plastic)] * (1.1 if v["tube"] == "yes" else 1.0)
    out = {
        "minimum_coefficient": minimum,
        "overstrength_factor": eta,
        "non_dissipative_factor": 1.1 * eta,
    }
    ductility = DUCTILITY[v["category"]].get(level)
    if ductility is None:
        ctx.warn(
            "level_not_listed",
            f"Table 17.1.4-2 gives no ductility class for performance {level} in this category; choose another level.",
        )
    else:
        out["ductility_class"] = float(ductility)
    if v["intensity"] is not None and v["height"] is not None:
        band = 0 if v["single_storey"] == "yes" else (1 if v["height"] <= 50.0 else 2)
        start = REFERENCE[v["intensity"]][band]
        out["reference_level_start"] = float(start)
        if v["category"] == "C" and level < start:
            ctx.warn(
                "above_reference",
                f"Table 17.1.4-1 suggests performance {start} to 7 here; performance {level} is a higher target.",
            )

    share = v["brace_shear_share"]
    if share is not None:
        share = min(share, 0.714)
        out["brace_system_factor"] = 1.1 * eta * (1.0 + 0.7 * share)

    system = v["system"]
    actual = None
    if system == "frame" and v["section_modulus"] is not None:
        if v["horizontal_moment"] is None:
            raise CalcError(
                "missing_input",
                "The actual coefficient of a frame needs the horizontal seismic moment M_Ehk2.",
                hint="Enter horizontal_moment, the moment from the horizontal fortification earthquake.",
            )
        capacity = v["section_modulus"] * v["yield_strength"] / 1e6
        actual = (capacity - v["gravity_moment"] - 0.4 * v["vertical_moment"]) / v["horizontal_moment"]
    elif system == "braced" and v["brace_resistance"] is not None:
        if v["brace_horizontal_force"] is None or share is None:
            raise CalcError(
                "missing_input",
                "The actual coefficient of a brace needs N'_Ehk2 and the brace shear share β_i.",
                hint="Enter brace_horizontal_force and brace_shear_share.",
            )
        actual = (v["brace_resistance"] - v["brace_gravity_force"] - 0.4 * v["brace_vertical_force"]) / (
            (1.0 + 0.7 * share) * v["brace_horizontal_force"]
        )
    elif system == "eccentric" and v["link_plastic_modulus"] is not None:
        need = ("link_area", "link_shear_resistance", "horizontal_moment", "horizontal_shear")
        if any(v[k] is None for k in need):
            raise CalcError(
                "missing_input",
                "The link check needs its area, shear resistance and the horizontal moment and shear.",
                hint="Enter link_area, link_shear_resistance, horizontal_moment and horizontal_shear.",
            )
        fy = v["yield_strength"]
        squash = v["link_area"] * fy / 1e3
        axial = v["link_gravity_axial"] + 0.28 * v["link_horizontal_axial"] + 0.4 * v["link_vertical_axial"]
        out["link_axial_force"] = axial
        wp = v["link_plastic_modulus"] * fy / 1e6
        shear_cap = v["link_shear_resistance"]
        if axial > 0.15 * squash:
            wp = 1.2 * wp * (1.0 - axial / squash)
            if v["link_shear_resistance_axial"] is None:
                raise CalcError(
                    "missing_input",
                    "With N_p,l > 0.15A·f_y the shear check uses V_lc, the shear resistance with axial force.",
                    hint="Enter link_shear_resistance_axial.",
                )
            shear_cap = v["link_shear_resistance_axial"]
        bending = (wp - v["gravity_moment"] - 0.4 * v["vertical_moment"]) / v["horizontal_moment"]
        shear = (shear_cap - v["gravity_shear"] - 0.4 * v["vertical_shear"]) / v["horizontal_shear"]
        out["bending_coefficient"] = bending
        out["shear_coefficient"] = shear
        actual = min(bending, shear)
    if actual is not None:
        out["actual_coefficient"] = actual
        out["coefficient_ratio"] = actual / minimum
        if actual < minimum:
            ctx.warn(
                "below_minimum",
                f"The actual performance coefficient {actual:.3f} is below the minimum {minimum:.3f} for performance "
                f"{level}.",
            )
    return out


def _force(name, desc, symbol, unit="kN"):
    return Param(name, desc, unit=unit, symbol=symbol, default=0.0, default_reason="none unless entered")


register(
    Calculation(
        id=CALC_ID,
        name="Performance-based seismic design of steel structures: performance coefficients (GB 50017 ch. 17)",
        version="1.0.0",
        summary=(
            "Performance-based seismic design of steel frames and braced frames by GB 50017 chapter 17: the minimum "
            "performance coefficient of the plastic energy-dissipating zone for performance 1 to 7 (table 17.2.2-1, "
            "raised for irregular structures), the actual coefficient of a frame beam, a brace or an eccentric brace "
            "link from its capacity and the fortification-earthquake actions, the overstrength factor η_y with the "
            "non-dissipative factors 1.1η_y and 1.1η_y(1 + 0.7β_i), and the lowest ductility class of table 17.1.4-2."
        ),
        keywords=(
            "performance-based seismic design steel",
            "performance coefficient plastic zone",
            "steel overstrength factor",
            "ductility class steel members",
            "抗震性能化设计 性能系数",
            "塑性耗能区 性能系数",
            "钢材超强系数",
            "结构构件延性等级",
        ),
        inputs=(
            Param(
                "performance_level",
                "Seismic bearing performance level of the plastic zone, 1 (highest) to 7.",
                whole=True,
                hard_min=1.0,
                hard_max=7.0,
            ),
            Param(
                "category",
                "Seismic fortification category: A (special, 甲), B (key, 乙), C (standard, 丙) or D (moderate, 丁).",
                kind="choice",
                choices=("A", "B", "C", "D"),
                default="C",
                default_reason="the standard category of most buildings",
            ),
            Param(
                "irregularity_increase",
                "Increase of the minimum for an irregular structure, 0.15 to 0.50; 0 for a regular structure.",
                default=0.0,
                default_reason="a regular structure",
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param(
                "system",
                "Structural system: frame, braced (central braces) or eccentric (eccentrically braced frame).",
                kind="choice",
                choices=("frame", "braced", "eccentric"),
            ),
            Param(
                "plastic_zone_steel",
                "Steel of the plastic zone (beam).",
                kind="choice",
                choices=("Q235", "Q345", "Q345GJ"),
            ),
            Param(
                "elastic_zone_steel",
                "Steel of the elastic zone (column).",
                kind="choice",
                choices=("Q235", "Q345", "Q345GJ", "Q390", "Q420", "Q460"),
            ),
            Param(
                "tube",
                "Plastic zone made of tube (η_y × 1.1): yes or no.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="rolled or welded open sections",
            ),
            Param(
                "intensity",
                "Fortification intensity, for the reference levels of table 17.1.4-1: 6, 7, 7_015g (7 at 0.15 g) or 8.",
                kind="choice",
                choices=("6", "7", "7_015g", "8"),
                required=False,
            ),
            Param("height", "Height of the building.", unit="m", symbol="H", required=False, hard_min=0.0),
            Param(
                "single_storey",
                "Single-storey building: yes or no.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="multi-storey",
            ),
            Param(
                "yield_strength",
                "Yield strength of the plastic-zone steel.",
                unit="MPa",
                symbol="f_y",
                default=235.0,
                default_reason="Q235; enter the actual value",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "section_modulus",
                "W_E of the frame beam end by its width-to-thickness class (table 17.2.2-2).",
                unit="mm**3",
                symbol="W_E",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            _force("gravity_moment", "Moment from the representative gravity load.", "M_GE", "kN*m"),
            Param(
                "horizontal_moment",
                "Moment from the horizontal fortification earthquake (elastic).",
                unit="kN*m",
                symbol="M_Ehk2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            _force(
                "vertical_moment",
                "Moment from the vertical fortification earthquake (8, above 50 m).",
                "M_Evk2",
                "kN*m",
            ),
            Param(
                "brace_resistance",
                "Characteristic resistance N'_br of the braces, compression brace with its residual factor η.",
                unit="kN",
                symbol="N'_br",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            _force("brace_gravity_force", "Brace axial force from the representative gravity load.", "N'_GE"),
            Param(
                "brace_horizontal_force",
                "Brace axial force from the horizontal fortification earthquake.",
                unit="kN",
                symbol="N'_Ehk2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            _force("brace_vertical_force", "Brace axial force from the vertical fortification earthquake.", "N'_Evk2"),
            Param(
                "brace_shear_share",
                "Share β_i of the storey seismic shear taken by the braces (capped at 0.714).",
                symbol="β_i",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "link_plastic_modulus",
                "Plastic modulus of the link.",
                unit="mm**3",
                symbol="W_p,l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "link_area",
                "Section area of the link.",
                unit="mm**2",
                symbol="A",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "link_shear_resistance",
                "Shear resistance V_l of the link.",
                unit="kN",
                symbol="V_l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "link_shear_resistance_axial",
                "Shear resistance V_lc of the link with axial force.",
                unit="kN",
                symbol="V_lc",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            _force("link_gravity_axial", "Link axial force from the representative gravity load.", "N_GE"),
            _force("link_horizontal_axial", "Link axial force from the horizontal fortification earthquake.", "N_Ehk2"),
            _force("link_vertical_axial", "Link axial force from the vertical fortification earthquake.", "N_Evk2"),
            _force("gravity_shear", "Link shear from the representative gravity load.", "V_GE"),
            Param(
                "horizontal_shear",
                "Link shear from the horizontal fortification earthquake.",
                unit="kN",
                symbol="V_Ehk2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            _force("vertical_shear", "Link shear from the vertical fortification earthquake.", "V_Evk2"),
        ),  # fmt: skip
        outputs=(
            Output("minimum_coefficient", "Minimum performance coefficient of the plastic zone.", "1", "Ω_min"),
            Output("actual_coefficient", "Actual performance coefficient Ω_0 of the plastic zone.", "1", "Ω_0"),
            Output("coefficient_ratio", "Ω_0/Ω_min.", "1"),
            Output("ductility_class", "Lowest ductility class, 1 = class I to 5 = class V.", "1"),
            Output("overstrength_factor", "η_y.", "1", "η_y"),
            Output("non_dissipative_factor", "1.1η_y, the least β_e outside the plastic zone.", "1", "β_e"),
            Output("brace_system_factor", "β_br,ei = 1.1η_y(1 + 0.7β_i).", "1", "β_br"),
            Output("reference_level_start", "Table 17.1.4-1: performance n to 7 is suggested; this is n.", "1"),
            Output("link_axial_force", "N_p,l = N_GE + 0.28N_Ehk2 + 0.4N_Evk2.", "kN", "N_p,l", intermediate=True),
            Output("bending_coefficient", "Link coefficient from bending.", "1", intermediate=True),
            Output("shear_coefficient", "Link coefficient from shear.", "1", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "Ω_min = 1.10, 0.9, 0.70, 0.55, 0.45, 0.35, 0.28 (levels 1 to 7)",
            "Ω_i ≥ β_e·Ω_i,min,   β_e = 1.0 (plastic zone), ≥ 1.1η_y (others)",
            "frame: Ω_0 = (W_E·f_y − M_GE − 0.4M_Evk2)/M_Ehk2",
            "brace: Ω_0 = (N'_br − N'_GE − 0.4N'_Evk2)/((1 + 0.7β_i)·N'_Ehk2)",
            "link: N_p,l = N_GE + 0.28N_Ehk2 + 0.4N_Evk2",
            "N_p,l ≤ 0.15A·f_y: lesser of (W_p,l·f_y − M_GE − 0.4M_Evk2)/M_Ehk2",
            "and (V_l − V_GE − 0.4V_Evk2)/V_Ehk2",
            "N_p,l > 0.15A·f_y: 1.2W_p,l·f_y[1 − N_p,l/(A·f_y)] and V_lc instead",
            "β_br,ei = 1.1η_y(1 + 0.7β_i),   β_i ≤ 0.714",
        ),
        assumptions=(
            "The minimum is raised by the irregularity increase (15 % to 50 % for irregular structures).",
            "Expression (17.2.2-2) is printed with 0.4M_Ehk2 in the numerator and M_Evk2 in the denominator; it is "
            "read as (W_E·f_y − M_GE − 0.4M_Evk2)/M_Ehk2, the form of (17.2.2-5) and of the other systems.",
            "Q345GJ, Q390, Q420 and Q460 use the Q345 rows and columns of table 17.2.2-3.",
            "Table 17.1.4-1 is a reference only and is applied to the standard category.",
        ),
        limitations=(
            "Only the coefficients are found; W_E, the brace and link resistances and the earthquake actions are "
            "inputs.",
            "The capacity checks of other members (17.2.3 to 17.2.12) and the detailing for each ductility class "
            "(17.3) are not covered.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-8506", "mechanical/G-8505", "mechanical/G-1408"),
        formula=_formula,
    )
)

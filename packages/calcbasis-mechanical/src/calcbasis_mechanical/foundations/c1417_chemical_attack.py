"""mechanical/C-1417 — Chemical attack of ground water and soil on concrete (GB/T 50476, GB 50021)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50021, gb50476, not_negative

CALC_ID = "mechanical/C-1417"
SCOPE = "Follows GB/T 50476-2019 and GB 50021-2001 (2009). Marine water and de-icing salt spray are not covered."
# lower limits of the classes C, D, E and the end of E, Tables 7.2.1 and 7.2.3
_SULFATE_WATER = {"ordinary": (200.0, 1000.0, 4000.0, 10000.0), "dry_or_high": (200.0, 500.0, 2000.0, 5000.0)}
_SULFATE_SOIL = {"ordinary": (300.0, 1500.0, 6000.0, 15000.0), "dry_or_high": (300.0, 750.0, 3000.0, 7500.0)}
_NONE = 1e99
# lower limits of the grades weak, medium and strong, Tables 12.2.1, 12.2.2 and 12.2.4 of GB 50021
_SULFATE = {"1": (200.0, 500.0, 1500.0), "2": (300.0, 1500.0, 3000.0), "3": (500.0, 3000.0, 6000.0)}
_MAGNESIUM = {"1": (1000.0, 2000.0, 3000.0), "2": (2000.0, 3000.0, 4000.0), "3": (3000.0, 4000.0, 5000.0)}
_ACID = {"permeable": (6.5, 5.0, 4.0), "tight": (5.0, 4.0, 3.5)}
_CARBONIC = {"permeable": (15.0, 30.0, 60.0), "tight": (30.0, 60.0, _NONE)}
_CHLORIDE_SOIL = {"permeable": (400.0, 750.0, 7500.0), "tight": (250.0, 500.0, 5000.0)}


def _count(value, limits, strict=False):
    return sum(value > x * (1.0 + 1e-9) if strict else value >= x * (1.0 - 1e-9) for x in limits)


def _formula(v, ctx):
    dry_wet, soil, site = v["wetting"] == "dry_wet", v["permeability"], v["site_class"]
    names = (
        "sulfate_water",
        "sulfate_soil",
        "magnesium_water",
        "ph",
        "carbonic_water",
        "chloride_water",
        "chloride_soil",
    )
    if all(v[n] is None for n in names):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give at least one test result of the water or the soil.",
            hint="Sulfate, chloride and the pH value decide in most cases.",
        )
    classes, grades = [], [0]

    def add(value, limits, eased):
        level = _count(value, limits)
        if level:
            classes.append(2 + (max(level - 1, 1) if eased and level < 4 else level))

    tight = soil == "tight"
    if v["sulfate_water"] is not None:
        add(v["sulfate_water"], _SULFATE_WATER[v["climate"]], not dry_wet and v["climate"] == "ordinary")
        grades.append(
            _count(v["sulfate_water"], [x * (1.0 if dry_wet or site == "3" else 1.3) for x in _SULFATE[site]], True)
        )
    if v["sulfate_soil"] is not None:
        add(v["sulfate_soil"], _SULFATE_SOIL[v["climate"]], (tight or not dry_wet) and v["climate"] == "ordinary")
        grades.append(
            _count(
                v["sulfate_soil"], [1.5 * x * (1.0 if dry_wet or site == "3" else 1.3) for x in _SULFATE[site]], True
            )
        )
    if v["magnesium_water"] is not None:
        add(v["magnesium_water"], (300.0, 1000.0, 3000.0), tight)
        grades.append(_count(v["magnesium_water"], _MAGNESIUM[site], True))
    if v["ph"] is not None:
        level = sum(v["ph"] <= x + 1e-9 for x in (6.5, 5.5)) + (v["ph"] < 4.5 - 1e-9)
        if level:
            classes.append(2 + (max(level - 1, 1) if tight else level))
        grades.append(sum(v["ph"] < x - 1e-9 for x in _ACID[soil]))
    if v["carbonic_water"] is not None:
        add(v["carbonic_water"], (15.0, 30.0, 60.0, 100.0), tight)
        grades.append(_count(v["carbonic_water"], _CARBONIC[soil], True))
    chemical = max(classes, default=0)
    if chemical and classes.count(chemical) > 1 and v["raise_combined"] == "yes":
        chemical += 1
    if chemical > 5:
        chemical = 6
        ctx.warn("beyond_class_e", "The attack is stronger than class V-E. The standard asks for a special study.")
    steel, salt = 0, 0
    for name, limits, bars in (
        ("chloride_water", (100.0, 500.0, 5000.0), (100.0, 500.0, 5000.0) if dry_wet else (10000.0, 20000.0)),
        ("chloride_soil", (150.0, 750.0, 7500.0), _CHLORIDE_SOIL[soil]),
    ):
        if v[name] is None:
            continue
        level = _count(
            v[name], limits[:1] if not dry_wet else (limits[0], limits[1] * (1.0 + 2e-9), limits[2] * (1.0 + 2e-9))
        )
        salt = max(salt, 2 + level if level else 0)
        steel = max(steel, _count(v[name], bars, True))
    if not dry_wet and v["chloride_water"] is not None and v["chloride_water"] > 20000.0 * (1.0 + 1e-9):
        ctx.warn(
            "chloride_study",
            "GB 50021 has no grade for more than 20 000 mg/L of chloride on concrete that stays under water. Study the case.",
        )
    if (v["ph"] is not None and v["ph"] < 3.5) or (
        v["sulfate_water"] is not None and v["sulfate_water"] > 1500.0 and v["flowing"] == "yes"
    ):
        ctx.warn("coating_needed", "GB/T 50476, 7.4.2 asks for a protective layer on the concrete.")
    return {
        "chemical_class": float(chemical),
        "chloride_class": float(salt),
        "concrete_grade": float(max(grades)),
        "steel_grade": float(steel),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Chemical attack of ground water and soil on concrete (GB/T 50476, GB 50021)",
        version="1.0.0",
        summary="Exposure class of foundation concrete in water or soil with sulfate, magnesium, acid, carbonic acid or chloride by GB/T 50476-2019, and the corrosion grades of GB 50021.",
        keywords=(
            "sulfate attack",
            "chemical attack on concrete",
            "aggressive ground water",
            "chloride exposure",
            "exposure class",
            "durability",
            "acid water",
            "硫酸盐腐蚀",
            "氯盐腐蚀",
            "化学腐蚀环境",
            "环境作用等级",
            "地下水腐蚀性",
            "土的腐蚀性评价",
            "耐久性设计",
            "GB/T 50476",
            "GB 50021",
        ),
        inputs=(
            not_negative("sulfate_water", "Sulfate (SO4) in the water.", "mg/L", "c_S", False),
            not_negative("sulfate_soil", "Sulfate (SO4) in the soil, dissolved in water.", "mg/kg", "w_S", False),
            not_negative("magnesium_water", "Magnesium in the water.", "mg/L", "c_Mg", False),
            Param("ph", "pH value of the water.", symbol="pH", hard_min=0.0, hard_max=14.0, required=False),
            not_negative("carbonic_water", "Aggressive carbon dioxide in the water.", "mg/L", "c_CO2", False),
            not_negative("chloride_water", "Chloride in the water.", "mg/L", "c_Cl", False),
            not_negative("chloride_soil", "Chloride in the soil.", "mg/kg", "w_Cl", False),
            Param(
                "wetting",
                "Does the concrete get wet and dry in turn, or does it always stay under water?",
                kind="choice",
                choices=("dry_wet", "immersed"),
                default="dry_wet",
                default_reason="the harder case",
            ),
            Param(
                "permeability",
                "Ground beside the concrete: permeable is gravel, sand or open water, tight is silt or clay.",
                kind="choice",
                choices=("permeable", "tight"),
                default="permeable",
                default_reason="the harder case",
            ),
            Param(
                "climate",
                "dry_or_high for a dry climate (dryness index of 1.5 or more) or a height above 3000 m.",
                kind="choice",
                choices=("ordinary", "dry_or_high"),
                default="ordinary",
                default_reason="most places",
            ),
            Param(
                "site_class",
                "Site class of GB 50021, Table G.0.1: 1 dry or high region with permeable ground or open water, or one side of the concrete in air; 2 the same regions with tight ground, or a humid region with permeable or wet ground; 3 moist tight ground, or permeable ground above the water table.",
                kind="choice",
                choices=("1", "2", "3"),
                default="1",
                default_reason="the harder case",
            ),
            Param(
                "raise_combined",
                "Raise the class by one when two substances reach the same highest class?",
                kind="choice",
                choices=("yes", "no"),
                default="yes",
                default_reason="they can make each other worse",
            ),
            Param(
                "flowing",
                "Does the water flow past the concrete?",
                kind="choice",
                choices=("yes", "no"),
                default="no",
                default_reason="ground water moves slowly",
            ),
        ),
        outputs=(
            Output(
                "chemical_class",
                "Class of the chemical attack by GB/T 50476: 0 none, 3 V-C, 4 V-D, 5 V-E, 6 beyond.",
                "1",
                "K_V",
            ),
            Output(
                "chloride_class",
                "Class of the chloride attack by GB/T 50476: 0 none, 3 IV-C, 4 IV-D, 5 IV-E.",
                "1",
                "K_IV",
            ),
            Output(
                "concrete_grade",
                "Corrosion of the concrete by GB 50021: 0 slight, 1 weak, 2 medium, 3 strong.",
                "1",
                "G_c",
            ),
            Output(
                "steel_grade",
                "Corrosion of the reinforcement by GB 50021: 0 slight, 1 weak, 2 medium, 3 strong.",
                "1",
                "G_s",
            ),
        ),
        formulas=(
            "K_V = highest class of SO4, Mg, pH and CO2 (Tables 7.2.1, 7.2.3)",
            "K_V one lower, not below V-C: always under water, or tight ground",
            "K_V one higher: two substances in the same highest class",
            "K_IV from the chloride (Table 6.2.5); under water IV-C",
            "G_c, G_s = highest grade of Tables 12.2.1, 12.2.2 and 12.2.4",
            "sulfate limits of G_c: ×1.3 under water (site 1, 2), ×1.5 for soil",
        ),
        assumptions=(
            "A value on the limit of two classes of GB/T 50476 counts for the higher class of sulfate, magnesium and carbon dioxide.",
            "Only one of the two reliefs (under water, tight ground) is used at a time.",
            "The table rows for ammonium, alkali, total salt and hydrogen carbonate of GB 50021 are left out.",
        ),
        limitations=(
            SCOPE,
            "Concrete grade, water to binder ratio and cover for the class are in Tables 6.3.2 and 7.3.2 of GB/T 50476.",
            "Water under high pressure or in strong flow needs a higher class.",
            "Limits for soil in GB 50021 use the total dissolved salt of its test method.",
        ),
        sources=(
            gb50476("6.2.5, 7.2.1 to 7.2.3, 7.4.2", "Classes of the attack by chlorides and chemicals."),
            gb50021("12.2.1 to 12.2.4 and Appendix G", "Corrosion grades and site classes."),
        ),
        related=(
            "mechanical/C-1416",
            "mechanical/C-1402",
        ),
        formula=_formula,
    )
)

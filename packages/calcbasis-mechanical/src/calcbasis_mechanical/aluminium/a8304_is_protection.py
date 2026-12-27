"""mechanical/A-8304 — protection of aluminium structures (IS 8147:1976)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import EPS, bad, choice, positive
from ._is8147 import IS_NOTE, is8147

CALC_ID = "mechanical/A-8304"

EXPOSURES = ("dry", "mild", "industrial_moderate", "industrial_severe", "marine", "sea_water")
GENERAL = {"A": (0, 0, 0, 1, 0, 0), "B": (0, 0, 1, 1, 1, 2), "C": (0, 1, 1, 2, 2, 2)}  # table 18; 2: not recommended
# tables 19 to 22; 0: not recommended
JOINTS = {
    "aluminium": {"A": (1, 1, 1, 2, 2, 3), "B": (1, 1, 1, 2, 2, 0), "C": (1, 2, 1, 0, 0, 0)},
    "aluminium_ferrous": {"A": (1, 1, 2, 4, 3, 5), "B": (1, 1, 2, 4, 4, 0), "C": (1, 2, 2, 0, 0, 0)},
    "galvanized_steel": {"A": (1, 1, 2, 4, 3, 5), "B": (1, 1, 2, 4, 4, 0), "C": (1, 2, 2, 0, 0, 0)},
    "steel_iron_lead": {"A": (1, 2, 2, 4, 4, 5), "B": (1, 2, 2, 4, 4, 0), "C": (1, 2, 3, 0, 0, 0)},
    "corrosion_resisting_steel": {"A": (1, 1, 2, 3, 3, 5), "B": (1, 1, 2, 3, 3, 0), "C": (1, 2, 3, 0, 0, 0)},
}
STEELS = ("steel", "galvanized_steel", "corrosion_resisting_steel")
FASTENERS = {
    "aluminium": ("aluminium", *STEELS),
    "galvanized_steel": ("galvanized_steel",),
    "steel_iron_lead": STEELS,
    "corrosion_resisting_steel": STEELS,
    "copper": ("copper",),
}


def _formula(v, ctx):
    rating, place = v["durability"], EXPOSURES.index(v["exposure"])
    metal, bolts = v["joined_metal"], v["fastener"]
    level = GENERAL[rating][place]
    if rating == "B" and v["exposure"] in ("industrial_moderate", "marine") and v["thickness"] > 3.15 * (1.0 + EPS):
        level = 0
    allowed = FASTENERS[metal]
    if bolts not in allowed:
        raise bad("These bolts are not allowed with this metal.", "Use one of: " + ", ".join(allowed) + ".")
    if bolts == "corrosion_resisting_steel" and v["exposure"] == "sea_water":
        raise bad("Bolts of corrosion-resisting steel are not allowed under sea water.", "Use another bolt material.")
    if metal == "copper":
        if rating == "C":
            raise bad("Alloys of rating C must not touch copper.", "Use an alloy of rating A or B.")
        ctx.warn("avoid_copper", "Contact with copper should be avoided.")
        step = 3 if v["exposure"] == "mild" else 5
    elif metal == "aluminium":
        step = JOINTS["aluminium" if bolts == "aluminium" else "aluminium_ferrous"][rating][place]
        if step == 4 and bolts == "corrosion_resisting_steel":
            step = 3
    else:
        step = JOINTS[metal][rating][place]
    if level == 2 or step == 0:
        ctx.warn("not_recommended", "The code does not recommend this alloy in this place.")
    return {"protection_level": float(level), "joint_procedure": float(step), "insulate": float(step == 5)}


register(
    Calculation(
        id=CALC_ID,
        name="Corrosion protection of aluminium structures and joints (IS 8147)",
        version="1.0.1",
        summary=(
            "General protection of an aluminium structure and the procedure for its joints with aluminium, "
            "steel, lead or copper, by the environment, to IS 8147."
        ),
        keywords=(
            "IS 8147 protection aluminium durability rating",
            "aluminium joint to steel protection procedure IS 8147",
            "Indian standard aluminum corrosion protection table",
            "印标 铝结构 防腐 耐久等级",
            "IS 8147 铝 钢 接触面 防护",
        ),
        inputs=(
            choice("durability", "Durability rating of the alloy; with several alloys the lowest one.", "A", "B", "C"),
            positive("thickness", "Thickness of the material.", "mm", "t"),
            choice(
                "exposure",
                (
                    "Environment. marine is without industry, within about 0.5 km of the coast; industrial also "
                    "covers industrial marine places."
                ),
                "dry",
                "mild",
                "industrial_moderate",
                "industrial_severe",
                "marine",
                "sea_water",
            ),
            choice(
                "joined_metal",
                "Metal that the aluminium is joined to.",
                "aluminium",
                "galvanized_steel",
                "steel_iron_lead",
                "corrosion_resisting_steel",
                "copper",
            ),
            choice(
                "fastener",
                "Material of the bolts or rivets.",
                "aluminium",
                "steel",
                "galvanized_steel",
                "corrosion_resisting_steel",
                "copper",
            ),
        ),
        outputs=(
            Output("protection_level", "Structure as a whole: 0 none, 1 protection, 2 not recommended.", "1", "k_P"),
            Output("joint_procedure", "Procedure 1 to 5 for the contact faces; 0 if not recommended.", "1", "k_J"),
            Output("insulate", "1 if the two metals must be insulated from each other.", "1", "k_i"),
        ),
        formulas=(
            "k_P: table 18; rating B above 3.15 mm needs no protection in moderate industrial and marine places",
            (
                "k_J: table 19 for aluminium, 20 for galvanized steel, 21 for steel, iron and lead, 22 for "
                "corrosion-resisting steel"
            ),
            (
                "aluminium with ferrous bolts: values in brackets of table 19; 3 in place of 4 for "
                "corrosion-resisting bolts"
            ),
            "copper: k_J = 3 in mild places, otherwise 5",
            "k_i = 1 for k_J = 5",
        ),
        assumptions=(
            (
                "1: no treatment, paint only for looks. 2: clean, prime both faces and join wet, prime the "
                "heads of steel bolts. 3: as 2 with a jointing compound or gasket. 4: as 3 with metal spray on "
                "the edges and heads of steel. 5: as 4 with full insulation."
            ),
        ),
        limitations=(
            IS_NOTE,
            (
                "For copper in dry places the rule for all other environments is used as written, which is on "
                "the safe side."
            ),
            (
                "For lead, bolts of corrosion-resisting steel are not allowed either; the calculation cannot "
                "tell lead from steel."
            ),
            (
                "Welded joints of rating B outside dry places and of rating C everywhere are sealed against "
                "moisture before painting."
            ),
        ),
        sources=(is8147("18.2, 21.1 to 21.6, tables 18 to 22", "Protection of structures and joints."),),
        related=(
            "mechanical/A-8301",
            "mechanical/A-8302",
            "mechanical/A-6301",
        ),
        formula=_formula,
    )
)

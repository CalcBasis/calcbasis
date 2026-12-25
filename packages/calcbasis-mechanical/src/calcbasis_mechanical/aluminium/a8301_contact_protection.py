"""mechanical/A-8301 — aluminium in contact with other metals (EN 1999-1-1)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, choice, en1999

CALC_ID = "mechanical/A-8301"

EXPOSURES = (
    "rural_dry",
    "rural_mild",
    "industrial_moderate",
    "industrial_severe",
    "marine",
    "marine_industrial_moderate",
    "marine_industrial_severe",
    "fresh_water",
    "sea_water",
)
# table D.2, contact faces (M); a and z are further treatments
CONTACT = {
    "aluminium": ("0", "0", "0/X", "X a", "0/X", "0/X a", "X a z", "X", "X"),
    "coated_steel": ("0", "0", "0/X a", "X a z", "0/X a", "0/X a", "X a z", "X z", "Y (Z) z"),
    "stainless_steel": ("0", "0", "0/X a", "X a z", "0/X a", "0/X a", "X a", "Y (X) (Z)", "Y (Z)"),
}
# table D.2, bolts and rivets (B/R): first digit treatment 1, second digit treatment 2; 1 stands for an entry in brackets
FIXING = {
    ("aluminium", "aluminium"): ("00", "00", "00", "20", "10", "10", "20", "20", "20"),
    ("aluminium", "stainless_steel"): ("00", "00", "00", "20", "10", "20", "20", "20", "22"),
    ("aluminium", "zinc_coated_steel"): ("00", "01", "11", "21", "11", "11", "21", "22", "22"),
    ("coated_steel", "aluminium"): ("00", "00", "00", "20", "10", "10", "20", "20", "22"),
    ("coated_steel", "stainless_steel"): ("00", "00", "00", "20", "00", "10", "20", "21", "22"),
    ("coated_steel", "zinc_coated_steel"): ("00", "01", "01", "21", "11", "21", "21", "22", "22"),
    ("stainless_steel", "aluminium"): ("00", "00", "00", "20", "10", "10", "20", "22", "22"),
    ("stainless_steel", "stainless_steel"): ("00", "00", "00", "20", "00", "10", "20", "20", "22"),
    ("stainless_steel", "zinc_coated_steel"): ("00", "01", "01", "21", "11", "11", "21", "22", "22"),
}


def _formula(v, ctx):
    place = EXPOSURES.index(v["exposure"])
    contact = CONTACT[v["joined_metal"]][place].split()
    fixing = FIXING[v["joined_metal"], v["fastener"]][place]
    seal, coat = int(fixing[0]), int(fixing[1])
    level = {"0": 0, "0/X": 1, "X": 2, "Y": 3}[contact[0]]
    if level == 3:
        choices = (
            ""
            if "(X)" not in contact
            else " Painting both faces wet on wet can be enough after a study of the conditions."
        )
        ctx.warn(
            "insulate",
            "The two metals must be kept apart by gaskets, sleeves and washers that do not conduct. If the force passes through the contact, seal the whole joint outside instead."
            + choices,
        )
    if level == 1 or seal == 1 or coat == 1:
        ctx.warn(
            "judge_conditions", "At least one measure depends on dirt, moisture, inspection and life of the structure."
        )
    return {
        "contact_level": float(level),
        "paint_adjacent": float("a" in contact),
        "protect_zinc": float("z" in contact),
        "seal_fasteners": float(seal),
        "coat_fasteners": float(coat),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Corrosion protection where aluminium touches other metals (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Treatment of the contact faces and of the bolts or rivets where aluminium is joined to "
            "aluminium, zinc-coated, painted or stainless steel, by annex D of Eurocode 9."
        ),
        keywords=(
            "galvanic corrosion aluminium stainless steel contact",
            "aluminum steel joint corrosion protection table",
            "EN 1999-1-1 table D.2 crevice galvanic",
            "铝 不锈钢 接触 电偶腐蚀 防护",
            "EN 1999 附录 D 异种金属 接触 防护",
        ),
        inputs=(
            choice(
                "joined_metal",
                "Metal that touches the aluminium. coated_steel is zinc-coated or painted steel.",
                "aluminium",
                "coated_steel",
                "stainless_steel",
            ),
            choice("fastener", "Material of the bolts or rivets.", "aluminium", "stainless_steel", "zinc_coated_steel"),
            choice(
                "exposure",
                (
                    "Place of the structure: rural, industrial or urban, marine without industry, marine with "
                    "industry, or under water."
                ),
                "rural_dry",
                "rural_mild",
                "industrial_moderate",
                "industrial_severe",
                "marine",
                "marine_industrial_moderate",
                "marine_industrial_severe",
                "fresh_water",
                "sea_water",
            ),
        ),
        outputs=(
            Output(
                "contact_level",
                "Contact faces: 0 nothing, 1 by conditions, 2 clean, prime and join wet, 3 insulate.",
                "1",
                "k_M",
            ),
            Output(
                "seal_fasteners", "Washers or compound under heads and nuts: 0 no, 1 by conditions, 2 yes.", "1", "k_1"
            ),
            Output("coat_fasteners", "Prime coat over heads and nuts: 0 no, 1 by conditions, 2 yes.", "1", "k_2"),
            Output(
                "paint_adjacent",
                "1 if the metal next to the contact may need paint where dirt or water stays.",
                "1",
                "k_a",
            ),
            Output("protect_zinc", "1 if zinc-coated parts may need more protection as a whole.", "1", "k_z"),
        ),
        formulas=(
            "k_M: treatment of the contact faces by table D.2 (0, 0/X, X, Y)",
            "k_1: treatment 1 of the bolts or rivets, 1 if it is in brackets",
            "k_2: treatment 2 of the bolts or rivets, 1 if it is in brackets",
            "k_a, k_z: further treatments a and z",
        ),
        assumptions=("The aluminium parts themselves are protected as a whole by table D.1 (A-8302).",),
        limitations=(
            EN_NOTE,
            ("Contact with copper or water that runs off copper is not in the table and must be avoided."),
            "For sheet in roofs and walls EN 508-2 applies.",
            "The details of each treatment are in EN 1090-3.",
        ),
        sources=(en1999("Annex D, D.3.3 and table D.2", "Protection at contacts of metals."),),
        related=(
            "mechanical/A-8302",
            "mechanical/A-8304",
            "mechanical/A-6502",
        ),
        formula=_formula,
    )
)

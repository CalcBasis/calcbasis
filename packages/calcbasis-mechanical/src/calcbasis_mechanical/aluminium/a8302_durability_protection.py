"""mechanical/A-8302 — durability rating and protection (EN 1999-1-1)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, EPS, choice, en1999, positive

CALC_ID = "mechanical/A-8302"

EXPOSURES = (
    "rural",
    "industrial_moderate",
    "industrial_severe",
    "marine",
    "marine_moderate",
    "marine_severe",
    "fresh_water",
    "sea_water",
)
# table D.1: 0 none, 1 by conditions, 2 needed, 3 not recommended
PROTECTION = {
    "A": (0, 0, 1, 0, 0, 1, 0, 1),
    "B_thin": (0, 0, 1, 1, 1, 1, 2, 2),
    "B": (0, 0, 0, 0, 0, 1, 1, 2),
    "C": (0, 0, 1, 0, 0, 1, 1, 3),
}


def _formula(v, ctx):
    rating = max(v["durability"], v["other_durability"] or "A")
    row = "B_thin" if rating == "B" and v["thickness"] < 3.0 * (1.0 - EPS) else rating
    place = EXPOSURES.index(v["exposure"])
    level = PROTECTION[row][place]
    wet = v["exposure"] in ("fresh_water", "sea_water")
    if level == 3:
        ctx.warn("not_recommended", "This alloy must not be used in sea water.")
    elif level == 1:
        ctx.warn(
            "judge_conditions",
            "The need depends on dirt, moisture, inspection and life of the structure. Write the decision into the specification.",
        )
    if wet and rating != "A" and level != 3:
        ctx.warn("prefer_rating_a", "Under water alloys of rating A are the better choice.")
    haz = rating == "C" and place != 0 and level != 3
    if haz:
        ctx.warn("weld_zones", "Check the heat-affected zones of alloy 7020 if it is not heat treated after welding.")
    coats = {"none": 0, "concrete_face": 1 if v["exposure"] == "rural" else 2, "embedded_in_concrete": 2, "soil": 2}[
        v["contact"]
    ]
    if v["contact"] == "concrete_face" and wet:
        ctx.warn(
            "wet_contact",
            "Contact with concrete under water should be avoided. If it is needed, separate the materials with mastic or a heavy damp course.",
        )
    out = {
        "protection_level": float(level),
        "rating_used": float("ABC".index(rating) + 1),
        "bitumen_coats": float(coats),
        "check_weld_zones": float(haz),
    }
    if v["contact"] == "embedded_in_concrete":
        out["coat_overlap"] = 75.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Corrosion protection of aluminium by durability rating (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Need for corrosion protection of an aluminium structure by its durability rating, thickness "
            "and exposure, and coats of bitumen paint against concrete and soil, by annex D of Eurocode 9."
        ),
        keywords=(
            "aluminium durability rating A B C protection",
            "does aluminum need painting marine industrial exposure",
            "EN 1999-1-1 table D.1 corrosion protection",
            "铝合金 耐久等级 防腐 涂装",
            "EN 1999 附录 D 海洋 工业 环境 防护",
        ),
        inputs=(
            choice(
                "durability",
                "Durability rating of the alloy in tables 3.1a and 3.1b of the code: A best, C lowest.",
                "A",
                "B",
                "C",
            ),
            choice(
                "other_durability",
                "Rating of a second alloy or of the weld metal; the lower rating counts.",
                "A",
                "B",
                "C",
                required=False,
            ),
            positive("thickness", "Smallest thickness of the material.", "mm", "t"),
            choice(
                "exposure",
                (
                    "Place of the structure: rural, industrial or urban, marine without industry, marine with "
                    "industry, or under water."
                ),
                "rural",
                "industrial_moderate",
                "industrial_severe",
                "marine",
                "marine_moderate",
                "marine_severe",
                "fresh_water",
                "sea_water",
            ),
            choice(
                "contact",
                "Contact with concrete, masonry or soil.",
                "none",
                "concrete_face",
                "embedded_in_concrete",
                "soil",
                default="none",
                default_reason="No contact.",
            ),
        ),
        outputs=(
            Output(
                "protection_level",
                "0 none needed, 1 depends on the conditions, 2 needed, 3 alloy not recommended.",
                "1",
                "k_P",
            ),
            Output("rating_used", "Rating that counts: 1 for A, 2 for B, 3 for C.", "1", "k_D"),
            Output("bitumen_coats", "Least number of coats of bitumen paint on the contact.", "1", "n_c"),
            Output("coat_overlap", "Least height of the coats above the concrete.", "mm", "h_c"),
            Output("check_weld_zones", "1 if the heat-affected zones need a check.", "1", "k_w"),
        ),
        formulas=(
            "k_D: lowest rating of all alloys and weld metals",
            ("k_P: table D.1 for the rating, thickness and exposure; rating B has two rows, below and from 3 mm"),
            "concrete face: n_c = 1 in rural air, 2 in industrial or marine air",
            "in concrete: n_c = 2 up to h_c = 75 mm above it; in soil: n_c = 2",
        ),
        assumptions=(
            (
                "The local climate at the structure is used, not that of the region: a site near a chimney or "
                "the surf can be more severe."
            ),
        ),
        limitations=(
            EN_NOTE,
            "Concrete with chlorides needs coal tar pitch and a seal over the finished joint.",
            "Contact with other metals is covered by mechanical/A-8301.",
            "Appearance is not covered. Anodizing and coatings also serve looks.",
        ),
        sources=(en1999("Annex D, D.2, D.3.2 and D.3.4, table D.1", "Need for protection by exposure."),),
        related=(
            "mechanical/A-8301",
            "mechanical/A-8303",
            "mechanical/A-8304",
        ),
        formula=_formula,
    )
)

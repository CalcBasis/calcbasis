"""mechanical/J-9104 — height limits of traditional timber houses in earthquakes (GB/T 50011)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..masonry._common import gb50011

CALC_ID = "mechanical/J-9104"


def _formula(v, ctx):
    if v["system"] == "post_and_beam":
        height, storeys = 3.0, 1.0
    elif v["intensity"] == "9":
        height, storeys = 3.3, 1.0
    else:
        height, storeys = 6.0, 2.0
    use = max(v["height"] / height, v["storeys"] / storeys)
    if use > 1.0 + 1e-9:
        ctx.warn("too_high", "The house is higher or has more storeys than the code recommends.")
    return {"utilization": use, "height_limit": height, "storey_limit": storeys}


register(
    Calculation(
        id=CALC_ID,
        name="Height limits of traditional timber houses in earthquakes (GB/T 50011)",
        version="1.0.0",
        summary="Checks storeys and height of houses with timber posts and trusses, column-and-tie frames or posts and beams against the earthquake code.",
        keywords=(
            "timber house height",
            "column-and-tie frame",
            "post and beam house",
            "rural house",
            "穿斗木构架",
            "木柱木屋架",
            "木柱木梁",
            "高度限值",
            "层数限值",
            "GB/T 50011",
            "timber",
            "木结构",
        ),
        inputs=(
            Param(
                "system",
                "post_and_truss: timber posts with roof trusses. column_and_tie: Chinese chuandou frame. post_and_beam: timber posts and beams.",
                kind="choice",
                choices=("post_and_truss", "column_and_tie", "post_and_beam"),
            ),
            Param("intensity", "Earthquake intensity.", kind="choice", choices=("6", "7", "8", "9")),
            Param("storeys", "Number of storeys.", symbol="n", hard_min=1.0, whole=True),
            Param(
                "height",
                "Total height, from the ground to the eaves.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Largest utilization. Safe up to 1.", "1", "u"),
            Output("height_limit", "Largest height.", "m", "H_max"),
            Output("storey_limit", "Largest number of storeys.", "1", "n_max"),
        ),
        formulas=(
            "u = max(H/H_max, n/n_max)",
            "H_max = 6 m, n_max = 2 at 6 to 8; 3.3 m and 1 at 9; posts and beams: 3 m and 1",
        ),
        assumptions=("The height is counted to the eaves, as for other low buildings in this code.",),
        limitations=(
            "Follows GB/T 50011-2010 with its later revision, section 11.3, for houses in towns and villages. Modern timber frames follow GB 50005 and GB/T 51226.",
            "The limits are recommendations, apart from the height of 3.3 m at intensity 9.",
            "Walls around the posts, joints, braces and the size of the posts have their own rules in 11.3.",
        ),
        sources=(gb50011("11.3.3", "Heights and storeys of timber houses by system and intensity."),),
        related=(
            "mechanical/J-8001",
            "mechanical/J-9101",
        ),
        formula=_formula,
    )
)

"""mechanical/L-4306 — wind pressure in Japan, Enforcement Order Article 87 and Notice 1454."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-4306"
TERRAIN = {"I": (5.0, 250.0, 0.10), "II": (5.0, 350.0, 0.15), "III": (5.0, 450.0, 0.20), "IV": (10.0, 550.0, 0.27)}
GUST = {"II": (2.2, 2.0), "III": (2.5, 2.1)}  # height up to 10 m, from 40 m


def _formula(v, ctx):
    low, gradient, alpha = TERRAIN[v["terrain"]]
    height = v["height"]
    er = 1.7 * (max(height, low) / gradient) ** alpha * v["terrain_speed_factor"]
    gust = v["gust_factor"]
    if gust is None:
        if v["terrain"] not in GUST:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: give gust_factor for terrain {v['terrain']}.",
                hint="The table of the notice was read for terrain II and III only.",
            )
        short, tall = GUST[v["terrain"]]
        gust = short + (tall - short) * (min(max(height, 10.0), 40.0) - 10.0) / 30.0
    exposure = er**2 * gust
    pressure = 0.6 * exposure * v["wind_speed"] ** 2 / 1000.0
    out = {
        "velocity_pressure": pressure,
        "exposure_factor": exposure,
        "height_factor": er,
        "gust_factor": gust,
        "cladding_pressure": 0.6 * er**2 * v["wind_speed"] ** 2 / 1000.0,
    }
    if v["force_coefficient"] is not None:
        out["wind_pressure"] = pressure * v["force_coefficient"]
        if v["area"] is not None:
            out["wind_force"] = out["wind_pressure"] * v["area"]
    elif v["area"] is not None:
        raise CalcError("missing_input", f"{CALC_ID}: the wind force needs force_coefficient.", hint="Give the coefficient, or leave the area out.")  # fmt: skip
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wind pressure on buildings (Building Standard Law, Japan)",
        version="1.0.0",
        summary="Velocity pressure and wind force on the structural frame of a building in Japan from the reference wind speed, the terrain category and the height, to Article 87 of the Enforcement Order and Notice 1454 as amended in 2020.",
        keywords=(
            "Building Standard Law Japan wind",
            "Notice 1454 wind",
            "q = 0.6 E Vo^2",
            "Er Gf gust influence factor",
            "surface roughness category Japan",
            "日本风荷载",
            "日本建筑基准法 风压",
            "建设省告示1454",
            "地表面粗糙度分区 日本",
        ),
        inputs=(
            Param(
                "wind_speed",
                "Reference wind speed V_0 of the place, 30 to 46 m/s.",
                unit="m/s",
                symbol="V_0",
                hard_min=30.0,
                hard_max=46.0,
                range_reason="The range that the order sets for Japan.",
            ),
            Param(
                "height",
                "Mean of the building height and the eaves height.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=60.0,
                range_reason="Buildings above 60 m need a time history analysis with approval.",
            ),
            Param(
                "terrain",
                "Terrain category: I and IV only where the authority has set them; II near the sea or a large lake, or where set; III everywhere else.",
                kind="choice",
                choices=tuple(TERRAIN),
                default="III",
                default_reason="All land outside the areas of I, II and IV.",
            ),
            Param(
                "gust_factor",
                "Gust influence factor, when known; needed for terrain I and IV.",
                symbol="G_f",
                required=False,
                hard_min=1.0,
                hard_max=4.0,
            ),
            Param(
                "terrain_speed_factor",
                "Factor on the mean speed where a hill or another building speeds up the wind.",
                symbol="k_t",
                default=1.0,
                default_reason="No local effect.",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "force_coefficient",
                "Wind force coefficient: external minus internal pressure coefficient, with its sign.",
                symbol="C_f",
                required=False,
            ),
            Param(
                "area",
                "Area that the pressure acts on.",
                unit="m^2",
                symbol="A",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("velocity_pressure", "Velocity pressure for the structural frame.", "kPa", "q"),
            Output("wind_pressure", "Wind pressure.", "kPa", "p"),
            Output("wind_force", "Wind force on the area.", "kN", "P"),
            Output("exposure_factor", "Factor E.", "1", "E", True),
            Output("height_factor", "Factor of the mean wind speed over the height.", "1", "E_r"),
            Output("gust_factor", "Gust influence factor used.", "1", "G_f"),
            Output("cladding_pressure", "Mean velocity pressure, for peak coefficients of cladding.", "kPa", "q_m"),
        ),
        formulas=(
            "q = 0.6 E V_0², E = E_r² G_f",
            "E_r = 1.7 (max(H, Z_b)/Z_G)^α",
            "G_f by straight line between H = 10 m and H = 40 m: II 2.2 to 2.0, III 2.5 to 2.1",
            "p = q C_f, P = p A",
            "q_m = 0.6 E_r² V_0²",
        ),
        assumptions=("The terrain is the same on all sides.",),
        limitations=(
            "The reference wind speeds of the places and the tables of force coefficients are not included.",
            "For the ultimate check of large buildings the wind pressure is raised to 1.6 times.",
        ),
        sources=(
            Source(
                title="Ministry of Construction Notice 1454 (2000), as amended by Notice 1437 of 7 December 2020",
                publisher="Ministry of Land, Infrastructure, Transport and Tourism, Japan",
                license_status="method_cited",
                section="1, paragraph 2",
                note="Factor E_r with Z_b, Z_G and α for the four terrain categories, in force since 1 January 2022 (www.mlit.go.jp/common/001381085.pdf).",
            ),
            Source(
                title="Explanation of the terrain categories for wind pressure",
                publisher="Kumamoto Prefecture, Japan",
                license_status="method_cited",
                section="E = E_r² G_f, table of G_f",
                note="Gust influence factor of terrain II and III (www.pref.kumamoto.jp).",
            ),
            Source(
                title="Explanatory slides on Notice 1458 (2000)",
                publisher="Ministry of Land, Infrastructure, Transport and Tourism, Japan",
                license_status="method_cited",
                section="W = q C_f, q = 0.6 E_r² V_0²",
                note="Mean velocity pressure for cladding (www.mlit.go.jp, s20000523).",
            ),
        ),
        related=("mechanical/L-8306", "mechanical/L-4310", "mechanical/L-4302"),
        formula=_formula,
    )
)

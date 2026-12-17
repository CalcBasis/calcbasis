"""mechanical/V-1017 — empty, operating and test weight of a vessel with the centre of gravity of each."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-1017"
G = 9.80665

STATICS = Source(
    title="Weight cases of a vessel and centre of gravity of a system of masses (statics)",
    license_status="public_domain",
    note="Empty mass Σm_i of the installed parts; operating mass adds the contents in service; test mass adds "
    "the test liquid filling the vessel. The centre of gravity of each case is Σm·z/Σm.",
)


def _formula(v, ctx):
    rows = v["parts"]
    empty = sum(row["mass"] for row in rows)
    if empty <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the mass of the installed parts is zero.",
            hint="Give the mass of at least one part.",
        )
    moment = sum(row["mass"] * row["elevation"] for row in rows)
    operating = empty + v["operating_contents_mass"]
    test = empty + v["test_liquid_mass"]
    operating_moment = moment + v["operating_contents_mass"] * v["operating_contents_elevation"]
    test_moment = moment + v["test_liquid_mass"] * v["test_liquid_elevation"]
    if v["test_liquid_mass"] < v["operating_contents_mass"]:
        ctx.warn(
            "test_lighter_than_operating",
            "The test liquid is lighter than the operating contents: the operating case governs the supports.",
        )
    return {
        "empty_mass": empty,
        "operating_mass": operating,
        "test_mass": test,
        "empty_weight": empty * G / 1e3,
        "operating_weight": operating * G / 1e3,
        "test_weight": test * G / 1e3,
        "empty_centre_of_gravity": moment / empty,
        "operating_centre_of_gravity": operating_moment / operating,
        "test_centre_of_gravity": test_moment / test,
        "test_to_empty_ratio": test / empty,
    }


def _mass(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="kg", symbol=symbol, hard_min=0.0)


def _elevation(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="mm", symbol=symbol, hard_min=-1e6, hard_max=1e6)


register(
    Calculation(
        id=CALC_ID,
        name="Vessel empty, operating and test weight with centres of gravity",
        version="1.0.0",
        summary=(
            "Empty, operating and hydrostatic test mass and weight of a vessel from a list of installed parts "
            "and the mass of the contents, with the centre of gravity of each of the three cases."
        ),
        keywords=(
            "empty weight",
            "operating weight",
            "hydrotest weight",
            "test weight",
            "weight summary",
            "centre of gravity",
            "空重",
            "操作重量",
            "充水重量",
            "水压试验重量",
            "重量汇总",
            "重心",
        ),
        inputs=(
            Param(
                "parts",
                "Parts installed in all three cases: shell courses, heads, supports, nozzles, internals, "
                "insulation, platforms, piping.",
                kind="table",
                fields=(
                    Param("mass", "Mass of the part.", unit="kg", hard_min=0.0),
                    Param(
                        "elevation",
                        "Height of the part's centre of gravity above the reference level (base of the skirt, "
                        "or one tangent line of a horizontal vessel).",
                        unit="mm",
                        hard_min=-1e6,
                        hard_max=1e6,
                    ),
                ),
                min_rows=1,
                max_rows=60,
            ),
            _mass("operating_contents_mass", "Mass of the liquid, packing or catalyst held in service.", "m_c"),
            _elevation(
                "operating_contents_elevation",
                "Height of the centre of gravity of the operating contents above the reference level.",
                "z_c",
            ),
            _mass("test_liquid_mass", "Mass of the test liquid filling the vessel (volume times density).", "m_w"),
            _elevation(
                "test_liquid_elevation",
                "Height of the centre of gravity of the test liquid above the reference level.",
                "z_w",
            ),
        ),
        outputs=(
            Output("empty_mass", "Mass of the installed parts.", "kg", "m_e"),
            Output("operating_mass", "Mass in service.", "kg", "m_o"),
            Output("test_mass", "Mass during the hydrostatic test.", "kg", "m_t"),
            Output("empty_weight", "Empty weight.", "kN", "W_e"),
            Output("operating_weight", "Operating weight.", "kN", "W_o"),
            Output("test_weight", "Test weight.", "kN", "W_t"),
            Output("empty_centre_of_gravity", "Elevation of the centre of gravity, empty.", "mm", "z_e"),
            Output("operating_centre_of_gravity", "Elevation of the centre of gravity in service.", "mm", "z_o"),
            Output("test_centre_of_gravity", "Elevation of the centre of gravity during the test.", "mm", "z_t"),
            Output("test_to_empty_ratio", "Test mass over empty mass.", "1", "m_t/m_e", intermediate=True),
        ),
        formulas=(
            "m_e = Σm_i;  m_o = m_e + m_c;  m_t = m_e + m_w",
            "z_e = Σm_i·z_i/m_e;  z_o = (Σm_i·z_i + m_c·z_c)/m_o;  z_t = (Σm_i·z_i + m_w·z_w)/m_t",
            "W = m·g",
        ),
        assumptions=(
            "Each part is a point mass at its own centre of gravity.",
            "The same parts are installed in all three cases; the operating contents are drained for the test.",
        ),
        limitations=(
            "The masses themselves come from other calculations (mechanical/V-1015 for shells and heads, "
            "mechanical/V-1012 and V-1013 for liquid volumes) or from vendor data; nothing is estimated here.",
            "For a shop test without insulation or platforms, or an erection case without internals, run the "
            "calculation with the parts present in that case; offsets from the centre line are in "
            "mechanical/V-6502.",
        ),
        sources=(STATICS,),
        related=("mechanical/V-6502", "mechanical/V-1015", "mechanical/V-1012", "mechanical/V-1013"),
        formula=_formula,
    )
)

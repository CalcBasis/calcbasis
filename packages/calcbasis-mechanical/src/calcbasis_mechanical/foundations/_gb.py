"""Sources, inputs and small rules shared by the foundation calculations to GB 50007 (IDs C-xxxx)."""

from __future__ import annotations

from calcbasis import CalcError, Param, Source

GB50007_URL = "https://www.yuanlin8.com/guifan/jiegou/09463512.html"
SCOPE = "Follows GB 50007-2011. GB 55003-2021 overrides it where the two differ; regional codes may set other values."
SCOPE_FREE = "A method of soil mechanics that is not tied to one code. Regional codes may set other limits."
NET = "Net pressure is the soil pressure without the part that the footing and the soil on it cause themselves."


def gb50007(section: str, note: str) -> Source:
    return Source(
        title="GB 50007-2011, Code for design of building foundation",
        publisher="Ministry of Housing and Urban-Rural Development of the PRC",
        license_status="method_cited",
        year=2011,
        section=section,
        url=GB50007_URL,
        note=note + " Read from a public full-text copy with commentary.",
    )


def gb55003(section: str, note: str) -> Source:
    return Source(
        title="GB 55003-2021, General code for foundation engineering of building and municipal projects",
        publisher="Ministry of Housing and Urban-Rural Development of the PRC",
        license_status="method_cited",
        year=2021,
        section=section,
        note=note + " Read from a public full-text copy with commentary (yuanlin8.com building code library).",
    )


def _read(title: str, publisher: str, year: int, page: str):
    def source(section: str, note: str) -> Source:
        return Source(
            title=title,
            publisher=publisher,
            license_status="method_cited",
            year=year,
            section=section,
            url=page,
            note=note + " Read from a public full-text copy.",
        )

    return source


_LIBRARY = "https://www.yuanlin8.com/guifan/jiegou/"
_MOHURD = "Ministry of Housing and Urban-Rural Development of the PRC"
gb50135 = _read(
    "GB 50135-2019, Standard for design of high-rising structures", _MOHURD, 2019, _LIBRARY + "718926fc17.html"
)
gb50011 = _read("GB 50011-2010 (2016), Code for seismic design of buildings", _MOHURD, 2016, _LIBRARY + "f4f8d279.html")
jgj6 = _read(
    "JGJ 6-2011, Technical code for tall building raft foundations and box foundations",
    _MOHURD,
    2011,
    _LIBRARY + "607a5c2c.html",
)
jgj94 = _read("JGJ 94-2008, Technical code for building pile foundations", _MOHURD, 2008, _LIBRARY + "5e51c40d.html")
geometry = Source(
    title="Own derivation from solid geometry",
    publisher="CalcBasis",
    license_status="own_derivation",
    note="Boxes and a pit with sloped sides; no coefficient of a code is used.",
)
jgj79 = _read(
    "JGJ 79-2012, Technical code for ground treatment of buildings", _MOHURD, 2012, _LIBRARY + "9f8fd0e2.html"
)
gb50025 = _read(
    "GB 50025-2018, Standard for building construction in collapsible loess regions",
    _MOHURD,
    2018,
    _LIBRARY + "23da507b7d.html",
)
gb50496 = _read(
    "GB 50496-2018, Standard for construction of mass concrete", _MOHURD, 2018, _LIBRARY + "421dc3b7df.html"
)
jgj118 = _read(
    "JGJ 118-2011, Code for design of soil and foundation of buildings in frozen soil region",
    _MOHURD,
    2011,
    _LIBRARY + "bd6d39cf04.html",
)
jgjt72 = _read(
    "JGJ/T 72-2017, Standard for geotechnical investigation of tall buildings",
    _MOHURD,
    2017,
    _LIBRARY + "9860cb0242.html",
)
is12070 = _read(
    "IS 12070:1987, Code of practice for design and construction of shallow foundations on rocks",
    "Bureau of Indian Standards",
    1987,
    "https://law.resource.org/pub/in/bis/S03/is.12070.1987.pdf",
)
is4091 = _read(
    "IS 4091:1979, Code of practice for design and construction of foundations for transmission line towers and poles",
    "Bureau of Indian Standards",
    1979,
    "https://law.resource.org/pub/in/bis/S03/is.4091.1979.pdf",
)
is1904 = _read(
    "IS 1904:1986, Code of practice for design and construction of foundations in soils: general requirements",
    "Bureau of Indian Standards",
    1986,
    "https://law.resource.org/pub/in/bis/S03/is.1904.1986.pdf",
)
gb50112 = _read(
    "GB 50112-2013, Technical code for buildings in expansive soil regions",
    _MOHURD,
    2013,
    _LIBRARY + "4c5eebb0b7.html",
)
jgj120 = _read(
    "JGJ 120-2012, Technical specification for retaining and protection of building foundation excavations",
    _MOHURD,
    2012,
    _LIBRARY + "5a5cc7b7a2.html",
)
is15284_1 = _read(
    "IS 15284 (Part 1):2003, Design and construction for ground improvement, Part 1, Stone columns",
    "Bureau of Indian Standards",
    2003,
    "https://law.resource.org/pub/in/bis/S03/is.15284.1.2003.pdf",
)
is15284_2 = _read(
    "IS 15284 (Part 2):2004, Design and construction for ground improvement, Part 2, Preconsolidation using vertical drains",
    "Bureau of Indian Standards",
    2004,
    "https://law.resource.org/pub/in/bis/S03/is.15284.2.2004.pdf",
)
is1498 = _read(
    "IS 1498:1970, Classification and identification of soils for general engineering purposes",
    "Bureau of Indian Standards",
    1970,
    "https://law.resource.org/pub/in/bis/S03/is.1498.1970.pdf",
)
is1888 = _read(
    "IS 1888:1982, Method of load test on soils",
    "Bureau of Indian Standards",
    1982,
    "https://law.resource.org/pub/in/bis/S03/is.1888.1982.pdf",
)
is2720_15 = _read(
    "IS 2720 (Part 15):1986, Methods of test for soils, Determination of consolidation properties",
    "Bureau of Indian Standards",
    1986,
    "https://law.resource.org/pub/in/bis/S03/is.2720.15.1965.pdf",
)
is4434 = _read(
    "IS 4434:1978, Code of practice for in-situ vane shear test for soils",
    "Bureau of Indian Standards",
    1978,
    "https://law.resource.org/pub/in/bis/S03/is.4434.1978.pdf",
)
is5249 = _read(
    "IS 5249:1992, Determination of dynamic properties of soil, Method of test",
    "Bureau of Indian Standards",
    1992,
    "https://law.resource.org/pub/in/bis/S03/is.5249.1992.pdf",
)
gb50756 = _read(
    "GB/T 50756-2012, Technical code for ground treatment of steel tanks", _MOHURD, 2012, _LIBRARY + "93dd7399.html"
)
jgj145 = _read(
    "JGJ 145-2013, Technical specification for post-installed fastenings in concrete structures",
    _MOHURD,
    2013,
    _LIBRARY + "c5f77ef2ec.html",
)
gb51006 = _read(
    "GB 51006-2014, Load code for the design of buildings and special structures in petrochemical industry",
    _MOHURD,
    2014,
    _LIBRARY + "32c3caf33f.html",
)
is13301 = _read(
    "IS 13301:1992, Vibration isolation for machine foundations, Guidelines",
    "Bureau of Indian Standards",
    1992,
    "https://law.resource.org/pub/in/bis/S03/is.13301.1992.pdf",
)
jgj196 = Source(
    title="JGJ 196-2010, Technical specification for safety installation, operation and dismantlement of tower crane in construction",
    publisher=_MOHURD,
    license_status="method_cited",
    year=2010,
    section="3.2.3",
    note="Overturning, soil pressure and moment for a slab. The formulas are damaged in the readable copy published by the Shanghai housing authority; they were rebuilt from the text and agree with the two worked examples of its commentary.",
)
jgj196_piles = Source(
    title=jgj196.title,
    publisher=_MOHURD,
    license_status="method_cited",
    year=2010,
    section="3.2.4",
    note="Mean and largest load on the piles of a tower crane foundation against the capacity of a pile.",
)
jgj123 = _read(
    "JGJ 123-2012, Technical code for improvement of soil and foundation of existing buildings",
    _MOHURD,
    2012,
    _LIBRARY + "018ced43b1.html",
)
gb50017 = _read(
    "GB 50017-2017, Standard for design of steel structures",
    _MOHURD,
    2017,
    "https://jncc.jinan.gov.cn/attach/0/c24799cca3194d3ba1d87c72caa1c3ef.pdf",
)
is2911_3 = _read(
    "IS 2911 (Part III):1980, Code of practice for design and construction of pile foundations, Under-reamed piles, with Amendments 1 to 3",
    "Bureau of Indian Standards",
    1980,
    "https://law.resource.org/pub/in/bis/S03/is.2911.3.1980.pdf",
)
is14593 = _read(
    "IS 14593:1998, Design and construction of bored cast-in-situ piles founded on rocks, Guidelines",
    "Bureau of Indian Standards",
    1998,
    "https://law.resource.org/pub/in/bis/S03/is.14593.1998.pdf",
)
jgj403 = _read(
    "JGJ/T 403-2017, Technical specification for static loading test of self-balanced method of building foundation piles",
    _MOHURD,
    2017,
    _LIBRARY + "b372068950.html",
)
jgj327 = _read(
    "JGJ/T 327-2014, Technical specification for strength composite piles",
    _MOHURD,
    2014,
    _LIBRARY + "1acecab8a8.html",
)
jgj330 = _read(
    "JGJ/T 330-2014, Technical specification for pile foundation of pipe pile embedded in cement soil",
    _MOHURD,
    2014,
    _LIBRARY + "3dac065fc0.html",
)
jgj135 = _read(
    "JGJ/T 135-2018, Technical standard for ram-compacted piles with bearing base",
    _MOHURD,
    2018,
    _LIBRARY + "5c8cbbc809.html",
)
is2974_5 = _read(
    "IS 2974 (Part 5):1987, Code of practice for design and construction of machine foundations, Part 5, Foundations for impact machines other than hammers",
    "Bureau of Indian Standards",
    1987,
    "https://law.resource.org/pub/in/bis/S03/is.2974.5.1987.pdf",
)
jgj186 = _read(
    "JGJ/T 186-2009, Technical specification for composite pile foundation by top-down method",
    _MOHURD,
    2009,
    _LIBRARY + "97da006275.html",
)
is9456 = _read(
    "IS 9456:1980, Code of practice for design and construction of conical and hyperbolic paraboloidal types of shell foundations",
    "Bureau of Indian Standards",
    1980,
    "https://law.resource.org/pub/in/bis/S03/is.9456.1980.pdf",
)
is14458_2 = _read(
    "IS 14458 (Part 2):1997, Retaining wall for hill area, Guidelines, Part 2, Design of retaining and breast walls",
    "Bureau of Indian Standards",
    1997,
    "https://law.resource.org/pub/in/bis/S03/is.14458.2.1997.pdf",
)
is2974_3 = _read(
    "IS 2974 (Part 3):1992, Design and construction of machine foundations, Code of practice, Part 3, Foundations for rotary type machines (medium and high frequency)",
    "Bureau of Indian Standards",
    1992,
    "https://law.resource.org/pub/in/bis/S03/is.2974.3.1992.pdf",
)
dod_floor_slabs = _read(
    "Design of concrete floor slabs-on-ground for DoD facilities, 1 March 2025",
    "U.S. Department of Defense",
    2025,
    "https://www.wbdg.org/FFC/DOD/UFC/floor_slabs_for_dod_facilities_03_2025.pdf",
)
is11089 = _read(
    "IS 11089:1984, Code of practice for design and construction of ring foundation",
    "Bureau of Indian Standards",
    1984,
    "https://law.resource.org/pub/in/bis/S03/is.11089.1984.pdf",
)
is11233 = _read(
    "IS 11233:1985, Code of practice for design and construction of radar antenna, microwave and TV tower foundations",
    "Bureau of Indian Standards",
    1985,
    "https://law.resource.org/pub/in/bis/S03/is.11233.1985.pdf",
)
statics = Source(
    title="Own derivation from statics",
    publisher="CalcBasis",
    license_status="own_derivation",
    note="Balance of forces and moments; no coefficient of a code is used.",
)
jgj225 = _read(
    "JGJ/T 225-2010, Technical specification for large-diameter belled cast-in-place pile foundation",
    _MOHURD,
    2010,
    _LIBRARY + "6a114171de.html",
)
jgj406 = _read(
    "JGJ/T 406-2017, Technical standard for prestressed concrete pipe pile", _MOHURD, 2017, _LIBRARY + "adcd1d0eac.html"
)
jgj476 = _read(
    "JGJ 476-2019, Technical standard for building engineering against uplift",
    _MOHURD,
    2019,
    _LIBRARY + "f26c8653.html",
)
gb50040 = _read(
    "GB 50040-2020, Standard for design of dynamic machine foundation", _MOHURD, 2020, _LIBRARY + "0a9bebbd27.html"
)
is2974_1 = _read(
    "IS 2974 (Part 1):1982, Code of practice for design and construction of machine foundations, Part 1, Foundation for reciprocating type machines",
    "Bureau of Indian Standards",
    1982,
    "https://law.resource.org/pub/in/bis/S03/is.2974.1.1982.pdf",
)
is2974_2 = _read(
    "IS 2974 (Part 2):1980, Code of practice for design and construction of machine foundations, Part 2, Foundations for impact type machines (hammer foundations)",
    "Bureau of Indian Standards",
    1980,
    "https://law.resource.org/pub/in/bis/S03/is.2974.2.1980.pdf",
)
gec3 = _read(
    "FHWA-NHI-11-032, Geotechnical Engineering Circular No. 3, LRFD Seismic Analysis and Design of Transportation Geotechnical Features and Structural Foundations",
    "Federal Highway Administration",
    2011,
    "https://rosap.ntl.bts.gov/view/dot/40372",
)
is2974_4 = _read(
    "IS 2974 (Part 4):1979, Code of practice for design and construction of machine foundations, Part 4, Foundations for rotary type machines of low frequency",
    "Bureau of Indian Standards",
    1979,
    "https://law.resource.org/pub/in/bis/S03/is.2974.4.1979.pdf",
)
llnl_soil_structure = _read(
    "A Study of Parameters Important to Soil-Structure Interaction in Seismic Analyses of Nuclear Power Plants (T. A. Nelson)",
    "Lawrence Livermore National Laboratory",
    1983,
    "https://www.osti.gov/servlets/purl/5486714-cT0ISO",
)
gb50051 = _read("GB 50051-2013, Code for design of chimneys", _MOHURD, 2013, _LIBRARY + "be7f676dfa.html")
gb50069 = _read(
    "GB 50069-2002, Structural design code for special structures of water supply and waste water engineering",
    _MOHURD,
    2002,
    _LIBRARY + "1021fe2962.html",
)
hk_foundations = _read(
    "Code of Practice for Foundations 2017",
    "Buildings Department, Hong Kong",
    2017,
    "https://www.bd.gov.hk/",
)
fhwa_soils = _read(
    "FHWA NHI-06-089, Soils and Foundations Reference Manual, Volume II",
    "Federal Highway Administration",
    2006,
    "https://rosap.ntl.bts.gov/view/dot/53656",
)
gec4 = _read(
    "FHWA-IF-99-015, Geotechnical Engineering Circular No. 4, Ground Anchors and Anchored Systems",
    "Federal Highway Administration",
    1999,
    "https://rosap.ntl.bts.gov/view/dot/712",
)
gec5 = _read(
    "FHWA-IF-02-034, Geotechnical Engineering Circular No. 5, Evaluation of Soil and Rock Properties",
    "Federal Highway Administration",
    2002,
    "https://rosap.ntl.bts.gov/view/dot/40554",
)
gec6 = _read(
    "FHWA-SA-02-054, Geotechnical Engineering Circular No. 6, Shallow Foundations",
    "Federal Highway Administration",
    2002,
    "https://rosap.ntl.bts.gov/view/dot/40555",
)
gec12 = _read(
    "FHWA-NHI-16-009, Geotechnical Engineering Circular No. 12, Design and Construction of Driven Pile Foundations, Volume I",
    "Federal Highway Administration",
    2016,
    "https://www.fhwa.dot.gov/engineering/geotech/",
)
gec8 = _read(
    "FHWA-HIF-07-03, Geotechnical Engineering Circular No. 8, Design and Construction of Continuous Flight Auger Piles",
    "Federal Highway Administration",
    2007,
    "https://rosap.ntl.bts.gov/view/dot/40557",
)
fhwa_micropiles = _read(
    "FHWA NHI-05-039, Micropile Design and Construction, Reference Manual",
    "Federal Highway Administration",
    2005,
    "https://rosap.ntl.bts.gov/view/dot/50231",
)
is2911_4 = _read(
    "IS 2911 (Part 4):1985, Code of practice for design and construction of pile foundations, Load test on piles",
    "Bureau of Indian Standards",
    1985,
    "https://law.resource.org/pub/in/bis/S03/is.2911.4.1985.pdf",
)
gb50191 = _read(
    "GB 50191-2012, Code for seismic design of special structures", _MOHURD, 2012, _LIBRARY + "4410e250.html"
)
gb50476 = _read(
    "GB/T 50476-2019, Standard for design of concrete structure durability", _MOHURD, 2019, _LIBRARY + "7020e34242.html"
)
gb50021 = _read(
    "GB 50021-2001 (2009), Code for investigation of geotechnical engineering",
    _MOHURD,
    2009,
    _LIBRARY + "70c612734d.html",
)
nceer1997 = _read(
    "NCEER-97-0022, Proceedings of the NCEER Workshop on Evaluation of Liquefaction Resistance of Soils (Youd and Idriss, editors)",
    "National Center for Earthquake Engineering Research",
    1997,
    "https://rosap.ntl.bts.gov/view/dot/42260",
)
en1998_1 = _read(
    "EN 1998-1:2004, Eurocode 8, Design of structures for earthquake resistance, Part 1, General rules, seismic actions and rules for buildings",
    "CEN",
    2004,
    "https://www.phd.eng.br/",
)
gec9 = _read(
    "FHWA-HIF-18-031, Geotechnical Engineering Circular No. 9, Design, Analysis, and Testing of Laterally Loaded Deep Foundations",
    "Federal Highway Administration",
    2018,
    "https://rosap.ntl.bts.gov/view/dot/62720",
)
jgj106 = _read(
    "JGJ 106-2014, Technical code for testing of building foundation piles", _MOHURD, 2014, _LIBRARY + "359a7f72a3.html"
)
is8009_2 = _read(
    "IS 8009 (Part 2):1980, Code of practice for calculation of settlement of foundations, Part 2, Deep foundations",
    "Bureau of Indian Standards",
    1980,
    "https://law.resource.org/pub/in/bis/S03/is.8009.2.1980.pdf",
)
is3370_2 = _read(
    "IS 3370 (Part 2):2009, Concrete structures for storage of liquids, Part 2, Reinforced concrete structures",
    "Bureau of Indian Standards",
    2009,
    "https://law.resource.org/pub/in/bis/S03/is.3370.2.2009.pdf",
)
is2911_precast = _read(
    "IS 2911 (Part 1/Sec 3):2010, Design and construction of pile foundations, Driven precast concrete piles",
    "Bureau of Indian Standards",
    2010,
    "https://law.resource.org/pub/in/bis/S03/is.2911.1.3.2010.pdf",
)
gb50330 = _read(
    "GB 50330-2013, Technical code for building slope engineering", _MOHURD, 2013, _LIBRARY + "844aae911d.html"
)
is2911 = _read(
    "IS 2911 (Part 1/Sec 2):2010, Design and construction of pile foundations, Bored cast in-situ concrete piles",
    "Bureau of Indian Standards",
    2010,
    "https://law.resource.org/pub/in/bis/S03/is.2911.1.2.2010.pdf",
)
is8009 = _read(
    "IS 8009 (Part 1):1976, Code of practice for calculation of settlements of foundations, Part 1, Shallow foundations",
    "Bureau of Indian Standards",
    1976,
    "https://law.resource.org/pub/in/bis/S03/is.8009.1.1976.pdf",
)


def positive(name: str, text: str, unit: str, symbol: str, required: bool = True, **more) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=True, **more)


def not_negative(name: str, text: str, unit: str, symbol: str, required: bool = True, **more) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, required=required, hard_min=0.0, **more)


def zero(name: str, text: str, unit: str, symbol: str, reason: str, **more) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, default=0.0, default_reason=reason, hard_min=0.0, **more)


EFFECTIVE_DEPTH = positive("effective_depth", "Effective depth of the section that is checked.", "mm", "h_0")
TENSILE = positive("tensile_strength", "Design tensile strength of the concrete (GB/T 50010).", "MPa", "f_t")
YIELD = positive("steel_strength", "Design strength of the reinforcement (GB/T 50010).", "MPa", "f_y")


def base_pressure(load: float, moment: float, width: float, length: float, calc_id: str) -> dict[str, float]:
    """Linear soil pressure under a rectangle, without tension (GB 50007, 5.2.2). width is along the moment."""
    area = width * length
    mean = load / area
    e = abs(moment) / load
    if e >= width / 2.0:
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: the resultant is {e:.4g} m from the centre, outside the base of {width:g} m. The footing tips over.",
            hint="Make the base wider in the direction of the moment, add weight, or reduce the moment.",
        )
    if e <= width / 6.0:
        change = abs(moment) * 6.0 / (length * width**2)
        return {"mean": mean, "max": mean + change, "min": max(mean - change, 0.0), "e": e, "contact": width}
    a = width / 2.0 - e
    return {"mean": mean, "max": 2.0 * load / (3.0 * length * a), "min": 0.0, "e": e, "contact": 3.0 * a}


def punching_depth_factor(height_mm: float) -> float:
    """β_hp of 8.2.8: 1.0 up to 800 mm, 0.9 from 2000 mm, linear between."""
    return 1.0 - 0.1 * (min(max(height_mm, 800.0), 2000.0) - 800.0) / 1200.0


def shear_depth_factor(effective_depth_mm: float) -> float:
    """β_hs of 8.2.9: (800/h0)^(1/4) with h0 taken between 800 and 2000 mm."""
    return (800.0 / min(max(effective_depth_mm, 800.0), 2000.0)) ** 0.25


SECTION = (
    Param(
        "section",
        "Shape of the section: a rectangle, two steps, or a sloped top.",
        kind="choice",
        choices=("rectangle", "stepped", "sloped"),
        default="rectangle",
        default_reason="the plainest section; choose stepped or sloped where the footing has these shapes",
    ),
    positive("top_width", "Width of the upper step, or of the flat top of a sloped footing.", "m", "b_2", False),
    positive(
        "upper_depth", "stepped: height of the upper step. sloped: height of the sloped part.", "mm", "h_1", False
    ),
)


def equivalent_width(v: dict, base_width: float, calc_id: str) -> float:
    """Width of the rectangle with the same area and effective depth (GB 50007, Appendix U)."""
    shape, top, upper = v["section"], v["top_width"], v["upper_depth"]
    if shape == "rectangle":
        if top is not None or upper is not None:
            raise CalcError(
                "invalid_value",
                f"{calc_id}: a rectangular section has no top_width or upper_depth.",
                hint="Choose section stepped or sloped, or leave both out.",
            )
        return base_width
    if top is None or upper is None:
        raise CalcError(
            "missing_input",
            f"{calc_id}: a {shape} section needs top_width and upper_depth.",
            hint="top_width is the width at the top, upper_depth the height of the upper step or of the slope.",
        )
    h0 = v["effective_depth"]
    if top > base_width or upper >= h0:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the top must not be wider than the base, and upper_depth must be below effective_depth.",
            hint="Check top_width and upper_depth.",
        )
    if shape == "stepped":
        return (base_width * (h0 - upper) + top * upper) / h0
    return (1.0 - 0.5 * upper / h0 * (1.0 - top / base_width)) * base_width

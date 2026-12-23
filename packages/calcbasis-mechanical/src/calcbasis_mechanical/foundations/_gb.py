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
jgj476 = _read(
    "JGJ 476-2019, Technical standard for building engineering against uplift",
    _MOHURD,
    2019,
    _LIBRARY + "f26c8653.html",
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

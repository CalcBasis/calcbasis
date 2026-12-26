"""mechanical/J-1010 — strength and stiffness of grouted concrete module masonry (CJJ/T 230)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import cjj230, scope_error

CALC_ID = "mechanical/J-1010"


_COMPRESSION = {  # Table 3.3.1-1, characteristic strength in MPa for C20, C25 and C30
    ("MU7.5", "400"): (7.41, 8.76, 10.46),
    ("MU7.5", "300"): (6.65, 7.69, 8.99),
    ("MU7.5", "240"): (6.16, 7.00, 8.06),
    ("MU7.5", "180"): (5.69, 6.34, 7.16),
    ("MU10", "400"): (7.91, 9.35, 11.16),
    ("MU10", "300"): (7.39, 8.54, 9.99),
    ("MU10", "240"): (7.04, 8.00, 9.21),
    ("MU10", "180"): (6.70, 7.46, 8.43),
    ("MU12.5", "400"): (8.40, 9.93, 11.86),
    ("MU12.5", "300"): (8.13, 9.39, 10.99),
    ("MU12.5", "240"): (7.92, 9.00, 10.36),
    ("MU12.5", "180"): (7.70, 8.58, 9.69),
    ("MU15", "400"): (8.63, 10.20, 12.18),
    ("MU15", "300"): (8.60, 9.94, 11.63),
    ("MU15", "240"): (8.54, 9.70, 11.17),
    ("MU15", "180"): (8.44, 9.41, 10.63),
}
_SHEAR = {"400": (0.75, 0.82, 0.91), "300": (0.71, 0.77, 0.84), "240": (0.68, 0.73, 0.79), "180": (0.65, 0.69, 0.74)}
_FLEXURE = {  # Table 3.3.2-1: across the bed joints and toothed; thick modules are 300 and 400 mm
    ("MU7.5", True): ((0.71, 1.11), (0.83, 1.23), (0.96, 1.36)),
    ("MU7.5", False): ((0.63, 0.71), (0.74, 0.79), (0.85, 0.87)),
    ("MU10", True): ((0.78, 1.23), (0.92, 1.37), (1.06, 1.51)),
    ("MU10", False): ((0.70, 0.79), (0.82, 0.88), (0.95, 0.96)),
    ("MU12.5", True): ((0.82, 1.42), (0.97, 1.58), (1.11, 1.73)),
    ("MU12.5", False): ((0.74, 0.91), (0.87, 1.01), (0.99, 1.11)),
}
_END = {"180": 0.75, "240": 0.81, "300": 0.86, "400": 0.92}


def _adjustment(v) -> float:
    factor = 0.9 if v["traffic"] == "yes" else 1.0
    limit, plus = (0.2, 0.8) if v["reinforced"] == "yes" else (0.3, 0.7)
    if v["section_area"] is not None and v["section_area"] < limit:
        factor *= v["section_area"] + plus
    if v["workmanship"] == "C":
        factor *= 0.89
    if v["stage"] == "construction":
        factor *= 1.1
    return factor


def _formula(v, ctx):
    module, unit, column = v["module"], v["unit"], ("C20", "C25", "C30").index(v["grout"])
    thin = module in ("180", "240")
    if v["reinforced"] == "yes":
        if v["workmanship"] == "C":
            raise scope_error(CALC_ID, "reinforced module masonry must not be built to class C.", "Use class B.")
        if thin:
            ctx.warn(
                "thin_module", "The code advises against modules of 240 mm or less for reinforced masonry (5.4.2)."
            )
    if v["workmanship"] == "C":
        ctx.warn("workmanship_c", "Class C is not allowed for structures that hold water (3.3.4).")
    shape = (1.1 if thin else 1.0) * {"wall": 1.0, "end": _END[module], "tee": 0.85}[v["piece"]]
    characteristic = _COMPRESSION[unit, module][column] * shape
    strength = characteristic / 1.5
    bed, toothed = (x / 1.7 for x in _FLEXURE["MU12.5" if unit == "MU15" else unit, not thin][column])
    adjustment = _adjustment(v)
    return {
        "strength": adjustment * strength,
        "table_strength": strength,
        "characteristic": characteristic,
        "adjustment": adjustment,
        "shear_strength": _SHEAR[module][column] / 1.6,
        "aligned_shear": 0.25 * strength**0.55,
        "bed_flexure": bed,
        "toothed_flexure": toothed,
        "bed_tension": 0.9 * bed,
        "toothed_tension": 0.9 * toothed,
        "modulus": 1900.0 * strength,
        "shear_modulus": 760.0 * strength,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Strength and stiffness of grouted concrete module masonry (CJJ/T 230)",
        version="1.0.0",
        summary="Design compressive, tensile and shear strength of walls of large hollow concrete modules filled with concrete, as used for channels and manholes, with their modulus of elasticity and shear modulus.",
        keywords=(
            "compressive strength",
            "shear strength",
            "modulus of elasticity",
            "grouted hollow block",
            "manhole",
            "抗压强度设计值",
            "抗剪强度",
            "弹性模量",
            "剪切模量",
            "检查井",
            "灌孔混凝土",
            "concrete module masonry",
            "drainage works",
            "混凝土模块砌体",
            "排水工程",
            "CJJ/T 230",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            Param(
                "module",
                "Nominal thickness of the module in mm. 180 and 240 are curved modules only.",
                kind="choice",
                choices=("400", "300", "240", "180"),
            ),
            Param("unit", "Strength grade of the modules.", kind="choice", choices=("MU7.5", "MU10", "MU12.5", "MU15")),
            Param("grout", "Grade of the concrete in the holes.", kind="choice", choices=("C20", "C25", "C30")),
            Param(
                "piece",
                "wall: straight wall. end: wall of end modules. tee: T-shaped section, the module is that of the flange.",
                kind="choice",
                choices=("wall", "end", "tee"),
                required=False,
                default="wall",
                default_reason="the common wall",
            ),
            Param(
                "reinforced",
                "yes: reinforced masonry.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="plain masonry",
            ),
            Param(
                "section_area",
                "Area of the section. Give it below 0.3 m², or 0.2 m² when reinforced.",
                unit="m**2",
                symbol="A",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "traffic",
                "yes: vehicles make up 75 % or more of the load effect.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="soil and dead load govern",
            ),
            Param(
                "workmanship",
                "Class of the work on site.",
                kind="choice",
                choices=("B", "C"),
                required=False,
                default="B",
                default_reason="the class of the tables",
            ),
            Param(
                "stage",
                "construction: check during construction.",
                kind="choice",
                choices=("use", "construction"),
                required=False,
                default="use",
                default_reason="finished structure",
            ),
        ),
        outputs=(
            Output("strength", "Design compressive strength with all factors.", "MPa", "f_g,a"),
            Output(
                "table_strength", "Design compressive strength without the factor γ_a, for local bearing.", "MPa", "f_g"
            ),
            Output("characteristic", "Characteristic compressive strength.", "MPa", "f_gk"),
            Output("adjustment", "Factor γ_a.", "1", "γ_a"),
            Output("shear_strength", "Design shear strength along the joints, Table 3.3.2-2.", "MPa", "f_v"),
            Output(
                "aligned_shear",
                "Design shear strength of masonry laid with its holes in line, equation 3.3.3.",
                "MPa",
                "f_vg",
            ),
            Output("bed_flexure", "Design bending tensile strength across the bed joints.", "MPa", "f_tm1"),
            Output("toothed_flexure", "Design bending tensile strength along the bed joints, toothed.", "MPa", "f_tm2"),
            Output("bed_tension", "Design tensile strength across the bed joints.", "MPa", "f_t1"),
            Output("toothed_tension", "Design tensile strength along the bed joints, toothed.", "MPa", "f_t2"),
            Output("modulus", "Modulus of elasticity.", "MPa", "E"),
            Output("shear_modulus", "Shear modulus.", "MPa", "G"),
        ),
        formulas=(
            "f_g = f_gk/1.5, f_v = f_vk/1.6, f_tm = f_tmk/1.7, f_t = 0.9·f_tm",
            "f_vg = 0.25·f_g^0.55",
            "E = 1900·f_g, G = 760·f_g",
        ),
        assumptions=(
            "Mortar M10 or stronger and all holes filled with concrete. Modules laid dry and then filled count the same (3.3.6).",
            "The design strengths are the characteristic ones over 1.5, 1.6 and 1.7, not the rounded values of the design tables.",
            "The modulus follows the strength without γ_a.",
        ),
        limitations=(
            "Follows CJJ/T 230-2015, for buried channels, manholes and tanks of drainage works. Look for a later edition before you build.",
            "The design table prints 6.83 MPa for MU15, 300 mm and C25. Its own characteristic value of 9.94 MPa gives 6.63 MPa, which is used here.",
            "The two shear strengths differ by about a third. The table goes with the tests of the joints; equation 3.3.3 needs holes that line up from course to course.",
            "The toothed tensile strengths need an overlap of at least the height of a module.",
        ),
        sources=(
            cjj230(
                "3.3.1 to 3.3.8, Tables 3.3.1-1 to 3.3.2-2",
                "Strengths, the factor for special cases, and the elastic constants.",
            ),
        ),
        related=(
            "mechanical/J-2008",
            "mechanical/J-2107",
            "mechanical/J-3309",
            "mechanical/J-1003",
        ),
        formula=_formula,
    )
)

"""mechanical/M-3102 — modified rating life of radial rolling bearings with a_1 and a_ISO."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._bearing import BEARING_TYPE, EQUIVALENT_LOAD, EXPONENT, heavy_load_warning, iso_281, life_hours
from ._drive import positive
from ._strength import need, optional

CALC_ID = "mechanical/M-3102"
BALL_CURVE = Source(
    title="Lazović, T.; Marinković, A.; Atanasovska, I.; Sedak, M.; Stojanović, B.: From Innovation to Standardization - A Century "
    "of Rolling Bearing Life Formula, Machines 12 (2024) 444",
    publisher="MDPI",
    license_status="cite_only",
    section="Equation 19 and table 1",
    url="https://scidar.kg.ac.rs/bitstream/123456789/21068/1/machines-12-00444.pdf",
    note="Read for the life modification factor a_ISO of radial ball bearings in the three ranges of κ. ISO 281:2007, "
    "where it comes from, was not read.",
)
ROLLER_CURVE = Source(
    title="Chen, S.; Zhang, Y.; Ma, C.; Han, Q.: Synchronous Optimization of Structural Parameters and Roller Profiling Parameters "
    "for High-Speed and Heavy-Duty Oil-Lubricated Cylindrical Roller Bearings, Machines 14 (2026) 140",
    publisher="MDPI",
    license_status="cite_only",
    section="Equation 6",
    url="https://www.mdpi.com/2075-1702/14/2/140",
    note="Read for the factor a_ISO of radial roller bearings.",
)
DG03 = Source(
    title="Harris, T.; Rumbarger, J. H.; Butterfield, C. P.: Wind Turbine Design Guideline DG03 (NREL/TP-500-42362)",
    publisher="National Renewable Energy Laboratory, 2009",
    license_status="public_domain",
    section="4.5.2.1 and 4.5.3, table 3",
    url="https://digital.library.unt.edu/ark:/67531/metadc929141/",
    note="Read for the reliability factor a_1 of ISO 281:2007 and the form L_nm = a_1·a_ISO·(C/P)^p.",
)
RELIABILITY = {
    "90": 1.0,
    "95": 0.64,
    "96": 0.55,
    "97": 0.47,
    "98": 0.37,
    "99": 0.25,
    "99.2": 0.22,
    "99.4": 0.19,
    "99.6": 0.16,
    "99.8": 0.12,
    "99.9": 0.093,
    "99.92": 0.087,
    "99.94": 0.080,
    "99.95": 0.077,
}
# lower end of the range of κ -> (constant, exponent)
RANGES = {
    "ball": ((0.1, 2.2649, 0.054381), (0.4, 1.9987, 0.19087), (1.0, 1.9987, 0.071739)),
    "roller": ((0.1, 1.3993, 0.054381), (0.4, 1.2348, 0.19087), (1.0, 1.2348, 0.071739)),
}


def life_factor(kind: str, kappa: float, clean: float) -> float:
    """a_ISO for κ ≥ 0.1 and e_C·C_u/P = clean; at most 50."""
    kappa = min(kappa, 4.0)
    _, c, x = [row for row in RANGES[kind] if row[0] <= kappa][-1]
    if kind == "ball":
        rest = 1.0 - (2.5671 - c / kappa**x) ** 0.83 * clean ** (1.0 / 3.0)
        power = -9.3
    else:
        rest = 1.0 - (1.5859 - c / kappa**x) * clean**0.4
        power = -9.185
    return 50.0 if rest <= 0.1 else min(50.0, 0.1 * rest**power)


def _formula(v, ctx):
    kind, load, rating, kappa = v["bearing_type"], v["equivalent_load"], v["dynamic_rating"], v["viscosity_ratio"]
    if kappa < 0.1:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a viscosity ratio of {kappa:g} is below 0.1.",
            hint="The factor a_ISO is not defined there. Use a thicker oil; the oil film does not separate the surfaces.",
        )
    clean = v["contamination_factor"] * v["fatigue_limit"] / load
    factor = life_factor(kind, kappa, clean)
    a_1 = RELIABILITY[v["reliability"]]
    basic = (rating / load) ** EXPONENT[kind]
    life = a_1 * factor * basic
    out = {
        "life_factor": factor,
        "reliability_factor": a_1,
        "clean_ratio": clean,
        "basic_life": basic,
        "modified_life": life,
    }
    if v["speed"] is not None:
        out.update(basic_life_hours=life_hours(basic, v["speed"]), modified_life_hours=life_hours(life, v["speed"]))
    if v["wanted_life"] is not None:
        need(CALC_ID, v, "the wanted life", "speed")
        out["needed_rating"] = rating * (v["wanted_life"] / out["modified_life_hours"]) ** (1.0 / EXPONENT[kind])
        if out["modified_life_hours"] < v["wanted_life"] * (1.0 - 1e-9):
            ctx.warn("life_short", "The bearing does not reach the wanted life.")
    heavy_load_warning(ctx, load, rating)
    if factor >= 50.0:
        ctx.warn(
            "factor_capped", "The factor reached its upper limit of 50. The life is then set by wear, grease or seals."
        )
    if factor < 1.0:
        ctx.warn(
            "poor_lubrication",
            "The film or the cleanliness is so poor that the bearing lasts less than its basic life.",
        )
    if kappa > 4.0:
        ctx.warn("kappa_limited", "The viscosity ratio counts only up to 4.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Modified rating life of a rolling bearing",
        version="1.0.0",
        summary="Modified life L_nm of radial ball and roller bearings with the reliability factor a_1 and the factor a_ISO for oil film, "
        "cleanliness and fatigue load limit.",
        keywords=(
            "modified rating life",
            "aISO factor",
            "Lnm bearing life",
            "L10m",
            "life modification factor",
            "ISO 281 modified life",
            "bearing life lubrication contamination",
            "修正额定寿命",
            "寿命修正系数",
            "aISO",
            "轴承寿命 润滑 污染",
        ),
        inputs=(
            BEARING_TYPE,
            positive("dynamic_rating", "Basic dynamic load rating.", "kN", "C"),
            EQUIVALENT_LOAD,
            positive("fatigue_limit", "Fatigue load limit from the catalogue or mechanical/M-3105.", "kN", "C_u"),
            Param(
                "viscosity_ratio",
                "Viscosity ratio from mechanical/M-3103.",
                symbol="κ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "contamination_factor",
                "Contamination factor from mechanical/M-3104; 1 for very clean oil.",
                symbol="e_C",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "reliability",
                "Share of bearings that reach the life, in percent.",
                kind="choice",
                choices=tuple(RELIABILITY),
                default="90",
                default_reason="usual rating life",
                required=False,
            ),
            optional("speed", "Speed of the bearing.", "rpm", "n"),
            optional("wanted_life", "Wanted life.", "h", "L_w"),
        ),
        outputs=(
            Output("modified_life_hours", "Modified life in hours.", "h", "L_nmh"),
            Output("modified_life", "Modified life in million turns.", "1", "L_nm"),
            Output("life_factor", "Life modification factor.", "1", "a_ISO"),
            Output("reliability_factor", "Factor for the reliability.", "1", "a_1"),
            Output("clean_ratio", "Fatigue load limit over load, times the contamination factor.", "1", "x_C"),
            Output("basic_life", "Basic rating life in million turns.", "1", "L_10"),
            Output("basic_life_hours", "Basic rating life in hours.", "h", "L_10h"),
            Output("needed_rating", "Dynamic rating for the wanted life with the same factor a_ISO.", "kN", "C_req"),
        ),
        formulas=(
            "L_nm = a_1·a_ISO·L_10, L_10 = (C/P)^p, p = 3 (ball) or 10/3 (roller), L_h = 10⁶·L/(60·n)",
            "x_C = e_C·C_u/P",
            "ball: a_ISO = 0.1·[1 − (2.5671 − c/κ^x)^0.83·x_C^(1/3)]^(−9.3)",
            "c, x = 2.2649, 0.054381 (κ < 0.4); 1.9987, 0.19087 (κ < 1); 1.9987, 0.071739 (κ ≤ 4)",
            "roller: a_ISO = 0.1·[1 − (1.5859 − c/κ^x)·x_C^0.4]^(−9.185)",
            "c, x = 1.3993, 0.054381 (κ < 0.4); 1.2348, 0.19087 (κ < 1); 1.2348, 0.071739 (κ ≤ 4)",
            "a_ISO ≤ 50; κ counts up to 4",
            "C_req = C·(L_w/L_nmh)^(1/p)",
        ),
        assumptions=(
            "Radial bearings of good through-hardened steel in the usual quality.",
            "Load and speed are steady, or P and n are mean values of the duty cycle.",
            "The bearing is not tilted beyond what its type allows.",
        ),
        limitations=(
            "Thrust bearings have a factor with other constants and are not covered.",
            "Wear, corrosion, ageing of the grease and stray currents often end the life earlier.",
            "The needed rating is a first guess: a larger bearing has another fatigue load limit and viscosity ratio.",
        ),
        sources=(
            BALL_CURVE,
            ROLLER_CURVE,
            DG03,
            iso_281("Basic rating life", "Read for L_10 = (C/P)^p."),
        ),
        related=("mechanical/M-3101", "mechanical/M-3103", "mechanical/M-3104", "mechanical/M-3105"),
        formula=_formula,
    )
)

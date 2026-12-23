"""mechanical/G-9609 — execution class of a steel structure, EN 1993-1-1 annex C and EN 1090-2 annex B."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-9609"
ANNEX_C = {1: (1, 2), 2: (2, 3), 3: (3, 3)}
ANNEX_B = {1: ((1, 2), (2, 2)), 2: ((2, 3), (2, 3)), 3: ((3, 3), (3, 4))}

METSEC = Source(
    title="voestalpine Metsec plc, Determination of the execution class",
    publisher="voestalpine Metsec plc",
    url="https://voestalpine.com/metsec/about/ce-marking/determination-of-the-execution-class",
    license_status="method_cited",
    section="matrix of EN 1090-2 table B.3 and its note",
    note="Read on 2026-12-22. The same matrix is on the BOC page on EN 1090 execution classes, which also defines the "
    "service and production categories. EN 1090-2 itself was not read. Method cited; text not reproduced.",
)
WIKI = Source(
    title="Designing Buildings, Execution classes (EN 1090)",
    publisher="Designing Buildings Ltd",
    url="https://www.designingbuildings.co.uk/wiki/Execution_classes_(EN_1090)",
    license_status="method_cited",
    section="table by consequence class and loading",
    note="Read on 2026-12-22 for the choice by annex C of EN 1993-1-1, which the standard itself was not read for. "
    "Method cited; text not reproduced.",
)
NSC = Source(
    title="New Steel Construction, Specifying the right execution class",
    publisher="New Steel Construction",
    url="https://www.newsteelconstruction.com/wp/specifying-the-right-execution-class/",
    license_status="method_cited",
    note="Read on 2026-12-22 for the definitions of the categories and the place of annex C.",
)


def _formula(v, ctx):
    cc = int(v["consequence_class"][2])
    dynamic = v["loading"] == "fatigue_or_seismic"
    out = {"class_annex_c": float(ANNEX_C[cc][dynamic])}
    welded = v["fabrication"]
    if welded == "welded" and v["yield_strength"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a welded structure needs yield_strength for the production category.",
            hint="Enter the nominal yield strength of the steel grade, for example 355 MPa for S355.",
        )
    if welded is not None:
        special = welded == "site_welded_or_hot_formed" or (welded == "welded" and v["yield_strength"] >= 355.0)
        out["production_category"] = 2.0 if special else 1.0
        out["class_annex_b"] = float(ANNEX_B[cc][special][dynamic])
        if out["class_annex_b"] != out["class_annex_c"]:
            ctx.warn(
                "annexes_differ", "The two annexes give different classes. Annex C of EN 1993-1-1 is the normative one."
            )
    if cc == 3:
        ctx.warn(
            "consider_class_4", "Use EXC4 where failure would have extreme consequences, or national rules ask for it."
        )
    if cc == 1 and out["class_annex_c"] == 1.0:
        ctx.warn("class_1_national_rules", "Some countries ask for at least EXC2, for example the United Kingdom.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Execution class EXC1 to EXC4 of a steel structure (EN 1993-1-1, EN 1090-2)",
        version="1.0.0",
        summary=(
            "Execution class of a steel structure or component from its consequence class and loading by annex C of "
            "EN 1993-1-1, and with the production category by annex B of EN 1090-2."
        ),
        keywords=(
            "execution class EN 1090",
            "EXC2 or EXC3",
            "consequence class CC2 execution class",
            "service category SC1 SC2",
            "production category PC1 PC2",
            "EN 1090-2 annex B",
            "EN 1993-1-1 annex C",
            "钢结构 执行等级 EXC",
            "EN 1090 制作等级 选用",
        ),
        inputs=(
            Param(
                "consequence_class",
                "Consequence class of EN 1990. CC1: farm and storage buildings. CC2: most residential, office and public "
                "buildings. CC3: stadiums, concert halls and other high consequences.",
                kind="choice",
                choices=("CC1", "CC2", "CC3"),
            ),
            Param(
                "loading",
                "static: static or quasi-static action, or seismic design for low ductility. fatigue_or_seismic: fatigue, "
                "or seismic design for medium or high ductility.",
                kind="choice",
                choices=("static", "fatigue_or_seismic"),
            ),
            Param(
                "fabrication",
                "How it is made, for the older choice by EN 1090-2. site_welded_or_hot_formed also covers heat treatment "
                "and lattice girders of round tubes with cut ends.",
                kind="choice",
                choices=("not_welded", "welded", "site_welded_or_hot_formed"),
                required=False,
            ),
            Param(
                "yield_strength",
                "Nominal yield strength of the steel grade, for a welded structure.",
                unit="MPa",
                symbol="f_y",
                required=False,
                hard_min=185.0,
                hard_max=960.0,
            ),
        ),
        outputs=(
            Output("class_annex_c", "Number of the execution class by EN 1993-1-1 annex C.", "1", "EXC_C"),
            Output("class_annex_b", "Number of the execution class by EN 1090-2 annex B.", "1", "EXC_B"),
            Output("production_category", "Production category PC.", "1", "PC", intermediate=True),
        ),
        formulas=(
            "EXC_C = f(CC, loading)",
            "EXC_B = f(CC, SC, PC)",
        ),
        assumptions=(
            "Annex C gives EXC1, 2, 3 for static loading and EXC2, 3, 3 for fatigue or seismic loading, for CC1, CC2, CC3.",
            "PC2 is welded steel of grade S355 or higher, site welding, hot forming, heat treatment, or cut round tubes.",
            "One structure can have parts in different classes.",
        ),
        limitations=(
            "National annexes may ask for a higher class.",
            "The specifier of the structure decides the class. This is only the recommended choice.",
        ),
        sources=(METSEC, WIKI, NSC),
        related=("mechanical/G-9601", "mechanical/G-1106"),
        formula=_formula,
    )
)

"""mechanical/V-1022 — extent of radiographic or ultrasonic examination of butt joints (GB/T 150.4, 10.3)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-1022"

GB1504 = Source(
    title="GB 150.4-2011 压力容器 第4部分：制造、检验和验收, 10.3 无损检测的实施范围, 10.6 合格级别",
    license_status="method_cited",
    note="Clauses 10.3.1 (conditions for examining all of every category A and B joint), 10.3.2 (spot "
    "examination: at least 20 % of each joint, 50 % for low-temperature vessels, never less than 250 mm) and "
    "the acceptance levels of 10.6 were read in the public copy of the standard at law.resource.org (the "
    "draft submitted for approval) and are restated in this project's own wording. Places that are always "
    "examined in full, surface examination and the 2024 edition are not covered. ASME UW-11 and EN 13445-5 "
    "were not read and are not included.",
)

# steel group -> joint thickness above which full examination is required (0: any thickness, None: no rule)
GROUPS = {
    "carbon_q345r_q370r_austenitic": 30.0,
    "18mnmonbr_13mnnimor_12mnnivr": 20.0,
    "15crmor_14cr1mor_08ni3dr_duplex": 16.0,
    "ferritic_stainless_or_other_crmo": 0.0,
    "low_alloy_rm_540_or_more": 0.0,
    "other": None,
}
CATEGORY = ("I", "II", "III")
TEST = ("hydraulic", "pneumatic_or_combined")
INSPECTION = ("possible", "not_possible")
TOXICITY = ("extreme", "high", "moderate", "mild_or_none")
SERVICE = ("low_temperature_vessel", "not_low_temperature")


def full_reasons(v) -> list[str]:
    reasons = []
    if v["vessel_category"] == "III" and v["design_pressure"] >= 1.6:
        reasons.append("category III vessel with design pressure of 1.6 MPa or more")
    if v["pressure_test"] == "pneumatic_or_combined":
        reasons.append("pneumatic or combined pressure test")
    if v["joint_coefficient"] >= 1.0:
        reasons.append("joint coefficient of 1.0")
    if v["internal_inspection"] == "not_possible":
        reasons.append("no internal inspection possible in service")
    if v["toxicity"] in ("extreme", "high"):
        reasons.append("medium of extreme or high toxicity")
    t = v["joint_thickness"]
    if v["service"] == "low_temperature_vessel" and (v["design_temperature"] < -40.0 or t > 25.0):
        reasons.append("low-temperature vessel below −40 °C or with joints thicker than 25 mm")
    limit = GROUPS[v["steel_group"]]
    if limit is not None and t > limit:
        reasons.append(
            "this steel at any thickness" if limit == 0.0 else f"joint thicker than {limit:g} mm for this steel"
        )
    return reasons


def _formula(v, ctx):
    reasons = full_reasons(v)
    full = bool(reasons)
    if full:
        extent = 1.0
        ctx.warn("full_examination_reasons", "All of every A and B joint is examined: " + "; ".join(reasons) + ".")
    else:
        extent = 0.5 if v["service"] == "low_temperature_vessel" else 0.2
    out = {
        "examination_extent": extent,
        "full_examination": 1.0 if full else 0.0,
        "radiographic_level": 2.0 if full else 3.0,
        "ultrasonic_level": 1.0 if full else 2.0,
    }
    if not full:
        out["minimum_length"] = 250.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Extent of radiographic or ultrasonic examination of butt joints (GB/T 150.4)",
        version="1.0.0",
        summary=(
            "Tells whether GB/T 150.4 requires all or part of the category A and B joints of a vessel to be "
            "examined by radiography or ultrasonics, the minimum fraction for spot examination, and the "
            "acceptance level that goes with it."
        ),
        keywords=(
            "radiography extent",
            "NDT extent",
            "spot radiography",
            "full radiography",
            "RT UT acceptance level",
            "无损检测比例",
            "射线检测比例",
            "局部探伤",
            "100%探伤",
            "合格级别",
        ),
        inputs=(
            Param(
                "vessel_category",
                "Vessel category by the safety supervision regulation.",
                kind="choice",
                choices=CATEGORY,
            ),
            Param(
                "design_pressure",
                "Design pressure.",
                unit="MPa",
                symbol="p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("pressure_test", "Kind of pressure test.", kind="choice", choices=TEST),
            Param(
                "joint_coefficient",
                "Welded joint coefficient used in design (1.0 or 0.85 for double-welded butt joints). No default.",
                symbol="φ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "internal_inspection",
                "Whether the vessel can be inspected inside once in service.",
                kind="choice",
                choices=INSPECTION,
            ),
            Param("toxicity", "Toxicity class of the medium.", kind="choice", choices=TOXICITY),
            Param("service", "Low-temperature vessel or not.", kind="choice", choices=SERVICE),
            Param(
                "design_temperature", "Design temperature.", unit="degC", symbol="T", hard_min=-196.0, hard_max=700.0
            ),
            Param("steel_group", "Steel group of the joints.", kind="choice", choices=tuple(GROUPS)),
            Param(
                "joint_thickness",
                "Thickness of the welded joint.",
                unit="mm",
                symbol="δ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("examination_extent", "Fraction of each A and B joint to examine.", "1", "x_NDT"),
            Output("full_examination", "1 if all of every joint is examined, 0 for spot examination.", "1", "n_100"),
            Output("minimum_length", "Shortest length examined on each joint (spot examination).", "mm", "l_min"),
            Output("radiographic_level", "Acceptance level for radiography (2 = II, 3 = III).", "1", "n_RT"),
            Output("ultrasonic_level", "Acceptance level for pulse-echo ultrasonics (1 = I, 2 = II).", "1", "n_UT"),
        ),
        formulas=(
            "x_NDT = 1 if any condition of 10.3.1 holds; otherwise 0.2 (0.5 for low-temperature vessels), at least 250 mm per joint",
        ),
        assumptions=("Category A and B butt joints of a steel vessel; the drawing asks for nothing stricter.",),
        limitations=(
            "Joints that are always examined in full (seams of formed heads, joints covered by pads, crossings "
            "and others) and surface examination are not listed here.",
            "GB/T 150.4-2011 only; ASME UW-11 and EN 13445-5 are not included.",
        ),
        sources=(GB1504,),
        related=("mechanical/V-1005", "mechanical/V-1021", "mechanical/V-1019"),
        formula=_formula,
    )
)

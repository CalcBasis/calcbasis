"""mechanical/K-8210 — corroded box girder of a crane."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import STATICS, optional_zero, positive

CALC_ID = "mechanical/K-8210"


def _section(wide, top, bottom, web, inner):
    """Area centre, moment of inertia; heights from the lower face of the web."""
    parts = (
        (wide * top, inner + top / 2.0, wide * top**3 / 12.0),
        (wide * bottom, -bottom / 2.0, wide * bottom**3 / 12.0),
        (web * inner, inner / 2.0, web * inner**3 / 12.0),
    )
    area = sum(a for a, _, _ in parts)
    centre = sum(a * y for a, y, _ in parts) / area
    inertia = sum(own + a * (y - centre) ** 2 for a, y, own in parts)
    return inertia / (inner + top - centre), inertia / (centre + bottom)


def _formula(v, ctx):
    plates = {}
    for key in ("top", "bottom", "web"):
        whole, loss = v[f"{key}_thickness"], v[f"{key}_loss"]
        if loss >= whole:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: {key}_loss is not smaller than the plate.",
                hint="Enter the lost thickness in the same unit as the plate, not the thickness that is left.",
            )
        plates[key] = (whole, whole - loss, 100.0 * loss / whole)
    count, wide, inner = v["web_count"], v["flange_width"], v["web_depth"]
    old = _section(wide, plates["top"][0], plates["bottom"][0], count * plates["web"][0], inner)
    new = _section(wide, plates["top"][1], plates["bottom"][1], count * plates["web"][1], inner)
    moment = v["moment"] * 1e6
    before = moment / min(old)
    after = moment / min(new)
    worst = max(p[2] for p in plates.values())
    limit = v["loss_limit"]
    if worst >= limit * (1.0 - 1e-9):
        ctx.warn("loss_limit_reached", "A plate has lost as much as the limit. Repair the girder or scrap it.")
    out = {
        "largest_loss": worst,
        "top_loss_share": plates["top"][2],
        "bottom_loss_share": plates["bottom"][2],
        "web_loss_share": plates["web"][2],
        "old_stress": before,
        "top_stress": moment / new[0],
        "bottom_stress": moment / new[1],
        "stress_rise": 100.0 * (after / before - 1.0),
        "web_shear": v["shear"] * 1000.0 / (count * plates["web"][1] * inner),
    }
    if v["allowable_stress"] is not None:
        out["utilization"] = 100.0 * after / v["allowable_stress"]
        out["moment_left"] = v["allowable_stress"] * min(new) / 1e6
        if after > v["allowable_stress"] * (1.0 + 1e-9):
            ctx.warn(
                "overstressed", "The corroded girder is above the allowable stress. Lower the rated load or repair it."
            )
    if v["age"] is not None and worst > 0.0:
        out["years_left"] = max(limit / worst - 1.0, 0.0) * v["age"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Corroded box girder of a crane",
        version="1.0.0",
        summary="Loss of plate thickness from corrosion against a limit of 10 %, the bending and shear stress of the thinner box girder or I-girder, the moment that it can still take, and the years until the limit.",
        keywords=(
            "corroded crane girder strength",
            "corrosion 10 percent plate thickness scrap crane",
            "crane structure corrosion limit GB 6067",
            "主要受力构件 腐蚀 报废",
            "起重机 主梁 锈蚀 减薄 强度",
            "断面腐蚀 设计厚度 10%",
        ),
        inputs=(
            positive("flange_width", "Width of each flange.", "mm", "b"),
            positive("web_depth", "Depth of the webs between the flanges.", "mm", "h_w"),
            Param(
                "web_count",
                "Number of webs: 2 for a box girder, 1 for an I-girder.",
                symbol="n",
                default=2,
                default_reason="box girder",
                hard_min=1,
                hard_max=4,
                whole=True,
            ),
            positive("top_thickness", "Design thickness of the top flange.", "mm", "t_1"),
            positive("bottom_thickness", "Design thickness of the bottom flange.", "mm", "t_2"),
            positive("web_thickness", "Design thickness of one web.", "mm", "t_w"),
            optional_zero("top_loss", "Thickness lost on the outside of the top flange.", "mm", "c_1", "no loss"),
            optional_zero("bottom_loss", "Thickness lost on the outside of the bottom flange.", "mm", "c_2", "no loss"),
            optional_zero("web_loss", "Thickness lost on one web, both faces together.", "mm", "c_w", "no loss"),
            positive("moment", "Bending moment in the girder.", "kN*m", "M"),
            optional_zero("shear", "Shear force in the girder.", "kN", "Q", "none given"),
            positive("allowable_stress", "Allowable bending stress.", "MPa", "σ_a", required=False),
            Param(
                "loss_limit",
                "Limit of the lost thickness over the design thickness.",
                unit="percent",
                symbol="κ_0",
                default=10.0,
                default_reason="clause 3.9.2 of GB 6067.1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            positive("age", "Years in which the thickness was lost.", None, "Y_0", required=False),
        ),
        outputs=(
            Output("largest_loss", "Largest loss of a plate over its design thickness.", "percent", "κ"),
            Output("top_loss_share", "Loss of the top flange.", "percent", "κ_1"),
            Output("bottom_loss_share", "Loss of the bottom flange.", "percent", "κ_2"),
            Output("web_loss_share", "Loss of a web.", "percent", "κ_w"),
            Output("old_stress", "Largest bending stress of the new girder.", "MPa", "σ_0"),
            Output("top_stress", "Bending stress at the top of the corroded girder.", "MPa", "σ_1"),
            Output("bottom_stress", "Bending stress at the bottom of the corroded girder.", "MPa", "σ_2"),
            Output("stress_rise", "Rise of the largest bending stress.", "percent", "Δσ"),
            Output("web_shear", "Mean shear stress in the corroded webs.", "MPa", "τ"),
            Output("utilization", "Largest bending stress over allowable stress.", "percent", "η"),
            Output("moment_left", "Moment that the corroded girder can take.", "kN*m", "M_r"),
            Output("years_left", "Years until the limit at the same rate.", "1", "Y"),
        ),
        formulas=(
            "κ_1 = c_1/t_1, κ_2 = c_2/t_2, κ_w = c_w/t_w, κ = max(κ_1, κ_2, κ_w)",
            "t_i' = t_i − c_i, A = b·(t_1' + t_2') + n·t_w'·h_w",
            "y_c = [b·t_1'·(h_w + t_1'/2) − b·t_2'²/2 + n·t_w'·h_w²/2]/A",
            "I = b·(t_1'³ + t_2'³)/12 + n·t_w'·h_w³/12 + b·t_1'·(h_w + t_1'/2 − y_c)² + b·t_2'·(y_c + t_2'/2)² + n·t_w'·h_w·(h_w/2 − y_c)²",
            "σ_1 = M·(h_w + t_1' − y_c)/I, σ_2 = M·(y_c + t_2')/I, τ = Q/(n·t_w'·h_w)",
            "η = max(σ_1, σ_2)/σ_a, M_r = M/η, Δσ = max(σ_1, σ_2)/σ_0 − 1",
            "Y = Y_0·max(κ_0/κ − 1, 0)",
        ),
        assumptions=(
            "Each plate is thinner by the same amount over its whole width at this place.",
            "Flanges rust on the outside. y_c counts from the lower edge of the webs.",
            "σ_0 uses the same formulas with the design thickness.",
        ),
        limitations=(
            "The 10 % limit was read in the draft for approval of GB 6067.1 from 2009. Compare it with the issued standard and with the rules of your country.",
            "The limit is for main members that cannot be repaired. Rust below the limit still needs paint and checks.",
            "Pits and holes, rust at welds and rust inside a box girder are worse than an even loss.",
            "Thinner plates buckle earlier, and rust lowers the fatigue strength. Check both.",
        ),
        sources=(
            Source(
                title="GB 6067.1, Safety rules for lifting appliances, Part 1: General (draft for approval, 2009)",
                publisher="Standardization Administration of China",
                license_status="method_cited",
                year=2009,
                section="clause 3.9.2",
                url="https://law.resource.org/pub/cn/ibr/gb.6067.1.c.2009.pdf",
                note="Main members that have lost 10 % of the design thickness and cannot be repaired are scrapped.",
            ),
            STATICS,
        ),
        related=("mechanical/K-8209", "mechanical/K-3007", "mechanical/K-3002", "mechanical/K-2301"),
        formula=_formula,
    )
)

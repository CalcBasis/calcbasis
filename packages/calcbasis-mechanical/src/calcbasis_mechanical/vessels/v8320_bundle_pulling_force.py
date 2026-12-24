"""mechanical/V-8320 — force to pull a removable tube bundle."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-8320"
G = 9.80665

PRACTICE = Source(
    title="Sliding friction (Coulomb); common purchase-specification practice for removable bundles",
    license_status="public_domain_theory",
    note="A bundle resting on the shell or on skid bars needs a force of friction coefficient × weight to slide. "
    "Fouled bundles stick, so specifications set the design pulling force as a multiple of the bundle weight "
    "instead; a requirement of at least 1.5 times the bundle mass for the pulling attachments is taken from "
    "API 660. The standard was not read; a trade article that quotes 7.3.1 of the 2015 edition, found on "
    "2026-12-22, gives 150 % of the bundle weight as the design force for the shell supports. Both the "
    "friction coefficient and the specified multiple are inputs here.",
)


def _formula(v, ctx):
    weight = v["bundle_mass"] * G / 1000.0  # kN
    sliding = v["friction_coefficient"] * weight
    design = max(sliding, v["weight_multiple"] * weight)
    out = {
        "design_pulling_force": design,
        "sliding_force": sliding,
        "bundle_weight": weight,
        "load_per_eye": design / v["pulling_eyes"],
    }
    area = v["skid_bearing_area"]
    if area is not None:
        out["skid_bearing_pressure"] = weight * 1000.0 / area  # N/mm² = MPa
    if sliding > v["weight_multiple"] * weight:
        ctx.warn(
            "friction_governs",
            f"Friction ({sliding:.1f} kN) exceeds the specified multiple of the weight "
            f"({v['weight_multiple'] * weight:.1f} kN) and sets the design force.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tube bundle pulling force",
        version="1.0.0",
        summary=(
            "Force to design the pulling eyes, the tubesheet and the bundle puller for when a removable tube "
            "bundle is drawn out of its shell: the larger of sliding friction and a specified multiple of the "
            "bundle weight, with the load per pulling eye and the bearing pressure on the skid bars."
        ),
        keywords=(
            "bundle pulling force",
            "removable bundle",
            "bundle extractor",
            "pulling eyes",
            "skid bars",
            "管束抽出力",
            "抽芯",
            "抽芯力",
            "管束滑道",
            "拉环",
            "可抽管束",
        ),
        inputs=(
            Param(
                "bundle_mass",
                "Mass of the tube bundle, dry.",
                unit="kg",
                symbol="m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "friction_coefficient",
                "Sliding friction coefficient of the bundle on the shell or skid bars (steel on steel is about "
                "0.3 to 0.5 clean and dry, more when fouled). No default.",
                unit="1",
                symbol="μ",
                hard_min=0.0,
                hard_max=2.0,
            ),
            Param(
                "weight_multiple",
                "Design pulling force as a multiple of the bundle weight, from the purchase specification "
                "(1.5 is common). No default.",
                unit="1",
                symbol="n",
                hard_min=0.0,
                hard_max=10.0,
            ),
            Param(
                "pulling_eyes",
                "Number of pulling eyes sharing the force.",
                unit="1",
                symbol="N",
                whole=True,
                hard_min=1.0,
                hard_max=16.0,
            ),
            Param(
                "skid_bearing_area",
                "Contact area of the skid bars or baffles on the shell (optional).",
                unit="mm**2",
                symbol="A_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("design_pulling_force", "Force to design the pulling attachments for.", "kN", "F"),
            Output("load_per_eye", "Force on each pulling eye.", "kN", "F_e"),
            Output("skid_bearing_pressure", "Bundle weight over the skid contact area (with the area).", "MPa", "p_s"),
            Output("sliding_force", "Friction force to slide the bundle.", "kN", "F_μ", intermediate=True),
            Output("bundle_weight", "Weight of the bundle.", "kN", "W", intermediate=True),
        ),
        formulas=(
            "W = m·g, F_μ = μ·W",
            "F = max(F_μ, n·W), F_e = F/N",
            "p_s = W/A_s",
        ),
        assumptions=("Horizontal pull on a level shell; the eyes share the force equally.",),
        limitations=(
            "The thread engagement of the eyes, the tubesheet as a plate under the pull, and the tie rods are "
            "checked separately with this force.",
            "A badly fouled or corroded bundle can need more than any specified multiple.",
        ),
        sources=(PRACTICE,),
        related=("mechanical/V-8319", "mechanical/V-8112", "mechanical/V-6502"),
        formula=_formula,
    )
)

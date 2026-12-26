"""mechanical/L-6315 — required response spectrum of a shake table test, ICC-ES AC156."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-6315"


def _formula(v, ctx):
    sds, share = v["sds"], v["height_ratio"]
    new = v["code"] == "ibc_2024"
    if new:
        ctx.warn("draft_text", "The expressions for the 2024 IBC come from the ICC-ES draft of February 2025. Check the criteria in force.")  # fmt: skip
        height = v["height_factor"] or 1.0 + 2.5 * share
        ductility = v["ductility_factor"] or (1.0 if share == 0.0 else 1.3)
        amplification = height / ductility
        limit = max(1.6 * sds, 3.2)
    else:
        if v["height_factor"] is not None or v["ductility_factor"] is not None:
            raise CalcError("conflicting_inputs", f"{CALC_ID}: H_f and R_μ belong to the 2024 IBC.", hint="Leave them out, or set code to ibc_2024.")  # fmt: skip
        height, ductility = 1.0 + 2.0 * share, None
        amplification = height
        limit = min(1.6 * sds, 3.2)
    flexible = sds * amplification
    if flexible > limit:
        ctx.warn("flexible_limited", f"A_FLX-H is limited to {limit:.4g} g.")
    out = {
        "flexible_horizontal": min(flexible, limit),
        "rigid_horizontal": 0.4 * flexible,
        "flexible_vertical": 2.0 / 3.0 * sds,
        "rigid_vertical": 0.4 * 2.0 / 3.0 * sds,
        "amplification": amplification,
        "height_factor": height,
    }
    if ductility is not None:
        out["ductility_factor"] = ductility
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Test spectrum for seismic certification of equipment (AC156)",
        version="1.0.0",
        summary="Levels of the required response spectrum for a shake table test of equipment to ICC-ES AC156: flexible and rigid, horizontal and vertical, for the 2021 IBC and earlier codes and for the 2024 IBC.",
        keywords=(
            "AC156",
            "ICC-ES AC156 required response spectrum",
            "RRS AFLX ARIG",
            "seismic certification of equipment",
            "shake table test nonstructural",
            "seismic qualification SDS z/h",
            "设备抗震鉴定",
            "振动台试验 反应谱",
            "要求反应谱",
        ),
        inputs=(
            Param(
                "sds",
                "Design spectral acceleration S_DS at short periods, in g.",
                symbol="S_DS",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=4.0,
            ),
            Param(
                "height_ratio",
                "Height of the attachment divided by the roof height; 0 at grade or below, 1 at the roof.",
                symbol="z/h",
                default=1.0,
                default_reason="Certified for every level of a building.",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "code",
                "Building code of the project: the 2021 IBC and earlier, or the 2024 IBC (ASCE 7-22).",
                kind="choice",
                choices=("ibc_2021_or_earlier", "ibc_2024"),
                default="ibc_2021_or_earlier",
                default_reason="The adopted text; the expressions of the 2024 IBC were read from a draft.",
            ),
            Param(
                "height_factor",
                "Factor H_f of ASCE 7-22, when the building is known; else 1 + 2.5 z/h.",
                symbol="H_f",
                required=False,
                hard_min=1.0,
                hard_max=6.0,
            ),
            Param(
                "ductility_factor",
                "Structure ductility reduction factor R_μ, when the building is known; else 1.3 above grade and 1.0 at grade.",
                symbol="R_μ",
                required=False,
                hard_min=1.0,
                hard_max=4.0,
            ),
        ),
        outputs=(
            Output("flexible_horizontal", "Horizontal level for flexible components, in g.", "1", "A_FLX-H"),
            Output("rigid_horizontal", "Horizontal level for rigid components, in g.", "1", "A_RIG-H"),
            Output("flexible_vertical", "Vertical level for flexible components, in g.", "1", "A_FLX-V"),
            Output("rigid_vertical", "Vertical level for rigid components, in g.", "1", "A_RIG-V"),
            Output("amplification", "Amplification by the building.", "1", "a_b", True),
            Output("height_factor", "Height factor used.", "1", "H_1", True),
            Output("ductility_factor", "Ductility factor used.", "1", "R_1", True),
        ),
        formulas=(
            "2021 IBC and earlier: A_FLX-H = S_DS (1 + 2 z/h) ≤ min(1.6 S_DS, 3.2), A_RIG-H = 0.4 S_DS (1 + 2 z/h)",
            "2024 IBC: A_FLX-H = S_DS H_f/R_μ ≤ max(1.6 S_DS, 3.2), A_RIG-H = 0.4 S_DS H_f/R_μ",
            "H_f = 1 + 2.5 z/h when the building is unknown",
            "A_FLX-V = 2/3 S_DS, A_RIG-V = 0.4 · 2/3 S_DS",
        ),
        assumptions=("Damping of 5 %.", "The vertical levels are for z/h = 0 at every height."),
        limitations=(
            "Only the four levels are given. The criteria set the shape of the spectrum between 1.3 and 33.3 Hz, the test itself and what counts as a pass.",
            "For multi-period spectra take S_DS from section 21.4 of ASCE 7-22.",
        ),
        sources=(
            Source(
                title="AC156 Acceptance Criteria for Seismic Certification by Shake-Table Testing of Nonstructural Components, staff letter and draft",
                publisher="ICC Evaluation Service",
                license_status="method_cited",
                year=2025,
                section="6.5.1 (2024 IBC), 6.5.2 (2021 IBC and earlier codes)",
                note="Levels of the required response spectra and their limits. Read from the published draft AC156-0225-R1.",
            ),
        ),
        related=("mechanical/L-6301", "mechanical/L-6004", "mechanical/L-6308"),
        formula=_formula,
    )
)

"""mechanical/G-8602 — corrosion allowance of structural steel over the design life, JGJ/T 251-2011 clause 3.1.5."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8602"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
FACES = {"one": 1.0, "two": 2.0}

JGJ_251 = Source(
    title="JGJ/T 251-2011, Technical specification for anticorrosion of building steel structure (建筑钢结构防腐蚀技术规程)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="3.1.4, 3.1.5",
    note="Allowance on one face from the mean corrosion rate, the protection efficiency while the coating lasts and the "
    "unprotected years after it. Method cited; text not reproduced. Read from a public online copy on 2026-12-22.",
)
INVERSE = Source(
    title="Time to reach a given loss",
    publisher="CalcBasis",
    license_status="own_derivation",
    note="Equation (3.1.5) solved for the time, on the protected branch or on the unprotected one.",
)


def _formula(v, ctx):
    rate, life, coating = v["corrosion_rate"], v["design_life"], v["coating_life"]
    protected = rate * (1.0 - v["protection_efficiency"] / 100.0)
    covered = min(coating, life)
    loss = protected * covered + rate * (life - covered)
    faces, thickness = FACES[v["exposed_faces"]], v["thickness"]
    remaining = thickness - faces * loss
    if remaining <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the steel, {thickness:g} mm thick, corrodes through within the design life: the loss is "
            f"{faces * loss:.3g} mm. No result is returned.",
            hint="Use thicker steel, a longer-lasting coating, or renew the coating.",
        )
    out = {
        "corrosion_allowance": loss,
        "protected_loss": protected * covered,
        "unprotected_loss": rate * (life - covered),
        "remaining_thickness": remaining,
        "thickness_ratio": remaining / thickness,
    }
    needed = v["required_thickness"]
    if needed is not None:
        if needed > thickness:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: required_thickness ({needed:g} mm) is above the thickness ({thickness:g} mm).",
                hint="The new plate is already too thin.",
            )
        out["ordered_thickness"] = needed + faces * loss
        out["utilization"] = needed / remaining
        spare = (thickness - needed) / faces
        if spare > protected * coating:
            out["time_to_required"] = coating + (spare - protected * coating) / rate
        elif protected > 0.0:
            out["time_to_required"] = spare / protected
        else:
            out["time_to_required"] = coating
        if needed > remaining:
            ctx.warn(
                "limit_exceeded",
                f"The steel falls below the required {needed:g} mm after {out['time_to_required']:.3g} years.",
            )
    if coating >= life:
        ctx.warn(
            "coating_outlasts", "The coating is taken to last for the whole design life; it must be real or renewed."
        )
    return out


def _q(name, description, unit, symbol, **extra):
    return Param(name, description, unit=unit, symbol=symbol, **{**_POS, **extra})


register(
    Calculation(
        id=CALC_ID,
        name="Corrosion allowance of structural steel over the design life (JGJ/T 251)",
        version="1.0.0",
        summary=(
            "Thickness that a steel member loses to atmospheric corrosion over its design life when the coating lasts for "
            "only a part of it and cannot be renewed, by the Chinese specification JGJ/T 251-2011, with the thickness left "
            "and the time until a required thickness is reached."
        ),
        keywords=(
            "corrosion allowance structural steel",
            "section loss over design life",
            "steel thickness loss atmospheric corrosion",
            "coating life protection efficiency",
            "钢结构 腐蚀裕量",
            "单面腐蚀裕量 JGJ/T 251",
            "防腐蚀保护层 使用年限 保护效率",
            "钢板锈蚀 剩余厚度",
        ),
        inputs=(
            _q("corrosion_rate", "Mean corrosion rate of bare steel on one face.", "mm/year", "K"),
            _q("design_life", "Design life of the structure.", "year", "t"),
            Param("coating_life", "Design life of the coating.", unit="year", symbol="t_l", hard_min=0.0),
            Param(
                "protection_efficiency",
                "Part of the corrosion the coating prevents while it lasts, in percent.",
                unit="percent",
                symbol="P",
                hard_min=0.0,
                hard_max=100.0,
            ),
            _q("thickness", "Thickness of the new steel.", "mm", "δ"),
            Param(
                "exposed_faces",
                "Faces that corrode: one for a sealed hollow section, two for open sections.",
                kind="choice",
                choices=tuple(FACES),
            ),
            _q(
                "required_thickness",
                "Least thickness needed at the end of the design life.",
                "mm",
                "δ_r",
                required=False,
            ),
        ),
        outputs=(
            Output("corrosion_allowance", "Loss on one face over the design life.", "mm", "Δδ"),
            Output("remaining_thickness", "Thickness left at the end of the design life.", "mm", "δ_t"),
            Output("thickness_ratio", "Thickness left over the original thickness.", "1", "ρ"),
            Output("ordered_thickness", "Required thickness plus the allowance on the exposed faces.", "mm", "δ_o"),
            Output("time_to_required", "Time until the required thickness is reached.", "year", "t_r"),
            Output("utilization", "Required thickness over the thickness left.", "1", "U"),
            Output("protected_loss", "Loss while the coating lasts.", "mm", "Δδ_1", intermediate=True),
            Output("unprotected_loss", "Loss after the coating has failed.", "mm", "Δδ_2", intermediate=True),
        ),
        formulas=(
            "Δδ = K·[(1 − P)·t_l + (t − t_l)]",
            "δ_t = δ − n·Δδ",
            "t_r = t_l + [(δ − δ_r)/n − K·(1 − P)·t_l]/K",
        ),
        assumptions=(
            "Uniform corrosion at a constant mean rate; the coating is not renewed.",
            "The specification asks for this allowance for a design life of 25 years or more in corrosive surroundings "
            "where the steel cannot be painted again.",
        ),
        limitations=(
            "Rate and protection efficiency are inputs. The specification tabulates both by corrosion class; hosted "
            "calculation G-8601 returns them.",
            "Pitting, crevice, galvanic and stress corrosion and contact with liquids or soil are not covered.",
        ),
        sources=(JGJ_251, INVERSE),
        related=("mechanical/P-239",),
        formula=_formula,
    )
)

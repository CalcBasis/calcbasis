"""mechanical/D-5002 — mixture point and lever rule in a ternary diagram."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BALANCE, BUFFALO_EXTRACTION, COMPANION_EXTRACTION, positive, scope_error, share

CALC_ID = "mechanical/D-5002"


def _formula(v, ctx):
    total = v["first_mass"] + v["second_mass"]

    def mixed(name):
        return (v["first_mass"] * v["first_" + name] + v["second_mass"] * v["second_" + name]) / total

    for prefix in ("first_", "second_"):
        solvent = v[prefix + "solvent"]
        if v[prefix + "solute"] + (solvent or 0.0) > 1.0 + 1e-9:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: solute and solvent of one stream add up to more than 100 %.",
                hint="Mass fractions of one stream add up to 1 with the carrier.",
            )
    x = mixed("solute")
    out = {"mixture_mass": total, "mixture_solute": x}
    if (v["first_solvent"] is None) != (v["second_solvent"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give the solvent content of both streams or of none.",
            hint="A stream without solvent has 0.",
        )
    if v["first_solvent"] is not None:
        out["mixture_solvent"] = mixed("solvent")
    raffinate, extract = v["raffinate_content"], v["extract_content"]
    if raffinate is None and extract is None:
        return out
    if raffinate is None or extract is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the lever rule needs the content of both layers.",
            hint="Read both ends of the tie line through the mixture point.",
        )
    if v["component"] == "solvent":
        if v["first_solvent"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the solvent content of both streams is missing.",
                hint="Give first_solvent and second_solvent, or use the solute for the lever rule.",
            )
        x = out["mixture_solvent"]
    low, high = min(raffinate, extract), max(raffinate, extract)
    if high - low < 1e-9 or not low - 1e-12 <= x <= high + 1e-12:
        raise scope_error(
            CALC_ID,
            f"the mixture ({x:.4g}) does not lie between the two layers.",
            "The tie line must pass through the mixture point. Outside the two-phase region there is one liquid only.",
        )
    share_extract = (x - raffinate) / (extract - raffinate)
    out["extract_mass"] = total * share_extract
    out["raffinate_mass"] = total * (1.0 - share_extract)
    out["extract_share"] = share_extract
    if high - low < 0.02:
        ctx.warn("short_lever", "The two contents are close together: use the other component for the lever rule.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Mixture point and lever rule for two liquid layers",
        version="1.0.0",
        summary=(
            "Composition of two mixed streams, the mixture point in a ternary diagram, and the masses of extract "
            "and raffinate that it splits into, from the ends of the tie line."
        ),
        keywords=(
            "lever rule",
            "mixture point",
            "ternary diagram",
            "tie line",
            "extract and raffinate mass",
            "liquid-liquid equilibrium split",
            "杠杆规则",
            "混合点",
            "三元相图",
            "联结线",
            "萃取相萃余相质量",
            "三角相图",
        ),
        inputs=(
            positive("first_mass", "Mass of the first stream. Masses can also be read as kg/h.", "kg", "F"),
            share("first_solute", "Mass fraction of the solute in the first stream.", "x_F"),
            share("first_solvent", "Mass fraction of the solvent in the first stream.", "z_F", required=False),
            positive("second_mass", "Mass of the second stream. Masses can also be read as kg/h.", "kg", "S"),
            share("second_solute", "Mass fraction of the solute in the second stream.", "x_S"),
            share("second_solvent", "Mass fraction of the solvent in the second stream.", "z_S", required=False),
            Param(
                "component",
                "Component whose content is given for the two layers.",
                kind="choice",
                choices=("solute", "solvent"),
                required=False,
                default="solute",
                default_reason="the content usually measured",
            ),
            share(
                "raffinate_content", "Mass fraction of that component in the raffinate layer.", "x_R", required=False
            ),
            share("extract_content", "Mass fraction of that component in the extract layer.", "x_E", required=False),
        ),
        outputs=(
            Output("mixture_mass", "Mass of the mixture.", "kg", "M"),
            Output("mixture_solute", "Mass fraction of the solute in the mixture.", "1", "x_M"),
            Output("mixture_solvent", "Mass fraction of the solvent in the mixture.", "1", "z_M"),
            Output("extract_mass", "Mass of the extract layer.", "kg", "E"),
            Output("raffinate_mass", "Mass of the raffinate layer.", "kg", "R"),
            Output("extract_share", "Share of the extract in the mixture.", "1", "f_E"),
        ),
        formulas=(
            "M = F + S",
            "x_M = (F·x_F + S·x_S)/M, z_M = (F·z_F + S·z_S)/M",
            "f_E = (x_M − x_R)/(x_E − x_R), with z_M if the solvent is given",
            "E = f_E·M, R = M − E",
        ),
        assumptions=(
            (
                "The two layers are in equilibrium, and their contents are the ends of one tie line through the "
                "mixture point."
            ),
        ),
        limitations=(
            ("The calculation does not know the diagram: read the tie line from measured data."),
            ("Masses from two components should agree; a difference shows an error in the tie line."),
        ),
        sources=(
            COMPANION_EXTRACTION,
            BUFFALO_EXTRACTION,
            BALANCE,
        ),
        related=(
            "mechanical/D-5102",
            "mechanical/D-5103",
        ),
        formula=_formula,
    )
)

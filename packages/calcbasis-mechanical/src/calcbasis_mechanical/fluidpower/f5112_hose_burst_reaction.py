"""mechanical/F-5112 — reaction force of a burst hose or pipe."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil import DENSITY, SHARP_EDGE_CD, positive

CALC_ID = "mechanical/F-5112"

MOMENTUM = Source(
    title="CalcBasis derivation: momentum of the jet from an open end",
    license_status="own_derivation",
    note="The reaction is mass flow times speed. The speed follows from the pressure behind the break and the loss on the "
    "way to it.",
)


def _formula(v, ctx):
    p, rho = v["pressure"] * 1e5, v["density"]
    area = math.pi * v["bore"] ** 2 / 4e6
    free = math.sqrt(2.0 * p / (rho * (1.0 + v["loss_coefficient"])))
    out = {
        "pressure_force": p * area,
        "stored_reaction": rho * area * free**2,
        "stored_flow": 6e4 * area * free,
        "stored_jet_speed": free,
    }
    out["largest_force"] = max(out["pressure_force"], out["stored_reaction"])
    if v["pump_flow"] is not None:
        speed = v["pump_flow"] / 6e4 / area
        out["pump_jet_speed"] = speed
        out["pump_reaction"] = rho * area * speed**2
        if speed > free:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the pump flow cannot pass this bore at the given pressure. No result is returned.",
                hint="Check the bore, the pressure and the unit of the flow.",
            )
    if v["pinhole_diameter"] is not None:
        hole = math.pi * v["pinhole_diameter"] ** 2 / 4e6
        jet = math.sqrt(2.0 * p / rho)
        out["pinhole_jet_speed"] = jet
        out["pinhole_flow"] = 6e4 * v["discharge_coefficient"] * hole * jet
        out["pinhole_reaction"] = rho * v["discharge_coefficient"] * hole * jet**2
        ctx.warn(
            "injection_hazard",
            "A jet of oil can go through the skin and needs a surgeon at once, even if the wound looks small. Never look for "
            "a leak by hand.",
        )
    if v["restraint_force"] is not None:
        out["restraint_safety"] = 1000.0 * v["restraint_force"] / out["largest_force"]
        if out["restraint_safety"] < 1.0:
            ctx.warn("restraint_too_weak", "The restraint is weaker than the largest force on the hose end.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Burst hydraulic hose: reaction force, whip and jet speed",
        version="1.0.0",
        summary=(
            "Force that throws a hydraulic hose about when it tears off, from the pressure and an accumulator "
            "behind it or from the pump alone, the jet from a pinhole, and whether a whip restraint holds."
        ),
        keywords=(
            "hose whip",
            "burst hose force",
            "hose restraint",
            "jet reaction force",
            "hydraulic injection injury",
            "pinhole leak jet",
            "软管甩击",
            "软管爆裂反力",
            "防甩绳",
            "高压油射流",
            "软管脱落",
        ),
        inputs=(
            positive("pressure", "Pressure at the hose before it fails.", "bar", "p"),
            positive("bore", "Inside diameter of hose or fitting.", "mm", "d"),
            DENSITY,
            Param(
                "loss_coefficient",
                "Loss on the way from the accumulator to the break, in velocity heads: friction "
                "factor × length/bore, plus fittings.",
                symbol="ζ",
                required=False,
                default=0.0,
                default_reason="no loss, the highest force",
                hard_min=0.0,
            ),
            positive(
                "pump_flow", "Flow of the pump, for a system without accumulator.", "L/min", "Q_P", required=False
            ),
            positive("pinhole_diameter", "Diameter of a pinhole in the hose.", "mm", "d_0", required=False),
            Param(
                "discharge_coefficient",
                "Discharge coefficient of the pinhole.",
                symbol="C_d",
                required=False,
                default=SHARP_EDGE_CD,
                default_reason="sharp edge",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            positive("restraint_force", "Load the whip restraint can take.", "kN", "F_R", required=False),
        ),
        outputs=(
            Output("largest_force", "Largest force on the free end.", "N", "F_max"),
            Output("pressure_force", "Force at the moment the hose tears off.", "N", "F_p"),
            Output("stored_reaction", "Reaction of the jet while an accumulator holds the pressure.", "N", "F_1"),
            Output("pump_reaction", "Reaction of the jet when only the pump delivers.", "N", "F_2"),
            Output("stored_jet_speed", "Speed of the oil with an accumulator.", "m/s", "v_1"),
            Output("pump_jet_speed", "Speed of the oil with the pump only.", "m/s", "v_2"),
            Output("stored_flow", "Flow with an accumulator.", "L/min", "Q_1"),
            Output("pinhole_jet_speed", "Speed of the jet from the pinhole.", "m/s", "v_0"),
            Output("pinhole_flow", "Flow through the pinhole.", "L/min", "Q_0"),
            Output("pinhole_reaction", "Reaction of that jet.", "N", "F_0"),
            Output("restraint_safety", "Load of the restraint over the largest force.", "1", "S_R"),
        ),
        formulas=(
            "A = π·d²/4, F_p = p·A",
            "v_1 = √{2·p/[ρ·(1 + ζ)]}, Q_1 = A·v_1, F_1 = ρ·A·v_1²",
            "v_2 = Q_P/A, F_2 = ρ·A·v_2²",
            "v_0 = √(2·p/ρ), Q_0 = C_d·π·d_0²/4·v_0, F_0 = ρ·Q_0·v_0",
            "F_max = max(F_p, F_1), S_R = F_R/F_max",
        ),
        assumptions=(
            ("The oil leaves straight out of the full bore, or straight out of the pinhole."),
            ("The accumulator is large enough to hold the pressure for a moment."),
        ),
        limitations=(
            (
                "A whipping hose hits with its own mass and speed on top of this force; a restraint must be "
                "fitted short."
            ),
            ("This is no safety assessment: guard hoses near people whatever the force."),
        ),
        sources=(MOMENTUM,),
        related=(
            "mechanical/F-5106",
            "mechanical/F-5002",
            "mechanical/F-5003",
            "mechanical/F-6103",
        ),
        formula=_formula,
    )
)

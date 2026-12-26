"""mechanical/N-9102 — cycles of concentration, blowdown and make-up of a cooling tower."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import EGG_TOWER, NPTEL_WATER, missing, scope_error

CALC_ID = "mechanical/N-9102"


WATERSENSE = Source(
    title="WaterSense at Work: best management practices for commercial and institutional facilities, section 6.3",
    publisher="U.S. Environmental Protection Agency",
    year=2012,
    license_status="public_domain",
    section="Equations 6-3 to 6-5 and the text on maximizing cycles",
    url="https://www.epa.gov/system/files/documents/2023-05/ws-commercial-watersense-at-work_Section_6.3_Cooling_Towers.pdf",
    note="Read for the balance of make-up water, the cycles from conductivity and from flows, the sign of hidden "
    "losses, and the saving of 20 % of the make-up from three to six cycles, which is used as a verification case.",
)


def _formula(v, ctx):
    evaporation, drift = v["evaporation"], v["drift"]
    contents = (v["makeup_content"], v["allowed_content"])
    if (contents[0] is None) != (contents[1] is None):
        raise missing(CALC_ID, "the two contents belong together.", "Give the make-up and the circulating water.")
    given = [v["cycles"] is not None, contents[0] is not None, v["blowdown"] is not None]
    if sum(given) != 1:
        raise CalcError(
            "invalid_value" if any(given) else "missing_input",
            f"{CALC_ID}: give exactly one of cycles, the two contents, or blowdown.",
            hint="Each of them fixes the others.",
        )
    if given[2]:
        blowdown = v["blowdown"]
        if blowdown + drift <= 0.0:
            raise scope_error(
                CALC_ID, "without blowdown and drift the salts never leave the tower.", "Give at least one of them."
            )
    else:
        cycles = v["cycles"] if given[0] else contents[1] / contents[0]
        if cycles <= 1.0:
            raise scope_error(
                CALC_ID, "the make-up water already has the allowed content.", "Soften or dilute the make-up water."
            )
        blowdown = evaporation / (cycles - 1.0) - drift
        if blowdown < 0.0:
            blowdown = 0.0
            ctx.warn("drift_is_enough", "The drift alone keeps the content below the limit: no blowdown is needed.")
    away = blowdown + drift
    makeup = evaporation + away
    out = {
        "blowdown_result": blowdown,
        "makeup": makeup,
        "cycles_result": makeup / away,
    }
    if v["present_cycles"] is not None:
        r0 = v["present_cycles"]
        before = max(evaporation * r0 / (r0 - 1.0), evaporation + drift)
        out["present_makeup"] = before
        out["water_saved"] = before - makeup
        out["saved_share"] = (before - makeup) / before
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cooling tower: cycles of concentration, blowdown and make-up water",
        version="1.0.0",
        summary=(
            "Blowdown and make-up water of a cooling tower from the evaporation and the cycles of concentration "
            "or the allowed content of salts, or the cycles from a measured blowdown, and the water saved by more "
            "cycles."
        ),
        keywords=(
            "cycles of concentration",
            "cooling tower blowdown",
            "make-up water",
            "concentration ratio",
            "cooling water conductivity",
            "water saving cooling tower",
            "浓缩倍数",
            "排污量",
            "补充水量",
            "冷却塔补水",
            "节水量",
        ),
        inputs=(
            Param(
                "evaporation",
                "Evaporated water, see mechanical/N-9101.",
                unit="m**3/h",
                symbol="E",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "drift",
                "Water lost as drops, with leaks.",
                unit="m**3/h",
                symbol="D",
                hard_min=0.0,
                default=0.0,
                default_reason="small behind a drift eliminator",
            ),
            Param(
                "cycles",
                "Cycles of concentration. Give this, or the two contents, or the blowdown.",
                unit="1",
                symbol="r_g",
                hard_min=1.0,
                hard_min_exclusive=True,
                hard_max=100.0,
                required=False,
            ),
            Param(
                "makeup_content",
                "Dissolved solids or conductivity of the make-up water, any unit.",
                unit="1",
                symbol="C_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "allowed_content",
                "Highest content of the circulating water, in the same unit.",
                unit="1",
                symbol="C_2",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param("blowdown", "Measured blowdown.", unit="m**3/h", symbol="B_g", hard_min=0.0, required=False),
            Param(
                "present_cycles",
                "Cycles today, to find the water saved.",
                unit="1",
                symbol="r_0",
                hard_min=1.0,
                hard_min_exclusive=True,
                hard_max=100.0,
                required=False,
            ),
        ),
        outputs=(
            Output("blowdown_result", "Blowdown.", "m**3/h", "B"),
            Output("makeup", "Make-up water.", "m**3/h", "M_w"),
            Output("cycles_result", "Cycles of concentration that result.", "1", "r"),
            Output("present_makeup", "Make-up at the present cycles.", "m**3/h", "M_0"),
            Output("water_saved", "Make-up saved against the present cycles.", "m**3/h", "ΔM"),
            Output("saved_share", "Saved share of the present make-up.", "1", "x_M"),
        ),
        formulas=(
            "r = r_g, r = C_2/C_1, or r = (E + B_g + D)/(B_g + D)",
            "B = [E − D·(r − 1)]/(r − 1) ≥ 0",
            "M_w = B + D + E",
            "r = M_w/(B + D)",
            "M_0 = max[E·r_0/(r_0 − 1), E + D]",
            "ΔM = M_0 − M_w, x_M = ΔM/M_0",
        ),
        assumptions=(
            "The salts leave only with the blowdown, the drift and leaks. Vapour carries none.",
            "The tower is in balance: the content no longer changes.",
        ),
        limitations=(
            "Chemicals that are added, dust from the air and salts that settle change the content.",
            "Which cycles the water allows depends on hardness, alkalinity, silica and the treatment.",
            (
                "If the cycles from the flows are more than 10 % above those from the conductivity, water is lost "
                "somewhere."
            ),
        ),
        sources=(
            NPTEL_WATER,
            WATERSENSE,
            EGG_TOWER,
        ),
        related=(
            "mechanical/N-9101",
            "mechanical/N-9001",
        ),
        formula=_formula,
    )
)

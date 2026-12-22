"""mechanical/F-5108 — loss of a hose with the narrow bores of its ends."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import MECHANICS
from ._lines import IOWA_BLASIUS, KINEMATIC_VISCOSITY, line_loss
from ._oil import positive

NPTEL_CONTRACTION = Source(
    title="Fluid mechanics (course 112104118), lecture 14: losses due to sudden contraction",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    section="Table 14.1",
    url="https://archive.nptel.ac.in/content/storage2/courses/112104118/lecture-14/14-7_losses_sudden_contract.htm",
    note="Read for the loss coefficient of a sudden contraction: 0.50 for a very large pipe in front, 0.38 at an area ratio "
    "of 0.16 and 0.14 at 0.64. The straight line 0.5·(1 - ratio) used here lies up to 0.04 above.",
)
CLARKSON_EXPANSION = Source(
    title="Minor losses (CH 330)",
    publisher="Clarkson University",
    license_status="method_cited",
    url="https://lin-web.clarkson.edu/projects/subramanian/ch330/notes/Minor%20Losses.pdf",
    note="Read for the loss coefficient (1 - d²/D²)² of a sudden expansion, on the velocity in the narrow pipe.",
)

CALC_ID = "mechanical/F-5108"


def _formula(v, ctx):
    narrow, wide = v["fitting_bore"], v["bore"]
    if narrow > wide:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the bore of the ends must not exceed that of the hose. No result is returned.",
            hint="Check that the two bores were not swapped.",
        )
    ends = v["ends"]
    ratio = (narrow / wide) ** 2
    change = 0.5 * (1.0 - ratio) + (1.0 - ratio) ** 2
    hose = line_loss({**v, "fittings_k": 0.0}, ctx)
    inner = {**v, "bore": narrow, "length": v["fitting_length"] / 1000.0, "fittings_k": change + v["end_k"]}
    end = line_loss(inner, ctx)
    ends_loss = ends * (end["friction"] + end["fittings"])
    total = hose["friction"] + ends_loss
    out = {
        "total_loss": total,
        "hose_loss": hose["friction"],
        "fitting_loss": ends_loss,
        "fitting_share": ends_loss / total if total > 0.0 else 0.0,
        "hose_velocity": hose["velocity"],
        "fitting_velocity": end["velocity"],
        "power_loss": total * v["flow"] / 600.0,
    }
    if hose["friction"] > 0.0:
        out["equivalent_length"] = v["length"] * ends_loss / hose["friction"]
    if v["allowed_loss"] is not None:
        out["use"] = total / v["allowed_loss"]
        if out["use"] > 1.0 + 1e-9:
            ctx.warn("hose_too_small", "The hose assembly loses more pressure than allowed.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic hose assembly loss with the narrow bore of the end fittings",
        version="1.0.0",
        summary=(
            "Pressure lost in a hydraulic hose together with its end fittings, whose nipples are narrower than "
            "the hose, with the share of the ends and the length of hose they are worth. In short hoses the ends "
            "often lose more than the hose."
        ),
        keywords=(
            "hose assembly loss end fittings",
            "hose nipple bore restriction",
            "hydraulic hose fitting narrow bore",
            "short hose loss at high flow",
            "hose tail insert bore",
            "软管总成 压降",
            "软管接头 芯子 内径",
            "胶管 接头 节流",
            "软管 压力损失 接头",
            "胶管总成 流量",
        ),
        inputs=(
            positive("flow", "Flow in the hose.", "L/min", "Q"),
            positive("bore", "Inside diameter of the hose.", "mm", "d"),
            Param("length", "Length of the hose between the ends.", unit="m", symbol="L", hard_min=0.0),
            positive("fitting_bore", "Smallest bore of an end fitting.", "mm", "d_i"),
            Param(
                "fitting_length",
                "Length of this bore in one end.",
                unit="mm",
                symbol="l_i",
                required=False,
                default=0.0,
                default_reason="friction in the ends left out",
                hard_min=0.0,
            ),
            Param(
                "ends",
                "Number of ends.",
                symbol="n",
                required=False,
                default=2,
                default_reason="one hose",
                whole=True,
                hard_min=0,
            ),
            Param(
                "end_k",
                "Further loss coefficient of one end on the velocity in its bore, for example of an elbow.",
                symbol="K_e",
                required=False,
                default=0.0,
                default_reason="straight ends",
                hard_min=0.0,
            ),
            KINEMATIC_VISCOSITY,
            positive("allowed_loss", "Loss you accept.", "bar", "Δp_a", required=False),
            positive(
                "density",
                "Density of the oil.",
                "kg/m**3",
                "ρ",
                required=False,
                default=870.0,
                default_reason="mineral oil",
            ),
        ),
        outputs=(
            Output("total_loss", "Loss of the hose with its ends.", "bar", "Δp"),
            Output("hose_loss", "Part of the hose.", "bar", "Δp_h"),
            Output("fitting_loss", "Part of the ends.", "bar", "Δp_e"),
            Output("fitting_share", "Share of the ends.", "1", "x_e"),
            Output("equivalent_length", "Length of hose the ends are worth.", "m", "L_e"),
            Output("hose_velocity", "Velocity in the hose.", "m/s", "v"),
            Output("fitting_velocity", "Velocity in the ends.", "m/s", "v_i"),
            Output("power_loss", "Power turned into heat.", "kW", "P"),
            Output("use", "Loss over the accepted one.", "1", "x"),
        ),
        formulas=(
            "v = 4·Q/(π·d²), v_i = 4·Q/(π·d_i²)",
            "f = 64/Re for Re ≤ 2300, f = 0.316/Re^0.25 above",
            "Δp_h = f·L/d·ρ·v²/2",
            "m = d_i²/d², K = 0.5·(1 − m) + (1 − m)²",
            "Δp_e = n·(K + K_e + f_i·l_i/d_i)·ρ·v_i²/2",
            "Δp = Δp_h + Δp_e, x_e = Δp_e/Δp",
            "L_e = L·Δp_e/Δp_h, P = Δp·Q, x = Δp/Δp_a",
        ),
        assumptions=(
            ("Each end narrows the flow once and widens it again, both suddenly. The inside of the hose is smooth."),
        ),
        limitations=(
            ("The coefficients hold for turbulent flow; with thick oil the ends lose more."),
            ("A hose bent tightly loses somewhat more than a straight one."),
        ),
        sources=(
            NPTEL_CONTRACTION,
            CLARKSON_EXPANSION,
            IOWA_BLASIUS,
            MECHANICS,
        ),
        related=(
            "mechanical/F-5003",
            "mechanical/F-5205",
            "mechanical/F-5104",
            "mechanical/F-5002",
        ),
        formula=_formula,
    )
)

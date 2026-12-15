"""mechanical/P-814 — heat loss of an insulated line with allowances for valves, flanges and supports."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-814"

ISO_12241_BRIDGES = Source(
    title="ISO 12241, Thermal insulation for building equipment and industrial installations, thermal bridges",
    license_status="method_cited",
    note="The standard allows for valves and flanges by adding an equivalent length of insulated pipe for each "
    "and for pipe supports and hangers by a supplementary factor on the loss. The equivalent lengths and "
    "the factor depend on size, temperature, insulation and location and are tabulated in the standard and "
    "in VDI 2055; the tables are not reproduced and both are inputs. Neither document was consulted. The "
    "factor of the order of 0.15 indoors and 0.25 outdoors mentioned with the input is quoted from memory.",
)


def _formula(v, ctx):
    q, length = v["heat_loss_per_length"], v["length"]
    fittings = v["valve_count"] * v["valve_equivalent_length"] + v["flange_count"] * v["flange_equivalent_length"]
    equivalent = length + fittings
    plain = q * length / 1e3
    total = q * equivalent * (1.0 + v["support_factor"]) / 1e3
    return {
        "total_heat_loss": total,
        "plain_pipe_heat_loss": plain,
        "bridge_heat_loss": total - plain,
        "bridge_share": (total - plain) / total,
        "equivalent_length": equivalent,
        "effective_heat_loss_per_length": total * 1e3 / length,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Thermal bridge losses at supports, valves and flanges",
        version="1.0.0",
        summary=(
            "Heat loss of an insulated line including valves and flanges as equivalent lengths of pipe and "
            "supports as a supplementary factor, with the share of the loss that the thermal bridges cause."
        ),
        keywords=(
            "thermal bridge heat loss",
            "valve flange equivalent length insulation",
            "pipe support heat loss",
            "ISO 12241 thermal bridges",
            "uninsulated valve heat loss",
            "热桥附加损失",
            "阀门法兰当量长度",
            "支架散热",
            "保温热桥",
        ),
        inputs=(
            Param(
                "heat_loss_per_length",
                "Heat loss per metre of the insulated pipe without thermal bridges (mechanical/P-802).",
                unit="W/m",
                symbol="q_l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length",
                "Length of the line.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "valve_count",
                "Number of valves.",
                symbol="n_v",
                default=0.0,
                default_reason="No valves unless given.",
                hard_min=0.0,
            ),
            Param(
                "valve_equivalent_length",
                "Length of insulated pipe that loses as much heat as one valve, from the standard or the "
                "insulation supplier. It is several metres for an uninsulated valve and about one metre for "
                "an insulated one.",
                unit="m",
                symbol="ΔL_v",
                default=0.0,
                default_reason="Only used with a valve count; give the value for the valve size and insulation.",
                hard_min=0.0,
            ),
            Param(
                "flange_count",
                "Number of flange pairs.",
                symbol="n_f",
                default=0.0,
                default_reason="No flanges unless given.",
                hard_min=0.0,
            ),
            Param(
                "flange_equivalent_length",
                "Length of insulated pipe that loses as much heat as one flange pair.",
                unit="m",
                symbol="ΔL_f",
                default=0.0,
                default_reason="Only used with a flange count; give the value for the flange size and insulation.",
                hard_min=0.0,
            ),
            Param(
                "support_factor",
                "Supplementary factor for supports and hangers: the fraction by which they raise the loss of "
                "the line. Of the order of 0.15 indoors and 0.25 outdoors for ordinary supports (from memory "
                "of ISO 12241, not checked). No default.",
                symbol="z",
                hard_min=0.0,
                soft_max=0.5,
                range_reason="Values above 0.5 mean the supports lose half as much as the pipe itself.",
            ),
        ),
        outputs=(
            Output("total_heat_loss", "Heat loss of the line with thermal bridges.", "kW", "Q"),
            Output("bridge_heat_loss", "Part of the loss caused by valves, flanges and supports.", "kW", "ΔQ"),
            Output("bridge_share", "Thermal bridge loss as a fraction of the total.", "1"),
            Output(
                "effective_heat_loss_per_length",
                "Total loss divided by the length of the line.",
                "W/m",
                "q_eff",
            ),
            Output("plain_pipe_heat_loss", "Loss of the pipe alone.", "kW", "Q_0", intermediate=True),
            Output("equivalent_length", "Length including valves and flanges.", "m", "L_eq", intermediate=True),
        ),
        formulas=(
            "L_eq = L + n_v·ΔL_v + n_f·ΔL_f",
            "Q = q_l·L_eq·(1 + z)",
            "ΔQ = Q − q_l·L, q_eff = Q/L",
        ),
        assumptions=(
            "The equivalent lengths refer to the same insulated pipe as q_l.",
            "The support factor applies to the whole equivalent length.",
        ),
        limitations=(
            "The result is only as good as the equivalent lengths and the factor entered; the tables of the "
            "standard are not reproduced.",
            "For cold lines the same form holds for heat gain, but condensation and icing at thermal bridges "
            "need separate attention (mechanical/P-804).",
        ),
        sources=(ISO_12241_BRIDGES,),
        related=("mechanical/P-802", "mechanical/P-805", "mechanical/P-808", "mechanical/P-810"),
        formula=_formula,
    )
)

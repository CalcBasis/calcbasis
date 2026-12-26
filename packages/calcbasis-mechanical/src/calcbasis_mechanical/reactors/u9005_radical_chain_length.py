"""mechanical/U-9005 — chain length in a free radical polymerization."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import missing, nonnegative, own, positive, scope_error
from ._polymer import CARBON_LECTURE, INITIATOR, RADICAL_BALANCE, radicals

CALC_ID = "mechanical/U-9005"


def _formula(v, ctx):
    start, chains = radicals(v)
    length = v["propagation_constant"] * v["monomer"] * chains / start
    bare = (1.0 - v["combination_share"] / 2.0) / length
    fixed = bare + v["transfer_monomer"] + v["transfer_initiator"] * v["initiator"] / v["monomer"]
    whole = fixed + v["transfer_agent"] * v["agent"] / v["monomer"]
    out = {
        "kinetic_length": length,
        "degree": 1.0 / whole,
        "degree_without_transfer": 1.0 / bare,
        "transfer_share": 1.0 - bare / whole,
        "chain_life": chains / start,
    }
    if v["molar_mass"] is not None:
        out["number_mass"] = v["molar_mass"] / whole
    if v["wanted_degree"] is not None:
        if v["transfer_agent"] <= 0.0:
            raise missing(CALC_ID, "the agent needed depends on its transfer constant.", "Give transfer_agent.")
        need = 1.0 / v["wanted_degree"] - fixed
        if need < 0.0:
            raise scope_error(CALC_ID, "even without the agent the chains are shorter.", "Use less initiator.")
        out["agent_needed"] = need * v["monomer"] / v["transfer_agent"]
    if whole > 0.05:
        ctx.warn("short_chains", "Chains below about 20 units: the relations for long chains get inexact.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Free radical polymerization: kinetic chain length and molar mass",
        version="1.0.0",
        summary=(
            "Kinetic chain length, mean degree of polymerization and molar mass of the polymer formed at the "
            "start of a free radical polymerization, with chain transfer to monomer, solvent or agent and "
            "initiator, and the transfer agent needed for a wanted chain length."
        ),
        keywords=(
            "kinetic chain length",
            "Mayo equation",
            "chain transfer agent",
            "radical polymerization molecular weight",
            "degree of polymerization",
            "transfer constant",
            "动力学链长",
            "聚合度",
            "链转移剂",
            "分子量调节剂",
            "链转移常数",
            "自由基聚合分子量",
        ),
        inputs=(
            *INITIATOR,
            Param(
                "combination_share",
                "Share of the growing chains that end by joining in pairs; the others end by disproportionation.",
                unit="1",
                symbol="c_c",
                hard_min=0.0,
                hard_max=1.0,
            ),
            nonnegative(
                "transfer_monomer",
                "Transfer constant to the monomer.",
                "1",
                "C_M",
                required=False,
                default=0.0,
                default_reason="no transfer",
            ),
            nonnegative(
                "transfer_initiator",
                "Transfer constant to the initiator.",
                "1",
                "C_I",
                required=False,
                default=0.0,
                default_reason="no transfer",
            ),
            nonnegative(
                "transfer_agent",
                "Transfer constant to the solvent or the transfer agent.",
                "1",
                "C_S",
                required=False,
                default=0.0,
                default_reason="no transfer",
            ),
            nonnegative(
                "agent",
                "Concentration of the solvent or the transfer agent.",
                "mol/L",
                "S_0",
                required=False,
                default=0.0,
                default_reason="none",
            ),
            positive("molar_mass", "Molar mass of the monomer.", "g/mol", "M_M", required=False),
            Param(
                "wanted_degree",
                "Wanted mean degree of polymerization, for the transfer agent needed.",
                unit="1",
                symbol="X_w",
                hard_min=1.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("kinetic_length", "Monomer units added per chain started.", "1", "ν"),
            Output("degree", "Number average degree of polymerization.", "1", "X_n"),
            Output("degree_without_transfer", "Degree of polymerization without transfer.", "1", "X_0"),
            Output("number_mass", "Number average molar mass.", "g/mol", "M_n"),
            Output("agent_needed", "Concentration of the transfer agent for the wanted degree.", "mol/L", "S_w"),
            Output("transfer_share", "Share of the chains made by transfer.", "1", "y_t"),
            Output("chain_life", "Mean life of a growing chain until termination.", "s", "θ_c"),
        ),
        formulas=(
            "R_i = 2·f·k_d·I_0, C_r = √(R_i/(2·k_t)), ν = k_p·M_0·C_r/R_i",
            "1/X_0 = (1 − c_c/2)/ν",
            "1/X_n = 1/X_0 + C_M + C_I·I_0/M_0 + C_S·S_0/M_0",
            "M_n = X_n·M_M, y_t = 1 − X_n/X_0, θ_c = C_r/R_i, S_w from X_n = X_w",
        ),
        assumptions=(
            (
                "Steady state of the radicals, long chains. Every transfer ends one chain and starts another that "
                "grows as fast."
            ),
            "The result holds for the polymer formed at the start; monomer and initiator then change.",
        ),
        limitations=(
            ("With a transfer constant far from 1 the ratio of agent to monomer drifts, and so does the chain length."),
            "The gel effect makes longer chains.",
            "Some tables count the termination as k_t·[M·]² without the 2: then put in half their value.",
        ),
        sources=(
            CARBON_LECTURE,
            RADICAL_BALANCE,
            own(
                "Count of the chains",
                "Chains made by termination and by transfer, over the monomer units added in the same time.",
            ),
        ),
        related=(
            "mechanical/U-9004",
            "mechanical/U-9001",
        ),
        formula=_formula,
    )
)

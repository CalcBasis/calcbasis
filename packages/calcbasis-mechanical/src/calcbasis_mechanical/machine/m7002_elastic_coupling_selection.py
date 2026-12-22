"""mechanical/M-7002 — selection of an elastic coupling by rated, peak and vibratory torque."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._coupling import inertia, omega
from ._drive import exactly_one, positive
from ._strength import need, optional

CALC_ID = "mechanical/M-7002"
KTR = Source(
    title="KTR: Coupling selection according to DIN 740 part 2",
    publisher="KTR Systems GmbH",
    license_status="method_cited",
    section="Coupling selection, formulas and factors",
    url="https://www.ktr.com/fileadmin/ktr/media/Tools_Downloads/kataloge/coupling_selection_DIN740_part2.pdf",
    note="Read for the three checks and for the inertia factors M_A and M_L. DIN 740-2 itself was not read. The tables of the factors belong to the "
    "couplings of this maker and are not reproduced.",
)
SHOCK = Source(
    title="Sudden torque on one side of an elastic coupling between two inertias",
    license_status="own_derivation",
    note="The coupling has to speed up the other side, which takes J_other/(J_A + J_L) of the torque; without damping it swings to twice that.",
)


def _formula(v, ctx):
    turn = omega(v["speed"])
    given = exactly_one(CALC_ID, v, "power", "torque")
    nominal = v["torque"] if given == "torque" else v["power"] * 1e3 / turn
    warm = v["temperature_factor"]
    out = {"nominal_torque": nominal, "required_rated_torque": nominal * warm}
    drive, load = v["drive_shock"], v["load_shock"]
    peak = 0.0
    if drive is not None or load is not None:
        need(CALC_ID, v, "a torque shock", "drive_inertia", "load_inertia")
        both = v["drive_inertia"] + v["load_inertia"]
        at_drive, at_load = v["load_inertia"] / both, v["drive_inertia"] / both
        out["drive_mass_factor"], out["load_mass_factor"] = at_drive, at_load
        if drive is not None:
            out["drive_shock_torque"] = drive * at_drive * v["shock_factor"]
        if load is not None:
            out["load_shock_torque"] = load * at_load * v["shock_factor"]
        peak = max(out.get("drive_shock_torque", 0.0), out.get("load_shock_torque", 0.0))
        out["required_maximum_torque"] = (peak * v["start_factor"] + nominal) * warm
    if v["vibratory_torque"] is not None:
        out["required_vibratory_torque"] = v["vibratory_torque"] * warm
    worst = 0.0
    for need_name, limit_name, use in (
        ("required_rated_torque", "rated_torque", "rated_use"),
        ("required_maximum_torque", "maximum_torque", "maximum_use"),
        ("required_vibratory_torque", "allowable_vibratory_torque", "vibratory_use"),
    ):
        limit = v[limit_name]
        if limit is None:
            continue
        if need_name not in out:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: {limit_name} is given, but nothing to compare it with.",
                hint="For the peak torque give drive_shock or load_shock with both inertias, for the vibratory torque give vibratory_torque.",
            )
        out[use] = 100.0 * out[need_name] / limit
        worst = max(worst, out[use])
    if worst > 0.0:
        out["largest_use"] = worst
    if worst > 100.0 * (1.0 + 1e-9):
        ctx.warn("coupling_too_small", "At least one torque is above the limit of the coupling. Take the next size.")
    return out


def _factor(name: str, text: str, symbol: str, value: float, reason: str) -> Param:
    return Param(name, text, symbol=symbol, default=value, default_reason=reason, hard_min=1.0)


register(
    Calculation(
        id=CALC_ID,
        name="Elastic coupling selection (DIN 740 method)",
        version="1.0.0",
        summary="Rated, maximum and vibratory torque that an elastic coupling needs, with the shocks from drive and load side shared by the "
        "inertias, the temperature and the number of starts, compared with the catalogue values.",
        keywords=(
            "elastic coupling selection",
            "flexible coupling DIN 740",
            "coupling torque shock",
            "coupling maximum torque",
            "jaw coupling selection",
            "弹性联轴器选型",
            "弹性联轴器",
            "联轴器冲击扭矩",
            "联轴器最大扭矩",
            "DIN 740",
        ),
        inputs=(
            optional("power", "Power in steady running. Give this or torque.", "kW", "P"),
            optional("torque", "Torque in steady running.", "N*m", "T_N"),
            positive("speed", "Speed of the coupling.", "rpm", "n"),
            optional(
                "drive_shock",
                "Peak torque of the driving side, for example the breakdown torque of the motor.",
                "N*m",
                "T_AS",
            ),
            optional("load_shock", "Peak torque of the driven side.", "N*m", "T_LS"),
            inertia(
                "drive_inertia", "Moment of inertia of the driving side, at the coupling speed.", "J_A", required=False
            ),
            inertia(
                "load_inertia", "Moment of inertia of the driven side, at the coupling speed.", "J_L", required=False
            ),
            _factor(
                "shock_factor",
                "Factor by which a sudden torque overshoots.",
                "S_A",
                2.0,
                "sudden torque without damping",
            ),
            _factor(
                "start_factor",
                "Factor for frequent starts, from the coupling maker.",
                "S_z",
                1.0,
                "few starts per hour",
            ),
            _factor(
                "temperature_factor",
                "Factor for a warm elastomer, from the coupling maker.",
                "S_t",
                1.0,
                "room temperature",
            ),
            optional(
                "vibratory_torque",
                "Amplitude of the vibratory torque in the coupling, from mechanical/M-7009.",
                "N*m",
                "T_W",
            ),
            optional("rated_torque", "Rated torque of the coupling.", "N*m", "T_KN"),
            optional("maximum_torque", "Maximum torque of the coupling.", "N*m", "T_Kmax"),
            optional("allowable_vibratory_torque", "Vibratory torque that the coupling allows.", "N*m", "T_KW"),
        ),
        outputs=(
            Output("required_rated_torque", "Rated torque that the coupling needs.", "N*m", "T_KN,req"),
            Output("required_maximum_torque", "Maximum torque that the coupling needs.", "N*m", "T_Kmax,req"),
            Output(
                "required_vibratory_torque", "Vibratory torque that the coupling needs to allow.", "N*m", "T_KW,req"
            ),
            Output("largest_use", "Largest of the three uses.", "percent", "u"),
            Output("rated_use", "Use of the rated torque.", "percent", "u_N"),
            Output("maximum_use", "Use of the maximum torque.", "percent", "u_max"),
            Output("vibratory_use", "Use of the vibratory torque.", "percent", "u_W"),
            Output("nominal_torque", "Torque in steady running.", "N*m", "T_N"),
            Output("drive_shock_torque", "Peak in the coupling from the driving side.", "N*m", "T_SA"),
            Output("load_shock_torque", "Peak in the coupling from the driven side.", "N*m", "T_SL"),
            Output(
                "drive_mass_factor",
                "Share of a shock from the driving side that goes through the coupling.",
                "1",
                "M_A",
            ),
            Output(
                "load_mass_factor", "Share of a shock from the driven side that goes through the coupling.", "1", "M_L"
            ),
        ),
        formulas=(
            "T_N = 30·P/(π·n), T_KN,req = T_N·S_t",
            "M_A = J_L/(J_A + J_L), M_L = J_A/(J_A + J_L)",
            "T_SA = T_AS·M_A·S_A, T_SL = T_LS·M_L·S_A",
            "T_Kmax,req = max(T_SA, T_SL)·S_z·S_t + T_N·S_t",
            "T_KW,req = T_W·S_t",
            "u_N = T_KN,req/T_KN, u_max = T_Kmax,req/T_Kmax, u_W = T_KW,req/T_KW",
            "u = max(u_N, u_max, u_W)",
        ),
        assumptions=(
            "Two inertias with the coupling as the only soft part between them.",
            "Shocks from the two sides do not come at the same time.",
        ),
        limitations=(
            "Drives with piston engines need a torsional vibration analysis; see mechanical/M-7009.",
            "The factors differ between makers; use those that belong to the catalogue of the coupling.",
            "Check bore, speed and shaft misalignment too; for the reaction of the coupling see mechanical/M-7008.",
        ),
        sources=(KTR, SHOCK),
        related=("mechanical/M-7001", "mechanical/M-7005", "mechanical/M-7009", "mechanical/M-7008"),
        formula=_formula,
    )
)

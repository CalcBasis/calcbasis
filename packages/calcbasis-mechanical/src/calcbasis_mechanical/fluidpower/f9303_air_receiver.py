"""mechanical/F-9303 — volume of a compressed air receiver."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Check, Output, Param, Source, register

from ._air import ESPOSITO_AIR, gauge
from ._oil import ATMOSPHERE, positive

CALC_ID = "mechanical/F-9303"

ORNL_MEASUR = Source(
    title="MEASUR Tools Suite: receiver tank compressor cycle size formula",
    publisher="Oak Ridge National Laboratory",
    license_status="method_cited",
    url="https://industrialresources.ornl.gov/measur/suite/docs/group__receiver__tank__compressor__cycle__size__"
    "formula.html",
    note="Read for the volume from the load and unload times of the compressor.",
)
BETTER_PLANTS = Source(
    title="Compressed air virtual training, session 7: system volume and storage (2024)",
    publisher="U.S. Department of Energy, Better Plants (Oak Ridge National Laboratory)",
    license_status="method_cited",
    url="https://bptraining.ornl.gov/wp-content/uploads/2024/03/Compressed-Air-VINPLT_Session-7_Compressed_2024.pdf",
    note="Read for the worked receivers: 100 scfm for 30 s from 100 to 90 psig, a filter that takes 100 cfm for 3 min "
    "from 95 to 70 psig, and a 500 acfm compressor with 55 s loaded and 14 s unloaded.",
)
SULLIVAN_16 = Source(
    title="Worked examples of chapter 16, Sizing pneumatic systems, of J. Sullivan, Fluid Power: Theory and "
    "Applications, 4th ed.",
    publisher="FOSSEE, IIT Bombay (Python companion of the textbook)",
    license_status="method_cited",
    url="https://tbc-python.fossee.in/convert-notebook/Fluid_Power_Theory_&_Applications_by_J._Sullivan,_4th_Edition/"
    "Chapter_No_16.ipynb",
    note="Example 16.4 was read in the companion notebook; the book itself was not read.",
)


def _need(v, *names: str) -> None:
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: purpose = {v['purpose']} needs {', '.join(missing)}.",
            hint="demand: air_demand and duration. compressor_cycle: compressor_flow and starts_per_hour.",
        )


def _formula(v, ctx):
    patm, band = v["atmospheric_pressure"], v["highest_pressure"] - v["lowest_pressure"]
    if v["purpose"] == "demand":
        _need(v, "air_demand", "duration")
        net = v["air_demand"] - v["supply_flow"]
        if net <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the supply covers the demand, so no storage is needed. No result is returned.",
                hint="Check the demand and the supply flow.",
            )
        free_air = net * v["duration"] / 60.0
    else:
        _need(v, "compressor_flow", "starts_per_hour")
        share = v["load_share"]
        net = v["compressor_flow"] * share
        free_air = v["compressor_flow"] * share * (1.0 - share) * 60.0 / v["starts_per_hour"]
    out = {"receiver_volume": 1000.0 * free_air * patm / band, "stored_air": 1000.0 * free_air}
    chosen = v["chosen_volume"]
    if chosen is not None:
        out["air_from_chosen"] = chosen * band / patm
        if v["purpose"] == "demand":
            out["time_with_chosen"] = 60.0 * out["air_from_chosen"] / 1000.0 / net
        else:
            out["starts_with_chosen"] = v["starts_per_hour"] * out["receiver_volume"] / chosen
        if chosen < out["receiver_volume"] * (1.0 - 1e-9):
            ctx.warn("receiver_too_small", "The chosen receiver is smaller than the volume needed.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Compressed air receiver volume",
        version="1.0.0",
        summary=(
            "Volume of an air receiver, either to cover a demand for a time while the pressure falls between two "
            "limits, or to keep a compressor with load and unload control below a number of cycles per hour. "
            "V = free air · p_atm/Δp. With a chosen receiver it returns the time or the cycles."
        ),
        keywords=(
            "air receiver",
            "receiver tank size",
            "compressed air storage",
            "compressor cycles per hour",
            "load unload",
            "buffer tank",
            "pressure band",
            "储气罐容积",
            "储气罐",
            "缓冲罐",
            "空压机启停",
            "应急用气",
            "加载卸载",
        ),
        inputs=(
            Param(
                "purpose",
                "demand: cover a use of air for some time. compressor_cycle: limit the load cycles of a compressor.",
                kind="choice",
                choices=("demand", "compressor_cycle"),
            ),
            gauge("highest_pressure", "Pressure in the full receiver, or the unload pressure.", "p_1"),
            gauge("lowest_pressure", "Lowest pressure allowed, or the load pressure.", "p_2"),
            positive("air_demand", "Free air used (demand).", "m**3/min", "Q_d", required=False),
            Param(
                "supply_flow",
                "Free air that compressors deliver meanwhile (demand).",
                unit="m**3/min",
                symbol="Q_s",
                required=False,
                default=0.0,
                default_reason="the receiver alone covers the demand",
                hard_min=0.0,
            ),
            positive("duration", "Time to cover (demand).", "s", "t", required=False),
            positive(
                "compressor_flow",
                "Free air delivery of the compressor (compressor_cycle).",
                "m**3/min",
                "Q_c",
                required=False,
            ),
            positive("starts_per_hour", "Load cycles allowed per hour (compressor_cycle).", "1/h", "f", required=False),
            Param(
                "load_share",
                "Demand over the delivery of the compressor (compressor_cycle).",
                symbol="x",
                required=False,
                default=0.5,
                default_reason="half load gives the most cycles, so the volume holds for every demand",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.999,
            ),
            positive("chosen_volume", "Volume of a receiver taken from a catalogue.", "L", "V_c", required=False),
            ATMOSPHERE,
        ),
        checks=(
            Check(
                "pressure_band",
                "hard",
                "The highest pressure must be above the lowest pressure.",
                lambda v: v["highest_pressure"] > v["lowest_pressure"],
                hint="Check that the two pressures were not swapped.",
            ),
        ),
        outputs=(
            Output("receiver_volume", "Volume needed, with the pipes counted in.", "L", "V"),
            Output("stored_air", "Free air the receiver has to give.", "L", "V_a"),
            Output("air_from_chosen", "Free air the chosen receiver gives.", "L", "V_ac"),
            Output("time_with_chosen", "Time the chosen receiver lasts (demand).", "s", "t_c"),
            Output("starts_with_chosen", "Load cycles with the chosen receiver (compressor_cycle).", "1/h", "f_c"),
        ),
        formulas=(
            "V_a = (Q_d − Q_s)·t (demand)",
            "V_a = Q_c·x·(1 − x)/f (compressor_cycle)",
            "V = V_a·p_atm/(p_1 − p_2)",
            "V_ac = V_c·(p_1 − p_2)/p_atm",
            "t_c = V_ac/(Q_d − Q_s)",
            "f_c = f·V/V_c",
        ),
        assumptions=(
            "Constant air temperature in the receiver, equal to that of the free air.",
            "The compressor cycles between full delivery and none.",
        ),
        limitations=(
            "The pressure drop between receiver and user is not counted; take it off the pressure band.",
            "Strength, inspection and safety valve of the receiver follow the pressure vessel rules.",
        ),
        sources=(BETTER_PLANTS, ORNL_MEASUR, ESPOSITO_AIR, SULLIVAN_16),
        related=("mechanical/F-9103", "mechanical/F-9204", "mechanical/F-9004"),
        formula=_formula,
    )
)

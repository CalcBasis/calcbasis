"""mechanical/F-1304 — target cleanliness of a hydraulic system."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .f1301_cleanliness_code import LIMITS

PARKER_CONTAMINATION = Source(
    title="Guide to contamination standards",
    publisher="Parker Hannifin",
    license_status="method_cited",
    url="https://res.cloudinary.com/iwh/image/upload/q_auto,g_center/assets/1/26/Parker_Guide_to_Contamination.pdf",
    note="Read for the suggested ISO 4406 codes of seven kinds of hydraulic system, from 23/21/17 for ram pumps to 15/13/09 "
    "for silt sensitive servo valves.",
)

ISO_23309_SAMPLE = Source(
    title="ISO 23309:2020, Hydraulic fluid power systems - Assembled systems - Methods of cleaning lines by flushing "
    "(free sample)",
    publisher="ISO, sample by iTeh",
    license_status="method_cited",
    year=2020,
    section="3.2",
    url="https://cdn.standards.iteh.ai/samples/74772/6b05723a3857478cba15a7d6b0656f80/ISO-23309-2020.pdf",
    note="Read for the flushing level, one code cleaner than the required cleanliness.",
)
TARGETS = {
    "low_pressure": (23, 21, 17),
    "heavy_industrial": (20, 18, 15),
    "general_machinery": (19, 17, 14),
    "reliable": (18, 16, 13),
    "proportional": (17, 15, 12),
    "servo": (16, 14, 11),
    "silt_sensitive": (15, 13, 9),
}
SIZES = ("4", "6", "14")

CALC_ID = "mechanical/F-1304"


def _formula(v, ctx):
    stricter = v["codes_stricter"]
    target = {s: t - stricter for s, t in zip(SIZES, TARGETS[v["system"]], strict=True)}
    if min(target.values()) < 1:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: codes this clean cannot be measured in practice. No result is returned.",
            hint="Take fewer codes off the suggested target.",
        )
    out = {f"target_{s}": float(t) for s, t in target.items()}
    out.update({f"flushing_{s}": float(t - 1) for s, t in target.items()})
    out.update({f"limit_{s}": LIMITS[int(t)] for s, t in target.items()})
    steps = [v[f"code_{s}"] - target[s] for s in SIZES if v[f"code_{s}"] is not None]
    if steps:
        above = max(steps)
        out["steps_above_target"] = float(above)
        out["particle_reduction"] = 2.0**above
        if above > 0:
            ctx.warn("dirtier_than_target", f"The oil is {above:.0f} code(s) dirtier than the target.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Target oil cleanliness (ISO 4406) for a hydraulic system",
        version="1.0.0",
        summary=(
            "Suggested ISO 4406 cleanliness code for seven kinds of hydraulic system, the level to flush the "
            "pipes to, and how far a measured code is away from it."
        ),
        keywords=(
            "target cleanliness level",
            "required oil cleanliness servo valve",
            "ISO 4406 target proportional valve",
            "recommended cleanliness code hydraulic system",
            "flushing cleanliness level",
            "目标清洁度",
            "伺服阀 清洁度 要求",
            "比例阀 油液清洁度",
            "液压系统 清洁度 推荐",
            "冲洗 清洁度",
        ),
        inputs=(
            Param(
                "system",
                "low_pressure: low pressure with large clearances, such as ram pumps; heavy_industrial: low pressure heavy industry, flow control valves and cylinders; general_machinery: general and mobile machinery at medium pressure, gear pumps and motors; reliable: vane and piston pumps, directional and pressure valves; proportional: proportional valves and hydrostatic transmissions; servo: industrial servo valves, high pressure and long life; silt_sensitive: high performance servo valves, laboratory and aerospace.",
                kind="choice",
                choices=tuple(TARGETS),
            ),
            Param(
                "codes_stricter",
                "Codes to take off the suggestion for a longer life or a costly stop.",
                symbol="k",
                required=False,
                default=0,
                default_reason="suggestion as it stands",
                whole=True,
                hard_min=0,
                hard_max=8,
            ),
            Param(
                "code_4", "Measured code at 4 µm.", symbol="R_4", required=False, whole=True, hard_min=0, hard_max=28
            ),
            Param(
                "code_6", "Measured code at 6 µm.", symbol="R_6", required=False, whole=True, hard_min=0, hard_max=28
            ),
            Param(
                "code_14", "Measured code at 14 µm.", symbol="R_14", required=False, whole=True, hard_min=0, hard_max=28
            ),
        ),
        outputs=(
            Output("target_4", "Target code at 4 µm.", "1", "R_t4"),
            Output("target_6", "Target code at 6 µm.", "1", "R_t6"),
            Output("target_14", "Target code at 14 µm.", "1", "R_t14"),
            Output("flushing_4", "Code at 4 µm to reach when flushing.", "1", "R_f4"),
            Output("flushing_6", "Code at 6 µm to reach when flushing.", "1", "R_f6"),
            Output("flushing_14", "Code at 14 µm to reach when flushing.", "1", "R_f14"),
            Output("limit_4", "Most particles of 4 µm and larger per mL at the target.", "1/mL", "N_max4"),
            Output("limit_6", "Most particles of 6 µm and larger per mL at the target.", "1/mL", "N_max6"),
            Output("limit_14", "Most particles of 14 µm and larger per mL at the target.", "1/mL", "N_max14"),
            Output("steps_above_target", "Largest number of codes above the target; negative when cleaner.", "1", "ΔR"),
            Output("particle_reduction", "How many times fewer particles the target asks for.", "1", "x_N"),
        ),
        formulas=(
            "R_t = R_s − k, R_s from the table of the source",
            "R_f = R_t − 1",
            "ΔR = max(R − R_t)",
            "x_N = 2^ΔR",
        ),
        assumptions=(("The most sensitive part of the system sets the kind of system."),),
        limitations=(
            (
                "Where the maker of a pump or valve gives a code of its own, that one counts, above all for the "
                "warranty."
            ),
            (
                "These are suggestions of one filter maker; others differ by a code or two and ask for cleaner "
                "oil at higher pressure."
            ),
        ),
        sources=(
            PARKER_CONTAMINATION,
            ISO_23309_SAMPLE,
        ),
        related=(
            "mechanical/F-1301",
            "mechanical/F-1310",
            "mechanical/F-1311",
        ),
        formula=_formula,
    )
)

"""mechanical/M-4313 — open gears of mills and kilns: power for pitting and bending and the service factors (AGMA 6014)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Source, register

from ._agma_pair import GEOMETRY, factor, pair, warn_overlap
from ._drive import positive

CALC_ID = "mechanical/M-4313"

UHEREK = Source(
    title="F. C. Uherek: How to Spec a Mill Gear, with the rating formulas of ANSI/AGMA 6014-A06",
    license_status="method_cited",
    publisher="Power Transmission Engineering",
    year=2014,
    section="February 2014, pp. 34-41: formulas (4) and (5), table 1, the text on rating standards",
    url="https://ik.imagekit.io/agmamedia/issues/0214/how-to-spec-a-mill-gear.pdf",
    note="The dynamic factor is printed in the formula for pitting and in the list of symbols for bending, but not in formula "
    "(5). It is used for bending here, as in the older formula (3).",
)


def _formula(v, ctx):
    for name in ("pinion", "gear"):
        if v[f"{name}_bending_geometry_factor"] > 1.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the geometry factor for bending of the {name} is above 1.",
                hint="Geometry factors for bending lie between about 0.2 and 0.7.",
            )
    p = pair(CALC_ID, v | {"power": v["pinion_power"], "tangential_force": None})
    line = p.speed
    common = v["dynamic_factor"] * v["distribution_factor"]
    out = {
        "pinion_diameter": p.pinion,
        "pitch_line_velocity": line,
        "force": p.force / 1e3,
        "gear_speed": v["pinion_speed"] / p.ratio,
        "axial_overlap": p.overlap,
    }
    pitting, bending = [], []
    for name in ("pinion", "gear"):
        contact = p.pinion * v["face_width"] * v["pitting_geometry_factor"] / common
        force = contact * (v[f"{name}_contact_allowable"] / v["elastic_coefficient"]) ** 2
        pitting.append(force * line / 1e3)
        rim = v["rim_factor"] if name == "gear" else 1.0
        force = p.module * v["face_width"] * v[f"{name}_bending_geometry_factor"] / (common * rim)
        bending.append(force * v[f"{name}_bending_allowable"] * line / 1e3)
        out[f"{name}_pitting_power"], out[f"{name}_bending_power"] = pitting[-1], bending[-1]
    durability, strength = min(pitting) / v["pinion_power"], min(bending) / v["pinion_power"]
    wanted = v["durability_service_factor"], v["strength_service_factor"]
    limit = min(min(pitting) / wanted[0], min(bending) / wanted[1])
    out |= {
        "durability_factor": durability,
        "strength_factor": strength,
        "motor_power_limit": limit,
        "utilisation": v["pinion_power"] / limit,
    }
    if durability < wanted[0] * (1.0 - 1e-9):
        ctx.warn(
            "pitting",
            f"The service factor for pitting is {durability:.3g} and {wanted[0]:.3g} is asked for. Use a wider face, larger "
            "gears or harder steel.",
        )
    if strength < wanted[1] * (1.0 - 1e-9):
        ctx.warn(
            "bending",
            f"The service factor for bending is {strength:.3g} and {wanted[1]:.3g} is asked for. Use a larger module or a "
            "wider face.",
        )
    warn_overlap(ctx, p)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Open gears of mills and kilns (AGMA 6014)",
        version="1.0.0",
        summary="Power that the pinion and the girth gear of a grinding mill or kiln can pass on, for pitting and for bending of the "
        "teeth, with the service factors that this leaves and the largest motor for the service factors that you ask for.",
        keywords=(
            "open gear rating",
            "girth gear",
            "mill gear",
            "ball mill pinion",
            "kiln gear",
            "ring gear and pinion of a mill",
            "AGMA 6014",
            "AGMA 321",
            "mill gear service factor",
            "grinding mill drive",
            "开式齿轮",
            "球磨机大齿轮",
            "回转窑齿轮",
            "大齿圈",
            "磨机小齿轮",
            "开式齿轮强度",
        ),
        inputs=(
            positive("pinion_power", "Power of the motor on this pinion.", "kW", "P"),
            positive("pinion_speed", "Speed of the pinion.", "rpm", "n_P"),
            *GEOMETRY,
            factor("dynamic_factor", "Dynamic factor, 1 or more; mechanical/M-4305 gives one.", "K_v"),
            factor("distribution_factor", "Load distribution factor; mechanical/M-4306 gives one.", "K_m"),
            factor("pitting_geometry_factor", "Geometry factor for pitting; mechanical/M-4303 gives one.", "I"),
            factor("pinion_bending_geometry_factor", "Geometry factor for bending of the pinion.", "J_P"),
            factor("gear_bending_geometry_factor", "Geometry factor for bending of the gear.", "J_G"),
            positive(
                "pinion_contact_allowable",
                "Allowable contact stress of the pinion, with the factor for its number of cycles.",
                "MPa",
                "σ_cP",
            ),
            positive(
                "gear_contact_allowable",
                "Allowable contact stress of the gear, with the factors for its cycles and for the harder pinion.",
                "MPa",
                "σ_cG",
            ),
            positive(
                "pinion_bending_allowable",
                "Allowable bending stress of the pinion, with the factor for its cycles.",
                "MPa",
                "σ_bP",
            ),
            positive(
                "gear_bending_allowable",
                "Allowable bending stress of the gear, with the factor for its cycles.",
                "MPa",
                "σ_bG",
            ),
            factor(
                "elastic_coefficient",
                "Elastic coefficient of the pair in √MPa; lower with a gear of ductile iron.",
                "C_p",
                191.0,
                "steel on steel, as in mechanical/M-4301",
            ),
            factor("rim_factor", "Rim thickness factor of the gear.", "K_B", 1.0, "rim thick enough"),
            factor(
                "durability_service_factor",
                "Service factor for pitting that is asked for.",
                "C_SF",
                1.75,
                "value of the source for grinding mills above 3350 kW",
            ),
            factor(
                "strength_service_factor",
                "Service factor for bending that is asked for.",
                "K_SF",
                2.5,
                "value of the example mill in the source",
            ),
        ),
        outputs=(
            Output("durability_factor", "Service factor that is there for pitting.", "1", "S_c"),
            Output("strength_factor", "Service factor that is there for bending.", "1", "S_b"),
            Output("motor_power_limit", "Largest motor power with the service factors asked for.", "kW", "P_max"),
            Output("utilisation", "Motor power over the largest motor power.", "1", "u"),
            Output("pinion_pitting_power", "Pitting power of the pinion.", "kW", "P_cP"),
            Output("gear_pitting_power", "Pitting power of the gear.", "kW", "P_cG"),
            Output("pinion_bending_power", "Bending power of the pinion.", "kW", "P_bP"),
            Output("gear_bending_power", "Bending power of the gear.", "kW", "P_bG"),
            Output("gear_speed", "Speed of the gear and of the mill.", "rpm", "n_G"),
            Output("pinion_diameter", "Pitch diameter of the pinion.", "mm", "d_P"),
            Output("pitch_line_velocity", "Pitch line speed.", "m/s", "V"),
            Output("force", "Tangential force at the motor power.", "kN", "W"),
            Output("axial_overlap", "Face width over axial pitch.", "1", "m_F", intermediate=True),
        ),
        formulas=(
            "d_P = m_n·z_P/cos ψ, V = π·d_P·n_P/60000, W = P/V, n_G = n_P·z_P/z_G",
            "P_c = V·d_P·F·I/(K_v·K_m)·(σ_c/C_p)², for the pinion and for the gear",
            "P_b = V·m_n·F·J·σ_b/(cos ψ·K_v·K_m·K_B), for the pinion (K_B = 1) and for the gear",
            "S_c = min(P_cP, P_cG)/P, S_b = min(P_bP, P_bG)/P",
            "P_max = min[min(P_cP, P_cG)/C_SF, min(P_bP, P_bG)/K_SF], u = P/P_max",
            "m_F = F·sin ψ/(π·m_n)",
        ),
        assumptions=(
            "External gears on bearings of their own, lined up at the site, with the pitch diameters of the numbers of teeth.",
            "The factors and the allowable stresses come from you. The source gives the formulas and no tables for them.",
            "With two pinions, each one is checked with the power of its own motor, with a margin for uneven sharing.",
        ),
        limitations=(
            "The formulas are those of the 2006 edition as printed in the source. The 2015 edition and its tables were not read.",
            "Factors of the general standard AGMA 2001 can be too favourable for open gears. The source names the dynamic factor, "
            "the stress cycle factors and the allowable stresses.",
            "Wear, scuffing, the bolted joints of the gear segments, the lubricant and the pinion shaft are not checked.",
        ),
        sources=(UHEREK,),
        related=(
            "mechanical/M-4301",
            "mechanical/M-4302",
            "mechanical/M-4306",
            "mechanical/M-4308",
            "mechanical/M-4312",
        ),
        formula=_formula,
    )
)

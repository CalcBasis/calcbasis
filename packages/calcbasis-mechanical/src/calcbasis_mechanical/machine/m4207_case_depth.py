"""mechanical/M-4207 — hardening depth that hardened gear teeth need below the flank and in the root."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import bisect, need, optional

CALC_ID = "mechanical/M-4207"

DNV = Source(
    title="DNV Classification Notes No. 41.2, Calculation of Gear Rating for Marine Transmissions",
    publisher="Det Norske Veritas, May 2012",
    license_status="method_cited",
    section="2.5, 2.13 Subsurface Fatigue and 3.13 Case Depth Factor",
    url="https://rules.dnv.com/docs/pdf/dnvpm/cn/2012-05/CN41-2.pdf",
)

HARDENING = ("case_hardened", "nitrided", "induction_or_flame_hardened")
WIDTH = 56300.0  # stress in MPa times radius over half width, steel on steel
ROOT = {550.0: 640.0, 400.0: 500.0, 300.0: 380.0}  # hardness in HV: constant for the root in MPa
FATIGUE = (0.4, 1.2, 0.5, 0.5)  # hardness per stress, stretch of the half width, limits of the angle
STATIC = (0.19, 1.0, 0.6, 0.7)


def hardness_needed(law: tuple, stress: float, radius: float, depth: float) -> float:
    """Hardness in HV that the material needs at this depth, with the stress already times the safety factor."""
    slope, stretch, start, spread = law
    ratio = max(depth / (stretch * stress * radius / WIDTH), start)
    return slope * stress * math.cos((ratio - start) / (ratio + spread) * math.pi / 2.0)


def depth_needed(law: tuple, stress: float, radius: float, hardness: float) -> float:
    """Depth down to which the material must be at least this hard; 0 if this hardness is enough everywhere."""
    slope, stretch, start, spread = law
    if hardness >= slope * stress:
        return 0.0
    part = math.acos(hardness / (slope * stress)) / (math.pi / 2.0)
    return (start + part * spread) / (1.0 - part) * stretch * stress * radius / WIDTH


def safety(law: tuple, stress: float, radius: float, points: list[tuple[float, float]]) -> float:
    """Safety factor at which the hardness needed just touches one of the points (depth, hardness)."""
    top = min(hardness for _, hardness in points) / (law[0] * stress)

    def spare(factor: float) -> float:
        return min(h - hardness_needed(law, factor * stress, radius, t) for t, h in points)

    high = top
    while spare(high) > 0.0:
        high *= 2.0
    return bisect(spare, top * 1e-6, high)


def _fail(text: str, hint: str) -> CalcError:
    return CalcError("invalid_value", f"{CALC_ID}: {text}.", hint=hint)


def _real_stress(v) -> float:
    across, along = v["transverse_contact_ratio"], v["overlap_ratio"]
    if along >= 1.0:
        return v["contact_stress"]
    need(CALC_ID, v, "gears with an overlap ratio below 1", "transverse_contact_ratio")
    share = along / across
    return v["contact_stress"] * math.sqrt((1.0 - along + share) / ((4.0 - across) / 3.0 * (1.0 - along) + share))


def _formula(v, ctx):
    case = v["hardening"] == "case_hardened"
    core = v["core_hardness"]
    if v["hardening"] == "induction_or_flame_hardened":
        need(CALC_ID, v, "induction and flame hardening", "minimum_hardness")
        levels = {v["minimum_hardness"]: 1.1 * v["minimum_hardness"]}
    elif v["minimum_hardness"] is not None:
        raise _fail(
            "minimum_hardness is only for induction and flame hardening",
            "Leave it out. The depth is counted to 550 HV for case hardening and to 400 HV for nitriding.",
        )
    elif case:
        levels = {h: c for h, c in ROOT.items() if h > 300.0 or (core is not None and core < 300.0)}
    else:
        levels = {400.0: ROOT[400.0]}
    main = next(iter(levels))
    if core is not None and core >= main:
        raise _fail(
            f"the core with {core:g} HV is as hard as the end of the hardened layer, {main:g} HV",
            "Check core_hardness.",
        )
    if v["surface_hardness"] is not None and v["surface_hardness"] <= main:
        raise _fail(
            f"the surface with {v['surface_hardness']:g} HV is not harder than the end of the layer, {main:g} HV",
            "Check surface_hardness and hardening.",
        )
    stress, radius = _real_stress(v), v["curvature_radius"]
    raised = stress * v["safety_factor"]
    out = {
        "real_contact_stress": stress,
        "surface_hardness_needed": FATIGUE[0] * raised,
        "half_width": raised * radius / WIDTH,
    }
    flank = {h: depth_needed(FATIGUE, raised, radius, h) for h in levels}
    if v["static_contact_stress"] is not None:
        static = v["static_contact_stress"] * stress / v["contact_stress"] * v["static_safety_factor"]
        flank = {h: max(t, depth_needed(STATIC, static, radius, h)) for h, t in flank.items()}
        out["surface_hardness_needed"] = max(out["surface_hardness_needed"], STATIC[0] * static)
    root = dict.fromkeys(levels, 0.0)
    if v["root_strength"] is not None:
        need(CALC_ID, v, "the tooth root", "root_radius")
        reach = (v["root_radius"] + 0.2 * v["normal_module"]) / 3.0
        root = {h: max(v["root_strength"] / c - 1.0, 0.0) * reach for h, c in levels.items()}
        out["root_depth"] = root[main]
    wanted = {h: max(flank[h], root[h]) for h in levels}
    out["flank_depth"] = flank[main]
    if case:
        if core is not None and core > 400.0:  # the layer to 400 HV then counts as 1.6 times the one to 550 HV
            wanted[550.0] = max(wanted[550.0], wanted[400.0] / 1.6)
        else:
            out["depth_400"] = wanted[400.0]
        if 300.0 in wanted:
            out["depth_300"] = wanted[300.0]
        limit = 0.25 * v["normal_module"]
        if v["tip_thickness"] is not None:
            limit = min(limit, v["tip_thickness"] / 3.0)
        out["largest_depth"] = limit
    out["required_depth"] = wanted[main]
    if case and wanted[main] > out["largest_depth"] * (1.0 + 1e-9):
        ctx.warn(
            "too_deep",
            f"The teeth need {wanted[main]:.3g} mm, but more than {out['largest_depth']:.3g} mm makes the tips brittle or weakens "
            "the root. Use a larger module or a lower stress.",
        )
    if v["case_depth"] is not None:
        points = [(v["case_depth"], main)]
        if v["surface_hardness"] is not None:
            points.append((0.0, v["surface_hardness"]))
        if case and core is not None and core > 400.0:
            points.append((1.6 * v["case_depth"], 400.0))
        out["subsurface_safety"] = safety(FATIGUE, stress, radius, points)
        if out["subsurface_safety"] < v["safety_factor"] * (1.0 - 1e-9):
            ctx.warn(
                "too_shallow",
                f"The safety below the flank is {out['subsurface_safety']:.3g} and {v['safety_factor']:.3g} is asked for. The "
                "layer is too thin or too soft.",
            )
        if v["root_strength"] is not None:
            factor = min(1.0, levels[main] / v["root_strength"] * (1.0 + v["case_depth"] / reach))
            if case:
                factor = min(factor, 1.25 - v["case_depth"] / v["normal_module"])
            if factor <= 0.0:
                raise _fail("the case is deeper than 1.25 modules", "Check case_depth and normal_module.")
            out["case_depth_factor"] = factor
            if factor < 1.0 - 1e-9:
                ctx.warn("root_weaker", f"With this case depth the root has only {factor:.3g} of its strength.")
    return out


def _hardness(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, symbol=symbol, required=False, hard_min=100.0, hard_max=1200.0)


register(
    Calculation(
        id=CALC_ID,
        name="Case depth of hardened gears",
        version="1.0.0",
        summary="Depth of the hardened layer that gear teeth need so that they do not break up below the flank or crack in the root, "
        "for case hardening, nitriding and induction hardening, with the largest sensible depth and a check of a given depth.",
        keywords=(
            "case depth",
            "effective case depth",
            "hardening depth of gears",
            "carburized gear case depth",
            "nitriding depth",
            "case crushing",
            "subsurface fatigue",
            "CHD 550 HV",
            "induction hardening depth",
            "case depth factor",
            "硬化层深度",
            "渗碳层深度",
            "渗氮层深度",
            "有效硬化层",
            "齿面剥落",
            "感应淬火深度",
        ),
        inputs=(
            Param("hardening", "How the teeth are hardened.", kind="choice", choices=HARDENING),
            positive("contact_stress", "Contact stress of the gears with all load factors.", "MPa", "σ_H"),
            positive("safety_factor", "Safety factor that is asked for on the contact stress.", None, "S_H"),
            positive(
                "curvature_radius", "Relative radius of curvature at the pitch point, normal to the flank.", "mm", "ρ_c"
            ),
            positive("normal_module", "Normal module.", "mm", "m_n"),
            Param(
                "overlap_ratio",
                "Overlap ratio; 0 for spur gears.",
                symbol="ε_β",
                default=1.0,
                default_reason="helical gears with an overlap of 1 or more",
                hard_min=0.0,
            ),
            Param(
                "transverse_contact_ratio",
                "Transverse contact ratio, for an overlap ratio below 1.",
                symbol="ε_α",
                required=False,
                hard_min=1.0,
                hard_max=2.5,
            ),
            optional("root_strength", "Endurance strength of the root without the case depth factor.", "MPa", "σ_FE"),
            optional("root_radius", "Radius of the root fillet at the critical section.", "mm", "ρ_F"),
            optional("tip_thickness", "Thickness of the tooth at the tip, if there is no tip relief.", "mm", "s_an"),
            optional("static_contact_stress", "Contact stress at the largest rare load.", "MPa", "σ_Hst"),
            positive(
                "static_safety_factor",
                "Safety factor at the largest rare load.",
                None,
                "S_Hst",
                default=1.0,
                default_reason="the load given is the largest one",
            ),
            _hardness("core_hardness", "Hardness of the core in HV.", "HV_c"),
            _hardness("minimum_hardness", "Induction and flame hardening: hardness at the end of the layer.", "HV_m"),
            _hardness("surface_hardness", "Hardness of the surface in HV, for the check.", "HV_s"),
            optional("case_depth", "Depth of the finished layer, for the check.", "mm", "t"),
        ),
        outputs=(
            Output("required_depth", "Depth that is needed to 550, 400 or HV_m.", "mm", "t_req"),
            Output("largest_depth", "Largest sensible depth to 550 HV.", "mm", "t_max"),
            Output("flank_depth", "Depth that the flank needs.", "mm", "t_H"),
            Output("root_depth", "Depth that the root needs.", "mm", "t_F"),
            Output("depth_400", "Case hardening: depth that is needed to 400 HV.", "mm", "t_400"),
            Output("depth_300", "Case hardening with a soft core: depth to 300 HV.", "mm", "t_300"),
            Output("surface_hardness_needed", "Hardness in HV that the surface needs.", "1", "HV_req"),
            Output("subsurface_safety", "Safety below the flank with the given layer.", "1", "S_sub"),
            Output("case_depth_factor", "Part of the root strength left with the given layer.", "1", "Y_C"),
            Output("real_contact_stress", "Contact stress of the most loaded tooth.", "MPa", "σ_HR", intermediate=True),
            Output("half_width", "Half contact width at the stress times S_H.", "mm", "a", intermediate=True),
        ),
        formulas=(
            "σ_HR = σ_H for ε_β ≥ 1, else σ_H·√[(1 − ε_β + ε_β/ε_α)/((4 − ε_α)/3·(1 − ε_β) + ε_β/ε_α)]",
            "a = σ_HR·S_H·ρ_c/56300",
            "HV(t) = 0.4·σ_HR·S_H·cos[90°·(t/(1.2·a) − 0.5)/(t/(1.2·a) + 0.5)], t ≥ 0.6·a; HV_req = 0.4·σ_HR·S_H",
            "largest rare load: HV(t) = 0.19·σ_HR·S_H·cos[90°·(t/a − 0.6)/(t/a + 0.7)], t ≥ 0.6·a, with σ_Hst and S_Hst",
            "t_H: depth where HV(t) falls to 550, 400, 300 or HV_m",
            "t_F = (σ_FE/c − 1)·(ρ_F + 0.2·m_n)/3, c = 640, 500, 380 MPa for 550, 400, 300 HV and 1.1·HV_m",
            "t_req = max(t_H, t_F), t_max = min(0.25·m_n, s_an/3)",
            "Y_C = min[1, c/σ_FE·(1 + 3·t/(ρ_F + 0.2·m_n)), 1.25 − t/m_n]",
        ),
        assumptions=(
            "Steel gears. The depth is measured at right angles to the finished flank, after grinding.",
            "The flank counts for more than 3 million load cycles. A rare load counts for less than 1000 cycles.",
            "Case hardening with a core above 400 HV: the layer to 400 HV counts as 1.6 times the layer to 550 HV.",
            "The depth to 300 HV is asked for only if the core is softer than 300 HV.",
            "The last term of Y_C is only for case hardening.",
        ),
        limitations=(
            "This is a rule of a ship classification society from 2012, which its newer rules have replaced.",
            "The check of a given layer uses its depth to 550, 400 or HV_m and the surface, not a full hardness curve.",
            "Cracks that start deep in the core are checked with mechanical/M-4218. Bevel gears are not covered.",
        ),
        sources=(DNV,),
        related=("mechanical/M-4203", "mechanical/M-4206", "mechanical/M-4218", "mechanical/M-1404"),
        formula=_formula,
    )
)

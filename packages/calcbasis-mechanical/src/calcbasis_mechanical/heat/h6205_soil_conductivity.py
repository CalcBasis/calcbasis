"""mechanical/H-6205 — thermal conductivity of soil."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import fraction, positive, scope_error

CALC_ID = "mechanical/H-6205"


DAI = Source(
    title="Evaluation of soil thermal conductivity schemes for use in land surface modelling",
    publisher="Y. Dai, N. Wei, H. Yuan and others, arXiv 1908.04579",
    year=2019,
    license_status="method_cited",
    section="Section 2.1, equations 1 to 8 and 14",
    url="https://arxiv.org/abs/1908.04579",
    note="Read for the methods of Johansen (1975) and of Balland and Arp (2005) and for their comparison with "
    "measured values.",
)
ATCHLEY = Source(
    title="Using field observations to inform thermal hydrology models of permafrost dynamics with ATS (v0.83)",
    publisher="A. L. Atchley, S. L. Painter, D. R. Harp and others, Geoscientific Model Development Discussions 8",
    year=2015,
    license_status="method_cited",
    section="Equations for the conductivity of dry and saturated soil",
    url="https://www.osti.gov/servlets/purl/1208877",
    note="Read to check the equation for dry soil and the rule for saturated soil.",
)


def _wetness(method: str, coarse: bool, frozen: bool, sr: float, sand: float) -> float | None:
    if frozen:
        return sr
    if method == "balland_arp":
        bend = (1.0 / (1.0 + math.exp(-18.1 * sr))) ** 3 - ((1.0 - sr) / 2.0) ** 3
        return sr ** (0.5 * (1.0 - 0.24 * sand)) * bend
    if sr <= (0.05 if coarse else 0.1):
        return None
    return (0.7 if coarse else 1.0) * math.log10(sr) + 1.0


def _formula(v, ctx):
    dry, solid, w = v["dry_density"], v["solid_density"], v["water_content"]
    porosity = 1.0 - dry / solid
    if porosity < 0.05:
        raise scope_error(
            CALC_ID, "the soil has next to no pores.", "Check the densities; rock needs a measured value."
        )
    if dry < 500.0:
        raise scope_error(CALC_ID, "a mineral soil is not that light.", "Peat needs other values.")
    sr = w * dry / (1000.0 * porosity)
    if sr > 1.02:
        raise scope_error(
            CALC_ID, f"the water would fill {100.0 * sr:.0f} % of the pores.", "Check density and water content."
        )
    sr = min(sr, 1.0)
    quartz, frozen = v["quartz"], v["state"] == "frozen"
    grains = 8.8**quartz * (2.0 if quartz > 0.2 else 3.0) ** (1.0 - quartz)
    full = grains ** (1.0 - porosity) * (2.29 if frozen else 0.57) ** porosity
    empty = (0.135 * dry + 64.7) / (solid - 0.947 * dry)
    names = ("balland_arp", "johansen") if v["method"] == "balland_arp" else ("johansen", "balland_arp")
    first, second = (_wetness(n, v["texture"] == "coarse", frozen, sr, v["sand"] * (1.0 - porosity)) for n in names)
    if first is None:
        raise scope_error(CALC_ID, f"the saturation {sr:.3g} is too low for this method.", "Choose balland_arp.")
    k = empty + first * (full - empty)
    out = {
        "conductivity": k,
        "dry_conductivity": empty,
        "saturated_conductivity": full,
        "solid_conductivity": grains,
        "wetness_factor": first,
        "saturation": sr,
        "porosity": porosity,
    }
    if second is not None and not frozen:
        out["other_conductivity"] = empty + second * (full - empty)
    if v["solid_specific_heat"] is not None:
        out["diffusivity"] = k / (dry * (v["solid_specific_heat"] + w * (2090.0 if frozen else 4187.0))) * 1e6
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thermal conductivity of soil from its density, water content and quartz",
        version="1.0.0",
        summary=(
            "Thermal conductivity of a mineral soil, thawed or frozen, from its dry density, water content, "
            "quartz and sand by the methods of Johansen and of Balland and Arp, with the dry and the saturated "
            "value and the diffusivity."
        ),
        keywords=(
            "soil thermal conductivity",
            "Johansen soil conductivity",
            "Kersten number",
            "frozen soil thermal conductivity",
            "ground conductivity buried pipe",
            "Balland Arp",
            "土壤导热系数",
            "岩土导热系数计算",
            "冻土导热系数",
            "含水率与导热系数",
            "凯尔斯滕数",
            "回填土导热系数",
        ),
        inputs=(
            positive("dry_density", "Dry density of the soil.", "kg/m**3", "ρ_d"),
            Param(
                "water_content",
                "Water content by mass over the dry soil.",
                unit="1",
                symbol="w",
                hard_min=0.0,
                hard_max=3.0,
            ),
            fraction(
                "quartz", "Share of quartz in the volume of the solids; for want of better the share of sand.", "x_q"
            ),
            fraction("sand", "Share of sand in the solids.", "x_s"),
            Param(
                "texture",
                "Coarse for sand and gravel, fine for silt and clay.",
                kind="choice",
                choices=("coarse", "fine"),
            ),
            Param(
                "state",
                "Thawed, or frozen through.",
                kind="choice",
                choices=("thawed", "frozen"),
                default="thawed",
                default_reason="usual case",
            ),
            Param(
                "method",
                "Method for the wetness.",
                kind="choice",
                choices=("balland_arp", "johansen"),
                default="balland_arp",
                default_reason="best of seven methods in the source",
            ),
            positive(
                "solid_density",
                "Density of the solids.",
                "kg/m**3",
                "ρ_s",
                default=2700.0,
                default_reason="value in the source",
            ),
            positive(
                "solid_specific_heat",
                "Specific heat of the dry solids, for the diffusivity.",
                "J/(kg*K)",
                "c_s",
                required=False,
            ),
        ),
        outputs=(
            Output("conductivity", "Thermal conductivity of the soil.", "W/(m*K)", "k"),
            Output("dry_conductivity", "Conductivity of the dry soil.", "W/(m*K)", "k_d"),
            Output("saturated_conductivity", "Conductivity with all pores filled.", "W/(m*K)", "k_f"),
            Output("solid_conductivity", "Conductivity of the solids.", "W/(m*K)", "k_s"),
            Output("wetness_factor", "Kersten number: 0 dry, 1 saturated.", "1", "K_e"),
            Output("saturation", "Share of the pores that is filled.", "1", "S_r"),
            Output("porosity", "Porosity.", "1", "n"),
            Output("other_conductivity", "Conductivity by the other method, for comparison.", "W/(m*K)", "k_2"),
            Output("diffusivity", "Thermal diffusivity.", "mm**2/s", "a"),
        ),
        formulas=(
            "n = 1 − ρ_d/ρ_s, S_r = w·ρ_d/(1000·n)",
            "k_d = (0.135·ρ_d + 64.7)/(ρ_s − 0.947·ρ_d)",
            "k_s = 8.8^x_q·k_o^(1 − x_q), k_o = 2.0 (x_q > 0.2), k_o = 3.0 (x_q ≤ 0.2)",
            "k_f = k_s^(1 − n)·k_w^n, k_w = 0.57 W/(m·K) (thawed), k_w = 2.29 W/(m·K) (frozen)",
            (
                "K_e = S_r^[0.5·(1 − 0.24·v_s)]·{[1/(1 + e^(−18.1·S_r))]³ − [(1 − S_r)/2]³}, v_s = x_s·(1 − n) "
                "(Balland and Arp, thawed)"
            ),
            "K_e = 0.7·lg S_r + 1 (coarse), K_e = lg S_r + 1 (fine) (Johansen, thawed)",
            "K_e = S_r (frozen)",
            "k = k_d + K_e·(k_f − k_d)",
            "a = k/(ρ_d·c_s + w·ρ_d·c_w)",
        ),
        assumptions=(
            "A mineral soil without gravel and with next to no organic matter, evenly wet.",
            "Frozen soil holds all its water as ice. The growth of the water when it freezes is left out.",
            "c_w is that of liquid water, 4187 J/(kg·K), or of ice, 2090 J/(kg·K).",
        ),
        limitations=(
            (
                "Measured values scatter by some 25 % around either method; take a range. For large projects have a "
                "test done: mechanical/H-6204."
            ),
            (
                "The equations of Johansen hold for S_r above 0.05 for coarse and 0.1 for fine soil; below, their "
                "value is left out."
            ),
            (
                "Peat, gravel, crushed stone and rock have other conductivities. Just below 0 °C much of the water in "
                "clay is still liquid."
            ),
            "Ground around hot pipes and cables dries out: check with water_content = 0.",
        ),
        sources=(
            DAI,
            ATCHLEY,
        ),
        related=(
            "mechanical/H-1001",
            "mechanical/H-2101",
            "mechanical/H-6201",
            "mechanical/H-6203",
            "mechanical/H-6204",
        ),
        formula=_formula,
    )
)

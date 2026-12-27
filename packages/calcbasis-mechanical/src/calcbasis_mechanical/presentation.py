"""What the public catalog and the website show for each calculation, beyond what the engine needs.

``catalog.json`` (schema version 2) takes from here, per calculation: its group, its URL slug, a
hand-written note on when to use it, and LaTeX for its formulas (same order as ``formulas`` in the
calculation). Symbols get their LaTeX automatically; ``SYMBOLS`` lists the ones that need help.

SLUGS ARE PERMANENT. A slug becomes a public URL. Never change or reuse one; a renamed calculation
keeps its slug.

LaTeX here must render in KaTeX (CI runs scripts/check_katex.mjs over catalog.json).
"""

from __future__ import annotations

from .presentation_aluminium import ALUMINIUM, ALUMINIUM_GROUPS, ALUMINIUM_SYMBOLS
from .presentation_columns import COLUMN_GROUPS, COLUMN_SYMBOLS, COLUMNS
from .presentation_concrete import CONCRETE_GROUPS, CONCRETE_SYMBOLS, CONCRETES
from .presentation_conveying import CONVEYING, CONVEYING_GROUPS, CONVEYING_SYMBOLS
from .presentation_cranes import CRANE_GROUPS, CRANE_SYMBOLS, CRANES
from .presentation_fluidpower import FLUID_POWER, FLUID_POWER_GROUPS, FLUID_POWER_SYMBOLS
from .presentation_foundations import FOUNDATION_GROUPS, FOUNDATION_SYMBOLS, FOUNDATIONS
from .presentation_heat import HEAT, HEAT_GROUPS, HEAT_SYMBOLS
from .presentation_hvac import HVAC, HVAC_GROUPS, HVAC_SYMBOLS
from .presentation_loads import LOAD_GROUPS, LOAD_SYMBOLS, LOADS
from .presentation_machine import MACHINE, MACHINE_GROUPS, MACHINE_SYMBOLS
from .presentation_manufacturing import MANUFACTURING, MANUFACTURING_GROUPS, MANUFACTURING_SYMBOLS
from .presentation_masonry import MASONRY, MASONRY_GROUPS, MASONRY_SYMBOLS
from .presentation_process import PROCESS, PROCESS_GROUPS, PROCESS_SYMBOLS
from .presentation_reactors import REACTOR_GROUPS, REACTOR_SYMBOLS, REACTORS
from .presentation_rotating import ROTATING, ROTATING_GROUPS, ROTATING_SYMBOLS
from .presentation_steel import STEEL, STEEL_GROUPS, STEEL_SYMBOLS
from .presentation_tanks import TANK_GROUPS, TANK_SYMBOLS, TANKS
from .presentation_timber import TIMBER, TIMBER_GROUPS, TIMBER_SYMBOLS
from .presentation_unitops import UNITOPS, UNITOPS_GROUPS, UNITOPS_SYMBOLS
from .presentation_vessels import VESSEL_GROUPS, VESSEL_SYMBOLS, VESSELS

GROUPS = {
    "bolted-joints": {
        "name": "Threads and bolted joints",
        "name_zh": "螺纹与螺栓连接",
        "description": "Thread geometry, tightening, preload, and strength checks of bolts and bolted joints.",
    },
    "welds": {
        "name": "Welded joints",
        "name_zh": "焊接接头",
        "description": "Weld geometry, static strength of fillet and butt welds, weld groups, fatigue, and "
        "welding procedure quantities.",
    },
    "pipe-data": {
        "name": "Pipe data and fluid properties",
        "name_zh": "管道数据与流体物性",
        "description": "Pipe dimensions by size and schedule, section properties and weights, wall roughness, "
        "and the fluid properties that piping calculations start from.",
    },
    "liquid-flow": {
        "name": "Liquid flow and pressure drop",
        "name_zh": "液体流动与压降",
        "description": "Velocity and Reynolds number, friction factor, pressure drop in straight pipe and through "
        "fittings, and the flow or pipe size that a given pressure drop allows.",
    },
    "pressure-design": {
        "name": "Pressure design and testing",
        "name_zh": "压力设计与试验",
        "description": "Wall thickness of pipe, bends and blanks for internal pressure, the pressure an existing "
        "wall allows, thick-wall stresses, and leak test pressures.",
    },
    "gas-steam-flow": {
        "name": "Gas and steam flow",
        "name_zh": "气体与蒸汽流动",
        "description": "Gas density and flow conversion, speed of sound and choking, compressible pressure drop "
        "in pipes, flow through nozzles and orifices, and velocity limits.",
    },
    "surge": {
        "name": "Surge and water hammer",
        "name_zh": "水锤与压力波",
        "description": "Pressure wave speed in liquid-filled pipes and first estimates of the pressure rise "
        "from valve closure and pump trip.",
    },
    "pipe-stress": {
        "name": "Thermal expansion, flexibility and pipe stress",
        "name_zh": "热膨胀、柔性与管道应力",
        "description": "Thermal growth, restrained thermal loads, pressure stresses, the ASME B31.3 sustained and "
        "displacement stress checks with their factors, and hand methods for expansion legs and loops.",
    },
    "pipe-supports": {
        "name": "Pipe supports and spans",
        "name_zh": "管道支架与跨距",
        "description": "Spans between pipe supports by bending stress and deflection, and the loads the "
        "supports carry.",
    },
    "insulation": {
        "name": "Pipe insulation and heat loss",
        "name_zh": "管道保温与热损失",
        "description": "Heat loss from bare and insulated pipes, surface temperatures, and insulation thickness "
        "for personnel protection.",
    },
    "pressure-relief": {
        "name": "Pressure relief",
        "name_zh": "安全泄放",
        "description": "Relief valve sizing for gas, steam and liquid in the form of API 520, standard orifice "
        "selection, and relief loads for the fire case and thermal expansion.",
    },
}

# Symbols whose plain-text form does not follow the base_subscript pattern.
SYMBOLS = {
    "s_{pref}": r"s_{pref}",
    "e_{min,std}": r"e_{min,std}",
    "e_{min}": r"e_{min}",
    "s_{max}": r"s_{max}",
    "F/F_p": r"F / F_p",
    "F_{M,min}": r"F_{M,min}",
    "F_{M,max}": r"F_{M,max}",
    "F_{M,zul}": r"F_{M,zul}",
    "α_{A,low}": r"\alpha_{A,low}",
    "α_{A,high}": r"\alpha_{A,high}",
    "ε_{low}": r"\varepsilon_{low}",
    "ε_{high}": r"\varepsilon_{high}",
    "μ_{low}": r"\mu_{low}",
    "μ_{high}": r"\mu_{high}",
    "μ_{mid}": r"\mu_{mid}",
    "s_{min}": r"s_{min}",
    "s_{max,o}": r"s_{max,o}",
    "s_{max,⊥}": r"s_{max,\perp}",
    "s_{max,c}": r"s_{max,c}",
    "s_{max,t}": r"s_{max,t}",
    "e_{1,min}": r"e_{1,min}",
    "e_{2,min}": r"e_{2,min}",
    "e_{max}": r"e_{max}",
    "d_{0,std}": r"d_{0,std}",
    "d_{0,os}": r"d_{0,os}",
    "d_{0,s}": r"d_{0,s}",
    "l_{slot}": r"l_{slot}",
    "l_1/d_0": r"l_1/d_0",
    "Δn/n": r"\Delta n/n",
    "n'": r"n'",
    "η N^b": r"\eta N^b",
    "N^b": r"N^b",
    "F_t,Ed": r"F_{t,Ed}",
    "B_p,Rd": r"B_{p,Rd}",
    "F_v,Rd": r"F_{v,Rd}",
    "β_Lf": r"\beta_{Lf}",
    "β_Lf F_v,Rd": r"\beta_{Lf} F_{v,Rd}",
    "L_j/d": r"L_j/d",
    "ΔA_1": r"\Delta A_1",
    "ΔA_2": r"\Delta A_2",
    "A_net/A": r"A_{net}/A",
    "N_u,Rd": r"N_{u,Rd}",
    "A_s,c": r"A_{s,c}",
    "A_s/A_s,c": r"A_s/A_{s,c}",
    "R_{p0.2}/R_m": r"R_{p0.2}/R_m",
    "A/d": r"A/d",
    "k_{max}": r"k_{\max}",
    "log C_0": r"\log C_0",
    "s_{log N}": r"s_{\log N}",
    "log C_d": r"\log C_d",
    "S_{2e6}": r"S_{2\cdot 10^6}",
    "S_{1e7}": r"S_{10^7}",
    "S_k": r"S_k",
    "N_k": r"N_k",
    "log a_1": r"\log a_1",
    "log a_2": r"\log a_2",
    "[Δσ]_{2e6}": r"[\Delta\sigma]_{2\times 10^6}",
    "[Δσ]_{5e6}": r"[\Delta\sigma]_{5\times 10^6}",
    "[Δσ_L]_{1e8}": r"[\Delta\sigma_L]_{1\times 10^8}",
    "[Δσ]": r"[\Delta\sigma]",
    "γ_t[Δσ]": r"\gamma_t [\Delta\sigma]",
    "γ_t": r"\gamma_t",
    "As": r"A_s",
    "ds": r"d_s",
    "Le": r"L_e",
    "Le_req": r"L_{e,\mathrm{req}}",
    "AS_s": r"AS_s",
    "AS_n": r"AS_n",
    "Kn_max": r"K_{n,\max}",
    "Ds_min": r"D_{s,\min}",
    "En_max": r"E_{n,\max}",
    "Es_min": r"E_{s,\min}",
    "Rp0.2": r"R_{p0.2}",
    "R_p0.2": r"R_{p0.2}",
    "t8/5": r"t_{8/5}",
    "αA": r"\alpha_A",
    "ΔF": r"\Delta F",
    "Δp": r"\Delta p",
    "Δp_f": r"\Delta p_f",
    "Δp_K": r"\Delta p_K",
    "Δp_z": r"\Delta p_z",
    "Δp_allow": r"\Delta p_{\mathrm{allow}}",
    "Δz": r"\Delta z",
    "ṁ": r"\dot{m}",
    "K_∞": r"K_{\infty}",
    "σ_θi": r"\sigma_{\theta i}",
    "σ_θo": r"\sigma_{\theta o}",
    "σ_ri": r"\sigma_{r i}",
    "σ_z": r"\sigma_z",
    "σ_e": r"\sigma_e",
    "P_Tp": r"P_{T,p}",
    "T_min": r"T_{\min}",
    "SE": r"SE",
    "Δϖ": r"\Delta\varpi",
    "Fr_max": r"Fr_{max}",
    "p_at": r"p_{at}",
    "Δp_choked": r"\Delta p_{\mathrm{choked}}",
    "p_2/p_1": r"p_2/p_1",
    "v/V_L": r"v/V_L",
    "f_c/f_s": r"f_c/f_s",
    "Δ_a": r"\Delta_a",
    "Δ_l": r"\Delta_l",
    "ṁ_1": r"\dot{m}_1",
    "Δm": r"\Delta m",
    "Δp_1": r"\Delta p_1",
    "ΔL_v": r"\Delta L_v",
    "ΔQ": r"\Delta Q",
    "ΔL_f": r"\Delta L_f",
    "Δp_n": r"\Delta p_n",
    "Δp_0": r"\Delta p_0",
    "Δp_obs": r"\Delta p_{obs}",
    "Δp_T": r"\Delta p_T",
    "Δp_x": r"\Delta p_x",
    "ΔV_x": r"\Delta V_x",
    "dp/dT": r"dp/dT",
    "R_m/R": r"R_m/R",
    "f_s/f_n": r"f_s/f_n",
    "ΔT_allow": r"\Delta T_{allow}",
    "Δp_a": r"\Delta p_a",
    "Δt": r"\Delta t",
    "γ̇_w": r"\dot{\gamma}_w",
    "μ_a": r"\mu_a",
    "q_max/q_0": r"q_{max}/q_0",
    "V_tk": r"V_{tk}",
    "V_pf": r"V_{pf}",
    "V_pe": r"V_{pe}",
    "V_out": r"V_{\mathrm{out}}",
    "V_in": r"V_{\mathrm{in}}",
    "V_op": r"V_{op}",
    "V_OT": r"V_{OT}",
    "V_ip": r"V_{ip}",
    "V_IT": r"V_{IT}",
    "M_allow": r"M_{\mathrm{allow}}",
    "F_allow": r"F_{\mathrm{allow}}",
    "v_low": r"v_{\mathrm{low}}",
    "v_high": r"v_{\mathrm{high}}",
    "d_max": r"d_{\max}",
    "SMTS": r"\mathrm{SMTS}",
    "R_t,max": r"R_{t,\max}",
    "R_m,max": r"R_{m,\max}",
    "Y/T_max": r"(Y/T)_{\max}",
    "SMYS/SMTS": r"\mathrm{SMYS}/\mathrm{SMTS}",
    "S_b/S_y": r"S_b/S_y",
    "A'": r"A'",
    "K_v,min": r"K_{v,\min}",
    "R_p,t": r"R_{p,t}",
    "R_m,t": r"R_{m,t}",
    "P_T/P": r"P_T/P",
    "σ_h/S_y": r"\sigma_h/S_y",
    "c_1/e_ord": r"c_1/e_{ord}",
    "D_o/D_i": r"D_o/D_i",
    "e_ord": r"e_{ord}",
    "e_min": r"e_{min}",
    "SDR": r"SDR",
    "MRS": r"MRS",
    "HDB": r"HDB",
    "DF": r"DF",
    "r/d": r"r/d",
    "L_e/d": r"L_e/d",
    "d_run": r"d_{run}",
    "d_br": r"d_{br}",
    "Q_br": r"Q_{br}",
    "Q_run": r"Q_{run}",
    "K_br": r"K_{br}",
    "K_run": r"K_{run}",
    "Δp_br": r"\Delta p_{br}",
    "Δp_run": r"\Delta p_{run}",
    "β²": r"\beta^2",
    "Z_Papay": r"Z_\mathrm{Papay}",
    "p_pr": r"p_{pr}",
    "T_pr": r"T_{pr}",
    "p_pc": r"p_{pc}",
    "T_pc": r"T_{pc}",
    "ΔT_sh": r"\Delta T_{sh}",
    "ṁ_s": r"\dot{m}_s",
    "ṁ_m": r"\dot{m}_m",
    "ṁ_d": r"\dot{m}_d",
    "ṁ_c": r"\dot{m}_c",
    "ṁ_w": r"\dot{m}_w",
    "ṁ_r": r"\dot{m}_r",
    "Δp_100": r"\Delta p_{100}",
    "h_fg": r"h_{fg}",
    "h_fg2": r"h_{fg2}",
    "h_f2": r"h_{f2}",
    "T_sat": r"T_{\mathrm{sat}}",
    "p_sat": r"p_{\mathrm{sat}}",
    "d/t": r"d/t",
    "S_flow": r"S_{\mathrm{flow}}",
    "SUS": r"\mathrm{SUS}",
    "API": r"{}^{\circ}\mathrm{API}",
    "SG": r"\mathrm{SG}",
    "A_avail": r"A_{\mathrm{avail}}",
    "S_Oa": r"S_{O,\mathrm{allow}}",
    "S_Ea": r"S_{E,\mathrm{allow}}",
    "S_lp": r"S_{lp}",
    "SMYS": r"\mathrm{SMYS}",
    "σ_eq": r"\sigma_{eq}",
    "σ_vM": r"\sigma_{vM}",
    "Δp_b": r"\Delta p_b",
    "P/P_m": r"P/P_m",
    "R_1min": r"R_{1,\min}",
    "P_4a": r"P_{4a}",
    "P_4b": r"P_{4b}",
    "P_4c": r"P_{4c}",
    "V_allow": r"V_{\mathrm{allow}}",
    "k_max": r"k_{\max}",
    "F_pt": r"F_{pt}",
    "ΣN_i": r"\Sigma N_i",
    "f_raw": r"f_{\mathrm{raw}}",
    "w/w_g": r"w/w_g",
    "P_set": r"P_{\mathrm{set}}",
    "x_allow": r"x_{\mathrm{allow}}",
    "Δp_in": r"\Delta p_{\mathrm{in}}",
    "K_max": r"K_{\max}",
    "Ma_e": r"\mathrm{Ma}_e",
    "p_atm": r"p_{\mathrm{atm}}",
    "t_act": r"t_{\mathrm{act}}",
    "t_req": r"t_{\mathrm{req}}",
    "t_init": r"t_{\mathrm{init}}",
    "t_prev": r"t_{\mathrm{prev}}",
    "Δt_LT": r"\Delta t_{LT}",
    "Δt_ST": r"\Delta t_{ST}",
    "CR": r"CR",
    "RL": r"RL",
    "RL/2": r"RL/2",
    "CR_gov": r"CR_{\mathrm{gov}}",
    "CR_LT": r"CR_{LT}",
    "CR_ST": r"CR_{ST}",
    "t_act − t_req": r"t_{\mathrm{act}} - t_{\mathrm{req}}",
    "q_l,allow": r"q_{l,\mathrm{allow}}",
    "q_allow": r"q_{\mathrm{allow}}",
    "c_pipe": r"c_{\mathrm{pipe}}",
    "t_fr": r"t_{\mathrm{fr}}",
    "t_tot": r"t_{\mathrm{tot}}",
    "P_inst": r"P_{\mathrm{inst}}",
    "P_tot": r"P_{\mathrm{tot}}",
    "Kμ′": r"K\mu'",
    "E′": r"E'",
    "Δx": r"\Delta x",
    "Δx/D": r"\Delta x/D",
    "EI/r³": r"EI/r^3",
    "0.061E′": r"0.061\,E'",
    "W_c/W_p": r"W_c/W_p",
    "f_soil": r"f_{\mathrm{soil}}",
    "ΔT_m": r"\Delta T_m",
    "T_in": r"T_{in}",
    "T_out": r"T_{out}",
    "NTU": r"NTU",
    "Nu_DB": r"Nu_{DB}",
    "RH": r"RH",
    "Nu": r"Nu",
    "Pr": r"Pr",
    "f_e/f_n": r"f_e/f_n",
    "Δh_min": r"\Delta h_{\min}",
    "i_min": r"i_{\min}",
    "γ′": r"\gamma'",
    "SF_req": r"SF_{\mathrm{req}}",
    "H_min": r"H_{\min}",
    "F_net": r"F_{\mathrm{net}}",
    "w_add": r"w_{\mathrm{add}}",
    "EI": r"EI",
    "SF": r"SF",
    "x_choked": r"x_{\mathrm{choked}}",
    "x_TP": r"x_{TP}",
    "F_γ": r"F_\gamma",
    "Re_D": r"Re_D",
    "N_2/N_1": r"N_2/N_1",
    "Q_BEP": r"Q_{BEP}",
    "ΔV": r"\Delta V",
    "Ma_1": r"\mathrm{Ma}_1",
    "Ma_2": r"\mathrm{Ma}_2",
    "v_0": r"v_0",
    "H_0": r"H_0",
    "DLF": r"\mathrm{DLF}",
    "F_d": r"F_d",
    "Δp_t": r"\Delta p_t",
    "Ω_s": r"\Omega_s",
    "y/d": r"y/d",
    "NPSH_r": r"\mathrm{NPSH_r}",
    "Q_full": r"Q_{\mathrm{full}}",
    "Q_ref": r"Q_{\mathrm{ref}}",
    "h_ref": r"h_{\mathrm{ref}}",
    "L_max": r"L_{\max}",
    "ΔP": r"\Delta P",
    "K_SH": r"K_{SH}",
    "P_cf": r"P_{cf}",
    "δ_allow": r"\delta_{\mathrm{allow}}",
    "L_δ": r"L_{\delta}",
    "T_lim": r"T_{\mathrm{lim}}",
    "ΔL": r"\Delta L",
    "ΔT": r"\Delta T",
    "Δ": r"\Delta",
    "S_A,lib": r"S_{A,\mathrm{lib}}",
    "W/H": r"W/H",
    "L_req": r"L_{\mathrm{req}}",
    "T_op": r"T_{\mathrm{op}}",
    "T_inst": r"T_{\mathrm{inst}}",
    "ΔH": r"\Delta H",
    "Δv": r"\Delta v",
    "p_max": r"p_{\max}",
    "ΣK": r"\Sigma K",
    "Ma": r"\mathrm{Ma}",
    "d_min": r"d_{\min}",
    "ρ_n": r"\rho_n",
    "ρ_m": r"\rho_m",
    "ρ_1": r"\rho_1",
    "NPSHa": r"\mathrm{NPSH_a}",
    "NPSHr": r"\mathrm{NPSH_r}",
    "NPSHr_1": r"\mathrm{NPSH_{r,1}}",
    "x̄": r"\bar{x}",
    "ȳ": r"\bar{y}",
    "σ⊥": r"\sigma_{\perp}",
    "τ⊥": r"\tau_{\perp}",
    "τ∥": r"\tau_{\parallel}",
    "CE": r"\mathrm{CE}",
    "CET": r"\mathrm{CET}",
    "Pcm": r"P_{cm}",
    "HD": r"\mathrm{HD}",
    "F_EXX": r"F_{EXX}",
}

_ARM = r"\frac{P}{2\pi} + \frac{\mu_{th}\, d_2}{2\cos 30^\circ}"

CALCULATIONS = {
    "mechanical/B-01": {
        "group": "bolted-joints",
        "slug": "b-01-metric-thread-geometry",
        "guidance": (
            "Start here for any ISO metric thread: it gives the pitch, pitch and root diameters and the tensile "
            "stress area that the other bolt calculations ask for. Give the pitch for a fine thread; without it the "
            "coarse pitch is used. For inch threads (UNC, UNF) use mechanical/B-15 instead."
        ),
        "formulas_latex": [
            r"H = \frac{\sqrt{3}}{2}\, P",
            r"d_2 = d - 0.75\,H = d - 0.649519\,P",
            r"d_1 = d - 1.25\,H = d - 1.082532\,P",
            r"d_3 = d_1 - \frac{H}{6} = d - 1.226869\,P",
            r"d_s = \frac{d_2 + d_3}{2}",
            r"A_s = \frac{\pi}{4}\, d_s^2",
            r"A_3 = \frac{\pi}{4}\, d_3^2",
        ],
    },
    "mechanical/B-02-long": {
        "group": "bolted-joints",
        "slug": "b-02-long-torque-preload",
        "guidance": (
            "Use this when you know, or can estimate, the friction in the thread and under the head separately. It "
            "works in both directions: torque from preload or preload from torque, and it also returns the thread "
            "torque that the stress checks need. If all you have is a nut factor K, use mechanical/B-02-short. For "
            "the spread of preload that a torque wrench gives, go on to mechanical/B-03."
        ),
        "formulas_latex": [
            r"T = F \left[ " + _ARM + r" + \frac{\mu_b\, D_{km}}{2} \right]",
            r"d_2 = d - 0.649519\,P",
            r"D_{km} = \frac{d_w + d_h}{2}",
            r"M_{th} = F \left[ " + _ARM + r" \right]",
            r"K = \frac{T}{F\, d}",
        ],
    },
    "mechanical/B-02-short": {
        "group": "bolted-joints",
        "slug": "b-02-short-nut-factor-torque",
        "guidance": (
            "The quick estimate T = K·F·d, for when a nut factor is known from tests or from experience with the "
            "same fasteners and lubrication. It hides the friction in one number, so the result is only as good as "
            "K. Use mechanical/B-02-long when the friction coefficients are known or when the thread torque is "
            "needed."
        ),
        "formulas_latex": [r"T = K\, F\, d"],
    },
    "mechanical/B-03": {
        "group": "bolted-joints",
        "slug": "b-03-preload-scatter",
        "guidance": (
            "Use this to see how much the preload can vary when a joint is tightened by torque: it combines the "
            "friction range and the wrench tolerance into a lowest and a highest preload. Check clamping and slip "
            "with the lowest value and bolt stress with the highest. For a single nominal value mechanical/B-02-long "
            "is enough."
        ),
        "formulas_latex": [
            r"\mathrm{arm}(\mu_{th}, \mu_b) = " + _ARM + r" + \frac{\mu_b\, D_{km}}{2}",
            r"F_{\max} = \frac{T\,(1 + \Delta)}{\mathrm{arm}(\mu_{th,\min},\, \mu_{b,\min})}",
            r"F_{\min} = \frac{T\,(1 - \Delta)}{\mathrm{arm}(\mu_{th,\max},\, \mu_{b,\max})}",
            r"F_{nom} = \frac{T}{\mathrm{arm}(\bar{\mu}_{th},\, \bar{\mu}_b)}",
            r"\alpha_A = \frac{F_{\max}}{F_{\min}}",
            r"\text{scatter} = \frac{F_{\max} - F_{\min}}{F_{\max} + F_{\min}}",
        ],
    },
    "mechanical/B-04": {
        "group": "bolted-joints",
        "slug": "b-04-joint-stiffness-load-factor",
        "guidance": (
            "Use this to find how an external axial load is shared between the bolt and the clamped parts: it "
            "returns the bolt stiffness, the stiffness of the clamped parts and the load factor. That load factor "
            "is an input of mechanical/B-05. It is part of the hosted service."
        ),
    },
    "mechanical/B-05": {
        "group": "bolted-joints",
        "slug": "b-05-bolt-working-stress",
        "guidance": (
            "Use this after the preload is known, to check the bolt under an external axial load: bolt force, "
            "tensile stress, safety against yield, and the stress during tightening when the thread torque is given. "
            "The share of the load taken by the bolt is an input; mechanical/B-04 calculates it. For shear loads use "
            "mechanical/B-12, and for tension with shear mechanical/B-18."
        ),
        "formulas_latex": [
            r"F_b = F_i + \Phi\, F_{ext} \quad \text{(joint closed: } F_i - (1 - \Phi)\, F_{ext} > 0\text{)}",
            r"F_b = F_{ext} \quad \text{(joint separated)}",
            r"\sigma = \frac{F_b}{A_s}",
            r"S_F = \frac{R_{p0.2}}{\sigma}",
            r"n_L = \frac{R_{p0.2}\, A_s - F_i}{\Phi\, F_{ext}}",
            r"\tau = \frac{M_{th}}{W_p}, \quad W_p = \frac{\pi\, d_s^3}{16}, \quad d_s = \sqrt{\frac{4 A_s}{\pi}}",
            r"\sigma_{red,M} = \sqrt{\left(\frac{F_i}{A_s}\right)^2 + 3\,\tau^2}",
        ],
    },
    "mechanical/B-06": {
        "group": "bolted-joints",
        "slug": "b-06-separation-and-slip",
        "guidance": (
            "Use this to check that a preloaded joint stays closed under the axial load and does not slip under "
            "the transverse load, using the lowest preload that can occur. It is part of the hosted service. For "
            "the lowest preload itself see mechanical/B-03."
        ),
    },
    "mechanical/B-07": {
        "group": "bolted-joints",
        "slug": "b-07-thread-stripping",
        "guidance": (
            "Use this to check that the threads do not strip before the bolt breaks, and to find the engagement "
            "length needed, above all for screws in tapped holes in a weaker material such as aluminium or cast "
            "iron. It uses the thread shear areas; it does not include nut dilation or thread bending, so keep a "
            "margin on short engagements."
        ),
        "formulas_latex": [
            r"AS_s = \pi\, L_e\, K_{n,\max} \left[ \frac{1}{2} + \tan 30^\circ\, \frac{E_{s,\min} - K_{n,\max}}{P} \right]",
            r"AS_n = \pi\, L_e\, D_{s,\min} \left[ \frac{1}{2} + \tan 30^\circ\, \frac{D_{s,\min} - E_{n,\max}}{P} \right]",
            r"F_s = \tau_s\, AS_s, \quad F_n = \tau_n\, AS_n, \quad F_{strip} = \min(F_s, F_n)",
            r"S = \frac{F_{strip}}{F}, \quad L_{e,req} = L_e\, \frac{F}{F_{strip}}",
            r"\text{basic dimensions: } AS_s = 0.75\,\pi\, L_e\, D_1, \quad AS_n = 0.875\,\pi\, L_e\, d, \quad "
            r"D_1 = d - 1.082532\,P",
        ],
    },
    "mechanical/B-08": {
        "group": "bolted-joints",
        "slug": "b-08-bolt-fatigue",
        "guidance": (
            "Use this when the external load on a preloaded bolt varies in service: it compares the stress "
            "amplitude in the bolt with what the thread can endure. It is part of the hosted service. It needs the "
            "load factor from mechanical/B-04."
        ),
    },
    "mechanical/B-09": {
        "group": "bolted-joints",
        "slug": "b-09-bolt-group-loads",
        "guidance": (
            "Use this to find the force on each bolt of a pattern under a load that does not pass through its "
            "centre, by the elastic method. Then check the most loaded bolt with mechanical/B-12, B-18 or B-19. It "
            "is part of the hosted service."
        ),
    },
    "mechanical/B-10": {
        "group": "bolted-joints",
        "slug": "b-10-property-class-strength",
        "guidance": (
            "Use this to turn a property class such as 8.8 or 10.9 into the nominal tensile and yield strength "
            "that the stress checks need. The values are the nominal ones encoded in the designation; where the "
            "exact minimum of ISO 898-1 or a proof load matters, take it from the standard or the supplier."
        ),
        "formulas_latex": [
            r"\text{class } X.Y: \quad R_{m,nom} = 100\, X \ \text{MPa}",
            r"R_{e,nom} = \frac{Y}{10}\, R_{m,nom}",
            r"F = R\, A_s",
        ],
    },
    "mechanical/B-11": {
        "group": "bolted-joints",
        "slug": "b-11-hex-fastener-dimensions",
        "guidance": (
            "Use this to look up the dimensions of a standard metric hexagon bolt, nut, washer and clearance hole for M3 to M36. The bearing diameter and hole diameter it returns are inputs of mechanical/B-04, B-14 and B-17. For thread geometry and stress area use mechanical/B-01."
        ),
        "formulas_latex": [
            r"\text{look-up by nominal diameter } d",
            r"e = \frac{s}{\cos 30^\circ}",
            r"A_p = \frac{\pi}{4} \left( d_w^2 - d_h^2 \right)",
        ],
    },
    "mechanical/B-12": {
        "group": "bolted-joints",
        "slug": "b-12-bolt-shear-bearing",
        "guidance": (
            "Use this for a bolt or pin loaded across its axis: shear stress in the bolt and bearing stress on the "
            "hole wall, compared with allowable stresses you provide. It is the plain machine-design check. For "
            "design resistances to Eurocode 3 use mechanical/B-19 and B-21."
        ),
        "formulas_latex": [
            r"A = \frac{\pi d^2}{4} \ \text{(shank)} \quad \text{or} \quad A = A_s \ \text{(threads in the shear plane)}",
            r"\tau = \frac{F}{n\, A}",
            r"\sigma_b = \frac{F}{d\, t}",
        ],
    },
    "mechanical/B-13": {
        "group": "bolted-joints",
        "slug": "b-13-preload-loss-in-service",
        "guidance": (
            "Use this to estimate how much preload a joint loses after tightening through embedding of the "
            "surfaces, and how it changes when bolt and parts warm up differently. It is part of the hosted "
            "service. Subtract the loss before checking clamping and slip."
        ),
    },
    "mechanical/B-14": {
        "group": "bolted-joints",
        "slug": "b-14-bolted-joint-check",
        "guidance": (
            "Use this for a complete check of one concentrically loaded preloaded bolt in a single call: "
            "tightening, stiffness, working stress, clamping, fatigue and preload loss together. It is part of the "
            "hosted service. Use the single calculations when only one of these questions is open."
        ),
    },
    "mechanical/B-15": {
        "group": "bolted-joints",
        "slug": "b-15-unified-inch-thread",
        "guidance": (
            "Use this for Unified inch threads (UNC, UNF, UNEF and constant-pitch series): pitch, pitch and minor "
            "diameters and the tensile stress area from the size and the threads per inch. For ISO metric threads "
            "use mechanical/B-01."
        ),
        "formulas_latex": [
            r"P = \frac{1}{n}, \quad H = \frac{\sqrt{3}}{2}\, P",
            r"D_2 = D - 0.75\,H = D - \frac{0.649519}{n}",
            r"D_1 = D - 1.25\,H = D - \frac{1.082532}{n}",
            r"A_t = \frac{\pi}{4} \left( D - \frac{0.9743}{n} \right)^2",
            r"A_r = \frac{\pi}{4} \left( D - \frac{1.3}{n} \right)^2",
        ],
    },
    "mechanical/B-16": {
        "group": "bolted-joints",
        "slug": "b-16-tightening-stress",
        "guidance": (
            "Use this to find how highly a bolt is stressed while it is being tightened, when tension and thread "
            "torsion act together, and the largest preload that keeps it below a chosen share of the yield "
            "strength. Use it to set a target preload. For the bolt under the working load afterwards use "
            "mechanical/B-05."
        ),
        "formulas_latex": [
            r"d_s = \frac{d_2 + d_3}{2}, \quad A_s = \frac{\pi d_s^2}{4}",
            r"M_G = F \left( \frac{P}{2\pi} + \frac{\mu_G\, d_2}{2 \cos 30^\circ} \right)",
            r"\sigma = \frac{F}{A_s}, \quad \tau = \frac{M_G}{\pi d_s^3 / 12}",
            r"\sigma_{red} = \sqrt{\sigma^2 + 3\,\tau^2}",
            r"F_{M,perm} = \frac{\nu\, R_{p0.2}\, A_s}{\sqrt{1 + 3\,(\tau / \sigma)^2}}",
        ],
    },
    "mechanical/B-17": {
        "group": "bolted-joints",
        "slug": "b-17-head-bearing-pressure",
        "guidance": (
            "Use this to check the pressure under the bolt head, nut or washer against what the clamped material "
            "can take, which matters for soft materials such as aluminium, and for high-strength bolts on mild "
            "steel. Too high a pressure makes the surface creep and the joint lose preload. It is not the bearing "
            "check of the hole wall; that is in mechanical/B-12."
        ),
        "formulas_latex": [
            r"A_p = \frac{\pi}{4} \left( d_w^2 - d_h^2 \right)",
            r"p = \frac{F}{A_p}",
        ],
    },
    "mechanical/B-18": {
        "group": "bolted-joints",
        "slug": "b-18-tension-shear-interaction",
        "guidance": (
            "Use this when one bolt carries tension and shear at the same time and you already have its two "
            "capacities. Choose the elliptical criterion for machine design or the linear one of EN 1993-1-8. For "
            "Eurocode work mechanical/B-19 calculates the resistances and the combined check in one step."
        ),
        "formulas_latex": [
            r"\text{elliptical: } I = \left( \frac{F_t}{F_{t,cap}} \right)^2 + \left( \frac{F_v}{F_{v,cap}} \right)^2, "
            r"\quad \text{utilization} = \sqrt{I}",
            r"\text{EN 1993-1-8: } I = \frac{F_v}{F_{v,cap}} + \frac{F_t}{1.4\, F_{t,cap}}, "
            r"\quad \text{utilization} = \max\!\left( I, \frac{F_t}{F_{t,cap}} \right)",
        ],
    },
    "mechanical/B-19": {
        "group": "bolted-joints",
        "slug": "b-19-eurocode-bolt-resistance",
        "guidance": (
            "Use this for a bolt in a steel structure designed to Eurocode 3: design resistance in shear and in "
            "tension, slip resistance of a preloaded joint, and the combined check. It does not check the plate; "
            "bearing and hole spacing are in mechanical/B-21. For machine design with allowable stresses use "
            "mechanical/B-12 and B-18."
        ),
        "formulas_latex": [
            r"F_{v,Rd} = \frac{n\, \alpha_v\, f_{ub}\, A}{\gamma_{M2}} \quad "
            r"\text{(} A = A_s \text{ through the threads, } \pi d^2 / 4 \text{ through the shank)}",
            r"\alpha_v = 0.6 \ \text{(classes 4.6, 5.6, 8.8, and the shank)}, \quad "
            r"\alpha_v = 0.5 \ \text{(classes 4.8, 5.8, 6.8, 10.9 through the threads)}",
            r"F_{t,Rd} = \frac{k_2\, f_{ub}\, A_s}{\gamma_{M2}} \quad \text{(} k_2 = 0.9;\ 0.63 \text{ countersunk)}",
            r"F_{p,C} = 0.7\, f_{ub}\, A_s, \quad F_{s,Rd} = \frac{k_s\, n_f\, \mu\, (F_{p,C} - 0.8\, F_{t,Ed})}{\gamma_{M3}}",
        ],
    },
    "mechanical/B-20": {
        "group": "bolted-joints",
        "slug": "b-20-turn-angle-preload",
        "guidance": (
            "Use this to estimate the preload gained by turning the nut through a given angle after the joint is "
            "snug, or the angle needed for a preload, while everything stays elastic. It needs the stiffness of the "
            "bolt and of the clamped parts. It does not cover tightening into the plastic range."
        ),
        "formulas_latex": [
            r"\frac{\theta}{360^\circ}\, P = \Delta F \left( \frac{1}{k_b} + \frac{1}{k_c} \right)",
            r"F = F_0 + \Delta F",
            r"\delta_b = \frac{\Delta F}{k_b}, \quad \delta_c = \frac{\Delta F}{k_c}",
        ],
    },
    "mechanical/B-21": {
        "group": "bolted-joints",
        "slug": "b-21-hole-spacing-bearing",
        "guidance": (
            "Use this for the plate side of a bolted joint to Eurocode 3: it checks end distance, edge distance, "
            "pitch and gauge against the minimum values and returns the bearing resistance, which depends on those "
            "distances. Use it together with mechanical/B-19 for the bolt itself. Block tearing and the net section "
            "are not included."
        ),
        "formulas_latex": [
            r"F_{b,Rd} = k_h\, \frac{k_1\, \alpha_b\, f_u\, d\, t}{\gamma_{M2}}, \qquad k_h = 0.8 \text{ for oversized holes, otherwise } 1",
            r"\alpha_b = \min\!\left( \alpha_d, \frac{f_{ub}}{f_u}, 1 \right), \quad "
            r"\alpha_d = \frac{e_1}{3 d_0} \ \text{(end bolt)}, \quad "
            r"\alpha_d = \frac{p_1}{3 d_0} - \frac{1}{4} \ \text{(inner bolt)}",
            r"k_1 = \min\!\left( 2.8\, \frac{e_2}{d_0} - 1.7,\ 1.4\, \frac{p_2}{d_0} - 1.7,\ 2.5 \right)",
            r"e_1, e_2 \ge 1.2\, d_0, \quad p_1 \ge 2.2\, d_0, \quad p_2 \ge 2.4\, d_0",
        ],
    },
    "mechanical/B-22": {
        "group": "bolted-joints",
        "slug": "b-22-aisc-bolt-strength",
        "guidance": (
            "Use this for the strength of one structural bolt to the US steel specification AISC 360, in LRFD or "
            "ASD: tension, shear and the two together in a bearing-type connection. Give the bolt's tensile "
            "strength (120 ksi for A325, 150 ksi for A490) and say whether the threads are in the shear plane. "
            "Check the plate at the holes with mechanical/B-23, and use mechanical/B-24 when the joint must not slip."
        ),
        "formulas_latex": [
            r"R_n = F_n\, A_b, \quad A_b = \frac{\pi d^2}{4}, \quad \phi = 0.75 \ \text{(LRFD)}, \quad "
            r"\Omega = 2.00 \ \text{(ASD)}",
            r"F_{nt} = 0.75\, F_u, \quad F_{nv} = 0.450\, F_u \ \text{(threads included)} \quad \text{or} \quad "
            r"0.563\, F_u \ \text{(threads excluded)}",
            r"F'_{nt} = 1.3\, F_{nt} - \frac{F_{nt}}{\phi\, F_{nv}}\, f_{rv} \le F_{nt} \ \text{(LRFD)}, \quad "
            r"F'_{nt} = 1.3\, F_{nt} - \frac{\Omega\, F_{nt}}{F_{nv}}\, f_{rv} \le F_{nt} \ \text{(ASD)}",
            r"f_{rv} = \frac{V}{n\, A_b}",
        ],
    },
    "mechanical/B-23": {
        "group": "bolted-joints",
        "slug": "b-23-aisc-bearing-tearout",
        "guidance": (
            "Use this for the plate at one bolt hole to AISC 360, in LRFD or ASD: it returns the lower of bearing "
            "on the hole wall and tearout of the material towards the next hole or the edge. Enter the clear "
            "distance in the direction of the force. Run it for each bolt and add the results; the bolt itself is "
            "in mechanical/B-22. Block shear and the net section are not included."
        ),
        "formulas_latex": [
            r"R_n = 2.4\, d\, t\, F_u \ \text{(bearing, deformation limited)} \quad \text{or} \quad 3.0\, d\, t\, F_u",
            r"R_n = 1.2\, l_c\, t\, F_u \ \text{(tearout, deformation limited)} \quad \text{or} \quad "
            r"1.5\, l_c\, t\, F_u",
            r"\phi = 0.75 \ \text{(LRFD)}, \quad \Omega = 2.00 \ \text{(ASD)}",
        ],
    },
    "mechanical/B-24": {
        "group": "bolted-joints",
        "slug": "b-24-aisc-slip-critical",
        "guidance": (
            "Use this when a bolted connection to AISC 360 must not slip: it returns the slip resistance of "
            "pretensioned bolts, per bolt and for the group, in LRFD or ASD, with the factors for hole type, "
            "fillers and applied tension. Give the minimum bolt pretension and the slip coefficient of the "
            "surfaces. The same connection still needs the bearing checks in mechanical/B-22 and B-23."
        ),
        "formulas_latex": [
            r"R_n = \mu\, D_u\, h_f\, T_b\, n_s, \quad D_u = 1.13",
            r"\phi = 1.00,\ \Omega = 1.50 \ \text{(standard holes)}; \quad \phi = 0.85,\ \Omega = 1.76 \ "
            r"\text{(oversized)}; \quad \phi = 0.70,\ \Omega = 2.14 \ \text{(long slots)}",
            r"k_{sc} = 1 - \frac{T}{D_u\, T_b\, n_b} \ \text{(LRFD)}, \quad "
            r"k_{sc} = 1 - \frac{1.5\, T}{D_u\, T_b\, n_b} \ \text{(ASD)}",
        ],
    },
    "mechanical/B-25": {
        "group": "bolted-joints",
        "slug": "b-25-eurocode-net-section",
        "guidance": (
            "Use this for a plate or member in tension that is weakened by bolt holes, to Eurocode 3: it compares "
            "yielding of the gross section, fracture of the net section and block tearing of the bolt group, and "
            "returns the governing resistance. You supply the areas. Use it with mechanical/B-19 and B-21, which "
            "cover the bolt and the bearing at the holes."
        ),
        "formulas_latex": [
            r"N_{pl,Rd} = \frac{A\, f_y}{\gamma_{M0}}",
            r"N_{u,Rd} = \frac{0.9\, A_{net}\, f_u}{\gamma_{M2}}",
            r"V_{eff,1,Rd} = \frac{f_u\, A_{nt}}{\gamma_{M2}} + \frac{f_y\, A_{nv}}{\sqrt{3}\, \gamma_{M0}} \quad "
            r"\text{(concentric bolt group)}",
            r"V_{eff,2,Rd} = \frac{0.5\, f_u\, A_{nt}}{\gamma_{M2}} + \frac{f_y\, A_{nv}}{\sqrt{3}\, \gamma_{M0}} \quad "
            r"\text{(eccentric bolt group)}",
        ],
    },
    "mechanical/B-26": {
        "group": "bolted-joints",
        "slug": "b-26-aisc-tension-block-shear",
        "guidance": (
            "Use this for a tension member or connecting plate at bolt holes to AISC 360, in LRFD or ASD: it "
            "compares tensile yielding, tensile rupture of the effective net section and block shear, and returns "
            "the governing strength. You supply the areas and the shear lag factor. Use it with mechanical/B-22 "
            "and B-23 for the bolts and the holes."
        ),
        "formulas_latex": [
            r"P_n = F_y\, A_g, \quad \phi = 0.90 \ \text{(LRFD)}, \quad \Omega = 1.67 \ \text{(ASD)}",
            r"P_n = F_u\, A_e, \quad A_e = A_n\, U, \quad \phi = 0.75, \quad \Omega = 2.00",
            r"R_n = 0.60\, F_u\, A_{nv} + U_{bs}\, F_u\, A_{nt} \le 0.60\, F_y\, A_{gv} + U_{bs}\, F_u\, A_{nt}, "
            r"\quad \phi = 0.75, \quad \Omega = 2.00",
        ],
    },
    "mechanical/B-27": {
        "group": "bolted-joints",
        "slug": "b-27-thread-stripping-nut-dilation",
        "guidance": (
            "Use this after mechanical/B-07 when a nut or tapped hole must not strip and a realistic strength is "
            "needed: it applies the corrections for the nut widening under load and for thread bending, which "
            "usually lower the strip force. Give the two shear areas from B-07, the tensile strengths and the "
            "nut's width across flats. It was calibrated on steel bolts and nuts."
        ),
        "formulas_latex": [
            r"F_{Sb} = 0.6\, R_m\, A_{Sb}\, C_1\, C_2, \quad F_{Sn} = 0.6\, R_{mn}\, A_{Sn}\, C_1\, C_3",
            r"C_1 = -\left(\frac{s}{d}\right)^2 + 3.8\, \frac{s}{d} - 2.61 \quad \text{for } 1.4 \le \frac{s}{d} < 1.9, "
            r"\quad C_1 = 1 \ \text{for } \frac{s}{d} \ge 1.9",
            r"R_s = \frac{R_{mn}\, A_{Sn}}{R_m\, A_{Sb}}",
            r"C_2 = 0.897 \ \text{for } R_s \le 1, \quad C_2 = 5.594 - 13.682\, R_s + 14.107\, R_s^2 - 6.057\, R_s^3 "
            r"+ 0.9353\, R_s^4 \ \text{for } 1 < R_s < 2.2",
            r"C_3 = 0.728 + 1.769\, R_s - 2.896\, R_s^2 + 1.296\, R_s^3 \ \text{for } 0.4 < R_s < 1, \quad "
            r"C_3 = 0.897 \ \text{for } R_s \ge 1",
        ],
    },
    "mechanical/B-28": {
        "group": "bolted-joints",
        "slug": "b-28-gb50017-bolt-capacity",
        "guidance": (
            "Use this for one ordinary bolt, or one high-strength bolt in a bearing-type connection, to the Chinese "
            "steel design standard GB 50017: shear, bearing on the plates, tension and the combined check. Take "
            "the design strengths from the tables of the standard and enter them. For friction-type high-strength "
            "bolts use mechanical/B-29."
        ),
        "formulas_latex": [
            r"N_v^b = n_v\, \frac{\pi d^2}{4}\, f_v^b \quad \text{(} A_e \text{ in place of } \pi d^2/4 "
            r"\text{ when the threads are in the shear plane)}",
            r"N_c^b = d\, \textstyle\sum t\; f_c^b",
            r"N_t^b = A_e\, f_t^b",
            r"\sqrt{\left(\frac{N_v}{N_v^b}\right)^2 + \left(\frac{N_t}{N_t^b}\right)^2} \le 1, \quad "
            r"N_v \le N_c^b \ \text{(ordinary bolt)}, \quad N_v \le \frac{N_c^b}{1.2} \ "
            r"\text{(bearing-type high-strength bolt)}",
        ],
    },
    "mechanical/B-29": {
        "group": "bolted-joints",
        "slug": "b-29-gb50017-friction-bolts",
        "guidance": (
            "Use this for high-strength bolts in a friction-type connection to the Chinese steel design standard "
            "GB 50017: shear carried by friction, tension and the combined check, per bolt and for the group. Take "
            "the bolt pretension and the slip coefficient from the tables of the standard and enter them. For "
            "ordinary and bearing-type bolts use mechanical/B-28."
        ),
        "formulas_latex": [
            r"N_v^b = 0.9\, k\, n_f\, \mu\, P",
            r"k = 1.0 \ \text{(standard holes)}, \quad 0.85 \ \text{(oversized)}, \quad 0.7 \ "
            r"\text{(slot across the force)}, \quad 0.6 \ \text{(slot along the force)}",
            r"N_t^b = 0.8\, P",
            r"\frac{N_v}{N_v^b} + \frac{N_t}{N_t^b} \le 1",
        ],
    },
    "mechanical/B-30": {
        "group": "bolted-joints",
        "slug": "b-30-prying-action",
        "guidance": (
            "Use this when bolts are loaded in tension through a flange that can bend, such as a T-stub hanger or an angle: it gives the extra bolt force from prying and the flange thickness needed. It is part of the hosted service. For the tension strength of the bolt itself use mechanical/B-19 or B-05."
        ),
    },
    "mechanical/B-31": {
        "group": "bolted-joints",
        "slug": "b-31-bolt-group-instantaneous-centre",
        "guidance": (
            "Use this for the ultimate strength of a bolt group loaded in its plane by an eccentric force, as in structural steel design: it returns the coefficient C of the instantaneous-centre method. It is part of the hosted service. For the elastic bolt forces, slip-critical joints, fatigue or out-of-plane moments use mechanical/B-09."
        ),
    },
    "mechanical/B-32": {
        "group": "bolted-joints",
        "slug": "b-32-eccentric-bolted-joint",
        "guidance": (
            "Use this when the bolt or the working load is offset from the centre of the clamped parts, as in flanged covers, bearing caps and brackets: it gives the higher load factor, the preload needed to keep the interface from opening on one side and the bolt stress with bending. It is part of the hosted service. For a concentric joint use mechanical/B-14; for thin flexible flanges B-30."
        ),
    },
    "mechanical/B-33": {
        "group": "bolted-joints",
        "slug": "b-33-gasketed-flange-bolt-load",
        "guidance": (
            "Use this for the bolt load and bolt area of a pressure flange with a ring gasket, by the ASME Appendix 2 rules with gasket factors m and y. It is part of the hosted service. It does not check the flange itself; for the tightening torque of the resulting bolt load use mechanical/B-02-long."
        ),
    },
    "mechanical/B-34": {
        "group": "bolted-joints",
        "slug": "b-34-bolt-group-compression-zone",
        "guidance": (
            "Use this for a bracket, end plate or base plate with snug-tight bolts that is bent so that one edge bears on the support: it finds the neutral axis and the tension in the top bolts. It is part of the hosted service. For forces and moments in all directions without bearing use mechanical/B-09; for a round flange use mechanical/B-35."
        ),
    },
    "mechanical/B-35": {
        "group": "bolted-joints",
        "slug": "b-35-bolt-circle-external-loads",
        "guidance": (
            "Use this for a round flange with equally spaced bolts under a bending moment, axial force, torque or shear: it gives the most loaded bolt and, for pressure flanges, the equivalent pressure of the external loads. It is part of the hosted service. For other bolt patterns use mechanical/B-09."
        ),
    },
    "mechanical/B-50": {
        "group": "bolted-joints",
        "slug": "b-50-preload-from-elongation",
        "guidance": (
            "Use this when preload is controlled or checked by measuring how much the bolt stretches: it turns a "
            "measured elongation into preload, or a target preload into the elongation to tighten to. Friction "
            "does not enter, so it is far more accurate than torque. It needs the shank and thread lengths inside "
            "the grip and holds only while the bolt is elastic."
        ),
        "formulas_latex": [
            r"\delta = \frac{F}{E} \left( \frac{l_s}{A} + \frac{l_t}{A_s} + \frac{l_e}{A} \right), \quad "
            r"A = \frac{\pi d^2}{4}",
            r"k_b = \frac{F}{\delta}",
            r"\sigma = \frac{F}{A_s}",
        ],
    },
    "mechanical/B-51": {
        "group": "bolted-joints",
        "slug": "b-51-friction-from-test",
        "guidance": (
            "Use this to evaluate a tightening test where torque and clamp force were measured together: it "
            "returns the nut factor and the friction coefficients, which you can then put into "
            "mechanical/B-02-short or B-02-long instead of assumed values. With the thread torque it separates "
            "thread friction from friction under the head. Evaluate several specimens, because friction scatters."
        ),
        "formulas_latex": [
            r"K = \frac{T}{F\, d}",
            r"\mu_{tot} = \frac{T/F - P/(2\pi)}{\dfrac{d_2}{2 \cos 30^\circ} + \dfrac{D_b}{2}}",
            r"\mu_{th} = \frac{T_{th}/F - P/(2\pi)}{d_2 / (2 \cos 30^\circ)}",
            r"\mu_b = \frac{T - T_{th}}{F\, D_b / 2}, \quad D_b = \frac{D_o + d_h}{2}",
        ],
    },
    "mechanical/B-52": {
        "group": "bolted-joints",
        "slug": "b-52-nasa-preload-range",
        "guidance": (
            "Use this to get the highest and lowest preload a torque specification can leave in the joint, the "
            "NASA-STD-5020 way: torque tolerance, running torque of a locking feature, preload scatter of the "
            "method, relaxation, creep and temperature. Use the maximum for strength and the minimum for "
            "separation and slip, for example in mechanical/B-53."
        ),
        "formulas_latex": [
            r"T_{max} = T + T_{tol} - T_{r,min}, \quad T_{min} = T - T_{tol} - T_{r,max}",
            r"P_{pi,max} = \frac{(1 + \Gamma)\, T_{max}}{K D}",
            r"P_{pi,min} = \frac{(1 - \Gamma / \sqrt{n_f})\, T_{min}}{K D}",
            r"P_{p,max} = P_{pi,max} + P_{th,max}",
            r"P_{p,min} = P_{pi,min} (1 - r) - P_{pc} - P_{th,min}",
        ],
    },
    "mechanical/B-53": {
        "group": "bolted-joints",
        "slug": "b-53-nasa-bolt-margins",
        "guidance": (
            "Use this for the strength and separation margins of a preloaded bolt under NASA-STD-5020: it applies "
            "the fitting factor and factors of safety to the limit loads, decides whether preload adds to the "
            "bolt load at ultimate, and checks separation with the minimum preload, shear, and combined tension "
            "and shear. Get the preloads from mechanical/B-52 first."
        ),
        "formulas_latex": [
            r"P'_{sep} = \frac{P_{p,max}}{1 - n \phi}, \quad P'_{tu} = \frac{P_{tu,allow} - P_{p,max}}{n \phi}",
            r"MS_u = \frac{\min(P_{tu,allow},\, P'_{tu})}{FF \cdot FS_u \cdot P_{tL}} - 1 "
            r"\quad (P_{tu,allow} \text{ if } P'_{sep} < P'_{tu})",
            r"MS_y: \text{ the same with } P_{ty,allow} \text{ and } FS_y",
            r"MS_{sep} = \frac{P_{p,min}}{FF \cdot FS_{sep} \cdot P_{tL}} - 1",
            r"MS_{su} = \frac{P_{su,allow}}{FF \cdot FS_u \cdot P_{sL}} - 1",
            r"\left( \frac{P_{su}}{P_{su,allow}} \right)^{a} + \left( \frac{P_{tu}}{P_{tu,allow}} \right)^{b} \le 1, "
            r"\quad \text{body: } a = 2.5,\ b = 1.5; \quad \text{threads: } a = 1.2,\ b = 2",
            r"P_{tb} = P_{p,max} + n \phi P_{tL}",
        ],
    },
    "mechanical/B-54": {
        "group": "bolted-joints",
        "slug": "b-54-power-screw-torque",
        "guidance": (
            "Use this for a screw that moves a load rather than clamps a joint: a lead screw, screw jack, press or "
            "clamp spindle with square, Acme or trapezoidal thread. It gives the torque to raise and to lower "
            "the load, the efficiency, and whether the screw holds the load by itself. For tightening a "
            "fastener to a preload use mechanical/B-02-long."
        ),
        "formulas_latex": [
            r"T_R = \frac{F d_m}{2} \cdot \frac{l + \pi \mu d_m \sec\alpha}{\pi d_m - \mu l \sec\alpha} + T_c",
            r"T_L = \frac{F d_m}{2} \cdot \frac{\pi \mu d_m \sec\alpha - l}{\pi d_m + \mu l \sec\alpha} + T_c",
            r"T_c = \frac{F \mu_c d_c}{2}",
            r"e = \frac{F\, l}{2 \pi T_R}",
            r"\text{self-locking: } \pi \mu d_m \sec\alpha > l",
        ],
    },
    "mechanical/B-55": {
        "group": "bolted-joints",
        "slug": "b-55-gb50017-design-values",
        "guidance": (
            "Use this to look up the design values a GB 50017 check needs: steel, weld and bolt design "
            "strengths by grade and thickness, the pretension of a high-strength bolt and the slip coefficient "
            "of the faying surface. Feed the results into mechanical/B-28, B-29, W-16 or W-24. The data were "
            "compared with a published copy of the standard."
        ),
        "formulas_latex": [
            r"\text{look-up by steel grade and thickness } t",
            r"f_t^w = 0.85\, f \ \text{(quality grade 3, rounded to 5 MPa)}",
        ],
    },
    "mechanical/B-56": {
        "group": "bolted-joints",
        "slug": "b-56-iso898-property-data",
        "guidance": (
            "Use this when a check needs the minimum values a bolt of a property class must reach: minimum "
            "tensile strength, minimum yield or 0.2 % proof strength, proof stress and proof load. For class 8.8 "
            "give the diameter, because the values change above 16 mm. For the nominal values encoded in the "
            "designation alone, mechanical/B-10 is enough."
        ),
        "formulas_latex": [
            r"\text{look-up by property class and } d",
            r"F_{m,min} = R_{m,min}\, A_s",
            r"F_p = S_p\, A_s",
        ],
    },
    "mechanical/B-57": {
        "group": "bolted-joints",
        "slug": "b-57-thread-tolerances",
        "guidance": (
            "Use this to turn a thread tolerance class such as 6g or 6H into numbers: the allowance, the "
            "tolerances and the largest and smallest pitch and crest diameters of an ISO metric thread. It "
            "calculates from the formulas behind ISO 965-1, so values can differ from the rounded tables by a "
            "few micrometres; use the standard itself for gauges and drawings."
        ),
        "formulas_latex": [
            r"T_{d2}(6) = 90\, P^{0.4}\, d_m^{0.1}\ \mu\text{m}",
            r"T_{D2} = 0.85,\ 1.06,\ 1.32,\ 1.7,\ 2.12 \times T_{d2}(6) \ \text{for grades 4 to 8}",
            r"T_d(6) = 180\, P^{2/3} - \frac{3.15}{\sqrt{P}}\ \mu\text{m}",
            r"T_{D1}(6) = 433 P - 190 P^{1.22}\ (P < 1), \quad 230\, P^{0.7}\ (P \ge 1)\ \mu\text{m}",
            r"T_{d2},\ T_d,\ T_{D1} \ \text{in grades 3 to 9: } \times\, 0.5,\ 0.63,\ 0.8,\ 1,\ 1.25,\ 1.6,\ 2",
            r"es = -(15 + 11P)\ (g),\ -(30 + 11P)\ (f),\ -(50 + 11P)\ (e),\ 0\ (h); \quad "
            r"EI = +(15 + 11P)\ (G),\ 0\ (H)\ \mu\text{m}",
        ],
    },
    "mechanical/B-58": {
        "group": "bolted-joints",
        "slug": "b-58-embedding-guide-values",
        "guidance": (
            "Use this to estimate the amount of embedding of a steel bolted joint from the surface roughness, "
            "the kind of load and the number of contact faces. Pass the result to mechanical/B-13 or B-14 for "
            "the preload loss. The guide values were compared with a published software handbook that "
            "reproduces them."
        ),
        "formulas_latex": [
            r"f_Z = f_{thread} + n_{faces}\, f_{face} + n_{interfaces}\, f_{interface}",
            r"\text{guide values by } R_z \text{ range and load kind}",
        ],
    },
    "mechanical/B-59": {
        "group": "bolted-joints",
        "slug": "b-59-load-introduction-factor",
        "guidance": (
            "Use this to pick the load introduction factor n for a single-bolt joint from its joint type "
            "(SV 1 to SV 6) and two geometry ratios. n is an input of mechanical/B-04, B-14 and B-32, where it "
            "scales the share of the working load carried by the bolt. The table was compared with the one published in "
            "the FVA-Workbench help."
        ),
        "formulas_latex": [
            r"n = n\!\left(\text{SV},\ l_A/h,\ a_k/h\right) \ \text{by linear interpolation}",
        ],
    },
    "mechanical/B-100": {
        "group": "bolted-joints",
        "slug": "b-100-fine-pitch-threads",
        "guidance": (
            "Use this to find the fine pitch of a standard metric size and how much stress area it gains over "
            "the coarse thread. For a pitch that is not an ISO 262 selected one, use mechanical/B-01."
        ),
        "formulas_latex": [
            r"d_2 = d - 0.649519\, P",
            r"d_3 = d - 1.226869\, P",
            r"A_s = \frac{\pi}{4} \left(\frac{d_2 + d_3}{2}\right)^2",
        ],
    },
    "mechanical/B-101": {
        "group": "bolted-joints",
        "slug": "b-101-socket-head-cap-screws",
        "guidance": (
            "Use this to get the head diameter, head height, key size and socket depth of an ISO 4762 socket "
            "head cap screw, for example for the bearing diameter of a joint or a counterbore."
        ),
        "formulas_latex": [r"(P,\ d_k,\ k,\ s,\ t) = f(d)"],
    },
    "mechanical/B-102": {
        "group": "bolted-joints",
        "slug": "b-102-nut-proof-loads",
        "guidance": (
            "Use this to get the proof load of an ISO 898-2 coarse-thread nut (class 04 to 12) and check that "
            "the nut is not the weak part when the bolt is loaded to its proof or tensile load."
        ),
        "formulas_latex": [
            r"S_p = \frac{F_p}{A_s}, \quad A_s = \frac{\pi}{4} \left(\frac{d_2 + d_3}{2}\right)^2",
            r"\eta = \frac{F}{F_p}",
        ],
    },
    "mechanical/B-103": {
        "group": "bolted-joints",
        "slug": "b-103-stainless-property-classes",
        "guidance": (
            "Use this to get the minimum strengths of a stainless steel bolt class such as A2-70 or A4-80, and "
            "the tensile and 0.2 % loads for a size, before a preload or joint calculation."
        ),
        "formulas_latex": [r"F_m = A_s\, R_m", r"F_{p0.2} = A_s\, R_{p0.2}"],
    },
    "mechanical/B-104": {
        "group": "bolted-joints",
        "slug": "b-104-inch-bolt-grades",
        "guidance": (
            "Use this to get the proof, yield and tensile strength of an inch bolt grade (SAE grade 5 or 8, "
            "A325, A490, A193 B7, A307) for a diameter. Pair it with the stress area of mechanical/B-15."
        ),
        "formulas_latex": [r"(S_p,\ S_y,\ S_u) = f(\text{grade},\ d)"],
    },
    "mechanical/B-200": {
        "group": "bolted-joints",
        "slug": "b-200-tightening-factor",
        "guidance": (
            "Use this early in a design, before tests: it says how far apart the highest and lowest preload "
            "will be for the tightening method you plan, so the bolt can be sized for the highest one."
        ),
        "formulas_latex": [
            r"\alpha_A = \frac{F_{M,max}}{F_{M,min}}, \quad \varepsilon = \frac{\alpha_A - 1}{\alpha_A + 1}",
            r"F_{M,max} = \alpha_A F_{M,min}",
        ],
    },
    "mechanical/B-201": {
        "group": "bolted-joints",
        "slug": "b-201-friction-classes",
        "guidance": (
            "Use this to pick a friction range for torque calculations when the coating and lubricant are known "
            "but no friction test has been made."
        ),
        "formulas_latex": [r"\mu_{mid} = \frac{\mu_{low} + \mu_{high}}{2}"],
    },
    "mechanical/B-202": {
        "group": "bolted-joints",
        "slug": "b-202-assembly-preload-torque",
        "guidance": (
            "Use this to look up the largest preload and the matching wrench torque of a standard hexagon bolt, "
            "the same values as the usual tightening torque tables, for any friction coefficient."
        ),
        "formulas_latex": [
            r"F_{M,zul} = \frac{\nu R_{p0.2} A_s}{\sqrt{1 + 3 \left[ \frac{3}{d_s} \left( \frac{P}{2\pi} + \frac{\mu d_2}{2 \cos 30^\circ} \right) \right]^2}}",
            r"M_A = F_{M,zul} \left( \frac{P}{2\pi} + \frac{\mu d_2}{2 \cos 30^\circ} + \frac{\mu D_{km}}{2} \right)",
        ],
    },
    "mechanical/B-401": {
        "group": "bolted-joints",
        "slug": "b-401-ec3-punching-shear",
        "guidance": (
            "Use this for a bolt in tension through a thin plate: the head or nut can punch through before the "
            "bolt breaks. Check the head side and the nut side with the plate under each."
        ),
        "formulas_latex": [
            r"d_m = \frac{s + e}{2}, \quad e = \frac{2 s}{\sqrt{3}}",
            r"B_{p,Rd} = \frac{0.6\, \pi\, d_m\, t_p\, f_u}{\gamma_{M2}}",
        ],
    },
    "mechanical/B-402": {
        "group": "bolted-joints",
        "slug": "b-402-ec3-long-joint",
        "guidance": (
            "Use this when a lap or splice joint has many bolts in a line: the end bolts carry more than the "
            "middle ones, so EN 1993-1-8 reduces the shear resistance of every bolt beyond 15 d."
        ),
        "formulas_latex": [r"\beta_{Lf} = 1 - \frac{L_j - 15 d}{200 d}, \quad 0.75 \le \beta_{Lf} \le 1"],
    },
    "mechanical/B-403": {
        "group": "bolted-joints",
        "slug": "b-403-ec3-spacing-limits",
        "guidance": (
            "Use this to lay out bolt holes: the least distances for which the bearing formulas apply and the "
            "largest ones that keep water out and the plate from buckling between bolts."
        ),
        "formulas_latex": [
            r"e_1, e_2 \ge 1.2\, d_0, \quad p_1 \ge 2.2\, d_0, \quad p_2 \ge 2.4\, d_0",
            r"e \le 4 t + 40, \quad p \le \min(14 t,\ 200), \quad p_{1,i} \le \min(28 t,\ 400)",
            r"\text{weathering: } e \le \max(8 t,\ 125), \quad p \le \min(14 t,\ 175)",
        ],
    },
    "mechanical/B-404": {
        "group": "bolted-joints",
        "slug": "b-404-staggered-net-section",
        "guidance": (
            "Use this for a tension member with staggered holes: a zig-zag failure path can take less area than "
            "a straight one. Check each plausible path."
        ),
        "formulas_latex": [
            r"\Delta A_1 = t\, n_1 d_0",
            r"\Delta A_2 = t \left(n_2 d_0 - (n_2 - 1) \frac{s^2}{4 p}\right)",
            r"A_{net} = b\, t - \max(\Delta A_1,\ \Delta A_2)",
            r"N_{u,Rd} = \frac{0.9\, A_{net} f_u}{\gamma_{M2}}",
        ],
    },
    "mechanical/B-500": {
        "group": "bolted-joints",
        "slug": "b-500-aisc-spacing-edge",
        "guidance": (
            "Use this to lay out inch bolt holes to AISC 360: least spacing, least edge distance for standard, "
            "oversized and slotted holes, and the largest edge distance and spacing."
        ),
        "formulas_latex": [
            r"s_{min} = 2\tfrac{2}{3} d, \quad e_{min} = e_{min,std}(d) + C_2",
            r"e_{max} = \min(12 t,\ 6\ \text{in}), \quad s_{max} = \min(24 t,\ 12\ \text{in}) \text{ or } \min(14 t,\ 7\ \text{in})",
        ],
    },
    "mechanical/B-600": {
        "group": "bolted-joints",
        "slug": "b-600-gb50017-long-joint",
        "guidance": (
            "Use this for a GB 50017 bolted joint with many bolts in a line, or one made through a filler plate, "
            "a single lap or a lug angle: it gives the reduction on each bolt and how many more bolts to add."
        ),
        "formulas_latex": [
            r"\eta = 1.1 - \frac{l_1}{150 d_0}, \quad 15 d_0 < l_1 \le 60 d_0; \quad \eta = 0.7, \; l_1 > 60 d_0",
            r"n' = n \left(1 + \frac{\Delta n}{n}\right)",
        ],
    },
    "mechanical/B-601": {
        "group": "bolted-joints",
        "slug": "b-601-gb50017-spacing-limits",
        "guidance": (
            "Use this to lay out bolt holes to GB 50017: least and largest spacing, end and edge distances, and "
            "the standard, oversize and slotted hole sizes for slip-critical high-strength bolts."
        ),
        "formulas_latex": [
            r"s \ge 3 d_0, \quad s_{max,o} = \min(8 d_0, 12 t), \quad s_{max,c} = \min(12 d_0, 18 t)",
            r"e_1 \ge 2 d_0, \quad e_2 \ge 1.5 d_0 \text{ or } 1.2 d_0, \quad e_{max} = \min(4 d_0, 8 t)",
        ],
    },
    "mechanical/B-700": {
        "group": "bolted-joints",
        "slug": "b-700-bolt-group-properties",
        "guidance": (
            "Use this to get the centroid and the sums Σx², Σy², Σxy and Σr² of a bolt pattern of identical bolts, "
            "with the moduli that turn a moment into the force on the farthest bolt. For the bolt forces under a "
            "load use mechanical/B-701 (in-plane) or B-702 (tension and bending)."
        ),
        "formulas_latex": [
            r"\bar{x} = \frac{\sum x_i}{n}, \quad \bar{y} = \frac{\sum y_i}{n}",
            r"I_{x,u} = \sum (y_i - \bar{y})^2, \quad I_{y,u} = \sum (x_i - \bar{x})^2, \quad "
            r"I_{xy,u} = \sum (x_i - \bar{x})(y_i - \bar{y})",
            r"J_u = I_{x,u} + I_{y,u} = \sum r_i^2",
            r"Z_{x,u} = \frac{I_{x,u}}{c_y}, \quad Z_{y,u} = \frac{I_{y,u}}{c_x}, \quad Z_{p,u} = \frac{J_u}{r_{\max}}",
        ],
    },
    "mechanical/B-701": {
        "group": "bolted-joints",
        "slug": "b-701-bolt-group-eccentric-shear",
        "guidance": (
            "Use this for a bolted plate or bracket loaded in the plane of the bolts by a force that misses the "
            "centroid of the group: it finds the force on the most loaded bolt by the elastic method, for any "
            "layout. Then check that bolt with mechanical/B-12, B-19, B-22 or B-28. The hosted mechanical/B-31 "
            "gives the less conservative instantaneous-centre result."
        ),
        "formulas_latex": [
            r"M_{z,c} = M_z + (x_F - \bar{x})\, F_y - (y_F - \bar{y})\, F_x",
            r"J_u = \sum \left[ (x_i - \bar{x})^2 + (y_i - \bar{y})^2 \right]",
            r"R_{x,i} = \frac{F_x}{n} - \frac{M_{z,c}\, (y_i - \bar{y})}{J_u}, \quad "
            r"R_{y,i} = \frac{F_y}{n} + \frac{M_{z,c}\, (x_i - \bar{x})}{J_u}",
            r"R_i = \sqrt{R_{x,i}^2 + R_{y,i}^2}, \quad R_{\max} = \max_i R_i",
        ],
    },
    "mechanical/B-702": {
        "group": "bolted-joints",
        "slug": "b-702-bolt-group-tension-bending",
        "guidance": (
            "Use this for a bolt group pulled along the bolt axes and bent about axes in its plane, when the bolts "
            "alone carry the load (plate turning about the bolt centroid, interface held closed or flexible "
            "supports). If the plate tips about an edge, use mechanical/B-703 or the hosted mechanical/B-34."
        ),
        "formulas_latex": [
            r"M_{x,c} = M_x + (y_F - \bar{y})\, F_z, \quad M_{y,c} = M_y - (x_F - \bar{x})\, F_z",
            r"F_i = \frac{F_z}{n} + \frac{(M_{x,c} I_{y,u} + M_{y,c} I_{xy,u})(y_i - \bar{y}) - "
            r"(M_{y,c} I_{x,u} + M_{x,c} I_{xy,u})(x_i - \bar{x})}{I_{x,u} I_{y,u} - I_{xy,u}^2}",
            r"F_{\max} = \max_i F_i, \quad F_{\min} = \min_i F_i",
        ],
    },
    "mechanical/B-703": {
        "group": "bolted-joints",
        "slug": "b-703-bracket-bolt-group",
        "guidance": (
            "Use this for a bracket, angle or console bolted to a wall or column and loaded at a distance from "
            "the face: the bracket tips about its heel and the farthest bolt row takes the most tension, while the "
            "load is shared as shear. Check the most loaded bolt for tension and shear together with "
            "mechanical/B-18 or a code check."
        ),
        "formulas_latex": [
            r"M = V\, e",
            r"F_{t,i} = \frac{M\, h_i}{\sum n_j h_j^2} + \frac{P}{n}",
            r"F_v = \frac{V}{n}",
            r"C = \frac{M \sum n_j h_j}{\sum n_j h_j^2} - P",
        ],
    },
    "mechanical/B-704": {
        "group": "bolted-joints",
        "slug": "b-704-clevis-pin",
        "guidance": (
            "Use this for a pin joining an eye to a fork (clevis): shear, bending at mid-span and bearing on the "
            "plates. Bending often governs for long pins, so the gap and plate thicknesses matter. For the lug "
            "plate itself use mechanical/B-705."
        ),
        "formulas_latex": [
            r"\tau = \frac{F}{2 \cdot \pi d^2 / 4}",
            r"M = \frac{F}{2}\left(\frac{a}{2} + g + \frac{b}{4}\right) \ \text{(distributed)}, \quad "
            r"M = \frac{F}{2}\left(\frac{a}{2} + g + \frac{b}{2}\right) \ \text{(concentrated)}",
            r"\sigma_b = \frac{32\, M}{\pi d^3}",
            r"p_{lug} = \frac{F}{d\, b}, \quad p_{clevis} = \frac{F}{2\, d\, a}",
        ],
    },
    "mechanical/B-705": {
        "group": "bolted-joints",
        "slug": "b-705-lug-strength",
        "guidance": (
            "Use this for a quick check of a pin-loaded lug, pad eye or eye plate pulled along its axis: net "
            "section, shear-out to the end, and bearing. It warns when the lug is too slender for nominal "
            "stresses; lifting devices and aerospace lugs need their code methods."
        ),
        "formulas_latex": [
            r"\sigma_{net} = \frac{P}{(w - D)\, t}",
            r"\tau_{so} = \frac{P}{2\, (e - D/2)\, t}",
            r"\sigma_{br} = \frac{P}{d\, t}",
        ],
    },
    "mechanical/B-706": {
        "group": "bolted-joints",
        "slug": "b-706-flange-coupling-bolts",
        "guidance": (
            "Use this for the bolts of a flange coupling or any bolted flange on a shaft: force per bolt on the "
            "bolt circle, the clamp force needed for friction drive and the slip safety factor, or the shear and "
            "bearing stress of fitted bolts. For the preload from a tightening torque use mechanical/B-02-short."
        ),
        "formulas_latex": [
            r"F_t = \frac{2\, T}{n\, D_b}",
            r"F_{K,slip} = \frac{F_t}{\mu\, m}, \quad T_R = \frac{\mu\, m\, n\, F_K\, D_b}{2}, \quad S_{slip} = \frac{T_R}{T}",
            r"\tau = \frac{F_t}{\pi d^2 / 4}, \quad \sigma_{br} = \frac{F_t}{d\, t}",
        ],
    },
    "mechanical/B-300": {
        "group": "bolted-joints",
        "slug": "b-300-vdi-variable-cone-resiliences",
        "guidance": (
            "Use this for the bolt and clamped-part stiffness of a single bolted joint by VDI 2230, with the cone angle that depends on grip and part width and the flexibility of head, nut and engaged thread. It is part of the hosted service. For several clamped materials use mechanical/B-04."
        ),
    },
    "mechanical/B-400": {
        "group": "bolted-joints",
        "slug": "b-400-ec3-t-stub-tension",
        "guidance": (
            "Use this for the tension resistance of an end plate, column flange or base plate bolt row by the Eurocode T-stub: it compares flange yielding, bolt failure with prying and bolt failure. It is part of the hosted service. The effective lengths come from EN 1993-1-8 tables 6.4 to 6.6."
        ),
    },
    "mechanical/B-800": {
        "group": "bolted-joints",
        "slug": "b-800-asme-flange-stresses",
        "guidance": (
            "Use this to check a pressure flange by ASME VIII-1 Appendix 2: hub, radial and tangential stress for operating and seating, the five stress limits and the rigidity index. It is part of the hosted service. Get the bolt loads and G from mechanical/B-33 first."
        ),
    },
    "mechanical/B-801": {
        "group": "bolted-joints",
        "slug": "b-801-pcc1-assembly-bolt-stress",
        "guidance": (
            "Use this to choose the assembly bolt stress and torque of a gasketed flange so that the gasket is seated, not crushed and still tight in operation, in the way of ASME PCC-1 Appendix O. It is part of the hosted service. The gasket data come from the gasket maker."
        ),
    },
    "mechanical/B-950": {
        "group": "bolted-joints",
        "slug": "b-950-base-plate-anchor-tension",
        "guidance": (
            "Use this for a moment-resisting column base: it finds whether the anchor rods are in tension, how much, and the concrete bearing length, by AISC Design Guide 1. It is part of the hosted service. Check the plate thickness and the anchors' own strength separately."
        ),
    },
    "mechanical/W-01": {
        "group": "welds",
        "slug": "w-01-fillet-weld-throat",
        "guidance": (
            "Start here for a fillet weld: it turns the leg size on the drawing into the throat thickness and the "
            "effective area that every strength check uses. Use it for equal and unequal legs. For several welds "
            "that act together use mechanical/W-02 and W-03."
        ),
        "formulas_latex": [
            r"a = \frac{z_1\, z_2}{\sqrt{z_1^2 + z_2^2}} \quad \text{(equal legs: } a = z / \sqrt{2} = 0.7071\, z \text{)}",
            r"L_{eff} = L \ \text{(full-size ends)} \quad \text{or} \quad L_{eff} = L - 2a \ \text{(end craters deducted)}",
            r"A_w = a\, L_{eff}",
        ],
    },
    "mechanical/W-02": {
        "group": "welds",
        "slug": "w-02-weld-group-properties",
        "guidance": (
            "Use this to get the centroid and the unit section properties of a weld pattern made of straight runs. "
            "It is the geometry step before a stress calculation and is useful when comparing layouts. "
            "mechanical/W-03 does the same step internally and goes on to the stress."
        ),
        "formulas_latex": [
            r"L = \sum L_i, \quad \bar{x} = \frac{\sum L_i\, x_{m,i}}{L}, \quad \bar{y} = \frac{\sum L_i\, y_{m,i}}{L}",
            r"I_{x,u} = \sum L_i \left[ \frac{\Delta y_i^2}{12} + (y_{m,i} - \bar{y})^2 \right]",
            r"I_{y,u} = \sum L_i \left[ \frac{\Delta x_i^2}{12} + (x_{m,i} - \bar{x})^2 \right]",
            r"I_{xy,u} = \sum L_i \left[ \frac{\Delta x_i\, \Delta y_i}{12} + (x_{m,i} - \bar{x})(y_{m,i} - \bar{y}) \right]",
            r"J_u = I_{x,u} + I_{y,u}",
        ],
    },
    "mechanical/W-03": {
        "group": "welds",
        "slug": "w-03-weld-group-stress",
        "guidance": (
            "Use this for a bracket or plate held by several fillet welds under a load that does not pass through "
            "their centroid: it finds the highest resultant stress in the group by the elastic method. To find the "
            "weld size for a given allowable stress use mechanical/W-06. It is a stress calculation, not a code "
            "check; for Eurocode use mechanical/W-04 or W-10."
        ),
        "formulas_latex": [
            r"\mathbf{M}_c = \mathbf{M} + \mathbf{r} \times \mathbf{F}, \quad "
            r"\mathbf{r} = \text{load point} - \text{centroid}",
            r"A = a\, L, \quad I_x = a\, I_{x,u}, \quad I_y = a\, I_{y,u}, \quad I_{xy} = a\, I_{xy,u}, \quad J = I_x + I_y",
            r"\tau_x = \frac{F_x}{A} - \frac{M_{z,c}\, y}{J}, \quad \tau_y = \frac{F_y}{A} + \frac{M_{z,c}\, x}{J}",
            r"\sigma_z = \frac{F_z}{A} + \frac{(M_{x,c}\, I_y + M_{y,c}\, I_{xy})\, y - "
            r"(M_{y,c}\, I_x + M_{x,c}\, I_{xy})\, x}{I_x\, I_y - I_{xy}^2}",
            r"f = \sqrt{\tau_x^2 + \tau_y^2 + \sigma_z^2}",
        ],
    },
    "mechanical/W-04": {
        "group": "welds",
        "slug": "w-04-directional-method",
        "guidance": (
            "Use this for a fillet weld check to Eurocode 3 when you have the stress components on the throat "
            "plane. It gives the most resistance the code allows because it takes the direction of the load into "
            "account. If you only have a force per unit length, mechanical/W-10 is simpler and a little more "
            "conservative."
        ),
        "formulas_latex": [
            r"\sqrt{\sigma_{\perp}^2 + 3 \left( \tau_{\perp}^2 + \tau_{\parallel}^2 \right)} \le "
            r"\frac{f_u}{\beta_w\, \gamma_{M2}}",
            r"\sigma_{\perp} \le \frac{0.9\, f_u}{\gamma_{M2}}",
            r"f_{vw,d} = \frac{f_u}{\sqrt{3}\, \beta_w\, \gamma_{M2}}",
        ],
    },
    "mechanical/W-05": {
        "group": "welds",
        "slug": "w-05-butt-weld-stress",
        "guidance": (
            "Use this for a butt weld under axial force, shear and in-plane bending: it returns the normal, shear "
            "and equivalent stress on the weld section. For a full-penetration weld the section is the plate "
            "section; for partial penetration give the actual throat. Fillet welds are in mechanical/W-01 to W-04."
        ),
        "formulas_latex": [
            r"A = t\, L",
            r"\sigma = \frac{N}{A} \pm \frac{6\, \lvert M \rvert}{t\, L^2}",
            r"\tau = \frac{\lvert V \rvert}{A}",
            r"\sigma_{eq} = \sqrt{\sigma^2 + 3\,\tau^2}",
        ],
    },
    "mechanical/W-06": {
        "group": "welds",
        "slug": "w-06-fillet-weld-sizing",
        "guidance": (
            "Use this at the design stage, when the weld layout and the loads are known and the weld size is not: "
            "it returns the throat and leg size needed for an allowable stress. Check the chosen size afterwards "
            "with mechanical/W-03."
        ),
        "formulas_latex": [
            r"q_{\max} = \text{largest resultant force per unit length in the group}",
            r"a_{req} = \frac{q_{\max}}{\sigma_{allow}}",
            r"z_{req} = \sqrt{2}\, a_{req}",
        ],
    },
    "mechanical/W-07": {
        "group": "welds",
        "slug": "w-07-carbon-equivalent-preheat",
        "guidance": (
            "Use this to judge how sensitive a steel is to hydrogen cracking and whether it needs preheating: it "
            "returns the common carbon equivalents from the chemical analysis and a preheat temperature by the CET "
            "method of EN 1011-2. The heat input it asks for comes from mechanical/W-14. It is for unalloyed and "
            "low-alloy steels only."
        ),
        "formulas_latex": [
            r"\mathrm{CE} = \mathrm{C} + \frac{\mathrm{Mn}}{6} + \frac{\mathrm{Cr} + \mathrm{Mo} + \mathrm{V}}{5} + "
            r"\frac{\mathrm{Ni} + \mathrm{Cu}}{15}",
            r"\mathrm{CET} = \mathrm{C} + \frac{\mathrm{Mn} + \mathrm{Mo}}{10} + \frac{\mathrm{Cr} + \mathrm{Cu}}{20} + "
            r"\frac{\mathrm{Ni}}{40}",
            r"P_{cm} = \mathrm{C} + \frac{\mathrm{Si}}{30} + \frac{\mathrm{Mn} + \mathrm{Cu} + \mathrm{Cr}}{20} + "
            r"\frac{\mathrm{Ni}}{60} + \frac{\mathrm{Mo}}{15} + \frac{\mathrm{V}}{10} + 5\,\mathrm{B}",
            r"T_p = 697\,\mathrm{CET} + 160 \tanh\!\left( \frac{d}{35} \right) + 62\,\mathrm{HD}^{0.35} + "
            r"(53\,\mathrm{CET} - 32)\, Q - 328",
        ],
    },
    "mechanical/W-08": {
        "group": "welds",
        "slug": "w-08-weld-fatigue-fat-class",
        "guidance": (
            "Use this for a welded detail under a repeated load of constant range: it compares the stress range "
            "with the S-N curve of the detail's FAT class. It is part of the hosted service. For a load spectrum "
            "with several stress ranges use mechanical/W-09."
        ),
    },
    "mechanical/W-09": {
        "group": "welds",
        "slug": "w-09-weld-fatigue-spectrum",
        "guidance": (
            "Use this when the stress range in a welded detail varies: it adds up the fatigue damage of a load "
            "spectrum by the Miner rule. It is part of the hosted service. For a single constant stress range "
            "mechanical/W-08 is enough."
        ),
    },
    "mechanical/W-10": {
        "group": "welds",
        "slug": "w-10-simplified-method",
        "guidance": (
            "Use this for a quick fillet weld check or sizing to Eurocode 3 from the force per unit length, "
            "whatever its direction. It is the easiest of the two Eurocode methods and slightly conservative for "
            "welds loaded across their axis. When you have the stress components, mechanical/W-04 gives more "
            "resistance. For AISC use mechanical/W-11."
        ),
        "formulas_latex": [
            r"f_{vw,d} = \frac{f_u}{\sqrt{3}\, \beta_w\, \gamma_{M2}}",
            r"F_{w,Rd} = f_{vw,d}\, a",
            r"F_{w,Ed} \le F_{w,Rd}, \quad a_{req} = \frac{F_{w,Ed}}{f_{vw,d}}",
            r"l_{min} = \max(30\ \text{mm},\ 6 a)",
        ],
    },
    "mechanical/W-11": {
        "group": "welds",
        "slug": "w-11-aisc-fillet-strength",
        "guidance": (
            "Use this for a fillet weld designed to AISC 360 or AWS D1.1: available strength per unit length from "
            "the leg size and the electrode strength, in LRFD or ASD, with the increase for load across the weld "
            "axis. It does not check the base metal or the weld size limits. For Eurocode use mechanical/W-10 or "
            "W-04."
        ),
        "formulas_latex": [
            r"R_n = 0.60\, F_{EXX} \left( 1 + 0.50 \sin^{1.5}\theta \right) \frac{w}{\sqrt{2}}",
            r"\text{LRFD: } \phi R_n,\ \phi = 0.75 \qquad \text{ASD: } \frac{R_n}{\Omega},\ \Omega = 2.00",
        ],
    },
    "mechanical/W-12": {
        "group": "welds",
        "slug": "w-12-fillet-weld-rules",
        "guidance": (
            "Use this next to a Eurocode strength check: it tells whether a fillet weld is large and long enough "
            "to count as load-carrying, and how much the resistance of a long lap joint has to be reduced. It "
            "checks detailing rules only; the strength itself is in mechanical/W-04 or W-10."
        ),
        "formulas_latex": [
            r"l_{\min} = \max(30\ \text{mm},\ 6a)",
            r"\beta_{Lw,1} = 1.2 - \frac{0.2\, L_j}{150\, a} \le 1",
        ],
    },
    "mechanical/W-13": {
        "group": "welds",
        "slug": "w-13-partial-penetration-groove",
        "guidance": (
            "Use this for a groove weld that does not go through the full thickness, to AISC 360: it gives the "
            "effective throat from the groove depth and the weld metal strength per unit length in shear or in "
            "tension across the weld, in LRFD or ASD. Check the base metal next to the weld separately. For a "
            "full-penetration butt weld use mechanical/W-05."
        ),
        "formulas_latex": [
            r"E = S - \text{deduction}",
            r"R_n = 0.60\, F_{EXX}\, E",
            r"\phi = 0.75,\ \Omega = 2.00 \ \text{(shear)}; \quad \phi = 0.80,\ \Omega = 1.88 \ "
            r"\text{(tension across the weld axis)}",
        ],
    },
    "mechanical/W-14": {
        "group": "welds",
        "slug": "w-14-heat-input-cooling-time",
        "guidance": (
            "Use this when writing or checking a welding procedure: heat input from voltage, current and travel "
            "speed, and the cooling time from 800 to 500 °C, which governs the hardness and toughness of the "
            "heat-affected zone. The heat input is also an input of the preheat calculation, mechanical/W-07. It "
            "is for unalloyed and low-alloy steels."
        ),
        "formulas_latex": [
            r"Q = \frac{k\, U\, I}{v}",
            r"\text{3D: } t_{8/5} = (6700 - 5\,T_0)\, Q \left( \frac{1}{500 - T_0} - \frac{1}{800 - T_0} \right) F_3",
            r"\text{2D: } t_{8/5} = (4300 - 4.3\,T_0) \cdot 10^5\, \frac{Q^2}{d^2} "
            r"\left( \frac{1}{(500 - T_0)^2} - \frac{1}{(800 - T_0)^2} \right) F_2",
            r"d_t = \sqrt{ \frac{4300 - 4.3\,T_0}{6700 - 5\,T_0} \cdot 10^5\, Q "
            r"\left( \frac{1}{500 - T_0} + \frac{1}{800 - T_0} \right) }",
        ],
    },
    "mechanical/W-15": {
        "group": "welds",
        "slug": "w-15-weld-metal-quantity",
        "guidance": (
            "Use this for estimating: the cross-section, volume and mass of weld metal in a fillet or butt joint, "
            "and the filler to buy when the deposition efficiency is given. It is a geometric estimate for cost and "
            "planning, not a strength calculation."
        ),
        "formulas_latex": [
            r"\text{fillet: } A = \frac{z^2}{2}",
            r"\text{square butt: } A = g\, t",
            r"\text{single V: } A = g\, t + (t - c)^2 \tan\frac{\alpha}{2}",
            r"\text{double V: } A = g\, t + \frac{(t - c)^2}{2} \tan\frac{\alpha}{2}",
            r"V = A\, L\, k_{excess}, \quad m = \rho\, V",
        ],
    },
    "mechanical/W-16": {
        "group": "welds",
        "slug": "w-16-gb50017-fillet-weld",
        "guidance": (
            "Use this to check a right-angle fillet weld to the Chinese steel design standard GB 50017 when the "
            "force acts through the centroid of the welds: it combines the stress across and along the weld and "
            "compares it with the design strength of the fillet weld, which you take from the standard. For an "
            "eccentric load on a weld group, get the forces from mechanical/W-03 first."
        ),
        "formulas_latex": [
            r"h_e = 0.7\, h_f",
            r"\sigma_f = \frac{N}{h_e \sum l_w} \le \beta_f\, f_f^w, \quad \tau_f = \frac{V}{h_e \sum l_w} \le f_f^w",
            r"\sqrt{\left(\frac{\sigma_f}{\beta_f}\right)^2 + \tau_f^2} \le f_f^w",
            r"\beta_f = 1.22 \ \text{(static or indirect dynamic load)}, \quad \beta_f = 1.0 \ "
            r"\text{(direct dynamic load)}",
        ],
    },
    "mechanical/W-17": {
        "group": "welds",
        "slug": "w-17-circular-fillet-weld",
        "guidance": (
            "Use this for a fillet weld that runs all round a shaft, pin, tube or boss: it gives the largest "
            "force per unit length under axial force, shear, bending and torsion, the throat stress, and the "
            "weld size needed for an allowable stress that you choose. It is an elastic machine-design method. "
            "For welds made of straight runs use mechanical/W-03."
        ),
        "formulas_latex": [
            r"f_F = \frac{F}{\pi d}, \quad f_V = \frac{V}{\pi d}",
            r"f_M = \frac{M}{Z_w} = \frac{4 M}{\pi d^2}, \quad f_T = \frac{T\, d/2}{J_w} = \frac{2 T}{\pi d^2}",
            r"f = \sqrt{(f_F + f_M)^2 + (f_V + f_T)^2}",
            r"\tau = \frac{f}{a}, \quad a_{required} = \frac{f}{\tau_{allowable}}",
        ],
    },
    "mechanical/W-18": {
        "group": "welds",
        "slug": "w-18-beam-shear-flow",
        "guidance": (
            "Use this for the welds that hold a built-up beam together, such as flange to web in a plate girder or "
            "a cover plate: it turns the beam shear force into the force per unit length on each weld, for "
            "continuous or intermittent welds, and sizes the weld for an allowable stress. You supply Q and I of "
            "the section. The force per segment also applies to bolts at that spacing."
        ),
        "formulas_latex": [
            r"q = \frac{V\, Q}{I}",
            r"f = \frac{q}{n} \ \text{(continuous welds)}, \quad f = \frac{q\, p}{n\, l} \ \text{(intermittent welds)}",
            r"\tau = \frac{f}{a}, \quad a_{required} = \frac{f}{\tau_{allowable}}",
        ],
    },
    "mechanical/W-19": {
        "group": "welds",
        "slug": "w-19-skewed-fillet-throat",
        "guidance": (
            "Use this when the two plates of a T-joint do not meet at 90°: it gives the effective throat of the "
            "fillet weld on the obtuse or the acute side from its leg size, or the leg needed for a required "
            "throat. Put the throat into a strength check such as mechanical/W-04 or W-11. For a square joint "
            "use mechanical/W-01."
        ),
        "formulas_latex": [
            r"a = w \cos\frac{\Psi}{2} - Z",
            r"w = \frac{a_{required} + Z}{\cos(\Psi / 2)}",
            r"\text{face width} = 2 w \sin\frac{\Psi}{2}, \quad A = \frac{w^2 \sin\Psi}{2}",
        ],
    },
    "mechanical/W-20": {
        "group": "welds",
        "slug": "w-20-plug-slot-weld",
        "guidance": (
            "Use this for the shear strength of plug welds or slot welds in a lap joint under AISC 360, in LRFD or "
            "ASD. It takes the hole diameter or the slot size and the filler metal strength. These welds carry "
            "shear only, and the size and spacing rules of the specification still have to be checked by hand."
        ),
        "formulas_latex": [
            r"\text{plug: } A = \frac{\pi d^2}{4}; \quad \text{slot: } A = b (L - b) + \frac{\pi b^2}{4}",
            r"R_n = 0.60\, F_{EXX}\, A\, n",
            r"\phi = 0.75 \ \text{(LRFD)}, \quad \Omega = 2.00 \ \text{(ASD)}",
        ],
    },
    "mechanical/W-21": {
        "group": "welds",
        "slug": "w-21-intermittent-fillet-pitch",
        "guidance": (
            "Use this to lay out intermittent (stitch) fillet welds: it gives the largest spacing of the segments "
            "that still carries the force per unit length, or the utilization of a spacing you chose. Take the "
            "force from mechanical/W-18 or the joint loads and the strength per unit length from W-10, W-11 or "
            "W-16. Avoid intermittent welds under fatigue loading."
        ),
        "formulas_latex": [
            r"\text{required fraction} = \frac{q}{n\, r}",
            r"p_{max} = \frac{l\, n\, r}{q}",
            r"\text{utilization} = \frac{q\, p}{n\, r\, l}",
        ],
    },
    "mechanical/W-22": {
        "group": "welds",
        "slug": "w-22-welding-time-cost",
        "guidance": (
            "Use this to estimate how long a weld takes and what it costs: give the weld metal mass from "
            "mechanical/W-15, the deposition rate and operating factor of the process, and the prices of labour, "
            "filler and gas. Use it to compare weld sizes, joint preparations or processes. The rates are yours "
            "to supply; typical values vary widely between shops."
        ),
        "formulas_latex": [
            r"t_{arc} = \frac{m}{D}, \quad t_{total} = \frac{t_{arc}}{OF}",
            r"m_{filler} = \frac{m}{\eta}",
            r"\text{cost} = t_{total} \cdot \text{labour rate} + m_{filler} \cdot \text{filler price} + "
            r"\text{gas flow} \cdot t_{arc} \cdot \text{gas price}",
        ],
    },
    "mechanical/W-23": {
        "group": "welds",
        "slug": "w-23-fat-detail-classes",
        "guidance": (
            "Use this to find the fatigue class (FAT) of a common welded steel detail before a nominal stress "
            "fatigue check, then pass the class to mechanical/W-08 or W-09. It covers a selection of details "
            "only. The classes were compared with the 2008 IIW document; unwelded rolled material has an S-N "
            "slope of 5 instead of 3."
        ),
        "formulas_latex": [
            r"\text{FAT} = \text{FAT}(\text{detail},\ l)",
            r"m = 3 \ \text{(normal stress at a weld or cut edge)}, \quad m = 5 \ \text{(shear stress, unwelded rolled material)}",
        ],
    },
    "mechanical/W-24": {
        "group": "welds",
        "slug": "w-24-gb50017-butt-weld",
        "guidance": (
            "Use this to check a full-penetration butt weld between plates under GB 50017: tension or "
            "compression, in-plane bending and shear, and their combination. It matters mainly for grade 3 "
            "welds and for welds made without run-off tabs, where the ends do not count. You supply the "
            "design strengths of the weld."
        ),
        "formulas_latex": [
            r"l_w = l \ \text{(with run-off tabs)}, \quad l_w = l - 2t \ \text{(without)}",
            r"\sigma = \frac{N}{l_w t} \pm \frac{6 M}{t\, l_w^2} \le f_t^w \ \text{or}\ f_c^w",
            r"\tau = \frac{1.5\, V}{l_w t} \le f_v^w",
            r"\sqrt{\sigma_N^2 + 3 \tau^2} \le 1.1\, f_t^w",
        ],
    },
    "mechanical/W-25": {
        "group": "welds",
        "slug": "w-25-flare-groove-weld",
        "guidance": (
            "Use this for the weld in the curved gap beside a round bar or the corner of a rectangular hollow "
            "section (flare bevel or flare V groove) under AISC 360: it gives the effective throat for the "
            "welding process and the shear strength per unit length. The wall of the hollow section often "
            "governs and must be checked separately."
        ),
        "formulas_latex": [
            r"\text{flare bevel: } E = \tfrac{5}{8} R \ \text{(GMAW, FCAW-G)}, \quad \tfrac{5}{16} R \ "
            r"\text{(SMAW, FCAW-S, SAW)}",
            r"\text{flare V: } E = \tfrac{3}{4} R \ \text{(GMAW, FCAW-G)}, \quad \tfrac{5}{8} R \ "
            r"\text{(SMAW, FCAW-S)}, \quad \tfrac{1}{2} R \ \text{(SAW)}",
            r"R = 2t \ \text{for a hollow section}",
            r"R_n = 0.60\, F_{EXX}\, E; \quad \phi = 0.75,\ \Omega = 2.00",
        ],
    },
    "mechanical/W-26": {
        "group": "welds",
        "slug": "w-26-arc-weld-properties",
        "guidance": (
            "Use this when part of a weld follows a circular arc, for example a weld part-way round a tube or "
            "the rounded corners of a weld around a hollow section. It gives the length, centroid and "
            "unit-throat second moments of the arc, which you combine with straight segments by the "
            "parallel-axis rule. For a complete circle use mechanical/W-17."
        ),
        "formulas_latex": [
            r"L = r \theta, \quad \theta = \theta_2 - \theta_1",
            r"\bar{x} = \frac{r (\sin\theta_2 - \sin\theta_1)}{\theta}, \quad "
            r"\bar{y} = \frac{r (\cos\theta_1 - \cos\theta_2)}{\theta}",
            r"I_x = \frac{r^3}{2} \left( \theta - \frac{\sin 2\theta_2 - \sin 2\theta_1}{2} \right), \quad "
            r"I_y = \frac{r^3}{2} \left( \theta + \frac{\sin 2\theta_2 - \sin 2\theta_1}{2} \right)",
            r"I_{u,x} = I_x - L \bar{y}^2, \quad I_{u,y} = I_y - L \bar{x}^2, \quad J_u = I_{u,x} + I_{u,y}",
        ],
    },
    "mechanical/W-27": {
        "group": "welds",
        "slug": "w-27-ec3-2024-fillet-weld",
        "guidance": (
            "Use this for a fillet weld designed to the 2024 edition of EN 1993-1-8, above all in high-strength "
            "steel: it picks the correlation factor of that edition and, for S460 and above, can count the "
            "strength of the filler metal, which matters when the filler is weaker than the steel. For the 2005 "
            "edition use mechanical/W-04 or W-10. The values were not compared with the standard itself."
        ),
        "formulas_latex": [
            r"\sigma_{w,Rd} = \frac{f_u}{\beta_w\, \gamma_{M2}}",
            r"\sigma_{w,Rd} = \frac{0.25\, f_u + 0.75\, f_{u,FM}}{\beta_{w,mod}\, \gamma_{M2}} "
            r"\quad \text{(S460 and above)}",
            r"\sqrt{\sigma_{\perp}^2 + 3 \left( \tau_{\perp}^2 + \tau_{\parallel}^2 \right)} \le \sigma_{w,Rd}, "
            r"\quad \sigma_{\perp} \le \frac{0.9\, f_u}{\gamma_{M2}}",
            r"f_{vw,d} = \frac{\sigma_{w,Rd}}{\sqrt{3}}",
        ],
    },
    "mechanical/W-30": {
        "group": "welds",
        "slug": "w-30-weld-group-instantaneous-centre",
        "guidance": (
            "Use this for the strength of a fillet weld group loaded in its plane by an eccentric force by the instantaneous-centre method of AISC 360, which gives more strength than the elastic method. It is part of the hosted service. For the elastic stress, out-of-plane bending or other design codes use mechanical/W-03."
        ),
    },
    "mechanical/W-31": {
        "group": "welds",
        "slug": "w-31-hot-spot-fatigue",
        "guidance": (
            "Use this to check a weld toe for fatigue from finite element or strain gauge results when the detail has no clear nominal stress or no matching FAT class. It is part of the hosted service. When a nominal stress and a FAT class exist, mechanical/W-08 is simpler; for weld root failure use W-08 too."
        ),
    },
    "mechanical/W-32": {
        "group": "welds",
        "slug": "w-32-eurocode-fatigue-check",
        "guidance": (
            "Use this for a fatigue check to Eurocode 3 Part 1-9 when you know the detail category: it handles constant amplitude and load spectra with the partial factors of the code. It is part of the hosted service. For the IIW FAT class method use mechanical/W-08 or W-09."
        ),
    },
    "mechanical/W-33": {
        "group": "welds",
        "slug": "w-33-fatigue-ratio-misalignment",
        "guidance": (
            "Use this in place of mechanical/W-08 when the weld is stress relieved and the load cycle is partly compressive, or when the plates are offset: it applies the IIW stress ratio enhancement and the misalignment magnification before the fatigue check. It is part of the hosted service."
        ),
    },
    "mechanical/W-34": {
        "group": "welds",
        "slug": "w-34-effective-notch-stress-fatigue",
        "guidance": (
            "Use this when you have a finite element model with the weld toe or root rounded to a 1 mm radius and want the fatigue life from the peak stress there; it also covers weld root failure. It is part of the hosted service. With nominal stress use mechanical/W-08; with hot-spot stress W-31."
        ),
    },
    "mechanical/W-35": {
        "group": "welds",
        "slug": "w-35-post-weld-improvement-fatigue",
        "guidance": (
            "Use this to see how much fatigue life grinding, TIG dressing or peening of the weld toe adds to a steel detail under the IIW rules. It is part of the hosted service. The weld root is not improved by these treatments: check it with mechanical/W-08."
        ),
    },
    "mechanical/W-36": {
        "group": "welds",
        "slug": "w-36-aisc-fatigue-stress-range",
        "guidance": (
            "Use this for fatigue design to the AISC specification when you know the stress category of the detail: it returns the allowable stress range for the number of cycles and the threshold. It is part of the hosted service. For the IIW or Eurocode methods use mechanical/W-08 or W-32."
        ),
    },
    "mechanical/W-37": {
        "group": "welds",
        "slug": "w-37-combined-normal-shear-fatigue",
        "guidance": (
            "Use this when a weld sees a normal and a shear stress range in the same cycles, for example a shaft-to-flange weld in bending and torsion: it applies the IIW or the Eurocode interaction rule. It is part of the hosted service. With one stress component only use mechanical/W-08 or W-32."
        ),
    },
    "mechanical/W-38": {
        "group": "welds",
        "slug": "w-38-fatigue-crack-growth-life",
        "guidance": (
            "Use this to estimate how many load cycles a known or assumed crack needs to grow to a critical size, for setting inspection intervals or judging a found flaw. It is part of the hosted service. It uses a constant geometry factor; for design of uncracked welds use mechanical/W-08."
        ),
    },
    "mechanical/W-39": {
        "group": "welds",
        "slug": "w-39-weld-toe-crack-growth",
        "guidance": (
            "Use this to estimate the life of a crack growing from the toe of a transverse weld, where the weld shape raises the crack driving force of shallow cracks: for fitness-for-service of a found toe crack or inspection intervals. It is part of the hosted service. For a crack away from a weld use mechanical/W-38; for design of uncracked welds mechanical/W-08."
        ),
    },
}

PIPING = {
    "mechanical/W-100": {
        "group": "welds",
        "slug": "w-100-weld-group-shapes",
        "guidance": (
            "Use this for the unit properties of a common weld group (box, C, L, H, two lines, circle) from its "
            "width and depth, without listing segments. Divide a moment by the unit modulus to get the force per "
            "unit length of weld. For other layouts use mechanical/W-02, for stresses W-03."
        ),
        "formulas_latex": [
            r"\text{box: } I_{x,u} = \frac{d^2 (3b + d)}{6}, \quad J_u = \frac{(b + d)^3}{6}",
            r"\text{two vertical: } I_{x,u} = \frac{d^3}{6}, \ J_u = \frac{d (3b^2 + d^2)}{6}; \quad "
            r"\text{two horizontal: } I_{x,u} = \frac{b d^2}{2}, \ J_u = \frac{b (3d^2 + b^2)}{6}",
            r"\text{C: } \bar{x} = \frac{b^2}{2b + d}, \ I_{x,u} = \frac{d^2 (6b + d)}{12}, \ "
            r"J_u = \frac{(2b + d)^3}{12} - \frac{b^2 (b + d)^2}{2b + d}",
            r"\text{circle: } I_{x,u} = \pi r^3, \quad J_u = 2 \pi r^3, \quad S = \pi r^2",
            r"S_{x,top} = \frac{I_{x,u}}{y_{top} - \bar{y}}, \quad S_{x,bot} = \frac{I_{x,u}}{\bar{y} - y_{bot}}, "
            r"\quad S_p = \frac{J_u}{r_{\max}}",
        ],
    },
    "mechanical/W-101": {
        "group": "welds",
        "slug": "w-101-groove-weld-geometry",
        "guidance": (
            "Use this for the weld metal area of a butt weld from its joint preparation (V, X, bevel, K, U, J), "
            "with root gap, root face and cap. The area feeds the filler and cost estimate (mechanical/W-22), "
            "the travel speed (W-700) and the shrinkage estimate (W-800)."
        ),
        "formulas_latex": [
            r"A_g = g\, t + A_{groove}, \quad h = t - f",
            r"\text{V: } h^2 \tan\frac{\alpha}{2}; \quad \text{X: } 2 \left(\frac{h}{2}\right)^2 \tan\frac{\alpha}{2}; "
            r"\quad \text{bevel: } \frac{h^2 \tan\beta}{2}; \quad \text{K: } \left(\frac{h}{2}\right)^2 \tan\beta",
            r"\text{U: } \frac{\pi R^2}{2} + 2R (h - R) + (h - R)^2 \tan\beta; \quad "
            r"\text{J: } \frac{\pi R^2}{4} + R (h - R) + \frac{(h - R)^2 \tan\beta}{2}",
            r"A_c = \tfrac{2}{3}\, w\, h_c \ \text{per cap}, \quad A_w = A_g + A_c, \quad m/L = \rho\, A_w",
        ],
    },
    "mechanical/W-200": {
        "group": "welds",
        "slug": "w-200-full-strength-fillet",
        "guidance": (
            "Use this to size the two fillet welds of a T-joint so that they are as strong as the plate they "
            "hold, or to see what fraction of the plate strength a chosen leg size develops. Allowable stresses "
            "are yours; for code checks with the transverse strength bonus use mechanical/W-04, W-10 or W-11."
        ),
        "formulas_latex": [
            r"a_{req} = \frac{\sigma_p\, t}{2\, \tau_w}",
            r"z_{req} = \sqrt{2}\, a_{req}",
            r"q_w = 2 \frac{z}{\sqrt{2}} \tau_w, \quad \text{ratio} = \frac{q_w}{\sigma_p\, t}",
        ],
    },
    "mechanical/W-400": {
        "group": "welds",
        "slug": "w-400-aisc-weld-group-combination",
        "guidance": (
            "Use this for an AISC 360 check of a concentrically loaded lap or end connection with fillet welds "
            "both along and across the load: it takes the larger of the plain sum and the 0.85 / 1.5 rule. For a "
            "single weld line use mechanical/W-11."
        ),
        "formulas_latex": [
            r"R_{nwl} = 0.60\, F_{EXX}\, A_{wel}, \quad R_{nwt} = 0.60\, F_{EXX}\, A_{wet}",
            r"R_n = \max\left(R_{nwl} + R_{nwt},\ 0.85\, R_{nwl} + 1.5\, R_{nwt}\right)",
            r"\text{LRFD: } \phi R_n,\ \phi = 0.75; \quad \text{ASD: } R_n / \Omega,\ \Omega = 2.00",
        ],
    },
    "mechanical/W-604": {
        "group": "welds",
        "slug": "w-604-bs7608-sn-curves",
        "guidance": (
            "Use this to get the S-N curve of a BS 7608 weld class and the design stress range at a number of "
            "cycles before a BS 7608 fatigue check (mechanical/W-600). Classes C, D and E were compared with "
            "public sources; the calculation warns for the others."
        ),
        "formulas_latex": [
            r"\log C_d = \log C_0 - d\, s_{\log N}",
            r"N \le 10^7: \quad S = \left(\frac{C_d}{N}\right)^{1/m}",
            r"N > 10^7: \quad S = S_{10^7} \left(\frac{10^7}{N}\right)^{1/(m+2)}",
        ],
    },
    "mechanical/W-605": {
        "group": "welds",
        "slug": "w-605-dnv-sn-curves",
        "guidance": (
            "Use this to get the constants of a DNV-RP-C203 S-N curve for an offshore fatigue check "
            "(mechanical/W-601): in air, in seawater with cathodic protection, or for free corrosion. B1, C1, D "
            "and W3 were compared with public sources; the calculation warns for the others."
        ),
        "formulas_latex": [
            r"N \le N_k: \quad \log N = \log a_1 - m_1 \log S",
            r"N > N_k: \quad \log N = \log a_2 - m_2 \log S, \quad m_2 = 5",
            r"\text{free corrosion: } \log N = \log a - 3 \log S",
            r"f_t = \left(\frac{t}{25}\right)^{k}, \quad t > 25\ \mathrm{mm}",
        ],
    },
    "mechanical/W-606": {
        "group": "welds",
        "slug": "w-606-gb50017-fatigue-parameters",
        "guidance": (
            "Use this to get the fatigue parameters of a GB 50017 detail category (Z1 to Z14, J1 to J3) and the "
            "allowable stress range at a number of cycles, with the thickness factor. All values were compared "
            "with a public scan of the standard. The full fatigue check is mechanical/W-602."
        ),
        "formulas_latex": [
            r"[\Delta\sigma] = \left(\frac{C}{n}\right)^{1/\beta}, \quad n \le 5\times 10^6",
            r"[\Delta\sigma] = \left(\frac{[\Delta\sigma]_{5\times 10^6}^2\, C}{n}\right)^{1/(\beta+2)}, \quad 5\times 10^6 < n \le 10^8",
            r"[\Delta\sigma] = [\Delta\sigma_L]_{1\times 10^8}, \quad n > 10^8",
            r"\gamma_t = \left(\frac{25}{t}\right)^{0.25} \ \text{or} \ \left(\frac{30}{d}\right)^{0.25}",
        ],
    },
    "mechanical/W-700": {
        "group": "welds",
        "slug": "w-700-deposition-rate",
        "guidance": (
            "Use this for a wire process (MIG/MAG, flux-cored, submerged arc): how many kilograms per hour the "
            "wire feed deposits, how big a bead it lays at a travel speed, or how fast to travel for a target "
            "area. The deposition efficiency is yours to give."
        ),
        "formulas_latex": [
            r"\dot{m}_m = \rho\, \frac{\pi d_w^2}{4}\, v_f, \quad \dot{m}_d = \eta_d\, \dot{m}_m",
            r"A_b = \frac{\eta_d\, \pi d_w^2 v_f}{4\, v_s}",
            r"v_{s,req} = \frac{\eta_d\, \pi d_w^2 v_f}{4\, A_{target}}",
        ],
    },
    "mechanical/W-800": {
        "group": "welds",
        "slug": "w-800-transverse-shrinkage",
        "guidance": (
            "Use this for a shrinkage allowance across a steel butt weld from its weld area, plate thickness and "
            "root opening. It is an empirical estimate with wide scatter; restraint reduces the shrinkage."
        ),
        "formulas_latex": [
            r"S_t = 0.2\, \frac{A_w}{t} + 0.05\, d",
            r"S_{total} = n\, S_t",
        ],
    },
    "mechanical/W-600": {
        "group": "welds",
        "slug": "w-600-bs7608-fatigue-check",
        "guidance": (
            "Use this for the fatigue life of a welded steel joint designed to BS 7608, with the joint class constants and a stress spectrum. It is part of the hosted service. The class constants are given with the class, not looked up."
        ),
    },
    "mechanical/W-601": {
        "group": "welds",
        "slug": "w-601-dnv-fatigue-check",
        "guidance": (
            "Use this for offshore and marine steel details checked to DNV-RP-C203: in air, in seawater with cathodic protection or in free corrosion, with the design fatigue factor. It is part of the hosted service. The curve constants are inputs."
        ),
    },
    "mechanical/W-602": {
        "group": "welds",
        "slug": "w-602-gb50017-fatigue-check",
        "guidance": (
            "Use this for the fatigue check of steel members and connections to GB 50017-2017 chapter 16, for constant or variable amplitude. It is part of the hosted service. The category constants C and β are inputs."
        ),
    },
    "mechanical/W-603": {
        "group": "welds",
        "slug": "w-603-fillet-weld-root-fatigue",
        "guidance": (
            "Use this when the load of a cruciform or T joint passes through fillet welds, to see whether the weld root or the toe fails first in fatigue and how large the throat must be. It is part of the hosted service."
        ),
    },
    "mechanical/W-660": {
        "group": "welds",
        "slug": "w-660-failure-assessment-diagram",
        "guidance": (
            "Use this to decide whether a crack found in a weld or a component is acceptable, by the failure assessment diagram of BS 7910 Option 1 or API 579-1 Level 2, once the stress intensity factors and reference stress of the flaw are known. It is part of the hosted service."
        ),
    },
    "mechanical/P-323": {
        "group": "liquid-flow",
        "slug": "p-323-pipe-network-analysis",
        "guidance": (
            "Use this when pipes form loops or several sources feed one system, as in ring mains, cooling water and fire water networks: it finds the flow in every pipe and the pressure at every node. For pipes simply in series or in parallel, mechanical/P-321 is enough. It is part of the hosted service."
        ),
    },
    "mechanical/P-426": {
        "group": "gas-steam-flow",
        "slug": "p-426-beggs-brill-two-phase",
        "guidance": (
            "Use this for gas-liquid flow in a flowline, riser or well at any inclination when the static head matters: it gives the liquid holdup, the horizontal flow pattern and the pressure drop by the Beggs-Brill correlation. For friction alone in a horizontal line, mechanical/P-424 is simpler. It is part of the hosted service."
        ),
    },
    "mechanical/P-508": {
        "group": "surge",
        "slug": "p-508-water-hammer-characteristics",
        "guidance": (
            "Use this when the hand formulas are not enough: closure times near the pipe period, a valve that cuts the flow late in its stroke, friction, or pressures low enough for the liquid column to separate. It simulates the transient in time. For a first estimate use mechanical/P-502 or P-503. It is part of the hosted service."
        ),
    },
    "mechanical/P-904": {
        "group": "pressure-relief",
        "slug": "p-904-relief-valve-two-phase",
        "guidance": (
            "Use this to size a relief valve when liquid and vapour flow together or the liquid flashes in the valve, for example a runaway reaction, a flashing liquid or a subcooled liquid near saturation. For gas alone use mechanical/P-901, for a liquid that does not flash P-903. It is part of the hosted service."
        ),
    },
    "mechanical/P-237": {
        "group": "pressure-design",
        "slug": "p-237-effective-area-corrosion",
        "guidance": (
            "Use this when a corroded area failed the simple B31G check or when you have its depth profile: the effective area method uses the real shape of the metal loss and is less conservative than mechanical/P-236. It is part of the hosted service."
        ),
    },
    "mechanical/P-509": {
        "group": "surge",
        "slug": "p-509-surge-tank-air-vessel",
        "guidance": (
            "Use this to size an open surge tank on a tunnel or penstock, or an air vessel at a pump station: it gives the level or head swings and the gas volume after the flow stops. It treats the liquid as a rigid column; for fast events use mechanical/P-508. It is part of the hosted service."
        ),
    },
    "mechanical/P-216": {
        "group": "pressure-design",
        "slug": "p-216-pressure-area-branch-reinforcement",
        "guidance": (
            "Use this to check a fabricated right-angle branch the European way: instead of replacing the removed area as mechanical/P-214 does, it balances pressure against metal in the cut section, and tells you how much metal is missing. It is part of the hosted service."
        ),
    },
    "mechanical/P-625": {
        "group": "pipe-stress",
        "slug": "p-625-beam-element-stress-analysis",
        "guidance": (
            "Use this when the hand methods (guided cantilever, expansion loop formulas) no longer fit the layout: it solves a small three-dimensional system with anchors and supports for thermal expansion and weight. It is a screening tool, not a full code stress analysis. It is part of the hosted service."
        ),
    },
    "mechanical/P-710": {
        "group": "pipe-supports",
        "slug": "p-710-saddle-support-stress",
        "guidance": (
            "Use this for large thin pipe resting on saddles or piers, where the wall at the saddle horns, not the span, usually decides the spacing. For small process pipe on shoes use the span calculations instead. It is part of the hosted service."
        ),
    },
    "mechanical/P-720": {
        "group": "pipe-supports",
        "slug": "p-720-upheaval-buckling",
        "guidance": (
            "Use this at preliminary design of a hot buried or trenched pipeline to see how much cover an overbend of given height needs, before detailed analysis of the surveyed profile. It is part of the hosted service."
        ),
    },
    "mechanical/P-721": {
        "group": "pipe-supports",
        "slug": "p-721-hdd-pullback-force",
        "guidance": (
            "Use this to estimate the rig pull for a directionally drilled crossing and to compare path and ballast options: it adds friction, fluid drag and submerged weight segment by segment with the capstan effect in curves. It is a flexible-pipe estimate, not the PRCI or ASTM F1962 procedure. It is part of the hosted service."
        ),
    },
    "mechanical/V-1110": {
        "group": "vessel-basics",
        "slug": "v-1110-gb-plate-allowable-stress",
        "guidance": (
            "Use this to get the allowable stress of a plate, pipe, forging or stud at the design temperature for a vessel designed to GB/T 150, before any thickness calculation. For austenitic stainless plate, pipe and forgings say whether the part may deform slightly. It is part of the hosted service."
        ),
    },
    "mechanical/V-8302": {
        "group": "exchanger-mechanical",
        "slug": "v-8302-gb-baffle-thickness",
        "guidance": (
            "Use this when fixing the baffle and support plate thickness of a shell-and-tube exchanger built to GB/T 151: it returns the minimum the standard asks for the diameter and the tube span. It is a rule minimum, not a strength check. It is part of the hosted service."
        ),
    },
    "mechanical/V-8303": {
        "group": "exchanger-mechanical",
        "slug": "v-8303-gb-unsupported-span",
        "guidance": (
            "Use this when laying out baffles for an exchanger to GB/T 151: it gives the longest tube span the standard allows without support and the smallest usual baffle spacing. Check flow-induced vibration separately. It is part of the hosted service."
        ),
    },
    "mechanical/V-8304": {
        "group": "exchanger-mechanical",
        "slug": "v-8304-gb-baffle-clearances",
        "guidance": (
            "Use this for the baffle drawing of a steel tube bundle to GB/T 151, or to get the shell-to-baffle and tube-to-baffle clearances that a shell-side leakage calculation needs. It is part of the hosted service."
        ),
    },
    "mechanical/V-8305": {
        "group": "exchanger-mechanical",
        "slug": "v-8305-gb-tie-rods",
        "guidance": (
            "Use this to pick the diameter and number of tie rods of a tube bundle to GB/T 151, or to change to another rod size while keeping the total cross-section. It is part of the hosted service."
        ),
    },
    "mechanical/V-2113": {
        "group": "vessel-shells",
        "slug": "v-2113-gb-head-thinning",
        "guidance": (
            "Use this when ordering or checking a formed head to GB/T 25198: it gives the typical loss of thickness in forming and the plate thickness that still leaves the minimum thickness the design needs. Confirm the figure with the head manufacturer. It is part of the hosted service."
        ),
    },
    "mechanical/V-8113": {
        "group": "exchanger-mechanical",
        "slug": "v-8113-gb-tubesheet-holes",
        "guidance": (
            "Use this for the tubesheet drawing of an exchanger to GB/T 151: it gives the tube hole diameter with its deviations for the tube material and bundle grade, and the ligament width to hold after drilling. It is part of the hosted service."
        ),
    },
    "mechanical/V-3009": {
        "group": "vessel-external-pressure",
        "slug": "v-3009-gb-external-pressure-cylinder",
        "guidance": (
            "Use this to check a cylinder under vacuum or external pressure to GB/T 150.3 when you do not want to read the A and B charts by hand: give the size, the design length, the material and the temperature. It is part of the hosted service."
        ),
    },
    "mechanical/V-3206": {
        "group": "vessel-external-pressure",
        "slug": "v-3206-gb-stiffening-ring",
        "guidance": (
            "Use this to size a stiffening ring for external pressure to GB/T 150.3: it gives the moment of inertia the ring and shell section must have, with A read from the material's B chart for you. It is part of the hosted service."
        ),
    },
    "mechanical/V-5001": {
        "group": "vessel-flanges",
        "slug": "v-5001-gb-flange-stress",
        "guidance": (
            "Use this to check a non-standard vessel flange with a narrow gasket to GB/T 150.3: it works out the bolt loads and moments under internal or external pressure, finds the flange factors without the charts, and compares the hub, radial and tangential stresses and the rigidity index with their limits. It is part of the hosted service."
        ),
    },
    "mechanical/V-5002": {
        "group": "vessel-flanges",
        "slug": "v-5002-gb-reverse-fullface-flange",
        "guidance": (
            "Use this for two special vessel flanges to GB/T 150.3: a reverse flange, whose ring points inward from the shell, checked for stresses and rigidity, or a full-face flange with a soft gasket, for which it gives the bolt area and the flange thickness needed. It is part of the hosted service."
        ),
    },
    "mechanical/V-4013": {
        "group": "vessel-openings",
        "slug": "v-4013-gb-multiple-openings",
        "guidance": (
            "Use this when two or more nozzles sit close together in a vessel shell or a flat cover designed to GB/T 150.3: it tells whether each opening can still be reinforced on its own and, if not, checks the combined reinforcement areas and the spacing rules for the pair. It is part of the hosted service."
        ),
    },
    "mechanical/V-4014": {
        "group": "vessel-openings",
        "slug": "v-4014-gb-nozzle-analysis-method",
        "guidance": (
            "Use this for a large radial nozzle in a cylinder that the equal-area method of GB/T 150.3 does not cover: it gives the parameters to read the stress factor charts with, checks the range of the analysis method and compares the two equivalent stresses with their limits. It is part of the hosted service."
        ),
    },
    "mechanical/V-2305": {
        "group": "vessel-flat-covers",
        "slug": "v-2305-gb-cover-large-opening",
        "guidance": (
            "Use this for a welded flat cover with one central opening larger than half its diameter, with or without a nozzle, to GB/T 150.3: it gives the stresses where the cover meets the shell and at the opening and compares them with their limits. It is part of the hosted service."
        ),
    },
    "mechanical/V-2506": {
        "group": "vessel-shells",
        "slug": "v-2506-gb-half-pipe-jacket",
        "guidance": (
            "Use this for a vessel with a half-pipe (limpet coil) jacket designed to GB/T 150.3 annex G: it gives the largest jacket pressure the inner shell allows under the half pipe and the required thickness of the half pipe itself. It is part of the hosted service."
        ),
    },
    "mechanical/V-2606": {
        "group": "vessel-shells",
        "slug": "v-2606-gb-ribbon-wound-cylinder",
        "guidance": (
            "Use this for a flat steel ribbon wound high-pressure cylinder designed to GB/T 150.3 annex B: it gives the wall thickness, the inner shell's share, the number of ribbon layers, the winding angle and lead, and the gap between ribbons in each layer. It is part of the hosted service."
        ),
    },
    "mechanical/V-2607": {
        "group": "vessel-flanges",
        "slug": "v-2607-gb-double-cone-seal",
        "guidance": (
            "Use this for a high-pressure closure with a double-cone sealing ring designed to GB/T 150.3 annex C: it checks the ring's proportions and gives the main bolt loads for seating and operation, and can check the flat cover's section at the ring. It is part of the hosted service."
        ),
    },
    "mechanical/V-2607-wood": {
        "group": "vessel-flanges",
        "slug": "v-2607-wood-seal-closure-parts",
        "guidance": (
            "Use this for a high-pressure closure with a Wood seal designed to GB/T 150.3 annex C: it gives the axial loads and checks the restraining ring, the four-segment ring, the cover and the vessel end, each when its dimensions are given. It is part of the hosted service."
        ),
    },
    "mechanical/V-2607-casale": {
        "group": "vessel-flanges",
        "slug": "v-2607-casale-seal-closure-parts",
        "guidance": (
            "Use this for a high-pressure closure with a Casale seal designed to GB/T 150.3 annex C: it gives the axial loads and checks the press ring, the cover and its interrupted thread, the vessel end and the threaded sleeve, each when its dimensions are given. It is part of the hosted service."
        ),
    },
    "mechanical/V-2405": {
        "group": "vessel-shells",
        "slug": "v-2405-gb-noncircular-vessel",
        "guidance": (
            "Use this to check an unreinforced rectangular, rounded-rectangular, obround or elliptical vessel or header box under internal pressure to GB/T 150.3 annex A: it gives the membrane and total stresses at the annex's points and compares them with the limits. It is part of the hosted service."
        ),
    },
    "mechanical/V-2405-stiffened": {
        "group": "vessel-shells",
        "slug": "v-2405-stiffened-gb-rectangular-vessel",
        "guidance": (
            "Use this for a rectangular, rounded rectangular or obround vessel or header box with external stiffeners to GB/T 150.3 annex A: it gives the largest stiffener spacing, the effective plate width and the stresses of the plate-and-stiffener section at the annex's points. It is part of the hosted service."
        ),
    },
    "mechanical/V-2405-stayed": {
        "group": "vessel-shells",
        "slug": "v-2405-stayed-gb-stayed-vessel",
        "guidance": (
            "Use this for a rectangular vessel or header box divided by one or two stay plates, or an obround vessel with one stay plate, to GB/T 150.3 annex A: it gives the stresses of the side plates at the annex's points and the tension in the stay plate. It is part of the hosted service."
        ),
    },
    "mechanical/V-8105": {
        "group": "exchanger-mechanical",
        "slug": "v-8105-gb-u-tube-tubesheet",
        "guidance": (
            "Use this to check the tubesheet of a U-tube heat exchanger to GB/T 151: it gives the radial bending stresses at the centre, at the edge of the tubed region and at the rim for a tubesheet clamped between gaskets, welded to the shell, the channel or both, or extended as a bolted flange, with the stress of that extension, the tube axial stress and the tube-joint load. The coefficients the standard gives as charts are computed. It is part of the hosted service."
        ),
    },
    "mechanical/V-8105-floating": {
        "group": "exchanger-mechanical",
        "slug": "v-8105-floating-gb-floating-head-tubesheet",
        "guidance": (
            "Use this to check the stationary tubesheet of a floating-head or stuffing-box heat exchanger to GB/T 151: it gives the radial bending stress at the thickness you enter, the thickness that just meets the limit, the tube axial stress for each pressure case against the tensile and buckling limits, and the tube-joint load. The coefficients the standard gives as charts are computed. It is part of the hosted service."
        ),
    },
    "mechanical/V-8106": {
        "group": "exchanger-mechanical",
        "slug": "v-8106-gb-fixed-tubesheet",
        "guidance": (
            "Use this to check a fixed tubesheet heat exchanger to GB/T 151 at the tubesheet thickness you enter: for each load case of pressure and differential thermal expansion it gives the tubesheet bending and shear stress, the shell axial stress, the tube axial stress against the tensile and buckling limits and the tube-joint load, with or without a shell expansion joint, and reports the governing case of each. The coefficients the standard gives as charts are computed. It is part of the hosted service."
        ),
    },
    "mechanical/V-8309": {
        "group": "exchanger-mechanical",
        "slug": "v-8309-gb-floating-head-cover",
        "guidance": (
            "Use this to check the floating head cover of a floating-head heat exchanger to GB/T 151: it gives the head thickness under tube-side pressure, the bolt area, and the flange thickness needed at bolt-up, under tube-side pressure and under shell-side pressure, including the radial thrust of the spherical cap on the flange. Its bolt loads feed the hook ring calculation. It is part of the hosted service."
        ),
    },
    "mechanical/V-8310": {
        "group": "exchanger-mechanical",
        "slug": "v-8310-gb-hook-ring",
        "guidance": (
            "Use this for the hook ring (split backing ring) behind the floating tubesheet to GB/T 151: it gives the calculation thickness of a type A or type B ring and, for type B, the shear check of the neck. Take the bolt loads from the floating head cover calculation. It is part of the hosted service."
        ),
    },
    "mechanical/V-8408": {
        "group": "exchanger-mechanical",
        "slug": "v-8408-gb-tube-vibration-check",
        "guidance": (
            "Use this to check one zone of a shell-and-tube bundle for flow-induced vibration to GB/T 151 annex C: it finds the natural frequencies of the tube on its real spans, then tests fluidelastic instability, vortex shedding and turbulent buffeting amplitudes and, for a gas, acoustic resonance. Run it for the inlet, the outlet, the baffle windows and the central spans, each with its own crossflow velocity. It is part of the hosted service."
        ),
    },
    "mechanical/V-2313": {
        "group": "vessel-shells",
        "slug": "v-2313-gb-stiffened-flat-cover",
        "guidance": (
            "Use this for a circular flat cover stiffened by six or more radial ribs and a central ring to GB/T 150.3: it gives the cover thickness from the largest unstiffened panel and, when the rib size is entered, checks the section modulus of the rib acting with the cover. For a plain flat cover use the ordinary flat cover calculation. It is part of the hosted service."
        ),
    },
    "mechanical/V-2112": {
        "group": "vessel-shells",
        "slug": "v-2112-gb-flanged-cap-head",
        "guidance": (
            "Use this for a bolted dished cover to GB/T 150.3 clause 7.11 whose spherical cap is welded onto a flat ring flange (form 2) or made in one piece with a flanged rim (form 3): it gives the cap thickness and the flange thickness for a narrow-face or full-face gasket. Take the flange moments from the flange calculation. For a ring flange welded to the edge of the cap (form 4) use the floating head cover calculation. It is part of the hosted service."
        ),
    },
    "mechanical/V-1208-fracture": {
        "group": "vessel-basics",
        "slug": "v-1208-fracture-gb-minimum-allowable-temperature",
        "guidance": (
            "Use this to check a carbon or low-alloy steel vessel component against low-temperature brittle fracture to GB/T 150.3 annex F: it gives the minimum allowable temperature for the steel grade, heat treatment condition and governing thickness, and lowers it for a load case with a low stress ratio. Run it for each component; the vessel takes the highest result. For the low-stress rule of annex E use the low-temperature low-stress calculation. It is part of the hosted service."
        ),
    },
    "mechanical/V-6307": {
        "group": "vessel-supports",
        "slug": "v-6307-en-vortex-shedding-amplitude",
        "guidance": (
            "Use this when the critical wind speed of a tall vertical vessel, column or stack falls within the wind speeds of the site and you need the size of the vibration: it gives the largest cross-wind displacement at the tip to Eurocode 1 annex E (approach 1), the Scruton number and the inertia force per unit length for the cross-wind bending moment. Get the natural frequency from the period calculation first. It is part of the hosted service."
        ),
    },
    "mechanical/V-6405": {
        "group": "vessel-supports",
        "slug": "v-6405-housner-liquid-sloshing",
        "guidance": (
            "Use this for the earthquake response of the liquid in an upright tank or vessel standing on the ground: it splits the liquid into the part that moves with the tank and the part that sloshes, and gives the sloshing period, the two horizontal forces, the overturning moments on the wall and on the foundation, and the wave height for the freeboard, by Housner's model. Run it once for the period, read the spectral velocity from your design spectrum, then run it again. It is part of the hosted service."
        ),
    },
    "mechanical/V-7108": {
        "group": "vessel-stress",
        "slug": "v-7108-shell-junction-edge-loads",
        "guidance": (
            "Use this where a pressurised cylinder changes wall thickness or meets a hemispherical, part-spherical or flat head and you need the local bending: it gives the edge shear and moment that restore continuity and the axial and hoop stresses on both surfaces at the edge of the cylinder. For a thickness change, run it once from each side to get both cylinders. Cones and ellipsoidal heads are not covered. It is part of the hosted service."
        ),
    },
    "mechanical/V-6105": {
        "group": "vessel-supports",
        "slug": "v-6105-anchor-bolts-neutral-axis",
        "guidance": (
            "Use this for the anchor bolts of a skirt or stack base when the overturning moment lifts one side: it finds the neutral axis from equilibrium, with the bolts in tension and the concrete in compression, and gives the largest bolt stress and force and the largest concrete bearing stress. It is less conservative than the simplified bolt-circle formula. Compare the results with your allowable stresses yourself. It is part of the hosted service."
        ),
    },
    "mechanical/G-1102": {
        "group": "steel-sections",
        "slug": "g-1102-en-steel-strength",
        "guidance": (
            "Use this to get f_y and f_u of a hot-rolled European steel grade (EN 10025, S235 to S460) for the thickness of the flange or plate, before a Eurocode 3 resistance check. It also gives ε for the section classification. For hollow sections use mechanical/G-1103. It is part of the hosted service."
        ),
    },
    "mechanical/G-1103": {
        "group": "steel-sections",
        "slug": "g-1103-en-hollow-section-strength",
        "guidance": (
            "Use this to get f_y and f_u of a hot-finished (EN 10210) or cold-formed (EN 10219) hollow section grade for its wall thickness, before a Eurocode 3 check of an RHS, SHS or CHS member. It is part of the hosted service."
        ),
    },
    "mechanical/G-7401": {
        "group": "steel-stainless",
        "slug": "g-7401-en-stainless-material",
        "guidance": (
            "Use this for a stainless steel member to Eurocode 3: it gives f_y, f_u, E and G of the EN 10088 grade for the product form and thickness, the nonlinear stress-strain curve of annex C, and the secant modulus to use for deflections at the service stresses. It is part of the hosted service."
        ),
    },
    "mechanical/G-8417": {
        "group": "steel-fire",
        "slug": "g-8417-gb-high-temperature-steel",
        "guidance": (
            "Use this for steel that works for a long time at a raised temperature, such as flues, furnace supports or members near hot processes: it gives the design strength and elastic modulus at the steel temperature to GB 50017, the free thermal expansion and the 150 °C limit for high-strength bolts. Check the members with these values afterwards. For fire use the GB 51249 calculations. It is part of the hosted service."
        ),
    },
    "mechanical/G-3206": {
        "group": "steel-beams",
        "slug": "g-3206-gb-rolled-beam-stability",
        "guidance": (
            "Use this for a simply supported hot-rolled ordinary I-beam (I10 to I63) designed to GB 50017: it reads the overall stability factor from table C.0.2 for the loading and the unbraced length and gives the value to use in M/(φ_b W f). For welded or H sections use mechanical/G-3205. It is part of the hosted service."
        ),
    },
    "mechanical/G-8409": {
        "group": "steel-fire",
        "slug": "g-8409-en-fire-beam-column",
        "guidance": (
            "Use this for a steel column or beam-column in fire to Eurocode 3 Part 1-2, class 1, 2 or 3 section at a uniform temperature: it checks axial compression with bending by (4.21a) to (4.21d), with flexural and lateral-torsional buckling. For members in pure compression or bending use mechanical/G-8408. It is part of the hosted service."
        ),
    },
    "mechanical/G-4106": {
        "group": "steel-combined",
        "slug": "g-4106-en-interaction-method-1",
        "guidance": (
            "Use this for a Eurocode 3 beam-column check by method 1 (Annex A): with χ, λ̄ and the elastic critical forces of the member it gives k_yy, k_yz, k_zy, k_zz and the ratios of (6.61) and (6.62). For method 2 use mechanical/G-4107. It is part of the hosted service."
        ),
    },
    "mechanical/G-4109": {
        "group": "steel-combined",
        "slug": "g-4109-en-general-method",
        "guidance": (
            "Use this for out-of-plane buckling of a tapered or non-standard member or a plane frame to Eurocode 3 when the member rules of 6.3.1 to 6.3.3 do not apply: with the load amplifiers α_ult,k and α_cr,op from an analysis it gives λ̄_op, χ_op and the check (6.63). It is part of the hosted service."
        ),
    },
    "mechanical/G-5009": {
        "group": "steel-plates",
        "slug": "g-5009-en-reduced-stress-method",
        "guidance": (
            "Use this for a Eurocode 3 plate panel or web under longitudinal, transverse and shear stress together by the reduced stress method of EN 1993-1-5 section 10: from the stresses at the critical point and α_cr it gives α_ult,k, λ̄_p, ρ and the check ρ·α_ult,k/γ_M1 ≥ 1. It is part of the hosted service."
        ),
    },
    "mechanical/G-6503": {
        "group": "steel-joints",
        "slug": "g-6503-en-joint-initial-stiffness",
        "guidance": (
            "Use this for the rotational stiffness of a Eurocode 3 beam-to-column joint, welded or with a bolted end-plate of up to three tension rows: it gives the coefficients k1 to k5 and k10 of table 6.11, k_eq and z_eq, S_j,ini and S_j for the moment level. It is part of the hosted service."
        ),
    },
    "mechanical/G-7604": {
        "group": "steel-composite",
        "slug": "g-7604-en-composite-column",
        "guidance": (
            "Use this for a Eurocode 4 composite column (encased, partially encased or concrete filled tube) by the simplified method of 6.7.3: from the areas, second moments of area and materials it gives N_pl,Rd, λ̄, χ and the axial check, and with M_pl,Rd the second-order moment and the N-M check (6.45). It is part of the hosted service."
        ),
    },
    "mechanical/G-5007": {
        "group": "steel-plates",
        "slug": "g-5007-en-stiffened-plate-buckling",
        "guidance": (
            "Use this for a compressed Eurocode 3 plate panel, unstiffened or with longitudinal stiffeners, where column-like buckling may govern: it gives the plate type ρ, the column type χ_c and the interpolated ρ_c of EN 1993-1-5 4.5.4, with σ_cr,p from Annex A if needed. It is part of the hosted service."
        ),
    },
    "mechanical/G-7004": {
        "group": "steel-cold-formed",
        "slug": "g-7004-en-edge-stiffener-distortional",
        "guidance": (
            "Use this for distortional buckling of the lipped flange of a cold-formed C or Z section to Eurocode 3 Part 1-3: from the flat widths of flange and lip it gives the effective widths, the spring stiffness K, σ_cr,s, χ_d and the reduced thickness t_red of 5.5.3.2, with the optional iteration. It is part of the hosted service."
        ),
    },
    "mechanical/G-7005": {
        "group": "steel-cold-formed",
        "slug": "g-7005-en-intermediate-stiffener-distortional",
        "guidance": (
            "Use this for a compressed cold-formed plate element with one intermediate stiffener (groove or bend) to Eurocode 3 Part 1-3 5.5.3.3: from the flat widths and the stiffener geometry it gives A_s, I_s, K, σ_cr,s, χ_d and the reduced thickness t_red. It is part of the hosted service."
        ),
    },
    "mechanical/G-5006": {
        "group": "steel-plates",
        "slug": "g-5006-en-class4-effective-section",
        "guidance": (
            "Use this for a Eurocode 3 class 4 I-section, welded or rolled, with equal or unequal flanges: it gives A_eff and the centroid shift e_N for axial compression and I_eff and W_eff for major-axis bending by EN 1993-1-5 4.3 and 4.4, with the ρ of each flange and the web. It is part of the hosted service."
        ),
    },
    "mechanical/G-7006": {
        "group": "steel-cold-formed",
        "slug": "g-7006-en-lipped-channel-section",
        "guidance": (
            "Use this for the effective section of a cold-formed lipped C section (purlin, stud) to Eurocode 3 Part 1-3: from h, b, c and t it gives A_eff and e_N for compression and I_eff and W_eff for major-axis bending, with local buckling of each element and distortional buckling of the lips (t_red). It is part of the hosted service."
        ),
    },
    "mechanical/G-7307": {
        "group": "steel-cold-formed",
        "slug": "g-7307-en-sheeting-flange-stiffeners",
        "guidance": (
            "Use this for the compression flange of a trapezoidal profiled sheet with intermediate stiffeners to Eurocode 3 Part 1-3 5.5.3.4.2: for one or two stiffeners it gives σ_cr,s, χ_d and the reduced thickness t_red, with k_w = 1 or the restraint of the webs; for three or more equal stiffeners, the effective area of the whole flange. It is part of the hosted service."
        ),
    },
    "mechanical/G-7303": {
        "group": "steel-cold-formed",
        "slug": "g-7303-en-purlin-free-flange",
        "guidance": (
            "Use this for a cold-formed Z, C or Σ purlin whose top flange is fastened to the sheeting, to Eurocode 3 Part 1-3 10.1: it turns torsion and lateral bending into a lateral load on the free flange, works out the spring K and the lateral moment from table 10.1, and checks the cross-section stresses and the buckling of the free flange. It is part of the hosted service."
        ),
    },
    "mechanical/G-7309": {
        "group": "steel-cold-formed",
        "slug": "g-7309-en-sheeting-diaphragm",
        "guidance": (
            "Use this for roof or wall sheeting that also acts as a shear diaphragm, to Eurocode 3 Part 1-3: it gives the shear stiffness of trapezoidal sheeting or liner trays, checks whether a purlin counts as laterally restrained (10.1a), and applies the stressed skin limits of 10.3 to your shear flow and fastener resistances. It is part of the hosted service."
        ),
    },
    "mechanical/G-8204": {
        "group": "steel-beams",
        "slug": "g-8204-en-crane-actions",
        "guidance": (
            "Use this for the loads an overhead crane puts on its runway beams to Eurocode 1 Part 3 when the crane supplier has not given them: the dynamic factors φ_1 to φ_7, the drive force with its longitudinal and transverse forces, the skewing guide force S and H_S, and the buffer force. It is part of the hosted service."
        ),
    },
    "mechanical/G-1216": {
        "group": "steel-sections",
        "slug": "g-1216-sectorial-properties",
        "guidance": (
            "Use this when you need the warping properties of a thin-walled open section that is not in a table, such as a channel, Z, lipped C or hat section drawn as a chain of midline segments: it gives the shear centre, the sectorial coordinate at each node, I_w, I_t and the largest sectorial static moment. It is part of the hosted service."
        ),
    },
    "mechanical/G-3505": {
        "group": "steel-beams",
        "slug": "g-3505-open-section-torsion",
        "guidance": (
            "Use this when an I, channel or Z beam carries a torque, for example from an eccentric load: it solves warping torsion exactly for fork, warping-fixed or free ends and gives the twist, the bimoment, the split between warping and St Venant torque, and with ω, S_ω and t the warping and shear stresses. It is part of the hosted service."
        ),
    },
    "mechanical/G-4314": {
        "group": "steel-stability",
        "slug": "g-4314-frame-second-order",
        "guidance": (
            "Use this when you want to know whether a small rigid-jointed plane frame needs second-order analysis and what the second-order moments are: give up to six nodes with supports and loads and up to six members, and it gives α_cr, the first- and second-order largest moments and sway, the amplification and the EN 1993-1-1 5.2 checks. It is part of the hosted service."
        ),
    },
    "mechanical/G-3611": {
        "group": "steel-beams",
        "slug": "g-3611-horizontally-curved-beam",
        "guidance": (
            "Use this for a beam curved in plan, such as a curved balcony edge beam, walkway or box girder, under a vertical uniform or point load: it gives the deflection, bending moment and torque along the arc for fixed, torsionally restrained, pinned or free ends, which a straight-beam formula misses. It is part of the hosted service."
        ),
    },
    "mechanical/G-3308": {
        "group": "steel-beams",
        "slug": "g-3308-tapered-beam-mcr",
        "guidance": (
            "Use this for the elastic critical moment of a welded I-beam or rafter whose web depth tapers along the span, for example a portal-frame rafter haunch-to-apex segment: it solves the buckling problem with the section properties varying along the length, for any mix of end moments, uniform and point loads at their heights. It is part of the hosted service."
        ),
    },
    "mechanical/G-3508": {
        "group": "steel-beams",
        "slug": "g-3508-eccentric-load-stresses",
        "guidance": (
            "Use this when a load on a simply supported I-beam sits off the web, such as a crane rail, a cladding rail or a bracket on one flange: it adds the warping and St Venant torsion stresses to the bending stresses along the span and checks the worst point with the EN 1993-1-1 elastic yield criterion. It is part of the hosted service."
        ),
    },
    "mechanical/G-7108": {
        "group": "steel-cold-formed",
        "slug": "g-7108-finite-strip-buckling",
        "guidance": (
            "Use this when you need the elastic local, distortional and global buckling stresses of a cold-formed lipped channel, Z or thin hollow section for the direct strength or effective width method: it draws the finite strip signature curve and reads off the minima and the value at your member length. It is part of the hosted service."
        ),
    },
    "mechanical/G-5406": {
        "group": "steel-plates",
        "slug": "g-5406-web-opening-vierendeel",
        "guidance": (
            "Use this when a duct or pipe needs a rectangular hole through the web of a steel beam: give the moment and shear at the hole, and it splits them between the tees above and below, adds the Vierendeel bending over the hole length and checks the worst corner stress with the EN 1993-1-1 elastic yield criterion, with or without edge bars. It is part of the hosted service."
        ),
    },
    "mechanical/G-9406": {
        "group": "steel-systems",
        "slug": "g-9406-silo-janssen-pressures",
        "guidance": (
            "Use this when you size the vertical wall of a steel silo for a stored granular solid: give the plan size, the bulk unit weight and the K and μ values from your material data, and it gives the Janssen horizontal pressure, wall friction and the vertical force the wall carries at any depth, with the hoop and axial membrane stresses of a circular wall. It is part of the hosted service."
        ),
    },
    "mechanical/G-5408": {
        "group": "steel-plates",
        "slug": "g-5408-cellular-beam-stresses",
        "guidance": (
            "Use this for a first elastic check of a cellular beam: give the finished section, the opening diameter and spacing and the moment and shear at an opening, and it finds the worst cut around the opening for Vierendeel bending of the tees and the bending and shear in the web post between openings. Web-post buckling needs a separate check. It is part of the hosted service."
        ),
    },
    "mechanical/G-9412": {
        "group": "steel-plates",
        "slug": "g-9412-plate-panel-pressure",
        "guidance": (
            "Use this to size the flat plate between the stiffeners of a bin, hopper or tank wall: give the panel, the pressure at its bottom and top edge and how each edge is held, and it gives the deflection, the moments both ways and the worst surface stress. When the deflection passes half the thickness it warns that membrane action is left out. It is part of the hosted service."
        ),
    },
    "mechanical/G-6402": {
        "group": "steel-joints",
        "slug": "g-6402-aisc-hss-truss-connections",
        "guidance": (
            "Use this to check the joints of a hollow-section truss to AISC 360-22. Pick round T, Y, cross or K, or rectangular K, give the walls, angles and the gap or overlap, and the chord forces at the joint; it gives the strength of each branch and which failure governs. Joints outside the AISC limit tables are refused. Rectangular T, Y and cross joints are not included. It is part of the hosted service."
        ),
    },
    "mechanical/G-6403": {
        "group": "steel-joints",
        "slug": "g-6403-aisc-hss-moment-connections",
        "guidance": (
            "Use this for hollow-section joints that carry bending, such as Vierendeel girders and frames, to AISC 360-22. For round T, Y and cross joints it gives the axial and both flexural strengths and the combined check. For rectangular T and cross joints it gives the strengths from chord sidewall yielding and distortion and combines them with the Chapter J strengths you enter. It is part of the hosted service."
        ),
    },
    "mechanical/G-7603": {
        "group": "steel-composite",
        "slug": "g-7603-aisc-filled-beam-column",
        "guidance": (
            "Use this to check a concrete-filled steel tube column that carries bending as well as compression, to AISC 360-22. Give the outside size, wall, strengths, effective lengths and loads; it finds the plastic moment, reduces the curve for slenderness and gives the interaction ratio, next to the more conservative Section H1.1 result. Compact sections only. It is part of the hosted service."
        ),
    },
    "mechanical/G-4005": {
        "group": "steel-combined",
        "slug": "g-4005-aisc-beam-column-check",
        "guidance": (
            "Use this for a complete check of a rolled or welded I-shaped steel member that carries compression and bending, to AISC 360-22. Give the section dimensions, steel, effective lengths and loads; it classifies the section, finds the column and beam strengths and gives the interaction ratio by H1.1 and, where permitted, H1.3. It is part of the hosted service."
        ),
    },
    "mechanical/G-4209": {
        "group": "steel-combined",
        "slug": "g-4209-gb-beam-column-check",
        "guidance": (
            "Use this for a complete check of a rolled H or welded I-shaped steel column that carries compression and bending, to the Chinese code GB 50017-2017. Give the section dimensions, steel, effective lengths and design loads; it finds the section grade, the stability factors and the strength and stability ratios in both planes. It is part of the hosted service."
        ),
    },
    "mechanical/G-4110": {
        "group": "steel-combined",
        "slug": "g-4110-en-beam-column-check",
        "guidance": (
            "Use this for a complete check of a rolled or welded I-shaped steel column that carries compression and bending, to EN 1993-1-1. Give the section dimensions, steel, buckling lengths and design loads; it finds the section class, the buckling resistances and the cross-section and member interaction ratios with annex B. It is part of the hosted service."
        ),
    },
    "mechanical/G-5402": {
        "group": "steel-plates",
        "slug": "g-5402-aisc-plate-girder-check",
        "guidance": (
            "Use this for a complete check of a welded steel plate girder to AISC 360-22. Give the web and flange plates, steel, unbraced length, moment and shear; it checks bending with a slender web, shear with or without tension field action, and, when their sizes are given, the intermediate stiffeners, the web-to-flange welds and the bearing stiffeners. It is part of the hosted service."
        ),
    },
    "mechanical/G-7517": {
        "group": "steel-composite",
        "slug": "g-7517-aisc-composite-beam-check",
        "guidance": (
            "Use this for a complete check of a simply supported steel beam that acts with a concrete slab through headed studs, to AISC 360-22. Give the beam, slab or deck, studs, moment and shear; it finds the effective width, the degree of composite action, the bending and shear strength and, when asked, the bare beam during construction and the deflection. It is part of the hosted service."
        ),
    },
    "mechanical/G-2407": {
        "group": "steel-columns",
        "slug": "g-2407-gb-lattice-column-check",
        "guidance": (
            "Use this for a complete check of a steel lattice column with two limbs, laced or battened, to GB 50017-2017. Give the limb properties, their spacing, the effective lengths, the lacing or battens and the loads; it finds the equivalent slenderness, the stability of the column and limbs, the forces in the lacing or battens and the limb spacing for equal slenderness. It is part of the hosted service."
        ),
    },
    "mechanical/G-7607": {
        "group": "steel-composite",
        "slug": "g-7607-gb-encased-steel-member",
        "guidance": (
            "Use this for a concrete beam or column with a steel section inside, to the Chinese code JGJ 138-2016. Give the concrete, the steel section, the bars and the forces: it finds the bending resistance of a beam, or the axial resistance of a column at your eccentricity, and the shear resistance with its upper limit. Cross-shaped steel sections in columns are covered. It is part of the hosted service."
        ),
    },
    "mechanical/G-6106": {
        "group": "steel-joints",
        "slug": "g-6106-gb-rigid-beam-column",
        "guidance": (
            "Use this for a rigid beam-to-column connection of a steel frame to the Chinese specification JGJ 99-2015, with welded beam flanges and a welded or bolted web. Give the beam, the column type and, for a bolted web, the bolt layout: it checks the design moment, compares the ultimate moment with the plastic moment of the beam times the connection factor, and gives the ultimate shear. It is part of the hosted service."
        ),
    },
    "mechanical/G-9401": {
        "group": "steel-systems",
        "slug": "g-9401-gb-steel-stack",
        "guidance": (
            "Use this for a self-supporting cylindrical steel stack to the Chinese chimney code GB 50051-2013. Give the stack, its weight, the along-wind moment and the wind data: it finds the period and the critical wind speed, adds the resonance load when the code asks for it, and checks strength, shell buckling and overall stability at the base, with the wall temperature. It is part of the hosted service."
        ),
    },
    "mechanical/G-9506": {
        "group": "steel-systems",
        "slug": "g-9506-gb-suspension-cable",
        "guidance": (
            "Use this for a shallow single cable or tie rod of a roof to the Chinese specification JGJ 257-2012. Give the initial load and tension, then the design and service loads, with an extra load on one half if needed, support movement and temperature: it finds the new tension, checks strength and deflection, and gives the node design force and the natural frequencies. It is part of the hosted service."
        ),
    },
    "mechanical/G-9402": {
        "group": "steel-systems",
        "slug": "g-9402-gb-lattice-tower-panel",
        "guidance": (
            "Use this for one X-braced panel of a square, straight or tapered steel lattice tower to the Chinese standard GB 50135-2019. Give the panel geometry and the design moment, shear and weight at its top: it finds the leg and brace forces, applies the least brace force where the legs carry most of the shear, and checks strength, stability and slenderness. It is part of the hosted service."
        ),
    },
    "mechanical/G-9411": {
        "group": "steel-systems",
        "slug": "g-9411-cylindrical-shell-buckling",
        "guidance": (
            "Use this for the wall of a thin unstiffened steel cylinder, such as a chimney, mast or silo, under any mix of axial force, bending, external or internal pressure and torsion. It gives the critical load of each from NASA SP-8007 and adds the load ratios. It is not a check by EN 1993-1-6, and it warns when buckling is no longer elastic. It is part of the hosted service."
        ),
    },
    "mechanical/G-8601": {
        "group": "steel-systems",
        "slug": "g-8601-jgj-corrosion-class",
        "guidance": (
            "Use this to plan the corrosion protection of steel in a building to the Chinese specification JGJ/T 251: from the type of air and its humidity it gives the corrosion class, the corrosion rate of bare steel and the least thickness of paint or sprayed metal for the planned coating life. Carry the rate and the protection efficiency into G-8602 for steel that cannot be painted again. It is part of the hosted service."
        ),
    },
    "mechanical/G-1104": {
        "group": "steel-sections",
        "slug": "g-1104-gb-steel-design-strength",
        "guidance": (
            "Use this first in any check to the Chinese steel code: it gives the design strength of the plate or section by grade and thickness, with the shear and end bearing strength, the yield and tensile strength and the grade factor for width limits. Enter the thicker plate for members under axial force. It is part of the hosted service."
        ),
    },
    "mechanical/G-1105": {
        "group": "steel-sections",
        "slug": "g-1105-gb-tube-casting-strength",
        "guidance": (
            "Use this for seamless structural tubes and for steel castings, such as cast joints, in a design to the Chinese steel code. It gives the design strength by grade and wall thickness, because tubes and castings have their own tables. Plates and rolled sections are in G-1104. It is part of the hosted service."
        ),
    },
    "mechanical/G-9605": {
        "group": "steel-cold-formed",
        "slug": "g-9605-cold-bend-radius",
        "guidance": (
            "Use this when a plate or strip is bent cold on a press brake or rolled into a sheet pile. It gives the least inside radius by grade and thickness from the Hong Kong steel code, and the strain that the bend puts into the outer fibre. For products other than sheet piles, compare with the steel standard. It is part of the hosted service."
        ),
    },
    "mechanical/G-9602": {
        "group": "steel-systems",
        "slug": "g-9602-jgt-member-tolerances",
        "guidance": (
            "Use this to set or check shop tolerances of the columns and rafters of a light portal frame building made to the Chinese product standard JG/T 144. Enter the member, its length and depth and, if needed, the distance between bolt holes. It returns the allowed deviation of length, twist, sweep, end plate and hole distance. The section itself is checked in G-9603. It is part of the hosted service."
        ),
    },
    "mechanical/G-9603": {
        "group": "steel-systems",
        "slug": "g-9603-welded-h-section-tolerances",
        "guidance": (
            "Use this when a welded H-section for a light portal frame is assembled or inspected to the Chinese product standard JG/T 144. Enter the section and say whether the point is at a connection. It returns the allowed flange tilt, web offset, web flatness and size deviation, and compares measured values with them. It is part of the hosted service."
        ),
    },
    "mechanical/G-8304": {
        "group": "steel-beams",
        "slug": "g-8304-fatigue-load-model-3",
        "guidance": (
            "Use this at the start of a fatigue check of a steel road bridge girder to the Eurocodes. Enter the span, the share of the vehicle that the girder carries, the traffic category and the design life. It moves the four-axle vehicle of Fatigue Load Model 3 across the span and returns the stress range, the number of vehicles and the equivalent range at 2 million cycles. Compare that range with the detail category of the weld or plate. It is part of the hosted service."
        ),
    },
    "mechanical/G-7204": {
        "group": "steel-cold-formed",
        "slug": "g-7204-gb-cold-formed-sections",
        "guidance": (
            "Use this when a purlin, girt or light frame is designed to GB/T 50018 and you need the numbers of a standard section. Pick the section by its sizes: F for square tubes, C for lipped channels, Z and XZ for Z sections with straight and sloped lips. It returns the area, mass, inertias, moduli, radii of gyration, shear centre, torsion and warping constants. Pass them on to the effective width and beam checks. It is part of the hosted service."
        ),
    },
    "mechanical/G-9206": {
        "group": "steel-systems",
        "slug": "g-9206-steel-platform-sizing",
        "guidance": (
            "Use this at the start of a platform or mezzanine design, before a model exists. Enter the bay, the loads, the deflection limits and a list of the sections you can buy. It picks the lightest section for beams, girders and columns, and returns the brace force and the steel mass per area. Check the chosen members, connections and vibration afterwards with the detailed calculations. It is part of the hosted service."
        ),
    },
    "mechanical/G-9604": {
        "group": "steel-systems",
        "slug": "g-9604-rolled-section-tolerances",
        "guidance": (
            "Use this at goods inwards or when a connection depends on the real size of a rolled section. Enter the nominal sizes of a beam, channel or angle and, if you have them, the measured ones. It returns the allowed deviations of depth, width, squareness, web position, camber and mass by the Indian Standard IS 1852, and how much of them the bar uses. Sections ordered to ASTM, EN or GB standards follow those instead. It is part of the hosted service."
        ),
    },
    "mechanical/G-1106": {
        "group": "steel-sections",
        "slug": "g-1106-high-strength-steel",
        "guidance": (
            "Use this when a Eurocode design uses plate or strip above S460, such as S690QL or S700MC. It returns the nominal strengths for the thickness, the tension resistance with the net section rule for these steels, and the strength of a fillet weld when the filler metal is weaker than the plate. Grades up to S460 are in mechanical/G-1102. It is part of the hosted service."
        ),
    },
    "mechanical/G-8415": {
        "group": "steel-fire",
        "slug": "g-8415-composite-beam-fire",
        "guidance": (
            "Use this to check a simply supported composite beam for R30 to R240 without a table or a finite element model. Enter the steel section, the slab, the protection and, for partial connection, the studs. It heats each flange and the web, reduces the hot layers of the slab, and returns the moment and shear resistance after the fire. The slab itself and hogging moments need their own check. It is part of the hosted service."
        ),
    },
    "mechanical/G-9007": {
        "group": "steel-systems",
        "slug": "g-9007-steel-joist-selection",
        "guidance": (
            "Use this to pick an open web steel joist (bar joist) for a roof or floor in the US system when the loads are not only uniform, such as rooftop units or snow drift. Enter the loads on the joist, or give a joist name to check it. The table is the KCS table of the 1994 SJI edition, so confirm the choice with the maker's current catalog. It is part of the hosted service."
        ),
    },
    "mechanical/G-1101": {
        "group": "steel-sections",
        "slug": "g-1101-us-steel-strength",
        "guidance": (
            "Use this to look up the yield and tensile strength of an American structural steel such as A36, A992, A572 or A500, and the weld metal that matches it. Add areas and a force to get the tension strength of a member. The values are those of table 3.1 in the welding code AWS D1.1 of the year 2000, so compare them with the current ASTM standard. It is part of the hosted service."
        ),
    },
    "mechanical/G-6102": {
        "group": "steel-joints",
        "slug": "g-6102-flange-plate-moment-connection",
        "guidance": (
            "Use this for a beam joined to a column by top and bottom plates that are bolted to the beam flanges and welded to the column. Enter the moment, the sections, the plates and the bolts. It checks bolts, plates, block shear, the beam at the holes, the weld, the column and the panel zone, and names the check that governs. The web plate that takes the shear is a separate check. For flanges welded straight to the column use mechanical/G-6103. It is part of the hosted service."
        ),
    },
    "mechanical/G-6103": {
        "group": "steel-joints",
        "slug": "g-6103-welded-flange-moment-connection",
        "guidance": (
            "Use this for a beam whose flanges are welded straight to the column flange. Enter the beam moment and both sections. It returns how far the flange, the welds, the column and the panel zone are used, and the stiffeners the column needs. Add stiffener or doubler sizes to check them. Opposite moment is positive under wind and negative under gravity load. For bolted flange plates use mechanical/G-6102. It is part of the hosted service."
        ),
    },
    "mechanical/G-8107": {
        "group": "steel-systems",
        "slug": "g-8107-sensitive-equipment-floor",
        "guidance": (
            "Use this for a floor that carries microscopes, lithography, metrology or nano equipment. Enter velocities measured in one-third octave bands, or describe the floor and let the calculation put people walking on it. The limits are those of the Chinese standard GB 50868-2013; the maker's own limits go first. For the comfort of people use mechanical/G-8102. It is part of the hosted service."
        ),
    },
    "mechanical/G-1301": {
        "group": "steel-sections",
        "slug": "g-1301-us-wide-flange-shapes",
        "guidance": (
            "Use this to get the dimensions and section properties of an American W or HP shape in metric units: area, mass, second moments, elastic and plastic moduli, torsion and warping constants. The values feed the member checks of AISC 360, such as bending and compression. It is part of the hosted service."
        ),
    },
    "mechanical/G-1307": {
        "group": "steel-sections",
        "slug": "g-1307-ipe-ipn-beams",
        "guidance": (
            "Use this to get the dimensions and section properties of a European IPE or IPN beam: area, mass, second moments, elastic and plastic moduli, shear area, torsion and warping constants. The values feed the member checks of EN 1993-1-1. It is part of the hosted service."
        ),
    },
    "mechanical/G-1308": {
        "group": "steel-sections",
        "slug": "g-1308-hea-heb-hem-hd",
        "guidance": (
            "Use this to get the dimensions and section properties of a European HEA, HEB, HEM or HD section: area, mass, second moments, elastic and plastic moduli, shear area, torsion and warping constants. The values feed the member checks of EN 1993-1-1. It is part of the hosted service."
        ),
    },
    "mechanical/G-1309": {
        "group": "steel-sections",
        "slug": "g-1309-upe-upn-channels",
        "guidance": (
            "Use this to get the dimensions, centroid and section properties of a European UPE or UPN channel. The sloped flanges of UPN are taken into account. For the shear centre, use the calculation for thin-walled open sections. It is part of the hosted service."
        ),
    },
    "mechanical/G-1310": {
        "group": "steel-sections",
        "slug": "g-1310-european-steel-angles",
        "guidance": (
            "Use this to get the dimensions, centroid, principal axes and radii of gyration of a European equal or unequal angle. The least radius of gyration is the one for buckling of a single angle. It is part of the hosted service."
        ),
    },
    "mechanical/G-1312": {
        "group": "steel-sections",
        "slug": "g-1312-ub-uc-pfc",
        "guidance": (
            "Use this to get the dimensions and section properties of a British universal beam, universal column or parallel flange channel: area, mass, second moments, elastic and plastic moduli, shear area, torsion and warping constants. It is part of the hosted service."
        ),
    },
    "mechanical/G-1318": {
        "group": "steel-sections",
        "slug": "g-1318-lightest-steel-section",
        "guidance": (
            "Use this to pick the lightest rolled I or H shape for a beam or column: give the required section modulus, inertia, area or radius of gyration, and a limit on depth or width if there is one. The note names the shape and the next three. Check the chosen member with the design code afterwards. It is part of the hosted service."
        ),
    },
    "mechanical/G-1319": {
        "group": "steel-sections",
        "slug": "g-1319-equivalent-steel-section",
        "guidance": (
            "Use this when a shape is not available and you look for the nearest one of another series, such as a European section for an American W shape. The ratios show where the replacement is weaker. Check the member and the connections again with the new shape. It is part of the hosted service."
        ),
    },
    "mechanical/G-2107": {
        "group": "steel-columns",
        "slug": "g-2107-lightest-w-column",
        "guidance": (
            "Use this to pick the lightest W or HP column for an axial force and its effective lengths, or to get the strength of one named shape. Give the weak-axis length when that axis is braced. The note names the shape and the next three. For a column with bending use mechanical/G-4005. It is part of the hosted service."
        ),
    },
    "mechanical/G-3015": {
        "group": "steel-beams",
        "slug": "g-3015-lightest-w-beam",
        "guidance": (
            "Use this to pick the lightest W beam for a moment when you know the distance between lateral braces, or to check one named shape. You can add the shear, the least inertia for deflection and the greatest depth. The note names the shape and the next three. It is part of the hosted service."
        ),
    },
    "mechanical/G-1108": {
        "group": "steel-sections",
        "slug": "g-1108-steel-grade-comparison",
        "guidance": (
            "Use this to find which steel of another standard is nearest to yours, for example which American grade compares with S355 or Q355. Give the thickness, because the yield strength falls with it. The note names the grades. It compares strength only, so check toughness and weldability before you replace a steel. It is part of the hosted service."
        ),
    },
    "mechanical/G-1316": {
        "group": "steel-sections",
        "slug": "g-1316-japanese-h-sections",
        "guidance": (
            "Use this to get the dimensions and section properties of a Japanese H section, named by its real sizes, for example H400x200x8x13. Many Chinese and Korean H sections have the same sizes, but check the fillet. It is part of the hosted service."
        ),
    },
    "mechanical/G-1317": {
        "group": "steel-sections",
        "slug": "g-1317-australian-ub-uc-pfc",
        "guidance": (
            "Use this to get the dimensions and section properties of an Australian universal beam, universal column or parallel flange channel, named as in the trade, for example 310UB40.4. For British shapes use mechanical/G-1312. It is part of the hosted service."
        ),
    },
    "mechanical/G-7406": {
        "group": "steel-stainless",
        "slug": "g-7406-continuous-strength-method",
        "guidance": (
            "Use this when a stocky cross-section should be allowed to go past its plastic moment or its yield force, most of all in stainless steel. You need the elastic local buckling stress of the whole section, which mechanical/G-7108 can give. Member buckling is a separate check. It is part of the hosted service."
        ),
    },
    "mechanical/G-1302": {
        "group": "steel-sections",
        "slug": "g-1302-american-s-shapes",
        "guidance": (
            "Use this to get the dimensions and section properties of an American S shape (standard I-beam with sloped flanges), named as in the trade, for example S12X31.8. It is part of the hosted service."
        ),
    },
    "mechanical/G-1303": {
        "group": "steel-sections",
        "slug": "g-1303-american-c-channels",
        "guidance": (
            "Use this to get the dimensions, centroid and section properties of an American standard channel (C shape), named as in the trade, for example C10X15.3. It is part of the hosted service."
        ),
    },
    "mechanical/G-1304": {
        "group": "steel-sections",
        "slug": "g-1304-american-angles",
        "guidance": (
            "Use this to get the dimensions and section properties of an American angle, named as in the trade, for example L6X4X1/2, with the least radius of gyration r_z. Give the gap to get the radius of gyration of two angles back to back. It is part of the hosted service."
        ),
    },
    "mechanical/G-1305": {
        "group": "steel-sections",
        "slug": "g-1305-american-wt-tees",
        "guidance": (
            "Use this to get the dimensions and section properties of a structural tee cut from an American W shape, for example WT9X17.5 from W18X35, with the values needed for flexural-torsional buckling. It is part of the hosted service."
        ),
    },
    "mechanical/G-1313": {
        "group": "steel-sections",
        "slug": "g-1313-chinese-h-sections",
        "guidance": (
            "Use this to get the dimensions, weight and section properties of a Chinese hot-rolled H section of the series HW, HM, HN or HT, named by its real sizes, for example HN400x200x8x13. It is part of the hosted service."
        ),
    },
    "mechanical/G-1314": {
        "group": "steel-sections",
        "slug": "g-1314-chinese-beams-channels",
        "guidance": (
            "Use this to get the dimensions, weight and section properties of a Chinese hot-rolled I-beam or channel with sloped flanges, for example I20a or C20a. It is part of the hosted service."
        ),
    },
    "mechanical/G-1321": {
        "group": "steel-sections",
        "slug": "g-1321-chinese-angles",
        "guidance": (
            "Use this to get the dimensions, weight, centroid and section properties of a Chinese equal or unequal angle, for example L100x100x10. It is part of the hosted service."
        ),
    },
    "mechanical/G-1315": {
        "group": "steel-sections",
        "slug": "g-1315-chinese-hollow-sections",
        "guidance": (
            "Use this to get the weight and section properties of a Chinese square or rectangular steel tube, named by depth, width and wall, for example 200x100x6. The tubes are cold formed, so the corners are rounded. It is part of the hosted service."
        ),
    },
    "mechanical/G-8501": {
        "group": "steel-systems",
        "slug": "g-8501-expected-steel-strength",
        "guidance": (
            "Use this for the ratios R_y and R_t of American steels in seismic design, for example 1.1 for A992 or 1.3 for an A500 grade C brace. Choose the edition of AISC 341. Add an area or a plastic modulus to get the expected yield force or moment. The forces of a whole brace are in mechanical/G-8503. It is part of the hosted service."
        ),
    },
    "mechanical/G-7116": {
        "group": "steel-cold-formed",
        "slug": "g-7116-aisi-web-crippling",
        "guidance": (
            "Use this at a support or a point load of a cold-formed C-, Z-, hat, deck or built-up section without a web stiffener. Choose the load case by the distance to the member end and to the opposite load. The result is the available strength of all webs. If a moment acts there too, check both together with mechanical/G-7111. It is part of the hosted service."
        ),
    },
    "mechanical/G-7206": {
        "group": "steel-systems",
        "slug": "g-7206-gb-tapered-column",
        "guidance": (
            "Use this for the column of a portal frame that gets deeper towards the rafter. Describe the rafter up to mid-span when both of its ends are rigid. The result is the effective length factor and the in-plane check. Check the column out of its plane with mechanical/G-7207. It is part of the hosted service."
        ),
    },
    "mechanical/G-7207": {
        "group": "steel-systems",
        "slug": "g-7207-gb-tapered-lateral",
        "guidance": (
            "Use this for a tapered rafter or column between two lateral supports. Enter the plates of the section and the moments at both ends. Without axial force the beam rule is used, with axial force the column rule. If only fly braces hold the inner flange, see mechanical/G-7719. It is part of the hosted service."
        ),
    },
    "mechanical/G-7518": {
        "group": "steel-composite",
        "slug": "g-7518-sci-web-opening",
        "guidance": (
            "Use this when ducts pass through the web of a composite floor beam. Enter the moment and the shear at the opening. For a row of openings also enter their spacing and the shear between them. The check that governs tells you what to change: Vierendeel bending asks for a shorter opening, the web-post for a larger spacing. It is part of the hosted service."
        ),
    },
    "mechanical/G-8108": {
        "group": "steel-systems",
        "slug": "g-8108-sci-floor-response",
        "guidance": (
            "Use this for a regular composite floor when the project asks for a response factor, as in the United Kingdom. Find the frequency first, for example with mechanical/G-8101. Compare R with the limit for the room. If it is above, look at the number of crossings per day. It is part of the hosted service."
        ),
    },
    "mechanical/G-6104": {
        "group": "steel-joints",
        "slug": "g-6104-extended-end-plate",
        "guidance": (
            "Use this for a beam bolted to a column with an end plate that extends past the tension flange. A plate from the thickness thick_plate_thickness on suits a seismic frame. For a thinner plate enter the bolt pretension. Enter the column flange to see if it needs continuity plates. For a flush plate or for more rows see mechanical/G-6105. It is part of the hosted service."
        ),
    },
    "mechanical/G-6105": {
        "group": "steel-joints",
        "slug": "g-6105-flush-end-plate",
        "guidance": (
            "Use this for a rafter splice or a knee joint with bolts inside the flanges, or for deep built-up beams with one row outside and two or three rows inside. Start with the plate thickness. A thick plate needs smaller bolts, a thin plate needs larger bolts and their pretension. For four or eight bolts around the flange see mechanical/G-6104. It is part of the hosted service."
        ),
    },
    "mechanical/G-6108": {
        "group": "steel-joints",
        "slug": "g-6108-prequalified-seismic-joint",
        "guidance": (
            "Use this for the beam-to-column joints of a steel moment frame in a seismic area in the United States. Start in the middle of the permitted ranges of the cut, or with bolts for 1.25 M_pr. The result gives the forces for the web joint, the panel zone and the column. Check the strong column rule with mechanical/G-7723. It is part of the hosted service."
        ),
    },
    "mechanical/G-7730": {
        "group": "steel-systems",
        "slug": "g-7730-aisc-plate-shear-wall",
        "guidance": (
            "Use this for the first size of the web of a special plate shear wall. Take the web for the storey shear, then give the loads of the yielding web to the beams and columns in a frame model. A web much thicker than needed makes the columns heavy; holes in the web can help. It is part of the hosted service."
        ),
    },
    "mechanical/G-7731": {
        "group": "steel-systems",
        "slug": "g-7731-aisc-steel-tolerances",
        "guidance": (
            "Use this to judge a survey of erected steel or a delivered member, or to choose slotted holes and gaps for a façade. Choose the item first; the text says which length to enter. It is part of the hosted service."
        ),
    },
    "mechanical/G-7767": {
        "group": "steel-sections",
        "slug": "g-7767-aisc-old-steel-strength",
        "guidance": (
            "Use this when the drawings name a standard and a year, but there are no test results. Start with the year of construction; if the standard is not known, take the weakest one of that time. Tests of a few samples often give more strength, see mechanical/G-7775. It is part of the hosted service."
        ),
    },
    "mechanical/G-7768": {
        "group": "steel-beams",
        "slug": "g-7768-aisc-existing-steel-beam",
        "guidance": (
            "Use this to judge a beam of an old steel frame in an earthquake. Take the slenderness limits from mechanical/G-1407 with the expected yield stress. If lateral-torsional buckling lowers the factor m, extra bracing is usually the cheapest repair. The joints at the ends have their own limits, see mechanical/G-7771. It is part of the hosted service."
        ),
    },
    "mechanical/G-7769": {
        "group": "steel-combined",
        "slug": "g-7769-aisc-existing-steel-column",
        "guidance": (
            "Use this for the limits of a column in an old steel frame. The axial force matters most: above about half of the yield load little ductility is left. Give the factors m to mechanical/G-7776 for the check with axial force and bending. It is part of the hosted service."
        ),
    },
    "mechanical/G-7770": {
        "group": "steel-joints",
        "slug": "g-7770-aisc-existing-panel-zone",
        "guidance": (
            "Use this for the web of the column between the beam flanges. A panel zone much weaker than the beams kinks the column, and this can break old welds at the beam flanges. A doubler plate makes the panel zone stronger. The ratio of this page also goes into mechanical/G-7771. It is part of the hosted service."
        ),
    },
    "mechanical/G-7771": {
        "group": "steel-joints",
        "slug": "g-7771-aisc-existing-rigid-joint",
        "guidance": (
            "Use this for welded moment joints, first of all for those built before the Northridge earthquake of 1994. Those joints crack early in deep beams, so the limits are low. A haunch, a cover plate or a joint of AISC 358 gives much more rotation. Find the panel zone ratio with mechanical/G-7770. It is part of the hosted service."
        ),
    },
    "mechanical/G-7772": {
        "group": "steel-joints",
        "slug": "g-7772-aisc-semi-rigid-joint",
        "guidance": (
            "Use this for old joints with angles, tees or plates, and for simple shear connections. Find the part that fails first with mechanical/G-7777 and choose it here. Bending of an angle or a flange is ductile; broken rivets, bolts or welds are not. Shear connections also carry some moment and can help against collapse. It is part of the hosted service."
        ),
    },
    "mechanical/G-7773": {
        "group": "steel-systems",
        "slug": "g-7773-aisc-existing-brace",
        "guidance": (
            "Use this for the braces of an old braced frame. Very slender braces and braces with thick walls stay ductile longest; thin tube walls crack early after buckling. Check the gusset plates with mechanical/G-7779, because a gusset that cannot rotate limits the brace. It is part of the hosted service."
        ),
    },
    "mechanical/G-7774": {
        "group": "steel-systems",
        "slug": "g-7774-aisc-existing-deck-diaphragm",
        "guidance": (
            "Use this for a floor or roof of steel deck that carries earthquake forces to the frames. Find out how the deck is fastened, because the type of fastener sets the ductility. More fasteners raise the strength up to the point where the panels buckle. Check the chords and collectors separately. It is part of the hosted service."
        ),
    },
    "mechanical/G-7786": {
        "group": "steel-systems",
        "slug": "g-7786-aisc-nuclear-impact-blast",
        "guidance": (
            "Use this for steel members that must survive a missile, a pipe whip or a blast. First find the largest displacement with a dynamic analysis, then compare it with the permitted ductility here. Walls and connections must not fail before the member yields. It is part of the hosted service."
        ),
    },
    "mechanical/G-6110": {
        "group": "steel-joints",
        "slug": "g-6110-haunched-joint",
        "guidance": (
            "Use this for the haunch below a rafter at the eaves or for a haunched floor beam. Take the moments from the frame analysis at the end plate and at the end of the haunch. The result gives the forces for the haunch flange, the welds and the web of the beam. Check the bolts with the end plate method, for example mechanical/G-6106. It is part of the hosted service."
        ),
    },
    "mechanical/G-6202": {
        "group": "steel-joints",
        "slug": "g-6202-gusset-moved-work-point",
        "guidance": (
            "Use this when a smaller gusset needs a brace that does not aim at the crossing of the axes, or when the end shear of the beam is too large. Move the work point first and look at the moments in the beam and the column. For the usual case see mechanical/G-6201. It is part of the hosted service."
        ),
    },
    "mechanical/G-6209": {
        "group": "steel-joints",
        "slug": "g-6209-vertical-bracing-gusset",
        "guidance": (
            "Use this for the corner gusset of a braced frame that is welded to the beam and the column. Start with the weld length ideal_length along the beam, so that the edge has no moment. If buckling governs, a thicker gusset helps most. For a brace that does not aim at the crossing of the axes see mechanical/G-6202. It is part of the hosted service."
        ),
    },
    "mechanical/G-8214": {
        "group": "steel-beams",
        "slug": "g-8214-crane-girder-complete-check",
        "guidance": (
            "Use this for a simply supported welded crane girder with a rail on its top flange. Enter the wheels of both cranes if two can stand on one span, the larger crane first. If the top flange or the stability governs, make the top flange wider or add a surge girder. For heavy duty also enter the fatigue class from mechanical/G-8211. It is part of the hosted service."
        ),
    },
    "mechanical/V-6602": {
        "group": "vessel-supports",
        "slug": "v-6602-upending-lug-loads",
        "guidance": (
            "Use this when a column or vertical vessel is turned from horizontal to vertical with a main crane on the top lugs or trunnions and a tail crane on a tail lug: it gives the load on each at any angle, split along and across the vessel axis, and the largest values over the whole lift. The lugs, their welds and the shell still have to be checked for these loads. It is part of the hosted service."
        ),
    },
    "mechanical/W-900": {
        "group": "welds",
        "slug": "w-900-nozzle-weld-strength-paths",
        "guidance": (
            "Use this after the reinforcement areas of a pressure vessel nozzle are known, to check that the attachment welds and nozzle wall can carry the reinforcement load along every failure path of ASME VIII-1 UG-41. It is part of the hosted service."
        ),
    },
    "mechanical/P-101": {
        "group": "pipe-data",
        "slug": "p-101-steel-pipe-dimensions",
        "guidance": (
            "Use this to turn a nominal size and schedule (NPS 4 schedule 40, DN 300 XS) into the outside "
            "diameter, wall thickness, bore and mass of carbon or alloy steel pipe. For stainless schedules "
            "5S to 80S use mechanical/P-102. The wall is nominal: subtract the mill under-tolerance and "
            "corrosion allowance before a pressure or stress check."
        ),
        "formulas_latex": [
            r"\text{look-up of } D,\ t \text{ by nominal size and schedule}",
            r"d = D - 2t",
            r"m = \pi\,(D - t)\,t\,\rho",
        ],
    },
    "mechanical/P-102": {
        "group": "pipe-data",
        "slug": "p-102-stainless-pipe-dimensions",
        "guidance": (
            "Use this for stainless steel pipe ordered by schedule 5S, 10S, 40S or 80S. It returns the same "
            "quantities as mechanical/P-101; the mass uses the density you give, by default that of austenitic "
            "grades. Schedules without the S suffix are in mechanical/P-101."
        ),
        "formulas_latex": [
            r"\text{look-up of } D,\ t \text{ by nominal size and schedule}",
            r"d = D - 2t",
            r"m = \pi\,(D - t)\,t\,\rho",
        ],
    },
    "mechanical/P-103": {
        "group": "pipe-data",
        "slug": "p-103-en-pipe-dimensions",
        "guidance": (
            "Use this for European steel tube ordered by DN and wall thickness, such as DN 100 (114.3 mm) with "
            "a 3.6 mm wall. It gives the bore and mass and tells you when the wall is not in the standard "
            "series. For NPS and schedule use P-101; for any other diameter use P-105."
        ),
        "formulas_latex": [
            r"\text{look-up of } D \text{ by DN}",
            r"d = D - 2T",
            r"m = \pi\,(D - T)\,T\,\rho",
        ],
    },
    "mechanical/P-104": {
        "group": "pipe-data",
        "slug": "p-104-gb-pipe-dimensions",
        "guidance": (
            "Use this for Chinese steel pipe written as outside diameter times wall, such as 219 x 6. It gives "
            "the bore, the theoretical mass and the usual DN. The wall is not checked against the standard. "
            "For older series such as 57, 108 or 159 mm use P-105."
        ),
        "formulas_latex": [
            r"d = D - 2S",
            r"W = \pi\,(D - S)\,S\,\rho",
        ],
    },
    "mechanical/P-105": {
        "group": "pipe-data",
        "slug": "p-105-pipe-section-properties",
        "guidance": (
            "Use this when a span, support load or stress check needs the section modulus, moment of inertia "
            "or weight per metre of a pipe. Give the fluid density to include the contents and the insulation "
            "thickness and density to include insulation. Take the diameter and wall from mechanical/P-101 or "
            "P-102 when you only know the nominal size."
        ),
        "formulas_latex": [
            r"d = D - 2t",
            r"A_f = \frac{\pi d^2}{4}",
            r"A_m = \frac{\pi\,(D^2 - d^2)}{4}",
            r"I = \frac{\pi\,(D^4 - d^4)}{64}",
            r"Z = \frac{2I}{D}",
            r"r = \sqrt{I / A_m}",
            r"m = \rho_p A_m + \rho_f A_f + \rho_i\,\frac{\pi}{4}\left[(D + 2t_i)^2 - D^2\right]",
            r"w = m\,g",
        ],
    },
    "mechanical/P-106": {
        "group": "pipe-data",
        "slug": "p-106-pipe-roughness",
        "guidance": (
            "Use this to pick the absolute roughness for a friction factor calculation. Name the material; "
            "there is no default. The values are for new pipe, so raise them for old or corroded lines. For a "
            "material published as a range the upper end is returned, with the lower end as an intermediate."
        ),
        "formulas_latex": [
            r"\text{look-up of } \varepsilon \text{ by material}",
            r"\varepsilon/d = \frac{\varepsilon}{d}",
        ],
    },
    "mechanical/P-107": {
        "group": "pipe-data",
        "slug": "p-107-allowable-stress-basis",
        "guidance": (
            "Use this to get the basic allowable stress S for a wall thickness or stress check when the code "
            "table is not at hand. Pick the pipe grade, or give the strengths of a custom material. Add the yield "
            "and tensile strength at temperature when you have them. Above the creep range, and for final "
            "design, read Table A-1 of the governing code edition."
        ),
        "formulas_latex": [
            r"S = \min\!\left(\frac{S_T}{3},\ \frac{S_{Th}}{3},\ \frac{2}{3}S_y,\ f\,S_{yh}\right)",
            r"f = \tfrac{2}{3};\quad f = 0.9 \text{ for austenitic stainless steel}",
            r"\text{Grade B carbon steel: } S = \min\!\left(S,\ S_{\mathrm{tab}}(T)\right)",
        ],
    },
    "mechanical/P-108": {
        "group": "pipe-data",
        "slug": "p-108-en13480-design-stress",
        "guidance": (
            "Use this to get the EN 13480-3 design stress f of a material from the minimum proof and tensile "
            "strengths in its material standard, for use in P-206. It covers temperatures below the creep "
            "range; in the creep range the creep-rupture limit must be checked as well."
        ),
        "formulas_latex": [
            r"f = \min\!\left(\frac{R_{p0.2,t}}{1.5};\ \frac{R_m}{2.4}\right) \quad \text{(non-austenitic)}",
            r"f = \min\!\left(\frac{R_{p1.0,t}}{1.5};\ \frac{R_m}{2.4}\right) \quad "
            r"\text{(austenitic, } 30\,\% \le A < 35\,\%)",
            r"f = \max\!\left(\frac{R_{p1.0,t}}{1.5};\ \min\!\left(\frac{R_{p1.0,t}}{1.2};\ "
            r"\frac{R_{m,t}}{3}\right)\right) \quad \text{(austenitic, } A \ge 35\,\%)",
            r"f = \min\!\left(\frac{R_{p0.2,t}}{1.9};\ \frac{R_m}{3}\right) \quad \text{(cast steel)}",
        ],
    },
    "mechanical/P-124": {
        "group": "pipe-data",
        "slug": "p-124-common-gas-properties",
        "guidance": (
            "Use this for quick properties of air, nitrogen, oxygen, argon, carbon dioxide, carbon monoxide or "
            "hydrogen at low pressure, to feed Reynolds number, pressure drop and sonic velocity calculations. "
            "Pressure is absolute. For natural gas use P-401 to P-403, for steam P-123."
        ),
        "formulas_latex": [
            r"\rho = \frac{p\,M}{R\,T}",
            r"\mu = \mu_0\left(\frac{T}{T_0}\right)^{1.5}\frac{T_0 + S}{T + S}",
            r"\nu = \frac{\mu}{\rho}",
            r"c_p = \frac{k\,R}{M\,(k - 1)}",
            r"c = \sqrt{\frac{k\,R\,T}{M}}",
        ],
    },
    "mechanical/P-110": {
        "group": "pipe-data",
        "slug": "p-110-elastic-modulus-temperature",
        "guidance": (
            "Use this to get Young's modulus of a piping material at operating temperature, for thermal stress, "
            "flexibility and span calculations. Pick the material group and give the temperature. Temperatures "
            "outside the tabulated range of a material are refused, not extrapolated."
        ),
        "formulas_latex": [
            r"E(T) = E_i + (E_{i+1} - E_i)\,\frac{T - T_i}{T_{i+1} - T_i}",
            r"\text{ratio} = \frac{E(T)}{E(21\,^{\circ}\mathrm{C})}",
        ],
    },
    "mechanical/P-111": {
        "group": "pipe-data",
        "slug": "p-111-thermal-expansion-data",
        "guidance": (
            "Use this to get the thermal expansion of carbon steel, stainless steel, copper or aluminium pipe "
            "between installation and operating temperature without looking up a coefficient. It returns the "
            "expansion per metre, the mean coefficient for P-601 and P-602, and the growth of a given run."
        ),
        "formulas_latex": [
            r"e = e_0(T_{\mathrm{op}}) - e_0(T_{\mathrm{inst}})",
            r"\alpha = \frac{e}{T_{\mathrm{op}} - T_{\mathrm{inst}}}",
            r"\Delta L = e\,L",
        ],
    },
    "mechanical/P-112": {
        "group": "pipe-data",
        "slug": "p-112-line-pipe-grades",
        "guidance": (
            "Use this to look up the specified minimum yield and tensile strength of an API 5L or ISO 3183 "
            "line pipe grade before a pipeline wall thickness (P-204, P-205) or test pressure (P-229) "
            "calculation. Say whether the pipe is PSL 1 or PSL 2. The ISO grade name is given in the note."
        ),
        "formulas_latex": [
            r"\mathrm{SMYS}/\mathrm{SMTS} = \frac{\mathrm{SMYS}}{\mathrm{SMTS}}",
        ],
    },
    "mechanical/P-113": {
        "group": "pipe-data",
        "slug": "p-113-flange-pressure-rating",
        "guidance": (
            "Use this to check a carbon steel flange class against design pressure and temperature, or to find "
            "the lowest class that is adequate. Give the temperature and either the class, the design pressure "
            "or both. Only ASME B16.5 material group 1.1 (A105, WCB, LF2) is covered so far; stainless steel "
            "flanges have lower ratings."
        ),
        "formulas_latex": [
            r"P_r(T) = P_i + (P_{i+1} - P_i)\,\frac{T - T_i}{T_{i+1} - T_i}",
        ],
    },
    "mechanical/P-115": {
        "group": "pipe-data",
        "slug": "p-115-en-flange-rating",
        "guidance": (
            "Use this to check a PN designated steel flange against design pressure and temperature, or to find "
            "the lowest PN that is adequate, for the common carbon steel, 16Mo3 and austenitic stainless "
            "material groups of EN 1092-1. For ASME class flanges use mechanical/P-113."
        ),
        "formulas_latex": [
            r"PS(T) = PS_0 + (PS_1 - PS_0)\,\frac{T - T_0}{T_1 - T_0}",
        ],
    },
    "mechanical/P-117": {
        "group": "pipe-data",
        "slug": "p-117-valve-pressure-rating",
        "guidance": (
            "Use this to check a valve class against design pressure and temperature, or to find the lowest "
            "standard class that is adequate, for carbon steel, 2¼Cr-1Mo, 304 and 316 stainless bodies. It is "
            "the body rating; the seat, packing and trim of the actual valve can limit it further."
        ),
        "formulas_latex": [
            r"p_r(T) = p_0 + (p_1 - p_0)\,\frac{T - T_0}{T_1 - T_0}",
        ],
    },
    "mechanical/P-118": {
        "group": "pipe-data",
        "slug": "p-118-buttweld-fitting-dimensions",
        "guidance": (
            "Use this for the centre-to-end dimension of a butt-welding elbow or tee, or the length of a reducer "
            "or cap, when laying out pipework or working out cut lengths. Dimensions are the same for every "
            "schedule."
        ),
        "formulas_latex": [
            r"R = A",
        ],
    },
    "mechanical/P-119": {
        "group": "pipe-data",
        "slug": "p-119-flange-bolt-dimensions",
        "guidance": (
            "Use this to look up the outside diameter, bolt circle, number and size of bolts and bolt hole of "
            "an ASME B16.5 flange, for layout, bolt load and gasket calculations. Give the class and the "
            "nominal size."
        ),
        "formulas_latex": [
            r"d_h = d_b + \tfrac{1}{8}\,\text{in}",
            r"p = \frac{\pi C}{n}",
        ],
    },
    "mechanical/P-120": {
        "group": "pipe-data",
        "slug": "p-120-copper-tube-gauges",
        "guidance": (
            "Use this to look up the diameter and wall of copper water tube Types K, L and M, or the wall "
            "thickness behind a BWG or SWG gauge number on an instrument or heat exchanger tube. The result "
            "feeds flow and pressure calculations."
        ),
        "formulas_latex": [
            r"d = D - 2 t",
            r"A = \frac{\pi d^2}{4}",
        ],
    },
    "mechanical/P-121": {
        "group": "pipe-data",
        "slug": "p-121-plastic-pipe-sdr",
        "guidance": (
            "Use this for polyethylene, PVC and other thermoplastic pressure pipe sold by outside diameter and "
            "SDR: it gives the wall, the bore for hydraulic calculations and the pressure class at 20 °C. "
            "Take MRS from the material designation and the design coefficient from the product standard for "
            "the fluid; derate for temperature separately."
        ),
        "formulas_latex": [
            r"e_n = \frac{d_n}{SDR},\quad d_i = d_n - 2\,e_n",
            r"S = \frac{SDR - 1}{2}",
            r"\sigma_s = \frac{MRS}{C}",
            r"PN = \frac{10\,\sigma_s}{S} = \frac{20\,MRS}{C\,(SDR - 1)}",
        ],
    },
    "mechanical/P-122": {
        "group": "pipe-data",
        "slug": "p-122-water-properties",
        "guidance": (
            "Use this to get the density and viscosity of water for a pressure-drop calculation, or its vapour "
            "pressure for an NPSH check, at a temperature from 0 to 150 °C. It is for liquid water near "
            "atmospheric or saturation pressure; it does not cover steam, sea water or glycol mixtures."
        ),
        "formulas_latex": [
            r"\rho = \frac{a_0 + a_1 t + a_2 t^2 + a_3 t^3 + a_4 t^4 + a_5 t^5}{1 + b\,t}",
            r"\log_{10}\frac{\mu}{\mu_{20}} = \frac{20 - t}{t + 96}\left[1.2378 - 1.303\times10^{-3}(20 - t) + "
            r"3.06\times10^{-6}(20 - t)^2 + 2.55\times10^{-8}(20 - t)^3\right]",
            r"\nu = \frac{\mu}{\rho}",
            r"p_v = \left[\frac{2C}{-B + \sqrt{B^2 - 4AC}}\right]^4\ \text{MPa}",
        ],
    },
    "mechanical/P-301": {
        "group": "liquid-flow",
        "slug": "p-301-reynolds-number",
        "guidance": (
            "Use this to find the Reynolds number and whether pipe flow is laminar or turbulent before choosing a "
            "friction formula. Give the kinematic viscosity, or the dynamic viscosity together with the density. "
            "Between 2000 and 4000 the regime is uncertain and a warning is returned."
        ),
        "formulas_latex": [
            r"Re = \frac{\rho\,v\,d}{\mu} = \frac{v\,d}{\nu}",
            r"\text{laminar: } Re < 2000;\quad \text{critical zone: } 2000 \le Re \le 4000;\quad "
            r"\text{turbulent: } Re > 4000",
        ],
    },
    "mechanical/P-302": {
        "group": "liquid-flow",
        "slug": "p-302-flow-velocity-diameter",
        "guidance": (
            "Use this to convert between flow rate, velocity and pipe bore. Give exactly two of the three and "
            "the third is returned. The flow can be a volume flow or a mass flow with the density. A bore "
            "solved for is exact; round up to a standard size with mechanical/P-101."
        ),
        "formulas_latex": [
            r"A = \frac{\pi d^2}{4}",
            r"Q = v\,A",
            r"\dot m = \rho\,Q",
            r"d = \sqrt{\frac{4Q}{\pi v}}",
        ],
    },
    "mechanical/P-303": {
        "group": "liquid-flow",
        "slug": "p-303-friction-factor",
        "guidance": (
            "Use this for the Darcy friction factor from the Reynolds number and relative roughness. The default "
            "is the Colebrook equation; choose an explicit formula only to match another calculation. The result "
            "is the Darcy factor, four times the Fanning factor: check which one your pressure-drop formula uses."
        ),
        "formulas_latex": [
            r"f = \frac{64}{Re} \quad (Re < 2000)",
            r"\frac{1}{\sqrt f} = -2\log_{10}\!\left(\frac{\varepsilon}{3.7\,d} + \frac{2.51}{Re\sqrt f}\right)",
            r"f = 8\left[\left(\frac{8}{Re}\right)^{12} + (A + B)^{-3/2}\right]^{1/12},\ "
            r"A = \left[2.457\ln\frac{1}{(7/Re)^{0.9} + 0.27\,\varepsilon/d}\right]^{16},\ "
            r"B = \left(\frac{37530}{Re}\right)^{16}",
            r"f = \frac{0.25}{\left[\log_{10}\!\left(\frac{\varepsilon}{3.7\,d} + \frac{5.74}{Re^{0.9}}\right)\right]^2}",
            r"\frac{1}{\sqrt f} = -1.8\log_{10}\!\left[\left(\frac{\varepsilon}{3.7\,d}\right)^{1.11} + "
            r"\frac{6.9}{Re}\right]",
            r"f = \left[A - \frac{(B - A)^2}{C - 2B + A}\right]^{-2},\ "
            r"A = -2\log_{10}\!\left(\frac{\varepsilon}{3.7\,d} + \frac{12}{Re}\right),\ "
            r"B = -2\log_{10}\!\left(\frac{\varepsilon}{3.7\,d} + \frac{2.51A}{Re}\right),\ "
            r"C = -2\log_{10}\!\left(\frac{\varepsilon}{3.7\,d} + \frac{2.51B}{Re}\right)",
            r"f_F = \frac{f}{4}",
        ],
    },
    "mechanical/P-304": {
        "group": "liquid-flow",
        "slug": "p-304-darcy-weisbach-pressure-drop",
        "guidance": (
            "Use this for the friction pressure drop of a liquid in a straight pipe when you know the flow. It "
            "works out the velocity, Reynolds number and friction factor itself. Roughness, density and viscosity "
            "must be given; there are no defaults. For fittings and elevation use mechanical/P-320."
        ),
        "formulas_latex": [
            r"v = \frac{4Q}{\pi d^2}",
            r"Re = \frac{\rho\,v\,d}{\mu}",
            r"f = \frac{64}{Re}\ (Re < 2000),\ \text{else } f(Re,\ \varepsilon/d)",
            r"\Delta p = f\,\frac{L}{d}\,\frac{\rho v^2}{2}",
            r"h_f = \frac{\Delta p}{\rho g}",
        ],
    },
    "mechanical/P-305": {
        "group": "liquid-flow",
        "slug": "p-305-flow-from-pressure-drop",
        "guidance": (
            "Use this when the pressure drop is fixed (a head tank, a pump at a known duty, an allowable loss) "
            "and you need the flow a pipe will pass. The pressure drop must be the friction part in straight "
            "pipe only. No iteration is involved, so the answer is exact for the Colebrook equation."
        ),
        "formulas_latex": [
            r"v = \frac{\Delta p\,d^2}{32\,\mu L} \quad (\text{laminar})",
            r"v\sqrt f = \sqrt{\frac{2\,\Delta p\,d}{\rho L}}",
            r"v = -2\sqrt{\frac{2\,\Delta p\,d}{\rho L}}\,\log_{10}\!\left(\frac{\varepsilon}{3.7\,d} + "
            r"\frac{2.51\,\mu}{\rho\,d\sqrt{2\,\Delta p\,d/(\rho L)}}\right)",
            r"Q = \frac{\pi d^2}{4}\,v",
        ],
    },
    "mechanical/P-306": {
        "group": "liquid-flow",
        "slug": "p-306-diameter-for-pressure-drop",
        "guidance": (
            "Use this to size a line: it returns the smallest bore that passes the flow within the allowable "
            "friction pressure drop. The result is an exact bore, not a pipe size, so pick the next standard "
            "size above it (mechanical/P-101) and confirm with mechanical/P-304. Check the velocity against the "
            "limits for the service."
        ),
        "formulas_latex": [
            r"\Delta p(d) = f\,\frac{L}{d}\,\frac{\rho v^2}{2},\quad v = \frac{4Q}{\pi d^2}",
            r"f = \frac{64}{Re}\ (Re < 2000),\ \text{else}\ \frac{1}{\sqrt f} = "
            r"-2\log_{10}\!\left(\frac{\varepsilon}{3.7\,d} + \frac{2.51}{Re\sqrt f}\right)",
            r"\Delta p(d) = \Delta p_{allow}",
        ],
    },
    "mechanical/P-307": {
        "group": "liquid-flow",
        "slug": "p-307-hazen-williams",
        "guidance": (
            "Use this for water mains, irrigation and fire sprinkler piping where the Hazen-Williams formula is "
            "the convention. Give the C factor, or the pipe material for a typical value. It is valid for water "
            "near room temperature only; for anything else use mechanical/P-304."
        ),
        "formulas_latex": [
            r"v = \frac{4Q}{\pi d^2}",
            r"v = 0.849\,C\left(\frac{d}{4}\right)^{0.63} S^{0.54}",
            r"h_f = S\,L = L\left[\frac{v}{0.849\,C\,(d/4)^{0.63}}\right]^{1/0.54}",
            r"\Delta p = \rho\,g\,h_f",
        ],
    },
    "mechanical/P-318": {
        "group": "liquid-flow",
        "slug": "p-318-venturi-nozzle-meter",
        "guidance": (
            "Use this to work out the liquid flow through a venturi tube or flow nozzle from its measured "
            "differential pressure, or to check the differential a given flow will produce. Pick the meter "
            "type that matches the device; for a square-edged orifice plate use mechanical/P-317."
        ),
        "formulas_latex": [
            r"q_m = \frac{C}{\sqrt{1 - \beta^4}}\,\frac{\pi}{4}\,d^2\sqrt{2\,\Delta p\,\rho},\quad \beta = \frac{d}{D}",
            r"C = 0.9900 - 0.2262\,\beta^{4.1} - \left(0.00175\,\beta^2 - 0.0033\,\beta^{4.15}\right)\left(\frac{10^6}{Re_D}\right)^{1.15}",
            r"C = 0.9965 - 0.00653\,\beta^{0.5}\left(\frac{10^6}{Re_D}\right)^{0.5}",
            r"C = 0.9858 - 0.196\,\beta^{4.5}",
            r"C = 0.984,\ 0.995,\ 0.985",
            r"\Delta\varpi = \Delta p\,\frac{\sqrt{1 - \beta^4(1 - C^2)} - C\,\beta^2}{\sqrt{1 - \beta^4(1 - C^2)} + C\,\beta^2}",
        ],
    },
    "mechanical/P-320": {
        "group": "liquid-flow",
        "slug": "p-320-line-pressure-drop",
        "guidance": (
            "Use this for the pressure a pump or upstream vessel must supply to push a liquid through one line: "
            "pipe friction, fittings and the height difference together. Add up the K values of the fittings "
            "first and include K = 1 for discharge into a tank. Elevation is the outlet height minus the inlet "
            "height. For a line with several pipe sizes run each size separately."
        ),
        "formulas_latex": [
            r"v = \frac{4Q}{\pi d^2}",
            r"\Delta p_f = f\,\frac{L}{d}\,\frac{\rho v^2}{2}",
            r"\Delta p_K = \Sigma K\,\frac{\rho v^2}{2}",
            r"\Delta p_z = \rho\,g\,\Delta z",
            r"\Delta p = \Delta p_f + \Delta p_K + \Delta p_z",
            r"H = \frac{\Delta p}{\rho g}",
        ],
    },
    "mechanical/P-125": {
        "group": "pipe-data",
        "slug": "p-125-viscosity-density-conversion",
        "guidance": (
            "Use this to turn the viscosity and density figures on a data sheet into the units a pressure "
            "drop calculation needs: centipoise, centistokes, Saybolt seconds, specific gravity or API "
            "gravity. Give one viscosity form and one density form."
        ),
        "formulas_latex": [
            r"\nu = \frac{\mu}{\rho}",
            r"\mathrm{SG} = \frac{\rho}{\rho_w}",
            r"{}^{\circ}\mathrm{API} = \frac{141.5}{\mathrm{SG}} - 131.5",
            r"\mathrm{SUS}_{100} = 4.6324\,\nu + \frac{1 + 0.03264\,\nu}"
            r"{(3930.2 + 262.7\,\nu + 23.97\,\nu^2 + 1.646\,\nu^3)\times 10^{-5}}",
            r"\mathrm{SUS}_t = \left(1 + 0.000061\,(t - 100)\right)\mathrm{SUS}_{100}",
        ],
    },
    "mechanical/P-127": {
        "group": "pipe-data",
        "slug": "p-127-insulation-thermal-conductivity",
        "guidance": (
            "Use this to get the thermal conductivity of an insulation material at its mean temperature "
            "before a heat loss or thickness calculation (P-802 to P-805). Give the mean temperature, or the "
            "two surface temperatures. The values are specification-level; use the maker's curve for a final "
            "design."
        ),
        "formulas_latex": [
            r"T_m = \frac{T_1 + T_2}{2}",
            r"\lambda = \lambda_i + (\lambda_{i+1} - \lambda_i)\,\frac{T_m - T_i}{T_{i+1} - T_i}",
        ],
    },
    "mechanical/P-128": {
        "group": "pipe-data",
        "slug": "p-128-fitting-resistance-data",
        "guidance": (
            "Use this to look up the published resistance data of an elbow, tee or valve: the Crane equivalent "
            "length in diameters and the 2-K and 3-K coefficients. To get a resistance coefficient K for a "
            "given size and Reynolds number go straight to mechanical/P-309 (Crane) or P-310 (2-K, 3-K), which "
            "read this table themselves."
        ),
        "formulas_latex": [
            r"\text{look-up of } n,\ (K_1, K_\infty) \text{ and } (K_1, K_i, K_d) \text{ by fitting}",
            r"K = n\,f_T",
            r"K = \frac{K_1}{Re} + K_\infty\left(1 + \frac{1}{d_{in}}\right)",
            r"K = \frac{K_1}{Re} + K_i\left(1 + \frac{K_d}{D_n^{0.3}}\right)",
        ],
    },
    "mechanical/P-309": {
        "group": "liquid-flow",
        "slug": "p-309-fitting-k-crane",
        "guidance": (
            "Use this for the K of fittings and open valves in ordinary turbulent flow, the Crane way. Name the "
            "fitting or give its L/D, with the pipe bore and the number of fittings. Add the K values of all "
            "fittings in a line and pass the sum to mechanical/P-320. For viscous or laminar flow use "
            "mechanical/P-310 instead."
        ),
        "formulas_latex": [
            r"f_T = \frac{0.25}{\left[\log_{10}\!\left(\frac{\varepsilon}{3.7\,d}\right)\right]^2},\quad "
            r"\varepsilon = 0.046\ \text{mm}",
            r"K = N\,n\,f_T",
            r"L_e = N\,n\,d",
        ],
    },
    "mechanical/P-310": {
        "group": "liquid-flow",
        "slug": "p-310-fitting-2k-3k",
        "guidance": (
            "Use this for the K of fittings and open valves when the Reynolds number is low (viscous liquids, "
            "laminar flow) or the pipe is large, where a constant K is wrong. Choose the method explicitly: "
            "hooper_2k needs the inside diameter, darby_3k the nominal size in inches. Pass the result to "
            "mechanical/P-320."
        ),
        "formulas_latex": [
            r"K = N\left[\frac{K_1}{Re} + K_i\left(1 + \frac{1}{d_{in}}\right)\right]",
            r"K = N\left[\frac{K_1}{Re} + K_i\left(1 + \frac{K_d}{D_n^{0.3}}\right)\right]",
        ],
    },
    "mechanical/P-311": {
        "group": "liquid-flow",
        "slug": "p-311-enlargement-contraction-losses",
        "guidance": (
            "Use this for the loss at a reducer, a sudden change of bore, a pipe entrance from a tank or an "
            "exit into one. For size changes give the smaller and larger bore; the direction of flow is set by "
            "the kind. Use k_small with the velocity in the smaller pipe and k_large with the velocity in the "
            "larger pipe, never both."
        ),
        "formulas_latex": [
            r"\beta = \frac{d_1}{d_2}",
            r"K_1 = (1 - \beta^2)^2",
            r"K_1 = 2.6\,\sin\frac{\theta}{2}\,(1 - \beta^2)^2 \quad (\theta \le 45^\circ)",
            r"K_1 = 0.5\,(1 - \beta^2)",
            r"K_1 = 0.8\,\sin\frac{\theta}{2}\,(1 - \beta^2) \quad (\theta \le 45^\circ)",
            r"K_1 = 0.5\sqrt{\sin\frac{\theta}{2}}\,(1 - \beta^2) \quad (\theta > 45^\circ)",
            r"K_2 = \frac{K_1}{\beta^4}",
            r"K = 0.5,\ 0.78,\ 0.04 \ (\text{entrances});\quad K = 1 \ (\text{exit})",
        ],
    },
    "mechanical/P-312": {
        "group": "liquid-flow",
        "slug": "p-312-pipe-bend-resistance",
        "guidance": (
            "Use this for the loss in a pipe bend whose radius or angle is not one of the standard fittings: "
            "3D or 5D bends, 30° or 60° bends, return bends, coils, or a single mitre cut. For standard elbows "
            "P-309 is quicker; for laminar flow use P-310."
        ),
        "formulas_latex": [
            r"K_{90} = N(r/d)\,f_T",
            r"K = \left(\frac{\alpha}{90^\circ} - 1\right)\left(0.25\,\pi\,f_T\,\frac{r}{d} + 0.5\,K_{90}\right) "
            r"+ K_{90}",
            r"K_\mathrm{mitre} = N(\alpha)\,f_T",
            r"f_T = \frac{0.25}{\left[\log_{10}\!\left(\frac{\varepsilon}{3.7\,d}\right)\right]^2}, \qquad "
            r"\varepsilon = 0.046\ \text{mm}",
            r"L_e = \frac{K}{f_T}\,d",
        ],
    },
    "mechanical/P-313": {
        "group": "liquid-flow",
        "slug": "p-313-tee-flow-split",
        "guidance": (
            "Use this when flow divides or combines in a tee or lateral and the split matters: headers, "
            "manifolds, bypasses, mixing junctions. It gives separate coefficients for the branch path and the "
            "run path, both on the velocity of the combined flow. When all the flow turns into the branch or "
            "passes straight through, the fixed tee values in P-309 are enough."
        ),
        "formulas_latex": [
            r"q = \frac{Q_{br}}{Q_{br} + Q_{run}}, \qquad \beta^2 = \left(\frac{d_{br}}{d_{run}}\right)^2",
            r"\text{converging: } K_{br} = C\left[1 + \left(\frac{q}{\beta^2}\right)^2 - 2\,(1 - q)^2 - "
            r"2\cos\theta\,\frac{q^2}{\beta^2}\right]",
            r"\text{converging: } K_{run} = 1.55\,q - q^2 \ (90^\circ), \qquad K_{run} = 1 - (1 - q)^2 - "
            r"2\cos\theta\,\frac{q^2}{\beta^2} \ \text{(wye)}",
            r"\text{diverging: } K_{br} = G\left[1 + H\left(\frac{q}{\beta^2}\right)^2 - "
            r"J\,\frac{q}{\beta^2}\cos\theta\right]",
            r"\text{diverging: } K_{run} = M\,q^2",
            r"\Delta p = K\,\frac{\rho\,v_c^2}{2}",
        ],
    },
    "mechanical/P-314": {
        "group": "liquid-flow",
        "slug": "p-314-valve-cv-kv",
        "guidance": (
            "Use this when a valve maker gives Cv or Kv and you need the other, the equivalent K for a "
            "pressure-drop calculation, or the liquid flow for a pressure drop (or the reverse). Give exactly "
            "one coefficient. It does not size control valves: there is no choked-flow or cavitation check."
        ),
        "formulas_latex": [
            r"C_v = 1.156\,K_v",
            r"K = \frac{2\times10^{5}\,(3600\,\pi/4)^2\,d^4}{1000\,K_v^2} \approx 1.599\times10^{9}\,\frac{d^4}{K_v^2}",
            r"Q = K_v\sqrt{\frac{\Delta p / 1\,\text{bar}}{\rho / 1000\,\text{kg/m}^3}}",
            r"\Delta p = \left(\frac{Q}{K_v}\right)^2 \frac{\rho}{1000\,\text{kg/m}^3}\cdot 1\,\text{bar}",
        ],
    },
    "mechanical/P-123": {
        "group": "pipe-data",
        "slug": "p-123-steam-properties-if97",
        "guidance": (
            "Use this as a steam table. Give pressure and temperature for water or superheated steam, or "
            "just one of them for saturated steam and condensate, with a dryness fraction for wet steam. "
            "Pressures are absolute."
        ),
        "formulas_latex": [
            r"\frac{g}{R T} = \gamma(\pi, \tau)",
            r"v = \frac{R T}{p}\,\pi\,\gamma_\pi",
            r"h = R T\,\tau\,\gamma_\tau",
            r"s = R\,(\tau\,\gamma_\tau - \gamma)",
            r"c_p = -R\,\tau^2\,\gamma_{\tau\tau}",
            r"h = h_f + x\,h_{fg}",
        ],
    },
    "mechanical/P-126": {
        "group": "pressure-design",
        "slug": "p-126-b313-design-factors",
        "guidance": (
            "Use this to get the three factors that the ASME B31.3 wall thickness equations need: the quality "
            "factor E from how the pipe was made, the weld joint strength reduction factor W and the coefficient "
            "Y from the design temperature and the weld material group. Feed the results into P-201, P-202, P-211 and P-217. The allowable "
            "stress S itself is not included; take it from the code's stress tables."
        ),
        "formulas_latex": [
            r"E = E(\text{pipe type})",
            r"W = W(\text{weld material group},\,T)",
            r"W = 1 \ (T \le 510\,^\circ\mathrm{C});\quad W = 1 - 0.5\,\frac{T - 510}{815 - 510} \ (510 < T \le 815\,^\circ\mathrm{C},\ \text{other})",
            r"Y = Y(\text{material},\,T)",
        ],
    },
    "mechanical/P-201": {
        "group": "pressure-design",
        "slug": "p-201-b313-wall-thickness",
        "guidance": (
            "Use this to size the wall of straight process pipe for internal pressure to ASME B31.3. Give the "
            "design pressure, outside diameter, allowable stress at design temperature, quality factor and the "
            "sum of corrosion, erosion and thread or groove allowances. Give nominal_size as well to have the "
            "lightest schedule that is thick enough picked from the pipe table. It does not cover external "
            "pressure, and it refuses walls of D/6 or more."
        ),
        "formulas_latex": [
            r"t = \frac{P\,D}{2\,(S\,E\,W + P\,Y)}",
            r"t_m = t + c",
            r"T_{\min} = \frac{t_m}{1 - u}",
        ],
    },
    "mechanical/P-202": {
        "group": "pressure-design",
        "slug": "p-202-b313-allowable-pressure",
        "guidance": (
            "Use this for the reverse of P-201: the highest internal pressure an existing pipe wall allows under "
            "ASME B31.3, after taking off the mill under-tolerance and the corrosion allowance. Typical uses are "
            "re-rating a line and checking a pipe class against a new design condition. Flanges and other "
            "components may limit the line to a lower pressure."
        ),
        "formulas_latex": [
            r"t = T\,(1 - u) - c",
            r"P = \frac{2\,S\,E\,W\,t}{D - 2\,t\,Y}",
        ],
    },
    "mechanical/P-206": {
        "group": "pressure-design",
        "slug": "p-206-en13480-wall-thickness",
        "guidance": (
            "Use this for the wall thickness of straight pipe designed to EN 13480-3 (European industrial "
            "piping, PED). You need the design stress f and the joint coefficient z. For ASME B31.3 use P-201, "
            "for the Chinese codes P-207."
        ),
        "formulas_latex": [
            r"e = \frac{p_c\,D_o}{2\,f\,z + p_c} \quad (D_o/D_i \le 1.7)",
            r"e = \frac{D_o}{2}\left(1 - \sqrt{\frac{f\,z - p_c}{f\,z + p_c}}\right) \quad (D_o/D_i > 1.7)",
            r"e_{min} = e + c_0 + c_2",
            r"e_{ord} = \frac{e_{min}}{1 - c_1/e_{ord}}",
        ],
    },
    "mechanical/P-207": {
        "group": "pressure-design",
        "slug": "p-207-gb-wall-thickness",
        "guidance": (
            "Use this for the wall thickness of straight pipe designed to GB/T 20801.3 or GB 50316 (Chinese "
            "industrial piping). The equation has the same form as ASME B31.3 (P-201); the inputs and the "
            "calculated, design and nominal thickness follow the Chinese terms."
        ),
        "formulas_latex": [
            r"t = \frac{P\,D}{2\,(S\,\Phi\,W + P\,Y)}",
            r"t_d = t + C",
            r"t_n \ge \frac{t_d}{1 - u}",
        ],
    },
    "mechanical/P-233": {
        "group": "pressure-design",
        "slug": "p-233-plastic-pipe-rating",
        "guidance": (
            "Use this to rate PE, PVC, PP or other thermoplastic pipe from its SDR, or to see which SDR a "
            "pressure needs. Choose mrs for ISO and EN pipe (PE100, PE80, PN ratings) and hdb for pipe to "
            "ASTM and AWWA standards. Take the temperature factor from the pipe standard for service above "
            "20 °C."
        ),
        "formulas_latex": [
            r"\sigma_s = \frac{MRS}{C} \quad \text{or} \quad \sigma_s = HDB \cdot DF",
            r"p = \frac{2\,\sigma_s\,f_T}{SDR - 1}",
            r"e_{min} = \frac{D}{SDR}",
        ],
    },
    "mechanical/P-208": {
        "group": "pressure-design",
        "slug": "p-208-barlow-formula",
        "guidance": (
            "Use this for a quick hoop stress from pressure, or the pressure that brings the wall to a given "
            "stress: yield strength for a yield pressure, tensile strength for a burst estimate. Give either "
            "pressure or stress. It uses the outside diameter and no code factors; for a code wall thickness use "
            "P-201, and for thick walls use P-209."
        ),
        "formulas_latex": [
            r"\sigma = \frac{P\,D}{2\,t}",
            r"P = \frac{2\,\sigma\,t}{D}",
        ],
    },
    "mechanical/P-209": {
        "group": "pressure-design",
        "slug": "p-209-lame-thick-cylinder",
        "guidance": (
            "Use this when the wall is too thick for the thin-wall formulas (roughly D/t below 10, or t at or "
            "above D/6): high-pressure tubing, hydraulic cylinders, heavy-wall pipe. It gives the elastic hoop, "
            "radial and axial stresses at the bore and the outside surface and the equivalent stress. It is "
            "elastic only: no autofrettage, no plastic collapse, no thermal stress."
        ),
        "formulas_latex": [
            r"A = \frac{p_i\,r_i^2 - p_o\,r_o^2}{r_o^2 - r_i^2}",
            r"B = \frac{(p_i - p_o)\,r_i^2\,r_o^2}{r_o^2 - r_i^2}",
            r"\sigma_\theta(r) = A + \frac{B}{r^2}",
            r"\sigma_r(r) = A - \frac{B}{r^2}",
            r"\sigma_z = A \ (\text{closed ends}),\quad 0 \ (\text{open ends}),\quad 2\,\nu\,A \ (\text{plane strain})",
            r"\sigma_e = \sqrt{\tfrac{1}{2}\left[(\sigma_\theta - \sigma_r)^2 + (\sigma_r - \sigma_z)^2 + (\sigma_z - \sigma_\theta)^2\right]}",
        ],
    },
    "mechanical/P-210": {
        "group": "pressure-design",
        "slug": "p-210-high-pressure-wall-thickness",
        "guidance": (
            "Use this when the owner has designated the piping as high pressure fluid service under Chapter IX "
            "of ASME B31.3, typically above Class 2500 pressures. It gives the required wall and, for a chosen "
            "pipe or tube, the allowable pressure. For ordinary process piping use mechanical/P-201."
        ),
        "formulas_latex": [
            r"t = \frac{D - 2 c_o}{2}\left[1 - \exp\!\left(-\frac{F P}{S}\right)\right]",
            r"t_m = t + c_i + c_o",
            r"P_a = \frac{S}{F}\,\ln\frac{D - 2 c_o}{D - 2\,(T_{min} - c_i)}",
            r"T_{min} = T\,(1 - u)",
        ],
    },
    "mechanical/P-211": {
        "group": "pressure-design",
        "slug": "p-211-b313-bend-thickness",
        "guidance": (
            "Use this for the wall a pipe bend or elbow needs after bending, to ASME B31.3. The inside of the "
            "bend (intrados) needs more wall than straight pipe and the outside (extrados) less. Compare the "
            "results with the thickness left after bending, since bending thins the extrados. Mitre bends are "
            "not covered."
        ),
        "formulas_latex": [
            r"I_i = \frac{4\,(R_1/D) - 1}{4\,(R_1/D) - 2}",
            r"I_e = \frac{4\,(R_1/D) + 1}{4\,(R_1/D) + 2}",
            r"t = \frac{P\,D}{2\,(S\,E\,W/I + P\,Y)}",
            r"t_m = t + c",
        ],
    },
    "mechanical/P-217": {
        "group": "pressure-design",
        "slug": "p-217-b313-blank-thickness",
        "guidance": (
            "Use this for the thickness of a permanent blank, spade or the solid half of a spectacle blind "
            "clamped between flanges, to ASME B31.3. Give the inside diameter of the gasket for raised or flat "
            "face flanges, or the gasket pitch diameter for ring joint flanges. A blank is wetted on both sides "
            "in some services; put the allowance for both sides into c."
        ),
        "formulas_latex": [
            r"t = d_g\,\sqrt{\frac{3\,P}{16\,S\,E\,W}}",
            r"t_m = t + c",
        ],
    },
    "mechanical/P-218": {
        "group": "pressure-design",
        "slug": "p-218-flat-cover-thickness",
        "guidance": (
            "Use this for a flat welded end plate on a pipe or header, or for a bolted flat cover that is not a "
            "standard blind flange. Read the factor C from the code figure for the actual attachment detail. "
            "For a bolted cover run it with the operating bolt load and again with the gasket seating load."
        ),
        "formulas_latex": [
            r"t = d\,\sqrt{\frac{C\,P}{S\,E}}",
            r"t = d\,\sqrt{\frac{C\,P}{S\,E} + \frac{1.9\,W\,h_G}{S\,E\,d^3}}",
            r"t_m = t + c",
        ],
    },
    "mechanical/P-219": {
        "group": "pressure-design",
        "slug": "p-219-head-reducer-thickness",
        "guidance": (
            "Use this for a fabricated end cap or a rolled conical reducer that is not a standard butt-welding "
            "fitting. Choose the shape, give inside dimensions and the piping allowable stress. For a reducer "
            "the junctions with the pipe at both ends still need their own check."
        ),
        "formulas_latex": [
            r"t = \frac{P\,D}{2\,S\,E - 0.2\,P}",
            r"t = \frac{P\,L\,M}{2\,S\,E - 0.2\,P},\quad M = \frac{3 + \sqrt{L/r}}{4}",
            r"t = \frac{P\,D/2}{2\,S\,E - 0.2\,P}",
            r"t = \frac{P\,D}{2\cos\alpha\,(S\,E - 0.6\,P)}",
            r"t_m = t + c",
        ],
    },
    "mechanical/P-220": {
        "group": "pressure-design",
        "slug": "p-220-external-pressure-buckling",
        "guidance": (
            "Use this to judge whether a thin-walled pipe or duct can stand vacuum or external pressure: large "
            "low-pressure lines, jacketed pipe, lines that can be steamed out and then cool. It gives the "
            "elastic collapse pressure, the effect of stiffener spacing and of ovality. For code design use "
            "the external pressure rules of the governing code; this is the physics behind them."
        ),
        "formulas_latex": [
            r"p_{cr} = \frac{E}{4\,(1 - \nu^2)}\left(\frac{t}{R}\right)^3",
            r"p = \frac{E\,t/R}{n^2 - 1 + Z^2/2}\left(\frac{1}{(n^2/Z^2 + 1)^2} + \frac{t^2}{12\,R^2\,(1 - \nu^2)}\,(n^2 - 1 + Z^2)^2\right),\quad Z = \frac{\pi R}{L}",
            r"p_y^2 - \left(\sigma_y\,\frac{t}{R} + \left(1 + 3\,\frac{R}{t}\,O\right)p_{cr}\right)p_y + \sigma_y\,\frac{t}{R}\,p_{cr} = 0",
            r"p_{allow} = \frac{\min(p_{cr},\,p_y)}{SF}",
        ],
    },
    "mechanical/P-228": {
        "group": "pressure-design",
        "slug": "p-228-pneumatic-test-energy",
        "guidance": (
            "Use this when a line or vessel is to be tested with air or nitrogen instead of water: it gives "
            "the energy stored in the gas, its TNT equivalent and the distances to keep people back. Split the "
            "system into smaller test sections if the energy is high. The site procedure and the governing "
            "code decide the actual exclusion zone."
        ),
        "formulas_latex": [
            r"E = \frac{1}{k - 1}\,p_{at}\,V\left(1 - \left(\frac{p_a}{p_{at}}\right)^{(k - 1)/k}\right)",
            r"\mathrm{TNT} = \frac{E}{4.26692\ \mathrm{MJ/kg}}",
            r"R = R_{scaled}\,\mathrm{TNT}^{1/3}",
            r"V = \frac{\pi}{4}\,d^2\cdot 8\,d \quad \text{(piping, single failure)}",
        ],
    },
    "mechanical/P-230": {
        "group": "pressure-design",
        "slug": "p-230-test-pressure-temperature",
        "guidance": (
            "Use this during the hold period of a hydrostatic test, to tell a pressure change caused by "
            "temperature from one that points to a leak. Give the pipe size, the test liquid properties and "
            "the temperature change; add the pressure change you measured and the section volume to see "
            "what volume of liquid the unexplained part corresponds to."
        ),
        "formulas_latex": [
            r"\Delta p_T = \frac{(\beta - k_\alpha\,\alpha)\,\Delta T}{\frac{1}{K} + \frac{c\,d}{E\,e}}",
            r"\Delta p_x = \Delta p_{obs} - \Delta p_T",
            r"\Delta V_x = -V\,\Delta p_x\left(\frac{1}{K} + \frac{c\,d}{E\,e}\right)",
            r"u_p = \left|\frac{dp}{dT}\right| u_T",
        ],
    },
    "mechanical/P-231": {
        "group": "pressure-design",
        "slug": "p-231-fill-pressurizing-volume",
        "guidance": (
            "Use this when planning a hydrostatic test: how much water fills the line, and how much more the "
            "test pump must add to reach test pressure. The litres per bar also show how a small leak or a "
            "temperature change will move the gauge. If the measured volume is well above the calculated one, "
            "air is trapped in the line."
        ),
        "formulas_latex": [
            r"V = \frac{\pi}{4}\,d^2\,L",
            r"\Delta V = V\,\Delta p\left(\frac{1}{K} + \frac{c\,d}{E\,e}\right)",
            r"c = \tfrac{5}{4} - \nu \ \text{(free, closed ends)};\quad 1 - \nu^2 \ \text{(axially restrained)};\quad 1 \ \text{(hoop strain only)}",
            r"\Delta V_{air} = V\,\varphi\left(1 - \frac{p_0}{p_0 + \Delta p}\right)",
        ],
    },
    "mechanical/P-232": {
        "group": "pressure-design",
        "slug": "p-232-trapped-liquid-heating",
        "guidance": (
            "Use this for a liquid-full section that can be closed at both ends and then warm up: sun on a "
            "blocked line, heat tracing, a hydrotest left overnight. It shows how fast the pressure climbs "
            "per degree, which is usually several bar, and so whether thermal relief is needed. P-911 gives "
            "the relief flow."
        ),
        "formulas_latex": [
            r"\Delta p = \frac{(\beta - k_\alpha\,\alpha)\,\Delta T}{\dfrac{1}{K} + \dfrac{c\,d}{E\,e}}",
            r"k_\alpha = 3 \ \text{(pipe free to grow)};\quad 2\,(1 + \nu) \ \text{(axially restrained)}",
            r"c = \tfrac{5}{4} - \nu \ \text{(free, closed ends)};\quad 1 - \nu^2 \ \text{(axially restrained)};\quad 1 \ \text{(hoop strain only)}",
            r"\frac{\Delta V}{V} = (\beta - k_\alpha\,\alpha)\,\Delta T",
        ],
    },
    "mechanical/P-222": {
        "group": "pressure-design",
        "slug": "p-222-flange-equivalent-pressure",
        "guidance": (
            "Use this as a quick screen of whether pipe loads from a stress analysis could make a flanged "
            "joint leak. It is conservative: passing means the joint is fine, failing means look closer "
            "before changing the flange class."
        ),
        "formulas_latex": [
            r"P_{eq} = \frac{16 M}{\pi G^3} + \frac{4 F}{\pi G^2}",
            r"P_{\mathrm{tot}} = P + P_{eq}",
            r"U = \frac{P_{\mathrm{tot}}}{P_r}",
        ],
    },
    "mechanical/P-234": {
        "group": "pressure-design",
        "slug": "p-234-pe-pipe-pressure-rating",
        "guidance": (
            "Use this to rate polyethylene pressure pipe (PE 2708, PE 3608, PE 4710) at its service "
            "temperature and for its fluid, in the North American DR and HDS system. For other plastics, or "
            "the ISO system with MRS, use mechanical/P-233."
        ),
        "formulas_latex": [
            r"DR = \frac{D}{t}",
            r"PR = \frac{2\, HDS\, F_T\, A_F}{DR - 1}",
        ],
    },
    "mechanical/P-235": {
        "group": "pressure-design",
        "slug": "p-235-copper-tube-pressure",
        "guidance": (
            "Use this for the pressure a copper tube can carry at its service temperature, for annealed or "
            "drawn temper and with the wall tolerance taken off. Check the joints and fittings separately; "
            "they often govern."
        ),
        "formulas_latex": [
            r"P = \frac{2 S\, t_{min}}{D_{max} - 0.8\, t_{min}}",
            r"t_{min} = t - \text{tolerance}, \quad D_{max} = D + \text{tolerance}",
        ],
    },
    "mechanical/P-236": {
        "group": "pressure-design",
        "slug": "p-236-corroded-pipe-strength",
        "guidance": (
            "Use this when an inspection finds a corrosion pit or patch in a pipeline and you need to know "
            "whether the line can stay at its operating pressure. Enter the deepest point and the axial "
            "length. The modified method is less conservative for long, shallow defects."
        ),
        "formulas_latex": [
            r"z = \frac{L^2}{D\,t}",
            r"M = \sqrt{1 + 0.8\,z}",
            r"S_F = 1.1\,\mathrm{SMYS}\;\frac{1 - \tfrac{2}{3}\,\tfrac{d}{t}}{1 - \tfrac{2}{3}\,\tfrac{d}{t}\,\tfrac{1}{M}}",
            r"M = \sqrt{1 + 0.6275\,z - 0.003375\,z^2}",
            r"S_F = (\mathrm{SMYS} + 69\ \mathrm{MPa})\;\frac{1 - 0.85\,\tfrac{d}{t}}{1 - 0.85\,\tfrac{d}{t}\,\tfrac{1}{M}}",
            r"P_F = \frac{2\,S_F\,t}{D}",
            r"P_S = \frac{P_F}{SF}",
        ],
    },
    "mechanical/P-242": {
        "group": "pressure-design",
        "slug": "p-242-handling-minimum-thickness",
        "guidance": (
            "Use this after pressure design of large welded steel water pipe, to see whether the wall is "
            "also thick enough to be shipped and laid without damage. It is an empirical rule; lined pipe "
            "and current manual editions may ask for more."
        ),
        "formulas_latex": [
            r"t_{\min} = \frac{D}{288} \quad (D \le 1372\ \mathrm{mm})",
            r"t_{\min} = \frac{D + 508\ \mathrm{mm}}{400} \quad (D > 1372\ \mathrm{mm})",
        ],
    },
    "mechanical/P-241": {
        "group": "pressure-design",
        "slug": "p-241-pressure-variation-allowance",
        "guidance": (
            "Use this when an upset, a relieving event or a start-up takes a process line above its allowable "
            "pressure for a short time, to see whether ASME B31.3 accepts it without raising the design "
            "pressure. Take the allowable pressure at the temperature of the upset, and confirm the other "
            "conditions listed in the note."
        ),
        "formulas_latex": [
            r"\text{overpressure} = 100\left(\frac{P_v}{P_a} - 1\right)",
            r"\text{permitted} = 33\,\% \ (t_e \le 10\ \mathrm{h},\ t_y \le 100\ \mathrm{h}),\quad 20\,\% \ (t_e \le 50\ \mathrm{h},\ t_y \le 500\ \mathrm{h})",
            r"P_{\max} = P_a\left(1 + \frac{\text{permitted}}{100}\right)",
        ],
    },
    "mechanical/P-239": {
        "group": "pressure-design",
        "slug": "p-239-corrosion-remaining-life",
        "guidance": (
            "Use this after a thickness survey to turn readings into a corrosion rate and the years left "
            "before the pipe reaches its minimum required thickness. Give the required thickness from P-201 "
            "or the owner's structural minimum. Half the remaining life is the usual basis for the next "
            "inspection date."
        ),
        "formulas_latex": [
            r"CR_{LT} = \frac{t_{\mathrm{init}} - t_{\mathrm{act}}}{\Delta t_{LT}}",
            r"CR_{ST} = \frac{t_{\mathrm{prev}} - t_{\mathrm{act}}}{\Delta t_{ST}}",
            r"RL = \frac{t_{\mathrm{act}} - t_{\mathrm{req}}}{CR_{\mathrm{gov}}}, \quad CR_{\mathrm{gov}} = \max(CR_{LT}, CR_{ST}, CR)",
        ],
    },
    "mechanical/P-229": {
        "group": "pressure-design",
        "slug": "p-229-code-test-pressure",
        "guidance": (
            "Use this for the hydrostatic test pressure of piping to EN 13480, ASME B31.1, ASME B31.4 or "
            "GB/T 20801, or with a test factor from your own specification, and to check that the test does "
            "not overstress the pipe wall. For ASME B31.3 use P-227."
        ),
        "formulas_latex": [
            r"P_T = \max\!\left(1.25\,P\,\frac{S_T}{S};\ 1.43\,P\right) \quad \text{(EN 13480-5)}",
            r"P_T = 1.5\,P \ \text{(ASME B31.1)}, \qquad P_T = 1.25\,P \ \text{(ASME B31.4)}",
            r"P_T = 1.5\,P\,\frac{S_T}{S} \quad \text{(GB/T 20801.5)}",
            r"P_T = F_t\,P\,\frac{S_T}{S} \quad \text{(own factor)}",
            r"\sigma_h = \frac{P_T\,D}{2\,t}",
        ],
    },
    "mechanical/P-225": {
        "group": "pressure-design",
        "slug": "p-225-flange-bolt-torque",
        "guidance": (
            "Use this for the assembly torque of flange bolts once the target bolt stress is chosen. Give the "
            "nut factor of the lubricant actually used; it has no default. Add the bolt count and gasket area "
            "to see the gasket stress. It does not check the flange or choose the bolt stress. For general "
            "bolted joints use B-02."
        ),
        "formulas_latex": [
            r"A_b = \frac{\pi}{4}\left(D - c\,P\right)^2",
            r"F = S_b\,A_b",
            r"T = K\,D\,F",
            r"W = n\,F",
            r"S_g = \frac{W}{A_g}",
        ],
    },
    "mechanical/P-226": {
        "group": "pressure-design",
        "slug": "p-226-gasket-seating-loads",
        "guidance": (
            "Use this to find the bolt load a gasketed flange needs by the code rules: one load to hold the "
            "joint at design pressure and one to seat the gasket. Enter m, y and the basic seating width for "
            "your gasket and facing. For the assembly torque use P-225."
        ),
        "formulas_latex": [
            r"b = b_0,\ G = \frac{G_o + G_i}{2} \ (b_0 \le 6.35\ \text{mm});\quad b = 2.52\sqrt{b_0},\ G = G_o - 2b \ (b_0 > 6.35\ \text{mm})",
            r"W_{m1} = \frac{\pi}{4} G^2 P + 2 b\,\pi\,G\,m\,P",
            r"W_{m2} = \pi\,b\,G\,y",
            r"A_m = \max\left(\frac{W_{m1}}{S_b},\ \frac{W_{m2}}{S_a}\right)",
        ],
    },
    "mechanical/P-227": {
        "group": "pressure-design",
        "slug": "p-227-b313-hydrotest-pressure",
        "guidance": (
            "Use this for the minimum hydrostatic leak test pressure of an ASME B31.3 line, and the pneumatic "
            "test pressure if water cannot be used. Give the allowable stress at design temperature and at test "
            "temperature. Give the pipe size, wall and yield strength as well to have the test pressure reduced "
            "where it would take the pipe past yield. Check separately that flanges, valves and vessels in the "
            "test circuit can take the test pressure."
        ),
        "formulas_latex": [
            r"R_r = \frac{S_T}{S},\quad 1 \le R_r \le 6.5",
            r"P_T = 1.5\,P\,R_r",
            r"P_T\,\frac{D}{2\,t} > S_y \ \Rightarrow\ P_T = \frac{2\,S_y\,t}{D}",
            r"P_{T,p} = 1.1\,P",
        ],
    },
    "mechanical/P-203": {
        "group": "pressure-design",
        "slug": "p-203-b311-wall-thickness",
        "guidance": (
            "Use this to size the wall of straight power piping (steam, feedwater, boiler external piping) for "
            "internal pressure to ASME B31.1. Give the outside diameter for pipe bought to nominal size, or the "
            "inside diameter for pipe bought to a minimum bore. The stress to enter is the tabulated S·E value "
            "at design temperature. For process piping use P-201."
        ),
        "formulas_latex": [
            r"t_m = \frac{P\,D_o}{2\,(SE\,W + P\,y)} + A",
            r"t_m = \frac{P\,d + 2\,SE\,W\,A + 2\,y\,P\,A}{2\,(SE\,W + P\,y - P)}",
            r"T_{\min} = \frac{t_m}{1 - u}",
        ],
    },
    "mechanical/P-204": {
        "group": "pressure-design",
        "slug": "p-204-b314-pipeline-wall-thickness",
        "guidance": (
            "Use this for the wall thickness or the internal design pressure of a liquid pipeline (crude oil, "
            "products, water, slurry) to ASME B31.4. Give the specified minimum yield strength of the line "
            "pipe grade and either the design pressure or the nominal wall. For gas pipelines use P-205; for "
            "plant piping use P-201."
        ),
        "formulas_latex": [
            r"S = F\,E\,S_y",
            r"t = \frac{P\,D}{2\,S}",
            r"t_n = t + A",
            r"P = \frac{2\,S\,(t_n - A)}{D}",
        ],
    },
    "mechanical/P-205": {
        "group": "pressure-design",
        "slug": "p-205-b318-gas-pipeline-pressure",
        "guidance": (
            "Use this for the design pressure or the wall thickness of a steel gas transmission or distribution "
            "line to ASME B31.8. Choose the location class of the section; the design factor follows from it. "
            "For crossings, stations and fabricated assemblies give the lower design factor the code sets for "
            "them. For liquid pipelines use P-204."
        ),
        "formulas_latex": [
            r"P = \frac{2\,S\,t}{D}\,F\,E\,T",
            r"t = \frac{P\,D}{2\,S\,F\,E\,T}",
            r"F = F(\text{location class})",
            r"T = T(\text{design temperature})",
        ],
    },
    "mechanical/P-308": {
        "group": "liquid-flow",
        "slug": "p-308-manning-gravity-flow",
        "guidance": (
            "Use this for drains, sewers and other sloping pipes that run under gravity, full or part full. Give "
            "the bore, the slope, the Manning n for the pipe material and the depth ratio. For a pipe under "
            "pressure use the Darcy-Weisbach calculation instead."
        ),
        "formulas_latex": [
            r"\theta = 2\arccos\!\left(1 - \frac{2y}{d}\right)",
            r"A = \frac{d^2}{8}\left(\theta - \sin\theta\right),\quad P = \frac{d\,\theta}{2},\quad R = \frac{A}{P}",
            r"v = \frac{1}{n}\,R^{2/3}\,S^{1/2}",
            r"Q = v\,A",
        ],
    },
    "mechanical/P-315": {
        "group": "liquid-flow",
        "slug": "p-315-control-valve-liquid",
        "guidance": (
            "Use this to find the Kv or Cv a control valve needs at one operating point of a liquid service, "
            "including the check for choked flow from cavitation or flashing. Give the valve and pipe sizes when "
            "the valve is smaller than the line so the reducers are accounted for. Run it at minimum, normal "
            "and maximum flow and choose a valve whose rated Kv comfortably exceeds the largest result."
        ),
        "formulas_latex": [
            r"F_F = 0.96 - 0.28\sqrt{\frac{p_v}{p_c}}",
            r"K_v = \frac{Q}{N_1\,F_P}\sqrt{\frac{\rho/\rho_0}{p_1 - p_2}}",
            r"K_v = \frac{Q}{N_1\,F_{LP}}\sqrt{\frac{\rho/\rho_0}{p_1 - F_F\,p_v}}\quad\text{(choked)}",
            r"F_P = \frac{1}{\sqrt{1 + \frac{\Sigma\zeta}{N_2}\left(\frac{K_v}{d^2}\right)^2}},\quad F_{LP} = \frac{F_L}{\sqrt{1 + \frac{F_L^2\,\zeta_1}{N_2}\left(\frac{K_v}{d^2}\right)^2}}",
            r"\Delta p_{\mathrm{choked}} = \left(\frac{F_{LP}}{F_P}\right)^2\left(p_1 - F_F\,p_v\right)",
        ],
    },
    "mechanical/P-319": {
        "group": "liquid-flow",
        "slug": "p-319-multistage-orifice-cavitation",
        "guidance": (
            "Use this when a liquid has to lose a large pressure across restriction orifices and one plate "
            "would cavitate. It gives the cavitation index of a single stage, the fewest stages that meet the "
            "allowable index, and the drop of each stage. Size each plate for its drop with P-316."
        ),
        "formulas_latex": [
            r"\sigma_1 = \frac{p_{up} - p_v}{\Delta p},\quad \sigma_2 = \frac{p_{down} - p_v}{\Delta p} = \sigma_1 - 1",
            r"n_{min} = \left\lceil \frac{\ln\dfrac{p_{out} - p_v}{p_{in} - p_v}}{\ln\left(1 - \dfrac{1}{\sigma_{1,allow}}\right)} \right\rceil",
            r"r = \left(\frac{p_{out} - p_v}{p_{in} - p_v}\right)^{1/n},\quad \sigma_{1,stage} = \frac{1}{1 - r}",
            r"\Delta p_i = (p_{in} - p_v)\,r^{\,i-1}\,(1 - r),\quad i = 1 \ldots n",
        ],
    },
    "mechanical/P-333": {
        "group": "liquid-flow",
        "slug": "p-333-screen-perforated-plate",
        "guidance": (
            "Use this for the pressure drop of a perforated plate, a wire screen or a strainer element from "
            "its free area ratio. Enter the velocity over the face of the element, and repeat the calculation "
            "with the blockage at which the strainer is cleaned."
        ),
        "formulas_latex": [
            r"f = f_0\,(1 - b)",
            r"\zeta_{thin} = \frac{\left(0.707\,(1 - f)^{0.375} + 1 - f\right)^2}{f^2}",
            r"\zeta_{thick} = \frac{0.5\,(1 - f)^{0.75} + (1 - f)^2}{f^2}",
            r"\zeta_{screen} = 1.3\,(1 - f) + \left(\frac{1}{f} - 1\right)^2",
            r"\Delta p = \zeta\,\frac{\rho v^2}{2},\quad h = \frac{\Delta p}{\rho g}",
        ],
    },
    "mechanical/P-336": {
        "group": "liquid-flow",
        "slug": "p-336-air-valve-capacity",
        "guidance": (
            "Use this to size or check an air/vacuum valve on a pipeline. It gives the air the orifice passes "
            "at the differential you allow, as the water filling or draining rate it can follow. For "
            "draining, keep the differential below the vacuum the pipe wall can stand."
        ),
        "formulas_latex": [
            r"\text{filling: } p_1 = p_{atm} + \Delta p,\ p_2 = p_{atm};\quad \text{draining: } p_1 = p_{atm},\ p_2 = p_{atm} - \Delta p;\quad r = \frac{p_2}{p_1}",
            r"\dot{m} = C_d\,\frac{\pi d^2}{4}\,p_1 \sqrt{\frac{2}{R_a T}\,\frac{k}{k-1}\left(r^{2/k} - r^{(k+1)/k}\right)},\quad r \ge \left(\frac{2}{k+1}\right)^{k/(k-1)}",
            r"Q_{cap} = \frac{\dot{m}\,R_a T}{p_p}",
            r"d_{req} = d\,\sqrt{\frac{Q_w}{Q_{cap}}}",
        ],
    },
    "mechanical/P-316": {
        "group": "liquid-flow",
        "slug": "p-316-restriction-orifice",
        "guidance": (
            "Use this to size a restriction orifice that takes a set pressure drop at a given liquid flow, or "
            "to find the drop of an existing plate: minimum-flow bypasses, flow balancing, pressure letdown. "
            "The result is the permanent loss, not the larger differential read across the plate. Check "
            "cavitation separately when the drop is a large part of the upstream pressure."
        ),
        "formulas_latex": [
            r"\beta = \frac{d_o}{d}",
            r"\Delta p = \frac{\rho}{2}\,(1 - \beta^4)\left(\frac{Q}{C\,A_o}\right)^2",
            r"\Delta\varpi = \Delta p\,\frac{\sqrt{1 - \beta^4\,(1 - C^2)} - C\,\beta^2}{\sqrt{1 - \beta^4\,(1 - C^2)} + C\,\beta^2}",
            r"K = \frac{\Delta\varpi}{\rho\,v^2/2}",
        ],
    },
    "mechanical/P-317": {
        "group": "liquid-flow",
        "slug": "p-317-orifice-flow-meter",
        "guidance": (
            "Use this to turn the differential pressure read across a metering orifice plate into a liquid flow, "
            "or to check the range of a plate before it is ordered. Choose the tapping arrangement that is "
            "actually installed. For a plate used only to drop pressure, P-316 is simpler; for gases use P-413."
        ),
        "formulas_latex": [
            r"q_m = \frac{C}{\sqrt{1 - \beta^4}}\,\frac{\pi}{4}\,d_o^2\,\sqrt{2\,\Delta p\,\rho}",
            r"C = f(\beta,\ Re_D,\ \text{tappings})",
            r"Re_D = \frac{4\,q_m}{\pi\,d\,\mu}",
            r"\Delta\varpi = \Delta p\,\frac{\sqrt{1 - \beta^4\,(1 - C^2)} - C\,\beta^2}{\sqrt{1 - \beta^4\,(1 - C^2)} + C\,\beta^2}",
        ],
    },
    "mechanical/P-321": {
        "group": "liquid-flow",
        "slug": "p-321-series-parallel-pipes",
        "guidance": (
            "Use this when a line changes size along its length, or when two or more pipes run side by side "
            "between the same points, such as a looped section or a bypass. It gives the total head loss and, "
            "for parallel pipes, how the flow divides. Take each friction factor from P-303 and rerun once "
            "with the factors for the reported branch flows."
        ),
        "formulas_latex": [
            r"r_i = \frac{8\left(f_i\,L_i/d_i + \Sigma K_i\right)}{\pi^2\,g\,d_i^4}",
            r"\text{series: } r = \sum r_i",
            r"\text{parallel: } \frac{1}{\sqrt{r}} = \sum \frac{1}{\sqrt{r_i}},\quad Q_i = Q\,\sqrt{\frac{r}{r_i}}",
            r"h = r\,Q^2",
            r"L_e = \frac{r\,\pi^2\,g\,d_1^5}{8\,f_1}",
        ],
    },
    "mechanical/P-344": {
        "group": "liquid-flow",
        "slug": "p-344-pump-minimum-flow",
        "guidance": (
            "Use this to see how much a centrifugal pump heats the liquid at a given operating point, and to "
            "size a minimum-flow bypass on thermal grounds. Read head, efficiency and low-flow power from the "
            "pump curve. The maker's minimum stable flow is a separate, usually higher, limit."
        ),
        "formulas_latex": [
            r"\Delta T = \frac{g\,H\left(\frac{1}{\eta} - 1\right)}{c_p}",
            r"Q_{min} = \frac{P}{\rho\,c_p\,\Delta T_{allow}}",
        ],
    },
    "mechanical/P-346": {
        "group": "liquid-flow",
        "slug": "p-346-pump-intake-submergence",
        "guidance": (
            "Use this to set the lowest operating level of a sump, tank or basin a pump draws from, so that "
            "it does not pull air through surface vortices. Enter the largest flow. Check NPSH separately; "
            "the higher level of the two governs."
        ),
        "formulas_latex": [
            r"V = \frac{4 Q}{\pi D^2}",
            r"F_D = \frac{V}{\sqrt{g D}}",
            r"S = D\,(1 + 2.3\,F_D)",
        ],
    },
    "mechanical/P-345": {
        "group": "liquid-flow",
        "slug": "p-345-pump-acceleration-head",
        "guidance": (
            "Use this when checking NPSH for a plunger, piston or diaphragm pump. Each stroke has to speed up "
            "the liquid in the suction line, and that costs head on top of friction. Give the suction line "
            "length and velocity, the crank speed and the pump type; subtract the result from NPSH available."
        ),
        "formulas_latex": [
            r"h_a = \frac{L\,v\,N\,C}{K\,g}",
            r"\Delta p_a = \rho\,g\,h_a",
            r"NPSH_a = NPSH_{a,0} - h_a",
        ],
    },
    "mechanical/P-341": {
        "group": "liquid-flow",
        "slug": "p-341-pump-operating-point",
        "guidance": (
            "Use this to find the flow a pump will actually deliver in a system. Enter points read from the "
            "manufacturer's head-flow curve and describe the system by its static head and one friction "
            "point (P-322). Change the speed ratio to see a variable-speed pump. Then check NPSH with P-337 "
            "and power with P-338 at the reported flow."
        ),
        "formulas_latex": [
            r"H_{pump}(Q) = H_s + h_{ref}\left(\frac{Q}{Q_{ref}}\right)^{n}",
            r"Q' = Q\,\frac{N_2}{N_1},\quad H' = H\left(\frac{N_2}{N_1}\right)^2",
            r"P_h = \rho\,g\,Q\,H",
        ],
    },
    "mechanical/P-342": {
        "group": "liquid-flow",
        "slug": "p-342-pumps-series-parallel",
        "guidance": (
            "Use this to see what a second or third identical pump adds. In parallel the gain in flow is "
            "always less than the number of pumps and can be small in a friction-dominated system; in series "
            "the pumps add head. The comparison with one pump running alone also shows whether a single pump "
            "would run off the end of its curve."
        ),
        "formulas_latex": [
            r"\text{parallel: } Q_N(H) = N\,Q_1(H)",
            r"\text{series: } H_N(Q) = N\,H_1(Q)",
            r"H_N(Q) = H_s + h_{ref}\left(\frac{Q}{Q_{ref}}\right)^{n}",
        ],
    },
    "mechanical/P-322": {
        "group": "liquid-flow",
        "slug": "p-322-system-head-curve",
        "guidance": (
            "Use this to get the head a pump must deliver at a flow, from the static head and the friction head "
            "known at one flow. Run it at several flows to draw the system curve and compare it with the pump "
            "curve. Recalculate the friction head when the flow is far from the reference point."
        ),
        "formulas_latex": [
            r"H_s = \Delta z + \frac{\Delta p}{\rho\,g}",
            r"h_f = h_{\mathrm{ref}}\left(\frac{Q}{Q_{\mathrm{ref}}}\right)^{n}",
            r"H = H_s + h_f",
        ],
    },
    "mechanical/P-324": {
        "group": "liquid-flow",
        "slug": "p-324-hydraulic-diameter",
        "guidance": (
            "Use this before a friction calculation for a rectangular duct, a jacket or annulus, or any other "
            "non-circular section running full. Put the hydraulic diameter into the Reynolds number and the "
            "pressure drop calculation, but take the velocity from the true flow area."
        ),
        "formulas_latex": [
            r"D_h = \frac{4A}{P}",
            r"\text{rectangle: } A = a\,b,\quad P = 2\,(a + b)",
            r"\text{annulus: } A = \frac{\pi}{4}\left(D_o^2 - D_i^2\right),\quad P = \pi\,(D_o + D_i),\quad D_h = D_o - D_i",
            r"v = \frac{Q}{A}",
        ],
    },
    "mechanical/P-325": {
        "group": "liquid-flow",
        "slug": "p-325-power-law-drop",
        "guidance": (
            "Use this for liquids whose viscosity changes with shear rate and that have no yield stress: polymer "
            "solutions, many food products, fine suspensions. You need the power-law constants K and n from "
            "viscometer data. For ordinary liquids use P-304; for pastes with a yield stress this is not the "
            "right model."
        ),
        "formulas_latex": [
            r"Re_{MR} = \frac{\rho\,v^{2-n}\,d^{\,n}}{K\,8^{\,n-1}\left(\frac{3n+1}{4n}\right)^{n}}",
            r"Re_c = \frac{6464\,n}{(1+3n)^2\left(\frac{1}{2+n}\right)^{\frac{2+n}{1+n}}}",
            r"f = \frac{64}{Re_{MR}}\quad (Re_{MR} \le Re_c)",
            r"\frac{1}{\sqrt{f/4}} = \frac{4}{n^{0.75}}\log_{10}\!\left(Re_{MR}\,(f/4)^{1-n/2}\right) - \frac{0.4}{n^{1.2}}\quad (Re_{MR} > Re_c)",
            r"\Delta p_f = f\,\frac{L}{d}\,\frac{\rho\,v^2}{2}",
            r"\dot{\gamma}_w = \frac{8\,v}{d}\,\frac{3n+1}{4n},\quad \mu_a = K\,\dot{\gamma}_w^{\,n-1}",
        ],
    },
    "mechanical/P-326": {
        "group": "liquid-flow",
        "slug": "p-326-bingham-plastic-drop",
        "guidance": (
            "Use this for liquids and fine, non-settling slurries that do not flow until a yield stress is "
            "exceeded: drilling mud, mineral and sewage sludges, pastes. You need the yield stress and plastic "
            "viscosity from viscometer data. It also gives the pressure needed to restart a stopped line."
        ),
        "formulas_latex": [
            r"Re = \frac{\rho\,v\,d}{\mu_p},\quad He = \frac{\rho\,d^2\,\tau_0}{\mu_p^2}",
            r"\frac{8\,v}{d} = \frac{\tau_w}{\mu_p}\left(1 - \frac{4\,\xi}{3} + \frac{\xi^4}{3}\right),\quad \xi = \frac{\tau_0}{\tau_w},\quad f_L = \frac{8\,\tau_w}{\rho\,v^2}",
            r"f_T = 4\cdot 10^{a}\,Re^{-0.193},\quad a = -1.47\left[1 + 0.146\,e^{-2.9\times10^{-5}\,He}\right]",
            r"f = \left(f_L^{\,m} + f_T^{\,m}\right)^{1/m},\quad m = 1.7 + \frac{40000}{Re}",
            r"\Delta p_f = f\,\frac{L}{d}\,\frac{\rho\,v^2}{2}",
            r"\Delta p_0 = \frac{4\,\tau_0\,L}{d}",
        ],
    },
    "mechanical/P-328": {
        "group": "liquid-flow",
        "slug": "p-328-recommended-pipe-velocity",
        "guidance": (
            "Use this at the start of line sizing: pick the service to get the usual velocity range, add the "
            "flow at flowing conditions to get the range of inside diameters, then pick a standard pipe "
            "(P-101) and check the pressure drop (P-320). Rules of thumb only; project standards come first."
        ),
        "formulas_latex": [
            r"d_{\min} = \sqrt{\frac{4\,Q}{\pi\,v_{\mathrm{high}}}}",
            r"d_{\max} = \sqrt{\frac{4\,Q}{\pi\,v_{\mathrm{low}}}}",
            r"v = \frac{4\,Q}{\pi\,d^2}",
        ],
    },
    "mechanical/P-329": {
        "group": "liquid-flow",
        "slug": "p-329-economic-pipe-diameter",
        "guidance": (
            "Use this at the start of line sizing for a pumped line that runs many hours a year, to see where "
            "pumping energy and pipe cost balance. Get the cost exponent from two quotations for neighbouring "
            "sizes. Round to a standard size and then check velocity, NPSH and surge."
        ),
        "formulas_latex": [
            r"\frac{\Delta p}{L} = \frac{f\,\rho\,v^2}{2\,d},\quad v = \frac{4\,Q}{\pi d^2}",
            r"K_E = \frac{\Delta p}{L}\,\frac{Q\,\tau\,c_E}{1000\,\eta}",
            r"K_P = b\,C_{ref}\left(\frac{d}{d_{ref}}\right)^{n}",
            r"K(d) = K_E + K_P \rightarrow \min \ \text{at } d = d_{ec}",
        ],
    },
    "mechanical/P-330": {
        "group": "liquid-flow",
        "slug": "p-330-self-venting-flow",
        "guidance": (
            "Use this for lines that drain by gravity with gas above the liquid: tank overflows, vessel drains, "
            "column side draws, condensate drains. A self-venting line runs partly full and lets gas pass "
            "back up, so it does not gulp or siphon. Give the flow to get the minimum bore, or add the bore "
            "to check an existing line."
        ),
        "formulas_latex": [
            r"Fr = \frac{v}{\sqrt{g\,d}},\quad v = \frac{4\,Q}{\pi\,d^2}",
            r"Fr < Fr_{max}",
            r"d_{min} = \left(\frac{4\,Q}{\pi\,Fr_{max}\,\sqrt{g}}\right)^{0.4}",
            r"Q_{max} = Fr_{max}\,\sqrt{g\,d}\;\frac{\pi}{4}\,d^2",
        ],
    },
    "mechanical/P-327": {
        "group": "liquid-flow",
        "slug": "p-327-slurry-deposition-velocity",
        "guidance": (
            "Use this to set the minimum velocity of a settling slurry line (sand, tailings, dredged "
            "material) so that solids do not settle into a bed. Read the Durand coefficient for the "
            "particle size and concentration, and design some margin above the result."
        ),
        "formulas_latex": [
            r"V_L = F_L\,\sqrt{2\,g\,D\,(s - 1)},\quad s = \frac{\rho_s}{\rho_l}",
            r"\rho_m = C_v\,\rho_s + (1 - C_v)\,\rho_l,\quad C_w = \frac{C_v\,\rho_s}{\rho_m}",
            r"Q_L = V_L\,\frac{\pi\,D^2}{4}",
        ],
    },
    "mechanical/P-331": {
        "group": "liquid-flow",
        "slug": "p-331-tank-drain-time",
        "guidance": (
            "Use this to estimate how long a vented vertical tank takes to drain by gravity through its outlet "
            "line. Give the tank diameter, the outlet bore, the start and end levels above the nozzle and the "
            "total loss coefficient of the drain line. Add the outlet drop when the pipe ends below the tank."
        ),
        "formulas_latex": [
            r"H = h + z",
            r"v = \sqrt{\frac{2\,g\,H}{1 + K}}",
            r"t = \frac{2\,A_t}{a}\sqrt{\frac{1 + K}{2\,g}}\left(\sqrt{H_1} - \sqrt{H_2}\right)",
            r"A_t = \frac{\pi\,D_t^2}{4},\quad a = \frac{\pi\,d^2}{4}",
        ],
    },
    "mechanical/P-332": {
        "group": "liquid-flow",
        "slug": "p-332-coil-pressure-drop",
        "guidance": (
            "Use this for the pressure drop through a helical coil: heating and cooling coils, coiled "
            "heat-exchanger tubes, sample coolers and coiled instrument tubing. Give the tube bore, the mean "
            "coil diameter and the developed tube length. The coil can lose several times the pressure of a "
            "straight tube of the same length."
        ),
        "formulas_latex": [
            r"Re_c = 2300\left(1 + 8.6\left(\frac{d}{D_c}\right)^{0.45}\right)",
            r"f_c = \frac{64}{Re}\left(1 + 0.14\left(\frac{d}{D_c}\right)^{0.97} Re^{\,1 - 0.644\,(d/D_c)^{0.312}}\right),\quad Re < Re_c",
            r"f_c = f_s\left(1 + \frac{28800}{Re}\left(\frac{d}{D_c}\right)^{0.62}\right),\quad Re_c \le Re < 22000",
            r"f_c = f_s\left(1 + 0.0823\left(1 + \frac{d}{D_c}\right)\left(\frac{d}{D_c}\right)^{0.53} Re^{0.25}\right),\quad Re \ge 22000",
            r"\Delta p_f = f_c\,\frac{L}{d}\,\frac{\rho\,v^2}{2},\quad De = Re\,\sqrt{\frac{d}{D_c}}",
        ],
    },
    "mechanical/P-334": {
        "group": "liquid-flow",
        "slug": "p-334-sprinkler-k-factor",
        "guidance": (
            "Use this at the start of a fire sprinkler hydraulic calculation: the flow a sprinkler gives at "
            "a pressure, or the pressure the most remote sprinkler needs to deliver the design density over "
            "its coverage area. Take the K-factor from the sprinkler's listing."
        ),
        "formulas_latex": [
            r"Q = K\,\sqrt{p}",
            r"p = \left(\frac{Q}{K}\right)^2",
            r"Q_d = d\,A_s",
        ],
    },
    "mechanical/P-335": {
        "group": "liquid-flow",
        "slug": "p-335-liquid-orifice-leak",
        "guidance": (
            "Use this to estimate how fast a liquid escapes through a hole in a pipe or tank, or drains through "
            "an opening. Give the hole size, the liquid density and the pressure difference or liquid level. It "
            "does not apply to liquids that flash on release."
        ),
        "formulas_latex": [
            r"\Delta p_t = \Delta p + \rho\,g\,h",
            r"v = \sqrt{\frac{2\,\Delta p_t}{\rho}}",
            r"Q = C_d\,A\,v",
            r"\dot{m} = \rho\,Q",
        ],
    },
    "mechanical/P-337": {
        "group": "liquid-flow",
        "slug": "p-337-npsh-available",
        "guidance": (
            "Use this to check that a pump will not cavitate. Give the vapour pressure of the liquid at pumping "
            "temperature, the height of the lowest liquid level above the pump (negative if the pump is above "
            "the liquid) and the friction loss of the suction line at the highest flow. Give the pump's NPSHr to "
            "get the margin. All pressures are absolute."
        ),
        "formulas_latex": [
            r"h_f = \frac{\Delta p_f}{\rho\,g}",
            r"\mathrm{NPSH_a} = \frac{p_s - p_v}{\rho\,g} + z_s - h_f",
            r"\text{margin} = \mathrm{NPSH_a} - \mathrm{NPSH_r};\quad \text{ratio} = \frac{\mathrm{NPSH_a}}{\mathrm{NPSH_r}}",
        ],
    },
    "mechanical/P-338": {
        "group": "liquid-flow",
        "slug": "p-338-pump-head-power",
        "guidance": (
            "Use this to turn a required pressure rise into pump head (or the reverse) and to get the hydraulic "
            "power, the shaft power and the electrical power of a pump. Give the flow, the liquid density, the "
            "pump efficiency from the curve and either head or differential pressure. Efficiencies are "
            "fractions, not percentages."
        ),
        "formulas_latex": [
            r"H = \frac{\Delta p}{\rho\,g}",
            r"P_h = \rho\,g\,Q\,H",
            r"P_s = \frac{P_h}{\eta_p}",
            r"P_e = \frac{P_s}{\eta_m}",
        ],
    },
    "mechanical/P-339": {
        "group": "liquid-flow",
        "slug": "p-339-pump-affinity-laws",
        "guidance": (
            "Use this to move a point of a pump curve to another speed (variable speed drive) or to a trimmed "
            "impeller. Give the known flow and head, and the two speeds, the two diameters or both. The result "
            "is the corresponding point on the new curve; the new operating point is where that curve crosses "
            "the system curve, which is at a different flow whenever the system has static head."
        ),
        "formulas_latex": [
            r"Q_2 = Q_1\,\frac{N_2}{N_1}\,\frac{D_2}{D_1}",
            r"H_2 = H_1\left(\frac{N_2}{N_1}\right)^2\left(\frac{D_2}{D_1}\right)^2",
            r"P_2 = P_1\left(\frac{N_2}{N_1}\right)^3\left(\frac{D_2}{D_1}\right)^3",
            r"\mathrm{NPSH_{r,2}} = \mathrm{NPSH_{r,1}}\left(\frac{N_2}{N_1}\right)^2",
        ],
    },
    "mechanical/P-340": {
        "group": "liquid-flow",
        "slug": "p-340-pump-specific-speed",
        "guidance": (
            "Use this to classify a pump by impeller type and to judge its suction design. Give speed, flow and "
            "head at the best efficiency point; add NPSHr for the suction specific speed. State the units when "
            "you quote the result, because the metric and US values differ by a factor of about 52."
        ),
        "formulas_latex": [
            r"N_s = \frac{N\,\sqrt{Q}}{(H/z)^{0.75}}",
            r"\Omega_s = \frac{\omega\,\sqrt{Q}}{(g\,H/z)^{0.75}}",
            r"N_{ss} = \frac{N\,\sqrt{Q_{\mathrm{eye}}}}{\mathrm{NPSH_r}^{0.75}},\quad Q_{\mathrm{eye}} = Q/2 \text{ for double suction}",
        ],
    },
    "mechanical/P-401": {
        "group": "gas-steam-flow",
        "slug": "p-401-gas-density-flow",
        "guidance": (
            "Use this for the density of a gas at line conditions and to convert a gas flow between actual "
            "m³/h, normal or standard m³/h and kg/s. Pressure is absolute. Choose the reference condition the "
            "standard flow was stated at; there is no default because 0 °C, 15 °C, 20 °C and 60 °F are all in "
            "use. Give a compressibility factor for natural gas, carbon dioxide or any gas at high pressure."
        ),
        "formulas_latex": [
            r"\rho = \frac{p\,M}{Z\,R\,T}",
            r"\rho_n = \frac{p_n\,M}{Z_n\,R\,T_n}",
            r"\dot{m} = \rho\,Q = \rho_n\,Q_n",
            r"Q = Q_n\,\frac{p_n}{p}\,\frac{T}{T_n}\,\frac{Z}{Z_n}",
        ],
    },
    "mechanical/P-402": {
        "group": "gas-steam-flow",
        "slug": "p-402-gas-compressibility-factor",
        "guidance": (
            "Use this for the compressibility factor Z of natural gas or another light hydrocarbon gas, to feed "
            "density, flow and pressure-drop calculations (P-401, P-405, P-409). Give the gas gravity, or the "
            "pseudo-critical pressure and temperature when you have a composition or the gas is sour. Not for "
            "steam, hydrogen, ammonia or refrigerants."
        ),
        "formulas_latex": [
            r"p_{pr} = \frac{p}{p_{pc}}, \qquad T_{pr} = \frac{T}{T_{pc}}",
            r"p_{pc} = 756.8 - 131.0\,\gamma_g - 3.6\,\gamma_g^2 \ \text{(psia)}, \qquad "
            r"T_{pc} = 169.2 + 349.5\,\gamma_g - 74.0\,\gamma_g^2 \ (^\circ\mathrm{R})",
            r"Z = 1 + \left(A_1 + \frac{A_2}{T_{pr}} + \frac{A_3}{T_{pr}^3} + \frac{A_4}{T_{pr}^4} + "
            r"\frac{A_5}{T_{pr}^5}\right)\rho_r + \left(A_6 + \frac{A_7}{T_{pr}} + \frac{A_8}{T_{pr}^2}\right)"
            r"\rho_r^2 - A_9\left(\frac{A_7}{T_{pr}} + \frac{A_8}{T_{pr}^2}\right)\rho_r^5 + A_{10}\left(1 + "
            r"A_{11}\rho_r^2\right)\frac{\rho_r^2}{T_{pr}^3}\,e^{-A_{11}\rho_r^2}",
            r"\rho_r = \frac{0.27\,p_{pr}}{Z\,T_{pr}}",
            r"Z_\mathrm{Papay} = 1 - \frac{3.52\,p_{pr}}{10^{0.9813\,T_{pr}}} + "
            r"\frac{0.274\,p_{pr}^2}{10^{0.8157\,T_{pr}}}",
        ],
    },
    "mechanical/P-403": {
        "group": "gas-steam-flow",
        "slug": "p-403-gas-viscosity",
        "guidance": (
            "Use this for the viscosity of a gas when you need a Reynolds number or friction factor. Choose "
            "sutherland for air and other gases at low pressure, with a reference viscosity and constant from "
            "your data source; choose lee_gonzalez_eakin for natural gas at pipeline or wellhead pressure."
        ),
        "formulas_latex": [
            r"\mu = \mu_0\left(\frac{T}{T_0}\right)^{1.5}\frac{T_0 + S}{T + S}",
            r"\mu = 10^{-4}\,K\,\exp\!\left(X\,\rho^{\,Y}\right) \quad (\text{mPa·s};\ T\ \text{in}\ "
            r"^\circ\mathrm{R},\ \rho\ \text{in g/cm}^3)",
            r"K = \frac{(9.379 + 0.01607\,M)\,T^{1.5}}{209.2 + 19.26\,M + T}",
            r"X = 3.448 + \frac{986.4}{T} + 0.01009\,M, \qquad Y = 2.447 - 0.2224\,X",
            r"\nu = \frac{\mu}{\rho}",
        ],
    },
    "mechanical/P-404": {
        "group": "gas-steam-flow",
        "slug": "p-404-speed-of-sound",
        "guidance": (
            "Use this for the speed of sound in a gas, to see how close a line velocity is to sonic, and for "
            "the pressure ratio at which a valve, orifice or nozzle chokes. A Mach number above about 0.3 means "
            "an incompressible pressure-drop calculation is no longer good enough."
        ),
        "formulas_latex": [
            r"c = \sqrt{\frac{k\,Z\,R\,T}{M}}",
            r"\mathrm{Ma} = \frac{v}{c}",
            r"r_c = \left(\frac{2}{k + 1}\right)^{k/(k - 1)}",
        ],
    },
    "mechanical/P-405": {
        "group": "gas-steam-flow",
        "slug": "p-405-isothermal-gas-flow",
        "guidance": (
            "Use this for the pressure drop of a gas line when the drop is more than about 10 % of the inlet "
            "pressure, or to find the flow a gas line passes between two pressures: compressed air, nitrogen, "
            "fuel gas, vent lines. Pressures are absolute. For smaller drops P-304 or P-320 with the gas "
            "density is enough. Flows beyond the choking limit are refused."
        ),
        "formulas_latex": [
            r"\dot{m}^2 = \frac{A^2\,(p_1^2 - p_2^2)}{\dfrac{Z\,R\,T}{M}\left(f\,\dfrac{L}{d} + \Sigma K + 2\ln\dfrac{p_1}{p_2}\right)}",
            r"Re = \frac{4\,\dot{m}}{\pi\,d\,\mu}",
            r"v_2 = \frac{\dot{m}\,Z\,R\,T}{A\,M\,p_2}",
            r"v_2 \le \sqrt{\frac{Z\,R\,T}{M}}",
        ],
    },
    "mechanical/P-406": {
        "group": "gas-steam-flow",
        "slug": "p-406-adiabatic-gas-flow",
        "guidance": (
            "Use this for gas lines that are short or insulated, such as vent, blowdown and relief discharge "
            "lines, where the gas speeds up and cools along the pipe. Give the mass flow to get the outlet "
            "pressure, or the outlet pressure to get the flow. When the result shows choked flow, the pressure "
            "at the pipe end is above the back pressure and the flow shown is the maximum."
        ),
        "formulas_latex": [
            r"\mathrm{Ma}_1 = \frac{\dot{m}}{A\,p_1}\sqrt{\frac{Z\,R\,T_1}{k\,M}}",
            r"F(\mathrm{Ma}) = \frac{1 - \mathrm{Ma}^2}{k\,\mathrm{Ma}^2} + \frac{k + 1}{2k}\,\ln\frac{(k + 1)\,\mathrm{Ma}^2}{2 + (k - 1)\,\mathrm{Ma}^2}",
            r"\frac{f\,L}{d} + \Sigma K = F(\mathrm{Ma}_1) - F(\mathrm{Ma}_2)",
            r"\frac{T_2}{T_1} = \frac{2 + (k - 1)\,\mathrm{Ma}_1^2}{2 + (k - 1)\,\mathrm{Ma}_2^2}",
            r"\frac{p_2}{p_1} = \frac{\mathrm{Ma}_1}{\mathrm{Ma}_2}\sqrt{\frac{T_2}{T_1}}",
        ],
    },
    "mechanical/P-409": {
        "group": "gas-steam-flow",
        "slug": "p-409-gas-transmission-flow",
        "guidance": (
            "Use this for long gas pipelines, kilometres rather than metres: capacity between two pressures, or "
            "the delivery pressure at a given flow. Choose the equation your company or code uses; the general "
            "equation with a calculated friction factor is the neutral choice. For plant piping and short "
            "lines use P-405 instead. Pressures are absolute and the flow is at the base conditions you choose."
        ),
        "formulas_latex": [
            r"Q_n = C\,E\left(\frac{T_b}{p_b}\right)^{a}\left(\frac{p_1^2 - p_2^2}{L\,S^{b}\,T\,Z}\right)^{c} d^{\,e}",
            r"\text{general: } Q_n = \frac{\pi}{4}\sqrt{\frac{R}{M_{air}}}\;E\,\frac{T_b}{p_b}\left(\frac{(p_1^2 - p_2^2)\,d^5}{f\,L\,S\,T\,Z}\right)^{0.5}",
            r"\text{Weymouth: } C = 137.33,\ a = 1,\ b = 1,\ c = 0.5,\ e = 2.667",
            r"\text{Panhandle A: } C = 158.02,\ a = 1.0788,\ b = 0.8539,\ c = 0.5394,\ e = 2.6182",
            r"\text{Panhandle B: } C = 152.88,\ a = 1.02,\ b = 0.961,\ c = 0.51,\ e = 2.53",
            r"F = \frac{2}{\sqrt{f}}",
        ],
    },
    "mechanical/P-410": {
        "group": "gas-steam-flow",
        "slug": "p-410-low-pressure-gas-flow",
        "guidance": (
            "Use this for gas distribution mains and building gas piping at low pressure: Spitzglass when the "
            "drop is a few percent of the absolute pressure, IGT for distribution mains with larger drops. For "
            "long transmission lines use P-409."
        ),
        "formulas_latex": [
            r"Q_n = 125.106\,\frac{T_b}{p_b}\,E\,d^{2.5}\sqrt{\frac{2\,(p_1 - p_2)\,(p_b + 1210)}{L\,S\,T\,Z\,(1 + 0.09144/d + 1.1811\,d)}}",
            r"Q_n = 24.6241\,\frac{T_b}{p_b}\,E\left(\frac{p_1^2 - p_2^2}{T\,L\,Z}\right)^{5/9}\frac{d^{8/3}}{S^{4/9}\,\mu^{1/9}}",
        ],
    },
    "mechanical/P-411": {
        "group": "gas-steam-flow",
        "slug": "p-411-compressed-air-pipe",
        "guidance": (
            "Use this to size a compressed air main or branch, or to check the drop of an existing one, from "
            "the compressor's free air delivery. Add the equivalent length of fittings to the pipe length, and "
            "keep the whole fixed network within about 0.1 bar."
        ),
        "formulas_latex": [
            r"\Delta p = \frac{450\,q_c^{1.85}\,l}{d^5\,p}",
            r"d_{\min} = \left(\frac{450\,q_c^{1.85}\,l}{\Delta p_{\mathrm{allow}}\,p}\right)^{1/5}",
            r"v = \frac{q_c\,(1.01325/p)}{\pi d^2/4}",
        ],
    },
    "mechanical/P-412": {
        "group": "gas-steam-flow",
        "slug": "p-412-control-valve-gas",
        "guidance": (
            "Use this to find the Kv or Cv a control valve needs at one operating point of a gas, vapour or "
            "steam service, including the expansion factor and the check for choked flow. Give the valve and "
            "pipe sizes when the valve is smaller than the line. Run it at minimum, normal and maximum flow, "
            "and check noise and outlet velocity separately."
        ),
        "formulas_latex": [
            r"x = \frac{p_1 - p_2}{p_1},\quad F_\gamma = \frac{k}{1.4}",
            r"Y = 1 - \frac{x}{3\,F_\gamma\,x_{TP}},\quad x \le F_\gamma\,x_{TP}",
            r"K_v = \frac{Q_n}{N_9\,F_P\,p_1\,Y}\sqrt{\frac{M\,T\,Z}{x}}",
            r"F_P = \frac{1}{\sqrt{1 + \frac{\Sigma\zeta}{N_2}\left(\frac{K_v}{d^2}\right)^2}},\quad x_{TP} = \frac{x_T/F_P^2}{1 + \frac{x_T\,\zeta_1}{N_5}\left(\frac{K_v}{d^2}\right)^2}",
        ],
    },
    "mechanical/P-413": {
        "group": "gas-steam-flow",
        "slug": "p-413-gas-orifice-flow",
        "guidance": (
            "Use this for gas, vapour or steam flow through a metering orifice plate, or through a restriction "
            "orifice whose downstream pressure stays above about three quarters of the upstream pressure. Give "
            "the absolute upstream pressure. For a restriction orifice at a larger drop, compare with the "
            "critical flow from P-408."
        ),
        "formulas_latex": [
            r"\rho_1 = \frac{p_1\,M}{Z\,R\,T}",
            r"\varepsilon = 1 - \left(0.351 + 0.256\,\beta^4 + 0.93\,\beta^8\right)\left[1 - \left(\frac{p_2}{p_1}\right)^{1/k}\right]",
            r"q_m = \frac{C}{\sqrt{1 - \beta^4}}\,\varepsilon\,\frac{\pi}{4}\,d_o^2\,\sqrt{2\,\Delta p\,\rho_1}",
            r"\Delta\varpi = \Delta p\,\frac{\sqrt{1 - \beta^4\,(1 - C^2)} - C\,\beta^2}{\sqrt{1 - \beta^4\,(1 - C^2)} + C\,\beta^2}",
        ],
    },
    "mechanical/P-414": {
        "group": "gas-steam-flow",
        "slug": "p-414-steam-pipe-sizing",
        "guidance": (
            "Use this to check or pick the size of a steam main: it gives the velocity and the pressure "
            "drop for saturated or superheated steam, and the bore that would give a velocity you choose. "
            "Good while the drop is under about a tenth of the inlet pressure."
        ),
        "formulas_latex": [
            r"v = \frac{4\,\dot{m}}{\pi D^2 \rho}",
            r"f = \left(2\log_{10}\frac{3.7\,D}{\varepsilon}\right)^{-2}",
            r"\Delta p = \left(\frac{f L}{D} + \Sigma K\right)\frac{\rho v^2}{2}",
            r"D_t = \sqrt{\frac{4\,\dot{m}}{\pi \rho\,v_t}}",
        ],
    },
    "mechanical/P-415": {
        "group": "gas-steam-flow",
        "slug": "p-415-flash-steam",
        "guidance": (
            "Use this to find how much flash steam comes off when hot condensate is discharged to a lower "
            "pressure, for sizing a flash vessel, a vent or a condensate return line. Pressures are "
            "absolute."
        ),
        "formulas_latex": [
            r"x = \frac{h_1 - h_{f2}}{h_{fg2}}",
            r"\dot{m}_s = x\,\dot{m}",
            r"\dot{m}_c = (1 - x)\,\dot{m}",
            r"Q_s = \dot{m}_s\,v_{g2}",
        ],
    },
    "mechanical/P-416": {
        "group": "gas-steam-flow",
        "slug": "p-416-condensate-line-sizing",
        "guidance": (
            "Use this for the line between steam traps and the condensate receiver or flash vessel. The "
            "flash steam, not the water, fills the pipe, so the line is much larger than a liquid line for "
            "the same flow. Pumped condensate lines are sized as liquid lines instead."
        ),
        "formulas_latex": [
            r"x = \frac{h_{f1} - h_{f2}}{h_{fg2}}",
            r"\frac{1}{\rho_m} = x\,v_{g2} + (1 - x)\,v_{f2}",
            r"Q_m = \frac{\dot m}{\rho_m}",
            r"v = \frac{4\,Q_m}{\pi d^2}",
            r"d_{\mathrm{req}} = \sqrt{\frac{4\,Q_m}{\pi\,v_{\mathrm{lim}}}}",
        ],
    },
    "mechanical/P-417": {
        "group": "gas-steam-flow",
        "slug": "p-417-steam-condensate-load",
        "guidance": (
            "Use this to find the condensate a steam main produces while it warms up from cold and once it "
            "is running, as the load for drain points and steam traps. Take the pipe mass from the pipe "
            "tables and the running heat loss from the bare or insulated pipe heat loss calculations."
        ),
        "formulas_latex": [
            r"M = m_p\,L + M_f",
            r"m_w = \frac{M\,c\,(T_s - T_0)}{h_{fg}}",
            r"\dot{m}_w = \frac{m_w}{t}",
            r"\dot{m}_r = \frac{q\,L}{h_{fg}}",
        ],
    },
    "mechanical/P-419": {
        "group": "gas-steam-flow",
        "slug": "p-419-vessel-blowdown-time",
        "guidance": (
            "Use this to estimate how long a gas-filled vessel or isolated pipe section takes to vent down "
            "through an orifice or blowdown valve, or to size the orifice for a target time. Run both the "
            "isothermal and the adiabatic case: the real time lies between them, and the adiabatic case "
            "shows how cold the gas can get."
        ),
        "formulas_latex": [
            r"\tau = \frac{V}{C_d\,A\,\psi\,c_1},\quad c_1 = \sqrt{\frac{Z\,R\,T_1}{M}},\quad \psi = \sqrt{k}\left(\frac{2}{k+1}\right)^{\frac{k+1}{2(k-1)}}",
            r"t = \tau\,\ln\frac{p_1}{p_2}\quad\text{(isothermal, choked)}",
            r"t = \tau\,\frac{2}{k-1}\left[\left(\frac{p_1}{p_2}\right)^{\frac{k-1}{2k}} - 1\right]\quad\text{(adiabatic, choked)}",
            r"T_2 = T_1\left(\frac{p_2}{p_1}\right)^{\frac{k-1}{k}}\quad\text{(adiabatic)}",
            r"p_c = p_b\left(\frac{k+1}{2}\right)^{\frac{k}{k-1}}",
            r"\dot{m}_1 = \frac{C_d\,A\,p_1\,\psi}{c_1}",
        ],
    },
    "mechanical/P-420": {
        "group": "gas-steam-flow",
        "slug": "p-420-pipeline-line-pack",
        "guidance": (
            "Use this to find how much gas a pipeline section holds, for inventory, blowdown or purge "
            "planning. Give the bore, length, end pressures, gas temperature and Z, and say which reference "
            "conditions the volume should be stated at. Run it at two pressure profiles to get usable line pack."
        ),
        "formulas_latex": [
            r"V = \frac{\pi}{4}\,d^2\,L",
            r"p_{avg} = \frac{2}{3}\left(p_1 + p_2 - \frac{p_1\,p_2}{p_1 + p_2}\right)",
            r"V_n = V\,\frac{p_{avg}}{p_n}\,\frac{T_n}{T}\,\frac{1}{Z}",
            r"m = \frac{p_{avg}\,V\,M}{Z\,R\,T}",
        ],
    },
    "mechanical/P-421": {
        "group": "gas-steam-flow",
        "slug": "p-421-joule-thomson-cooling",
        "guidance": (
            "Use this to estimate how cold a gas gets after a pressure-reducing valve, choke or leak: for "
            "hydrate and icing checks at gas regulating stations and for the minimum design temperature "
            "downstream. Give a Joule-Thomson coefficient for the gas from property data."
        ),
        "formulas_latex": [
            r"\Delta T = -\mu_{JT}\,(p_1 - p_2)",
            r"T_2 = T_1 + \Delta T",
        ],
    },
    "mechanical/P-423": {
        "group": "gas-steam-flow",
        "slug": "p-423-homogeneous-two-phase",
        "guidance": (
            "Use this for a first estimate of two-phase pressure drop when gas and liquid are well mixed: high "
            "velocity, high pressure, flashing condensate or mist flow. It treats the mixture as one fluid. "
            "When the warning about slip appears, compare with P-424. For long lines where the quality "
            "changes, run it in segments."
        ),
        "formulas_latex": [
            r"\frac{1}{\rho_h} = \frac{x}{\rho_g} + \frac{1 - x}{\rho_l}",
            r"\text{McAdams: } \frac{1}{\mu_h} = \frac{x}{\mu_g} + \frac{1 - x}{\mu_l}",
            r"Re = \frac{G\,d}{\mu_h}",
            r"\Delta p_f = f\,\frac{L}{d}\,\frac{G^2}{2\,\rho_h}",
            r"\Delta p_z = \rho_h\,g\,\Delta z",
            r"\alpha = \frac{x\,\rho_h}{\rho_g}",
        ],
    },
    "mechanical/P-424": {
        "group": "gas-steam-flow",
        "slug": "p-424-lockhart-martinelli-drop",
        "guidance": (
            "Use this for the friction pressure drop of gas-liquid flow in horizontal pipes when the phases do "
            "not move as one mixture: stratified, slug or annular flow at low to moderate pressure. "
            "lockhart_martinelli is the classical estimate; chisholm_b suits higher mass flux. Expect an "
            "uncertainty of 30 % or more and keep a margin."
        ),
        "formulas_latex": [
            r"X^2 = \frac{\Delta p_l}{\Delta p_g}",
            r"\phi_l^2 = 1 + \frac{C}{X} + \frac{1}{X^2}",
            r"\Delta p_f = \phi_l^2\,\Delta p_l",
            r"\Gamma^2 = \frac{\Delta p_{go}}{\Delta p_{lo}}",
            r"\phi_{lo}^2 = 1 + (\Gamma^2 - 1)\left(B\,x^{0.875}(1 - x)^{0.875} + x^{1.75}\right)",
            r"\Delta p_f = \phi_{lo}^2\,\Delta p_{lo}",
        ],
    },
    "mechanical/P-407": {
        "group": "gas-steam-flow",
        "slug": "p-407-net-expansion-factor",
        "guidance": (
            "Use this for a quick estimate of gas flow through a short line, vent or blowdown when you have "
            "the total resistance coefficient K: it gives the net expansion factor Y, the flow, and whether "
            "the outlet is sonic. Pressures are absolute. When the friction factor should follow the Reynolds "
            "number use P-406; for a plain orifice or nozzle use P-408."
        ),
        "formulas_latex": [
            r"\dot{m} = Y\,A\,\sqrt{\frac{2\,\rho_1\,\Delta p}{K}}",
            r"K = \frac{1 - \mathrm{Ma}_1^2}{k\,\mathrm{Ma}_1^2} - \frac{1 - \mathrm{Ma}_2^2}{k\,\mathrm{Ma}_2^2} "
            r"+ \frac{k + 1}{2k}\ln\frac{\mathrm{Ma}_1^2\left(2 + (k - 1)\mathrm{Ma}_2^2\right)}"
            r"{\mathrm{Ma}_2^2\left(2 + (k - 1)\mathrm{Ma}_1^2\right)}",
            r"\frac{p_2}{p_1} = \frac{\mathrm{Ma}_1}{\mathrm{Ma}_2}\sqrt{\frac{2 + (k - 1)\mathrm{Ma}_1^2}"
            r"{2 + (k - 1)\mathrm{Ma}_2^2}}",
            r"Y = \mathrm{Ma}_1\sqrt{\frac{k\,K\,p_1}{2\,\Delta p}}",
            r"x_s = 1 - \mathrm{Ma}_{1s}\sqrt{\frac{2 + (k - 1)\mathrm{Ma}_{1s}^2}{k + 1}} \quad "
            r"(\mathrm{Ma}_2 = 1)",
        ],
    },
    "mechanical/P-408": {
        "group": "gas-steam-flow",
        "slug": "p-408-gas-nozzle-orifice-flow",
        "guidance": (
            "Use this for the gas flow through a nozzle, a restriction orifice, a small hole or a leak between "
            "two pressures. It decides between subcritical and choked flow itself. Pressures are absolute and "
            "the discharge coefficient must be given: near 1 for a rounded nozzle, about 0.6 for a sharp edge. "
            "It is not a flow-meter or relief-valve sizing calculation."
        ),
        "formulas_latex": [
            r"r = \frac{p_2}{p_1};\quad r_c = \left(\frac{2}{k + 1}\right)^{k/(k - 1)}",
            r"\dot{m} = C_d\,A\,p_1\sqrt{\frac{2\,M}{Z\,R\,T_1}\,\frac{k}{k - 1}\left(r^{2/k} - r^{(k + 1)/k}\right)} \quad (r > r_c)",
            r"\dot{m} = C_d\,A\,p_1\sqrt{\frac{k\,M}{Z\,R\,T_1}}\left(\frac{2}{k + 1}\right)^{\frac{k + 1}{2\,(k - 1)}} \quad (r \le r_c)",
        ],
    },
    "mechanical/P-425": {
        "group": "gas-steam-flow",
        "slug": "p-425-friedel-msh-drop",
        "guidance": (
            "Use this as a second opinion on the two-phase friction pressure drop beside Lockhart-Martinelli "
            "(mechanical/P-424). friedel is widely recommended for liquids of low viscosity, such as "
            "water-steam and refrigerants; muller_steinhagen_heck is a simple, robust interpolation that "
            "needs no surface tension. Run more than one method and keep a margin of 30 % or more."
        ),
        "formulas_latex": [
            r"\Delta p_f = \phi_{lo}^2\,\Delta p_{lo},\quad \phi_{lo}^2 = E + \frac{3.24\,F\,H}{Fr^{0.0454}\,We^{0.035}}",
            r"E = (1 - x)^2 + x^2\,\frac{\rho_l\,f_{go}}{\rho_g\,f_{lo}},\quad F = x^{0.78}(1 - x)^{0.224}",
            r"H = \left(\frac{\rho_l}{\rho_g}\right)^{0.91}\left(\frac{\mu_g}{\mu_l}\right)^{0.19}\left(1 - \frac{\mu_g}{\mu_l}\right)^{0.7}",
            r"Fr = \frac{G^2}{g\,d\,\rho_h^2},\quad We = \frac{G^2\,d}{\sigma\,\rho_h},\quad \frac{1}{\rho_h} = \frac{x}{\rho_g} + \frac{1 - x}{\rho_l}",
            r"\Delta p_f = \left[\Delta p_{lo} + 2\,(\Delta p_{go} - \Delta p_{lo})\,x\right](1 - x)^{1/3} + \Delta p_{go}\,x^3",
        ],
    },
    "mechanical/P-427": {
        "group": "gas-steam-flow",
        "slug": "p-427-horizontal-flow-regime",
        "guidance": (
            "Use this to see which flow pattern a horizontal gas-liquid line will run in, mainly to find out "
            "whether it will slug. Give the properties of both phases at flowing conditions. Treat a point "
            "close to a boundary as either regime, and do not use the map for inclined or vertical lines."
        ),
        "formulas_latex": [
            r"v_{sl} = \frac{\dot{m}\,(1 - x)}{\rho_l\,A},\quad v_{sg} = \frac{\dot{m}\,x}{\rho_g\,A},\quad A = \frac{\pi d^2}{4}",
            r"X = \left(\frac{\rho_g}{1.294}\right)^{0.333}\left(\frac{0.0724\,\rho_l}{999.55\,\sigma}\right)^{0.25}\left(\frac{\mu_g}{1.8\times10^{-5}}\right)^{0.2}",
            r"Y = \left(\frac{0.0724\,\rho_l}{999.55\,\sigma}\right)^{0.25}\left(\frac{\mu_l}{10^{-3}}\right)^{0.2}",
            r"\text{regime} = f\left(v_{sg},\, v_{sl};\ \text{map boundaries scaled by } X \text{ and } Y\right)",
        ],
    },
    "mechanical/P-429": {
        "group": "gas-steam-flow",
        "slug": "p-429-void-fraction-slip",
        "guidance": (
            "Use this to turn a quality (gas mass fraction) into the share of the pipe actually filled with "
            "gas, the liquid holdup and the in-situ density for static head or liquid inventory. Pick the slip "
            "model deliberately and compare with the homogeneous value that is always reported."
        ),
        "formulas_latex": [
            r"\alpha = \frac{1}{1 + \frac{1 - x}{x}\,\frac{\rho_g}{\rho_l}\,S}",
            r"S = 1 \text{ (homogeneous)},\quad S = \left(\frac{\rho_l}{\rho_g}\right)^{1/3} \text{ (Zivi)}",
            r"S = \sqrt{1 - x\left(1 - \frac{\rho_l}{\rho_g}\right)} \text{ (Chisholm)}",
            r"S = K + (1 - K)\sqrt{\frac{\rho_l/\rho_g + K\,X}{1 + K\,X}},\quad X = \frac{1 - x}{x},\quad K = 0.4 \text{ (Smith)}",
            r"\rho_m = \alpha\,\rho_g + (1 - \alpha)\,\rho_l,\quad H_l = 1 - \alpha",
        ],
    },
    "mechanical/P-430": {
        "group": "gas-steam-flow",
        "slug": "p-430-erosional-velocity",
        "guidance": (
            "Use this as a screening limit on velocity in gas, liquid and two-phase production lines by the "
            "API RP 14E formula. Give the density of the stream at flowing conditions; for two-phase flow use "
            "the mixture density. It does not cover sand erosion, and for clean single-phase service noise and "
            "pressure drop usually govern before erosion does."
        ),
        "formulas_latex": [
            r"V_e = \frac{C}{\sqrt{\rho_m}} \quad (V_e\ \text{in ft/s},\ \rho_m\ \text{in lb/ft}^3)",
            r"V_e = \frac{1.22\,C}{\sqrt{\rho_m}} \quad (V_e\ \text{in m/s},\ \rho_m\ \text{in kg/m}^3)",
            r"d_{\min} = \sqrt{\frac{4\,Q}{\pi\,V_e}}",
        ],
    },
    "mechanical/P-431": {
        "group": "gas-steam-flow",
        "slug": "p-431-slug-flow-force",
        "guidance": (
            "Use this to size supports and anchors on a two-phase line that can run in slug flow: it gives "
            "the force of a liquid slug on a bend and along a straight leg. Give the liquid density, the bore "
            "and the slug velocity (about the mixture velocity in steady slug flow). It does not tell you "
            "whether slugs form."
        ),
        "formulas_latex": [
            r"F_m = \rho_l\,A\,v^2,\quad A = \frac{\pi\,d^2}{4}",
            r"F_r = F_m\,\sqrt{2\,(1 - \cos\theta)}",
            r"F_d = DLF \cdot F_r,\quad F_{leg} = DLF \cdot F_m",
            r"t_s = \frac{L_s}{v}",
        ],
    },
    "mechanical/P-501": {
        "group": "surge",
        "slug": "p-501-pressure-wave-speed",
        "guidance": (
            "Use this to get the water hammer wave speed of a liquid line before estimating surge with P-502. "
            "Give the bulk modulus and density of the liquid, the pipe bore and wall, the modulus of the pipe "
            "material and how the pipe is restrained. Free gas in the liquid lowers the wave speed far below "
            "this result."
        ),
        "formulas_latex": [
            r"a_0 = \sqrt{\frac{K}{\rho}}",
            r"a = \frac{a_0}{\sqrt{1 + \dfrac{K}{E}\,\dfrac{D}{e}\,c_1}}",
            r"c_1 = 1 - \frac{\nu}{2} \ (\text{anchored upstream}),\quad 1 - \nu^2 \ (\text{anchored throughout}),\quad 1 \ (\text{expansion joints})",
        ],
    },
    "mechanical/P-502": {
        "group": "surge",
        "slug": "p-502-joukowsky-surge-pressure",
        "guidance": (
            "Use this for a first estimate of the pressure rise when a valve closes quickly or a pump trips. "
            "Give the liquid density, the wave speed from P-501 and the change of velocity. With the pipe "
            "length it gives the pipe period: a closure faster than that produces the full Joukowsky pressure. "
            "It is a screening value; lines that fail it need a transient analysis."
        ),
        "formulas_latex": [
            r"\Delta p = \rho\,a\,\Delta v",
            r"\Delta H = \frac{a\,\Delta v}{g}",
            r"T_r = \frac{2\,L}{a}",
            r"\Delta p_{\text{slow}} \approx \Delta p\,\frac{T_r}{t_c} \quad (t_c > T_r)",
        ],
    },
    "mechanical/P-503": {
        "group": "surge",
        "slug": "p-503-slow-closure-surge",
        "guidance": (
            "Use this when a valve closes more slowly than the pipe period, where the Joukowsky pressure is too "
            "pessimistic. Give the effective closure time, not the stroke time. The Michaud value is the "
            "usual quick estimate; with the static head the Allievi value for uniform closure of the valve area "
            "is also returned, and it can be the higher of the two when the Joukowsky head is several times the "
            "static head."
        ),
        "formulas_latex": [
            r"T_r = \frac{2L}{a}",
            r"\Delta H_{\mathrm{Michaud}} = \frac{2\,L\,v_0}{g\,t_c}",
            r"\zeta_t^2 + \zeta_{t-T_r}^2 - 2 = 2\rho_A\left(\tau_{t-T_r}\,\zeta_{t-T_r} - \tau_t\,\zeta_t\right),\quad \rho_A = \frac{a\,v_0}{2\,g\,H_0},\quad \tau_t = 1 - \frac{t}{t_c}",
            r"\Delta H_{\mathrm{Allievi}} = H_0\left(\max_t \zeta_t^2 - 1\right)",
        ],
    },
    "mechanical/P-504": {
        "group": "surge",
        "slug": "p-504-closure-time-surge",
        "guidance": (
            "Use this to find how slowly a valve must close to keep the surge within an allowable pressure rise. "
            "The answer is an effective closure time; the actuator stroke time has to be longer. If the "
            "allowable rise already covers the Joukowsky pressure, any closure time will do."
        ),
        "formulas_latex": [
            r"T_r = \frac{2L}{a},\quad \Delta p_J = \rho\,a\,v_0",
            r"t_c = \frac{2\,L\,\rho\,v_0}{\Delta p_{\mathrm{allow}}}",
            r"\text{Allievi: smallest } t_c \ge T_r \text{ with } \Delta H(t_c) \le \frac{\Delta p_{\mathrm{allow}}}{\rho\,g}",
        ],
    },
    "mechanical/P-505": {
        "group": "surge",
        "slug": "p-505-surge-unbalanced-force",
        "guidance": (
            "Use this to size restraints and check supports for water hammer. Give the surge pressure and the "
            "bore; add the leg length, wave speed and pressure rise time to allow for a wave front longer than "
            "the leg. Apply the design force along each straight leg in turn."
        ),
        "formulas_latex": [
            r"A = \frac{\pi}{4}\,d^2",
            r"F = \Delta p\,A\,\min\!\left(1,\ \frac{L}{a\,t_r}\right)",
            r"F_d = \mathrm{DLF}\cdot F",
        ],
    },
    "mechanical/P-506": {
        "group": "surge",
        "slug": "p-506-liquid-column-acceleration",
        "guidance": (
            "Use this for slow changes of flow, where the liquid in the line moves as one mass: how long a "
            "gravity line takes to come up to speed after a valve opens, or how much head it takes to speed "
            "up or slow down the column over a given time. For fast valve closure use P-502 or P-503."
        ),
        "formulas_latex": [
            r"\frac{L}{g}\,\frac{dv}{dt} = H\left(1 - \frac{v^2}{v_f^2}\right)",
            r"v = v_f\tanh\frac{t}{\tau},\quad \tau = \frac{L\,v_f}{g\,H}",
            r"t_e = \frac{\tau}{2}\ln\frac{1+\varphi}{1-\varphi}",
            r"a_0 = \frac{g\,H}{L}",
            r"h_i = \frac{L\,\Delta v}{g\,\Delta t}",
        ],
    },
    "mechanical/P-507": {
        "group": "surge",
        "slug": "p-507-valve-dynamic-load-factor",
        "guidance": (
            "Use this when a force comes on quickly as a valve opens or closes, such as a safety valve "
            "reaction. It gives the factor by which the piping response exceeds the static one, from the "
            "rise time and the natural period. Use the envelope value unless both times are well known."
        ),
        "formulas_latex": [
            r"T = \frac{1}{f_n}",
            r"DLF = 1 + \frac{\left|\sin(\pi t_o / T)\right|}{\pi t_o / T},\quad DLF = 2 \ \text{for } t_o = 0",
            r"DLF_{env} = 2 \ (t_o/T \le 0.5),\quad DLF_{env} = 1 + \frac{T}{\pi t_o} \ (t_o/T > 0.5)",
            r"F_{dyn} = DLF \cdot F,\quad F_{env} = DLF_{env} \cdot F",
        ],
    },
    "mechanical/P-601": {
        "group": "pipe-stress",
        "slug": "p-601-pipe-thermal-expansion",
        "guidance": (
            "Use this for how much a pipe run grows or shrinks between installation and operating temperature. "
            "Give the mean expansion coefficient of the material over that temperature range. The result feeds "
            "the leg and loop sizing in P-613 and P-614 and the screening rule in P-612."
        ),
        "formulas_latex": [
            r"\Delta T = T_{\mathrm{op}} - T_{\mathrm{inst}}",
            r"\Delta L = \alpha\,L\,\Delta T",
        ],
    },
    "mechanical/P-602": {
        "group": "pipe-stress",
        "slug": "p-602-restrained-thermal-stress",
        "guidance": (
            "Use this to see the stress and anchor force when a straight pipe is held so it cannot expand: "
            "between two anchors, buried, or cast into a wall. Give the pipe size as well to get the force. The "
            "numbers are usually large enough to show that the line needs flexibility."
        ),
        "formulas_latex": [
            r"\sigma_T = E\,\alpha\,\Delta T",
            r"F = \sigma_T\,A",
        ],
    },
    "mechanical/P-603": {
        "group": "pipe-stress",
        "slug": "p-603-pressure-stress-end-thrust",
        "guidance": (
            "Use this for the hoop and longitudinal stress that internal pressure puts in a pipe wall, and for "
            "the pressure end force that an anchor, a blind flange or the tie rods of an expansion joint must "
            "carry. For a code wall thickness use P-201; for thick walls use P-209."
        ),
        "formulas_latex": [
            r"\sigma_h = \frac{P\,(D - t)}{2\,t}",
            r"\sigma_L = \frac{P\,d^2}{D^2 - d^2}",
            r"F_p = P\,\frac{\pi\,d^2}{4}",
        ],
    },
    "mechanical/P-604": {
        "group": "pipe-stress",
        "slug": "p-604-b313-allowable-stress-range",
        "guidance": (
            "Use this for the allowable displacement stress range S_A that the expansion stress of an ASME B31.3 "
            "line is compared with. Give the basic allowable stress cold and hot and the number of temperature "
            "cycles over the plant life. Give the sustained stress as well to get the higher liberal allowable."
        ),
        "formulas_latex": [
            r"f = 6\,N^{-0.2},\quad 0.15 \le f \le f_m",
            r"S_A = f\,(1.25\,S_c + 0.25\,S_h)",
            r"S_A = f\,\left(1.25\,(S_c + S_h) - S_L\right)",
        ],
    },
    "mechanical/P-605": {
        "group": "pipe-stress",
        "slug": "p-605-b313-displacement-stress-range",
        "guidance": (
            "Use this to turn the moment ranges from a flexibility analysis at one point (an elbow, a tee, an "
            "anchor) into the ASME B31.3 displacement stress range S_E. Take the stress intensification factors "
            "from P-607 and compare the result with S_A from P-604."
        ),
        "formulas_latex": [
            r"S_b = \frac{\sqrt{(i_i\,M_i)^2 + (i_o\,M_o)^2}}{Z}",
            r"S_t = \frac{i_t\,M_t}{2\,Z}",
            r"S_a = \frac{i_a\,F_a}{A}",
            r"S_E = \sqrt{(|S_a| + S_b)^2 + 4\,S_t^2}",
        ],
    },
    "mechanical/P-606": {
        "group": "pipe-stress",
        "slug": "p-606-b313-sustained-stress",
        "guidance": (
            "Use this for the ASME B31.3 sustained stress check at one point: pressure plus the bending moments "
            "from weight, compared with S_h. For wind, earthquake or relief loads choose the occasional case and "
            "give the combined moments; the limit is then 1.33 S_h. Take the stress intensification factors from "
            "P-607."
        ),
        "formulas_latex": [
            r"I_i = \max(0.75\,i_i,\ 1);\quad I_o = \max(0.75\,i_o,\ 1)",
            r"S_b = \frac{\sqrt{(I_i\,M_i)^2 + (I_o\,M_o)^2}}{Z}",
            r"S_t = \frac{M_t}{2\,Z}",
            r"S_a = \left|\frac{P\,A_i}{A_m} + \frac{F_a}{A_m}\right|",
            r"S_L = \sqrt{(S_a + S_b)^2 + (2\,S_t)^2}",
        ],
    },
    "mechanical/P-607": {
        "group": "pipe-stress",
        "slug": "p-607-flexibility-sif-factors",
        "guidance": (
            "Use this to get the stress intensification factors and the flexibility factor of an elbow, bend, "
            "mitre bend or tee for the stress checks in P-605 and P-606. Give the outside diameter and wall of "
            "the matching pipe and the dimension the component needs. The formulas are those of B31.3 Appendix D "
            "before the code referred to ASME B31J."
        ),
        "formulas_latex": [
            r"r_2 = \frac{D - T}{2}",
            r"h = \frac{T\,R_1}{r_2^2};\quad k = \frac{1.65}{h};\quad i_o = \frac{0.75}{h^{2/3}};\quad i_i = \frac{0.9}{h^{2/3}}",
            r"h = \frac{\cot\theta\,T\,s}{2\,r_2^2} \ \text{or}\ \frac{(1 + \cot\theta)\,T}{2\,r_2};\quad k = \frac{1.52}{h^{5/6}};\quad i = \frac{0.9}{h^{2/3}}",
            r"h = \frac{3.1\,T}{r_2},\ \frac{(T + T_r/2)^{2.5}}{T^{1.5}\,r_2},\ \frac{T}{r_2},\ \left(1 + \frac{r_x}{r_2}\right)\frac{T}{r_2},\ \frac{3.3\,T}{r_2}",
            r"k = 1;\quad i_o = \frac{0.9}{h^{2/3}};\quad i_i = 0.75\,i_o + 0.25",
            r"k,\ i \times h^{1/6} \ (\text{one end flanged}),\ h^{1/3} \ (\text{both});\quad k,\ i \ge 1",
        ],
    },
    "mechanical/P-612": {
        "group": "pipe-stress",
        "slug": "p-612-b313-flexibility-screening",
        "guidance": (
            "Use this quick ASME B31.3 rule to see whether a simple line between two anchors, of one size and "
            "with no supports that restrain it, needs a formal flexibility analysis. Give the displacement to "
            "absorb, the developed pipe length and the straight distance between the anchors. It says nothing "
            "about anchor or nozzle loads."
        ),
        "formulas_latex": [
            r"K_1 = 208\,000\,\frac{S_A}{E_a}",
            r"\frac{D\,y}{(L - U)^2} \le K_1",
        ],
    },
    "mechanical/P-613": {
        "group": "pipe-stress",
        "slug": "p-613-guided-cantilever-method",
        "guidance": (
            "Use this at layout stage for the length of pipe leg needed to take up a sideways movement by "
            "bending, for example the leg at right angles to a run that expands. Give the expansion from P-601 "
            "and the allowable stress range from P-604. With a leg length it returns the stress in that leg "
            "instead."
        ),
        "formulas_latex": [
            r"L_{\mathrm{req}} = \sqrt{\frac{3\,E\,D\,\delta}{S_A}}",
            r"S = \frac{3\,E\,D\,\delta}{L^2}",
            r"F = \frac{12\,E\,I\,\delta}{L^3}",
            r"M = \frac{6\,E\,I\,\delta}{L^2}",
        ],
    },
    "mechanical/P-614": {
        "group": "pipe-stress",
        "slug": "p-614-expansion-loop-sizing",
        "guidance": (
            "Use this for a first size of an L-bend, Z-bend or U-loop that absorbs a known thermal expansion. "
            "Give the total expansion from P-601 and the allowable stress range from P-604. The result is a "
            "layout estimate on the safe side; confirm the final layout and the anchor loads with a flexibility "
            "analysis."
        ),
        "formulas_latex": [
            r"H = \sqrt{\frac{3\,E\,D\,\Delta}{S_A}} \quad (\text{L-bend, Z-bend})",
            r"H = \sqrt{\frac{1.5\,E\,D\,\Delta}{S_A}};\quad W = (W/H)\,H \quad (\text{U-loop})",
        ],
    },
    "mechanical/P-616": {
        "group": "pipe-stress",
        "slug": "p-616-cold-spring-reactions",
        "guidance": (
            "Use this to see how much cold spring reduces the load on anchors or equipment nozzles in a "
            "simple two-anchor system. You need the reaction range from a flexibility analysis without cold "
            "spring. Cold spring does not reduce the displacement stress range."
        ),
        "formulas_latex": [
            r"R_m = R\left(1 - \frac{2\,C}{3}\right)\frac{E_m}{E_a}",
            r"C_1 = 1 - \frac{S_h\,E_a}{S_E\,E_m} \ge 0",
            r"R_a = \max(C,\,C_1)\,R",
        ],
    },
    "mechanical/P-617": {
        "group": "pipe-stress",
        "slug": "p-617-expansion-joint-forces",
        "guidance": (
            "Use this for the load an untied bellows expansion joint puts on the main anchors. Take the "
            "effective area and spring rate from the bellows data sheet, and give the test pressure, which "
            "usually governs. Tied, hinged and gimbal joints do not load the anchors this way."
        ),
        "formulas_latex": [
            r"A_e = \frac{\pi d_m^2}{4}",
            r"F_p = p\,A_e",
            r"F_s = k\,x",
            r"F = F_p + F_s",
        ],
    },
    "mechanical/P-212": {
        "group": "pressure-design",
        "slug": "p-212-bend-thinning-flattening",
        "guidance": (
            "Use this when ordering pipe that will be bent, to choose a wall that still meets the required "
            "thickness at the outside of the bend, and to check a finished bend's measured flattening. The "
            "thinning is an estimate; accept the bend on measured thickness."
        ),
        "formulas_latex": [
            r"t_{ext} = \frac{T\,R}{R + D/2},\quad \text{thinning} = 100\left(1 - \frac{t_{ext}}{T}\right)",
            r"t_{int} = \frac{T\,R}{R - D/2}",
            r"T_{geo} = t_m\,\frac{R + D/2}{R}",
            r"T_{rec} = k\,t_m,\quad k = 1.25,\ 1.14,\ 1.08,\ 1.06 \text{ at } R/D = 3,\ 4,\ 5,\ \ge 6",
            r"\text{flattening} = 100\,\frac{D_{\max} - D_{\min}}{D} \le 8\,\% \text{ (internal)},\ 3\,\% \text{ (external)}",
            r"u = 200\,\frac{D_{\max} - D_{\min}}{D_{\max} + D_{\min}}",
        ],
    },
    "mechanical/P-213": {
        "group": "pressure-design",
        "slug": "p-213-miter-bend-pressure",
        "guidance": (
            "Use this to rate a fabricated miter (segmented) bend for internal pressure under B31.3. Give the "
            "cut angle, which is half the direction change at each joint, and for a multi-cut bend the "
            "centreline radius. Miters are usually rated well below the straight pipe."
        ),
        "formulas_latex": [
            r"r_2 = \frac{D - T}{2}",
            r"P_{4a} = \frac{S E W (T-c)}{r_2}\cdot\frac{T-c}{(T-c) + 0.643\tan\theta\sqrt{r_2 (T-c)}}",
            r"P_{4b} = \frac{S E W (T-c)}{r_2}\cdot\frac{R_1 - r_2}{R_1 - 0.5\,r_2}",
            r"P_{4c} = \frac{S E W (T-c)}{r_2}\cdot\frac{T-c}{(T-c) + 1.25\tan\theta\sqrt{r_2 (T-c)}}",
            r"R_{1,\min} = \frac{A}{\tan\theta} + \frac{D}{2}",
        ],
    },
    "mechanical/P-705": {
        "group": "pipe-supports",
        "slug": "p-705-spring-hanger-variability",
        "guidance": (
            "Use this when a support point moves vertically with temperature and a rigid support would lift "
            "off or overload. It tells you whether a variable spring is acceptable or a constant support is "
            "needed, and gives the cold load to set the spring to."
        ),
        "formulas_latex": [
            r"\Delta F = k\,\Delta",
            r"V = \frac{\Delta F}{W_h}",
            r"W_c = W_h \pm \Delta F",
            r"k_{\max} = \frac{V_{\mathrm{allow}}\,W_h}{\Delta}",
        ],
    },
    "mechanical/P-706": {
        "group": "pipe-supports",
        "slug": "p-706-hanger-rod-capacity",
        "guidance": (
            "Use this to pick or check the threaded rod of a pipe hanger from the hanger load. Give the "
            "allowable stress of the governing code or hanger standard for the rod material and temperature. "
            "The clamp, the beam attachment and the structure have their own ratings."
        ),
        "formulas_latex": [
            r"A_r = \frac{\pi}{4}\left(D - \frac{1.3}{n}\right)^2",
            r"A_r = \frac{\pi}{4}\left(d - 1.22687\,P\right)^2",
            r"F_{\mathrm{allow}} = S\,A_r,\quad U = \frac{F}{F_{\mathrm{allow}}}",
        ],
    },
    "mechanical/P-707": {
        "group": "pipe-supports",
        "slug": "p-707-support-friction-force",
        "guidance": (
            "Use this for the horizontal load a thermally moving pipe puts on a sliding support, shoe or pipe "
            "rack beam. Give the operating load on the support and the friction coefficient of the sliding "
            "pair; add the axial and lateral movements to split the force, and the shoe height for the moment."
        ),
        "formulas_latex": [
            r"F_f = \mu\,N",
            r"F_a = F_f\,\frac{|\Delta_a|}{\sqrt{\Delta_a^2 + \Delta_l^2}},\quad F_l = F_f\,\frac{|\Delta_l|}{\sqrt{\Delta_a^2 + \Delta_l^2}}",
            r"M_f = F_f\,h",
        ],
    },
    "mechanical/P-708": {
        "group": "pipe-supports",
        "slug": "p-708-expansion-joint-guides",
        "guidance": (
            "Use this to space the alignment guides on a line with an untied axial bellows, so the pipe does "
            "not buckle under the pressure thrust. Check it at the test pressure, and also keep within the "
            "ordinary weight span."
        ),
        "formulas_latex": [
            r"I = \frac{\pi\left(D^4 - (D - 2t)^4\right)}{64}",
            r"F = p\,A_e \pm k\,x",
            r"L_{\max} = \pi\sqrt{\frac{E I}{n F}}",
            r"L_1 = 4D,\quad L_2 = 14D",
        ],
    },
    "mechanical/P-214": {
        "group": "pressure-design",
        "slug": "p-214-branch-reinforcement-area",
        "guidance": (
            "Use this when a branch pipe is welded straight into a header without a tee or a reinforced "
            "outlet fitting. It tells you whether the opening needs a reinforcing pad and whether a given "
            "pad is enough. A ratio of 1 or more passes."
        ),
        "formulas_latex": [
            r"t = \frac{P D}{2 (S E W + P Y)}",
            r"d_1 = \frac{D_b - 2 (T_b - c)}{\sin\beta}",
            r"d_2 = \max\left(d_1,\; (T_b - c) + (T_h - c) + \frac{d_1}{2}\right) \le D_h",
            r"L_4 = \min\left(2.5 (T_h - c),\; 2.5 (T_b - c) + T_r\right)",
            r"A_1 = t_h\,d_1\,(2 - \sin\beta)",
            r"A_2 = (2 d_2 - d_1)(T_h - t_h - c)",
            r"A_3 = \frac{2 L_4 (T_b - t_b - c)}{\sin\beta}",
            r"A_4 = \left(D_r - \frac{D_b}{\sin\beta}\right) T_r\,\frac{S_r}{S_h} + A_w",
            r"A_2 + A_3 + A_4 \ge A_1",
        ],
    },
    "mechanical/P-609": {
        "group": "pipe-stress",
        "slug": "p-609-b311-stress-equations",
        "guidance": (
            "Use this to check one point of a power piping system (boiler and steam lines under B31.1) once "
            "you have the moments from a stress analysis. It covers the sustained, occasional and thermal "
            "displacement checks in one go. For process piping under B31.3 use P-606 and P-605."
        ),
        "formulas_latex": [
            r"S_L = \frac{P D_o}{4 t_n} + \frac{0.75\,i\,M_A}{Z} \le S_h",
            r"S_O = S_L + \frac{0.75\,i\,M_B}{Z} \le k\,S_h",
            r"S_E = \frac{i\,M_C}{Z} \le S_A + f (S_h - S_L)",
            r"Z = \frac{\pi (D_o^4 - d^4)}{32 D_o}",
        ],
    },
    "mechanical/P-610": {
        "group": "pipe-stress",
        "slug": "p-610-pipeline-stresses",
        "guidance": (
            "Use this for cross-country oil and gas pipelines. Choose restrained for buried pipe, where "
            "temperature rise puts the pipe in compression, and unrestrained for above-ground runs free to "
            "expand. Each stress is compared with a fraction of the pipe's yield strength."
        ),
        "formulas_latex": [
            r"\sigma_h = \frac{P D}{2 t}",
            r"\sigma_L = \nu\,\sigma_h - E\,\alpha\,(T_2 - T_1) + \frac{F_a}{A} \pm \frac{i M}{Z}",
            r"\sigma_L = \frac{P D}{4 t} + \frac{F_a}{A} \pm \frac{i M}{Z}",
            r"\sigma_{eq} = \max\left(|\sigma_h - \sigma_L|,\; |\sigma_h|,\; |\sigma_L|\right)",
            r"\sigma_{vM} = \sqrt{\sigma_h^2 - \sigma_h \sigma_L + \sigma_L^2}",
        ],
    },
    "mechanical/P-619": {
        "group": "pipe-stress",
        "slug": "p-619-equivalent-cycles-factor",
        "guidance": (
            "Use this when a line sees several kinds of thermal cycle, such as daily swings plus occasional "
            "start-ups, to combine them into the equivalent cycle count and the factor f that B31.3 uses. Feed "
            "f or N into P-604."
        ),
        "formulas_latex": [
            r"r_i = \frac{S_i}{S_E}",
            r"N = N_E + \sum r_i^5\,N_i",
            r"f = 6\,N^{-0.2},\quad 0.15 \le f \le f_m",
        ],
    },
    "mechanical/P-622": {
        "group": "pipe-stress",
        "slug": "p-622-nozzle-load-check",
        "guidance": (
            "Use this after a pipe stress analysis to check the loads on a steam turbine nozzle (NEMA SM 23) or "
            "a compressor nozzle (API 617, 1.85 times NEMA). Give the resultant force and moment at the flange. "
            "It also returns how much moment is still allowed with that force. Not for API 610 pumps."
        ),
        "formulas_latex": [
            r"D_e = D\ (D \le 8\,\mathrm{in}),\quad \frac{16 + D}{3}\ (D > 8\,\mathrm{in})",
            r"U = \frac{3\,F_R + M_R}{k \cdot 500\,D_e}",
            r"D_c = D_t\ (D_t \le 9\,\mathrm{in}),\quad \frac{18 + D_t}{3}\ (D_t > 9\,\mathrm{in})",
            r"U_c = \frac{2\,F_c + M_c}{k \cdot 250\,D_c}",
        ],
    },
    "mechanical/P-626": {
        "group": "pipe-stress",
        "slug": "p-626-pipe-wind-load",
        "guidance": (
            "Use this for the sideways wind force on an exposed pipe, per metre and per span, for guide and "
            "support loads and the occasional-load stress check. Take the design wind speed, the code factors "
            "and the force coefficient from the wind code for the site."
        ),
        "formulas_latex": [
            r"q = \frac{\rho\,V^2}{2}",
            r"q_d = k\,q",
            r"w = q_d\,C_f\,D",
            r"F = w\,L",
        ],
    },
    "mechanical/P-627": {
        "group": "pipe-stress",
        "slug": "p-627-seismic-static-load",
        "guidance": (
            "Use this for the static equivalent earthquake load on piping in or on a structure, in the form "
            "of ASCE 7-16. It gives the horizontal and vertical forces as fractions of weight, ready to enter "
            "as g loads in a pipe stress analysis or to apply to the weight on a support."
        ),
        "formulas_latex": [
            r"C_h = \frac{F_p}{W_p} = \frac{0.4\,a_p\,S_{DS}\,(1 + 2 z/h)}{R_p / I_p}",
            r"0.3\,S_{DS}\,I_p \le C_h \le 1.6\,S_{DS}\,I_p",
            r"C_v = 0.2\,S_{DS}",
            r"F_p = C_h\,W_p,\quad F_v = C_v\,W_p",
        ],
    },
    "mechanical/P-628": {
        "group": "pipe-stress",
        "slug": "p-628-span-natural-frequency",
        "guidance": (
            "Use this to screen a straight pipe span for vibration: it gives the first bending natural "
            "frequency for the span, end condition and total weight per metre. Compare it with pump or "
            "compressor frequencies and keep it away from them. Runs with elbows or heavy valves vibrate at "
            "lower frequencies than this value."
        ),
        "formulas_latex": [
            r"m = \frac{w}{g}",
            r"f_n = \frac{\lambda^2}{2\pi L^2}\sqrt{\frac{E\,I}{m}}",
            r"\lambda^2 = 9.8696\ \text{(simple)},\ 15.418\ \text{(fixed-pinned)},\ 22.373\ \text{(fixed)},\ 3.5160\ \text{(cantilever)}",
        ],
    },
    "mechanical/P-629": {
        "group": "pipe-stress",
        "slug": "p-629-vortex-shedding-check",
        "guidance": (
            "Use this for exposed pipe spans, stacks and risers in wind or current, to see whether vortex "
            "shedding could match a natural frequency of the span. Get the natural frequency from P-628. "
            "It is a frequency screening only and gives no vibration amplitude."
        ),
        "formulas_latex": [
            r"f_s = \frac{St\,v}{D}",
            r"v_c = \frac{f_n\,D}{St}",
            r"V_r = \frac{v}{f_n\,D}",
            r"0.8 \le \frac{f_s}{f_n} \le 1.2 \;\Rightarrow\; \text{lock-in possible}",
        ],
    },
    "mechanical/P-630": {
        "group": "pipe-stress",
        "slug": "p-630-acoustic-induced-vibration",
        "guidance": (
            "Use this for gas lines downstream of relief valves, blowdown valves and other large pressure "
            "letdowns. It gives the sound power level that drives high-frequency fatigue at branches and "
            "welded attachments. Compare it with the allowable level of the guideline your project uses."
        ),
        "formulas_latex": [
            r"PWL = 10 \log_{10}\left[\left(\frac{p_1 - p_2}{p_1}\right)^{3.6} W^2 \left(\frac{T_1}{M}\right)^{1.2}\right] + 126.1 \ (+6 \ \text{sonic})",
            r"PWL_L = PWL - a\,\frac{L}{50\,D}",
            r"\text{margin} = PWL_{allow} - PWL_L",
        ],
    },
    "mechanical/P-701": {
        "group": "pipe-supports",
        "slug": "p-701-allowable-pipe-span",
        "guidance": (
            "Use this to space the supports of a straight horizontal pipe run. Give the total weight per metre "
            "(pipe, contents and insulation), the bending stress you allow for weight and the sag you accept. "
            "It returns the span by each limit and the smaller one. Put extra supports next to valves and "
            "other heavy items, which this does not include."
        ),
        "formulas_latex": [
            r"M = c_M\,w\,L^2;\quad \delta = \frac{c_\delta\,w\,L^4}{E\,I}",
            r"L_S = \sqrt{\frac{S_b\,Z}{c_M\,w}}",
            r"L_\delta = \left(\frac{\delta_{\mathrm{allow}}\,E\,I}{c_\delta\,w}\right)^{1/4}",
            r"L = \min(L_S,\,L_\delta)",
            r"(c_M,\,c_\delta) = \left(\tfrac{1}{8},\tfrac{5}{384}\right),\ \left(\tfrac{1}{10},\tfrac{3}{384}\right),\ "
            r"\left(\tfrac{1}{12},\tfrac{1}{384}\right)",
        ],
    },
    "mechanical/P-702": {
        "group": "pipe-supports",
        "slug": "p-702-support-spacing-table",
        "guidance": (
            "Use this for a quick support spacing of ordinary steel pipe or copper tube from the usual table, "
            "by nominal size and service. With a run length it also gives the number of equal spans. For "
            "thin-wall, heavy, hot or draining lines, or where valves sit in the span, calculate with P-701."
        ),
        "formulas_latex": [
            r"L_{\max} = \text{table value for the size and service}",
            r"n = \left\lceil \frac{L}{L_{\max}} \right\rceil;\quad \text{span} = \frac{L}{n}",
        ],
    },
    "mechanical/P-703": {
        "group": "pipe-supports",
        "slug": "p-703-span-deflection-slope",
        "guidance": (
            "Use this to check the sag and weight stress of a pipe span of known length, and to find how much "
            "slope a line needs so that the sag between supports does not trap liquid. Give the total weight "
            "per metre. P-701 works the other way and gives the longest span for a stress and sag limit."
        ),
        "formulas_latex": [
            r"\delta = c_\delta\,\frac{w\,L^4}{E\,I}",
            r"\sigma_b = c_M\,\frac{w\,L^2}{Z}",
            r"i_{\min} = c_i\,\frac{\delta}{L},\quad \Delta h_{\min} = i_{\min}\,L",
            r"c_M,\ c_\delta,\ c_i = \tfrac{1}{8},\ \tfrac{5}{384},\ 3.2\ \text{(simple)};\quad \tfrac{1}{10},\ \tfrac{3}{384},\ 3.2\ \text{(continuous)};\quad \tfrac{1}{12},\ \tfrac{1}{384},\ 3.08\ \text{(fixed)}",
        ],
    },
    "mechanical/P-704": {
        "group": "pipe-supports",
        "slug": "p-704-support-load-distribution",
        "guidance": (
            "Use this for the weight a single pipe support or hanger carries: half of each neighbouring span "
            "plus its share of a valve or other heavy item. It is a weight-only estimate for cold or mildly "
            "warm lines; hot lines with spring hangers need a stress analysis."
        ),
        "formulas_latex": [
            r"R_w = k_c\,w\,\frac{L_1 + L_2}{2}",
            r"R_P = P_1\left(1 - \frac{a_1}{L_1}\right) + P_2\left(1 - \frac{a_2}{L_2}\right)",
            r"R = R_w + R_P",
        ],
    },
    "mechanical/P-709": {
        "group": "pipe-supports",
        "slug": "p-709-riser-support-load",
        "guidance": (
            "Use this to find the weight a riser clamp, base support or hanger on a vertical pipe run must "
            "carry, and the axial stress that weight puts in the pipe wall. Give the weight per metre "
            "(filled), the height and any valves or connected pipe hanging on the riser."
        ),
        "formulas_latex": [
            r"W = w\,H + W_c",
            r"F_s = \frac{W}{n}",
            r"\sigma_a = \frac{W}{A_m},\quad A_m = \pi\,(D - t)\,t",
        ],
    },
    "mechanical/P-711": {
        "group": "pipe-supports",
        "slug": "p-711-thrust-block-sizing",
        "guidance": (
            "Use this for buried pipe with push-on or mechanical gasketed joints, to find the thrust at a bend, "
            "tee or dead end and the bearing area of the concrete block that carries it into the soil. Use the "
            "test pressure and the allowable bearing pressure from the geotechnical report."
        ),
        "formulas_latex": [
            r"A = \frac{\pi D^2}{4}",
            r"T = 2\,p\,A\,\sin\frac{\theta}{2} \quad \text{(bend)}",
            r"T = p\,A \quad \text{(tee branch, dead end, closed valve)}",
            r"A_b = \frac{SF\cdot T}{q_a}",
            r"b = \frac{A_b}{h}",
        ],
    },
    "mechanical/P-712": {
        "group": "pipe-supports",
        "slug": "p-712-restrained-joint-length",
        "guidance": (
            "Use this where a buried pressure pipe relies on welded or harnessed joints instead of a thrust "
            "block. It gives the length of restrained pipe on each side of a bend, or behind a dead end. "
            "Use the highest pressure, usually the field test, and a friction value suited to the coating."
        ),
        "formulas_latex": [
            r"A = \frac{\pi D^2}{4},\quad W_e = \gamma\,H\,D",
            r"F = P A\,(1 - \cos\Delta) \ \text{(bend)},\quad F = P A \ \text{(dead end)}",
            r"f = \mu\,(2 W_e + W_p + W_w)",
            r"L = \frac{F}{f}",
            r"T = 2\,P A\,\sin\frac{\Delta}{2}",
        ],
    },
    "mechanical/P-713": {
        "group": "pipe-supports",
        "slug": "p-713-buried-pipe-earth-load",
        "guidance": (
            "Use this for the weight of soil a buried pipe carries. The prism load is the usual choice for "
            "flexible pipe; give the trench width and the friction product to also get the Marston trench "
            "loads for rigid and flexible pipe. Add live loads separately."
        ),
        "formulas_latex": [
            r"p_s = \gamma\,H",
            r"W_p = \gamma\,H\,D",
            r"C_d = \frac{1 - e^{-2 K\mu' H/B_d}}{2 K\mu'}",
            r"W_d = C_d\,\gamma\,B_d^2",
            r"W_c = C_d\,\gamma\,B_d\,D",
        ],
    },
    "mechanical/P-714": {
        "group": "pipe-supports",
        "slug": "p-714-buried-pipe-live-load",
        "guidance": (
            "Use this for the extra pressure a wheel or other concentrated surface load puts on a buried pipe. "
            "Take the wheel load and the impact factor from the governing highway or railway code. Feed the "
            "pressure into P-715 together with the soil pressure from P-713."
        ),
        "formulas_latex": [
            r"\sigma_z = \frac{3\,P\,H^3}{2\pi\,(r^2 + H^2)^{5/2}}",
            r"p_L = F_i\,\sigma_z",
            r"W_L = p_L\,D",
        ],
    },
    "mechanical/P-715": {
        "group": "pipe-supports",
        "slug": "p-715-flexible-pipe-deflection",
        "guidance": (
            "Use this to predict how much a buried steel, ductile iron or plastic pipe ovalises under the soil "
            "and traffic above it. The answer depends mostly on the modulus of soil reaction of the embedment, "
            "so take that from the project specification. Get the soil pressure from P-713."
        ),
        "formulas_latex": [
            r"I = \frac{t^3}{12}, \quad r = \frac{D - t}{2}",
            r"W_s = p_s\,D, \quad W_L = p_L\,D",
            r"\Delta x = \frac{(D_l\,W_s + W_L)\,K\,r^3}{E\,I + 0.061\,E'\,r^3}",
            r"\frac{\Delta x}{D} \times 100\,\%",
        ],
    },
    "mechanical/P-716": {
        "group": "pipe-supports",
        "slug": "p-716-buried-pipe-buckling",
        "guidance": (
            "Use this for thin-walled buried steel pipe below the water table or subject to vacuum, after "
            "the deflection check. Get the soil load from the earth load calculation and E′ from the "
            "embedment specification. Check vacuum and live load as separate cases."
        ),
        "formulas_latex": [
            r"R_w = 1 - 0.33\,\frac{h_w}{H}",
            r"B' = \frac{1}{1 + 4\,e^{-0.213 H}} \quad (H\ \text{in m})",
            r"q_a = \frac{1}{FS}\sqrt{\frac{32\,R_w\,B'\,E'\,E I}{D^3}},\quad I = \frac{t^3}{12}",
            r"q = \gamma_w h_w + R_w\,\frac{W_c}{D} + P_v",
        ],
    },
    "mechanical/P-717": {
        "group": "pipe-supports",
        "slug": "p-717-virtual-anchor-length",
        "guidance": (
            "Use this where a buried line comes out of the ground or meets a flexible section, to find how far "
            "back the soil friction holds the pipe and how much the end moves with temperature and pressure. "
            "The friction coefficient is uncertain, so run a low and a high value."
        ),
        "formulas_latex": [
            r"f = \mu\,(2\,\gamma\,D\,H + w_p)",
            r"F = A\,\left(E\,\alpha\,\Delta T + (0.5 - \nu)\,\sigma_h\right), \quad \sigma_h = \frac{p\,D}{2\,t}",
            r"L_a = \frac{F}{f}",
            r"\delta = \frac{F\,L_a}{2\,A\,E}",
        ],
    },
    "mechanical/P-719": {
        "group": "pipe-supports",
        "slug": "p-719-buried-pipe-buoyancy",
        "guidance": (
            "Use this to check that a buried pipe will not float when the ground is flooded, and to find the "
            "cover or extra weight needed. Check the empty pipe. Give the submerged unit weight of the backfill "
            "from the geotechnical report and the diameter over any coating."
        ),
        "formulas_latex": [
            r"F_b = \rho_w\,g\,\frac{\pi D^2}{4}",
            r"F_r = w_p + w_c + \gamma'\,D\,H",
            r"SF = \frac{F_r}{F_b}",
            r"H_{\min} = \frac{SF_{\mathrm{req}}\,F_b - w_p - w_c}{\gamma'\,D}",
        ],
    },
    "mechanical/P-801": {
        "group": "insulation",
        "slug": "p-801-bare-pipe-heat-loss",
        "guidance": (
            "Use this for the heat lost by an uninsulated horizontal pipe whose surface temperature you know, "
            "indoors or in wind. The emissivity of the surface must be given because radiation is often half "
            "the loss. For an insulated pipe use P-802."
        ),
        "formulas_latex": [
            r"T_f = \frac{T_s + T_a}{2};\quad Ra = \frac{g\,|T_s - T_a|\,D^3\,Pr}{T_f\,\nu^2};\quad Re = \frac{v\,D}{\nu}",
            r"Nu_n = \left\{0.60 + \frac{0.387\,Ra^{1/6}}{\left[1 + (0.559/Pr)^{9/16}\right]^{8/27}}\right\}^2",
            r"Nu_f = 0.3 + \frac{0.62\,Re^{1/2}\,Pr^{1/3}}{\left[1 + (0.4/Pr)^{2/3}\right]^{1/4}}"
            r"\left[1 + \left(\frac{Re}{282000}\right)^{5/8}\right]^{4/5}",
            r"h_c = \left(Nu_n^4 + Nu_f^4\right)^{1/4}\,\frac{k}{D}",
            r"h_r = \varepsilon\,\sigma\,(T_s^2 + T_a^2)(T_s + T_a)",
            r"q_l = \pi\,D\,(h_c + h_r)\,(T_s - T_a)",
        ],
    },
    "mechanical/P-802": {
        "group": "insulation",
        "slug": "p-802-insulated-pipe-heat-loss",
        "guidance": (
            "Use this for the heat loss per metre and the outer surface temperature of an insulated pipe, hot "
            "or cold, with one or two insulation layers. Give the conductivity at the mean insulation "
            "temperature and the emissivity of the outer finish. Fittings, supports and wet insulation lose "
            "extra heat that is not included."
        ),
        "formulas_latex": [
            r"D_o = D + 2\,(s + s_2)",
            r"R = \frac{\ln\!\left(\frac{D + 2s}{D}\right)}{2\pi k} + \frac{\ln\!\left(\frac{D_o}{D + 2s}\right)}{2\pi k_2}",
            r"q_l = \frac{T_p - T_s}{R} = \pi\,D_o\,h\,(T_s - T_a)",
            r"h = h_c + h_r \quad (\text{surface model of P-801 at } T_s)",
            r"T_i = T_p - q_l\,\frac{\ln\!\left(\frac{D + 2s}{D}\right)}{2\pi k}",
        ],
    },
    "mechanical/P-803": {
        "group": "insulation",
        "slug": "p-803-personnel-protection-insulation",
        "guidance": (
            "Use this for the insulation thickness that keeps the outside of a hot pipe cool enough to touch, "
            "60 °C unless you give another limit. Use the highest air temperature and still air. Bright metal "
            "cladding needs noticeably more thickness than a painted finish. Round the result up to a "
            "commercial thickness."
        ),
        "formulas_latex": [
            r"T_s(s) = T_{\mathrm{lim}},\quad D_o = D + 2s",
            r"\frac{2\pi k\,(T_p - T_s)}{\ln(D_o/D)} = \pi\,D_o\,h\,(T_s - T_a)",
            r"h = h_c + h_r \quad (\text{surface model of P-801 at } T_s)",
        ],
    },
    "mechanical/P-804": {
        "group": "insulation",
        "slug": "p-804-condensation-control-thickness",
        "guidance": (
            "Use this for chilled water, refrigerant and other cold lines that must not sweat. Give the humid "
            "design condition of the space (air temperature and relative humidity), the pipe temperature and "
            "the insulation conductivity. It returns the dew point and the thickness that keeps the outer "
            "surface above it; round up to a commercial thickness and keep the vapour barrier sealed."
        ),
        "formulas_latex": [
            r"\gamma = \ln\frac{RH}{100} + \frac{17.625\,T_a}{243.04 + T_a},\quad T_d = \frac{243.04\,\gamma}{17.625 - \gamma}",
            r"\text{find } s:\ T_s(s) = T_d + \Delta T_m,\quad D_o = D + 2s",
            r"\frac{(T_s - T_p)\,2\pi k}{\ln(D_o/D)} = \pi D_o\,h\,(T_a - T_s)",
            r"h = h_c + h_r",
        ],
    },
    "mechanical/P-805": {
        "group": "insulation",
        "slug": "p-805-thickness-for-heat-loss",
        "guidance": (
            "Use this to size insulation from a heat loss limit, given per metre of pipe or per square metre of "
            "surface as insulation standards do. Use the design wind speed. Compare with the burn-protection "
            "(P-803) and condensation (P-804) thicknesses and use the largest."
        ),
        "formulas_latex": [
            r"\text{Find } s:\ |q_l(s)| = q_{l,\mathrm{allow}} \ \text{or}\ \frac{|q_l(s)|}{\pi D_o} = q_{\mathrm{allow}}, \quad D_o = D + 2s",
            r"q_l = \frac{2\pi k\,(T_p - T_s)}{\ln(D_o/D)} = \pi D_o\,h\,(T_s - T_a)",
            r"h = h_c + h_r",
        ],
    },
    "mechanical/P-806": {
        "group": "insulation",
        "slug": "p-806-economic-insulation-thickness",
        "guidance": (
            "Use this to choose an insulation thickness on cost: it balances the yearly cost of the heat lost "
            "against the yearly charge on the installed insulation. Put all prices in one currency. The "
            "minimum is flat, so round to a commercial thickness and check surface temperature separately."
        ),
        "formulas_latex": [
            r"K_E = \frac{|q(s)|\,\tau\,c_E}{1000}",
            r"K_I = b\left(c_V\,\frac{\pi\,(D_o^2 - D^2)}{4} + c_A\,\pi\,D_o\right),\quad D_o = D + 2s",
            r"K(s) = K_E + K_I \rightarrow \min \ \text{at } s = s_{ec}",
        ],
    },
    "mechanical/P-807": {
        "group": "insulation",
        "slug": "p-807-critical-insulation-radius",
        "guidance": (
            "Use this when insulating small tubing, tracing tube or wire, to see whether a thin layer would "
            "raise the heat loss instead of lowering it. Give the conductivity of the covering and the outside "
            "surface coefficient; add the tube diameter to get the thickness beyond which insulation starts "
            "to save heat."
        ),
        "formulas_latex": [
            r"r_c = \frac{k}{h},\quad D_c = \frac{2\,k}{h}",
            r"R(r) = \frac{\ln(r/r_0)}{2\,\pi\,k} + \frac{1}{2\,\pi\,r\,h}",
            r"\frac{q_{max}}{q_0} = \frac{R(r_0)}{R(r_c)}",
            r"R(r_0 + s_e) = R(r_0),\quad r_0 + s_e > r_c",
        ],
    },
    "mechanical/P-808": {
        "group": "insulation",
        "slug": "p-808-fluid-temperature-drop",
        "guidance": (
            "Use this to find how much a liquid or gas cools (or a cold fluid warms) along an insulated line: "
            "arrival temperature at the end of a transfer line, or the insulation needed to hold a temperature. "
            "Give the mass flow and specific heat. Not for saturated steam, which condenses instead of cooling."
        ),
        "formulas_latex": [
            r"T_{out} = T_a + (T_{in} - T_a)\,\exp\!\left(-\frac{U_l\,L}{\dot{m}\,c_p}\right)",
            r"U_l = \frac{q_l}{T - T_a}\ \text{at}\ T = \frac{T_{in} + T_{out}}{2}",
            r"Q = \dot{m}\,c_p\,(T_{in} - T_{out})",
        ],
    },
    "mechanical/P-809": {
        "group": "insulation",
        "slug": "p-809-cooling-freezing-time",
        "guidance": (
            "Use this to find how long a shut-in line can stand before the liquid reaches a critical "
            "temperature or starts to freeze solid, for frost protection and for deciding whether tracing is "
            "needed. Use the lowest ambient temperature and the design wind. Small lines are the critical ones."
        ),
        "formulas_latex": [
            r"C = \rho\,A_i\,c_p + \rho_p\,A_m\,c_{\mathrm{pipe}}",
            r"U_l = \frac{q_l(T_m)}{T_m - T_a}, \quad T_m = \frac{T_i + T_f}{2}",
            r"t_c = \frac{C}{U_l}\,\ln\frac{T_i - T_a}{T_f - T_a}",
            r"t_{\mathrm{fr}} = \frac{f\,\rho\,A_i\,h_{fs}}{q_l(T_f)}",
        ],
    },
    "mechanical/P-810": {
        "group": "insulation",
        "slug": "p-810-heat-tracing-power",
        "guidance": (
            "Use this for the watts per metre an electric heating cable must deliver to hold a line at "
            "temperature in the coldest design weather. Give the design wind speed and a safety factor, and "
            "the cable output at the maintain temperature to get the number of passes."
        ),
        "formulas_latex": [
            r"q_l = q_l(T_m, T_a) \ \text{from the heat balance of P-802}",
            r"P_d = SF\cdot q_l",
            r"n = \left\lceil \frac{P_d}{P_h} \right\rceil, \quad P_{\mathrm{inst}} = n\,P_h",
            r"P_{\mathrm{tot}} = P_{\mathrm{inst}}\,L",
        ],
    },
    "mechanical/P-811": {
        "group": "insulation",
        "slug": "p-811-steam-tracing",
        "guidance": (
            "Use this to decide how many steam tracers a line needs and how much steam they use. First get "
            "the heat loss at the maintain temperature from the insulated pipe calculation. The tracer "
            "conductance is the uncertain number; take it from your tracing standard or supplier."
        ),
        "formulas_latex": [
            r"U_a = \frac{q_m}{T_m - T_a}",
            r"n_0 = \frac{q_m}{C_t\,(T_s - T_m)}",
            r"T_p = \frac{n\,C_t\,T_s + U_a\,T_a}{n\,C_t + U_a}",
            r"q = U_a\,(T_p - T_a)",
            r"W_s = \frac{q\,L}{h_{fg}}",
        ],
    },
    "mechanical/P-812": {
        "group": "insulation",
        "slug": "p-812-buried-pipe-heat-loss",
        "guidance": (
            "Use this for the steady heat loss of a single buried line, bare or insulated: district heating "
            "and chilled water mains, buried oil or process lines. Give the depth to the centreline, the soil "
            "conductivity (it varies several-fold with moisture) and the ground surface temperature."
        ),
        "formulas_latex": [
            r"R_s = \frac{\operatorname{arccosh}(2\,H_e/D_o)}{2\,\pi\,k_s},\quad D_o = D + 2\,s",
            r"H_e = H + \frac{k_s}{h}",
            r"R_i = \frac{\ln(D_o/D)}{2\,\pi\,k}",
            r"q = \frac{T_p - T_g}{R_s + R_i}",
            r"T_o = T_p - q\,R_i,\quad Q = q\,L",
        ],
    },
    "mechanical/P-813": {
        "group": "insulation",
        "slug": "p-813-internal-convection-coefficient",
        "guidance": (
            "Use this when the film inside the pipe matters to a heat transfer calculation: gases, viscous "
            "liquids, heat tracing, or heat exchange through the pipe wall. Give the fluid properties at the "
            "bulk temperature. For water and other thin liquids in insulated lines the inside film is usually "
            "negligible next to the insulation."
        ),
        "formulas_latex": [
            r"Re = \frac{\rho\,v\,d}{\mu},\quad Pr = \frac{c_p\,\mu}{k}",
            r"Nu = \frac{(f/8)\,(Re - 1000)\,Pr}{1 + 12.7\sqrt{f/8}\,\left(Pr^{2/3} - 1\right)}\quad (Re \ge 2300)",
            r"f = \left(0.790\,\ln Re - 1.64\right)^{-2}",
            r"Nu = 3.66\quad (Re < 2300)",
            r"h_i = \frac{Nu\,k}{d}",
        ],
    },
    "mechanical/P-814": {
        "group": "insulation",
        "slug": "p-814-thermal-bridge-losses",
        "guidance": (
            "Use this after the heat loss per metre of the insulated pipe is known, to add what valves, "
            "flanges and supports lose. Enter the equivalent lengths and the support factor from the "
            "insulation standard or supplier. The result shows how much of the loss the thermal bridges cause."
        ),
        "formulas_latex": [
            r"L_{eq} = L + n_v\,\Delta L_v + n_f\,\Delta L_f",
            r"Q = q_l\,L_{eq}\,(1 + z)",
            r"\Delta Q = Q - q_l L,\quad q_{eff} = \frac{Q}{L}",
        ],
    },
    "mechanical/P-815": {
        "group": "insulation",
        "slug": "p-815-solar-pipe-heating",
        "guidance": (
            "Use this to estimate how hot a bare pipe gets when it stands in the sun with no flow, for the "
            "design temperature of sun-exposed lines and for deciding whether a blocked-in liquid line needs "
            "thermal relief. Give the site irradiance, the solar absorptivity and emissivity of the surface, "
            "the air temperature and the wind."
        ),
        "formulas_latex": [
            r"\alpha_s\,G\,D = h\,\pi\,D\,(T_s - T_a)",
            r"T_s - T_a = \frac{\alpha_s\,G}{\pi\,h}",
            r"q_s = \alpha_s\,G\,D",
            r"h = h_c + h_r \text{ at } T_s",
        ],
    },
    "mechanical/P-901": {
        "group": "pressure-relief",
        "slug": "p-901-relief-valve-gas",
        "guidance": (
            "Use this for the orifice area a relief valve needs to pass a known gas or vapour relieving rate. "
            "Give the absolute relieving pressure (set pressure plus overpressure plus atmospheric) and the gas "
            "properties at the inlet. It decides between critical and subcritical flow from the back pressure. "
            "Take the result to P-905 for the standard orifice. Use P-902 for steam."
        ),
        "formulas_latex": [
            r"P_{cf} = P_1\left(\frac{2}{k+1}\right)^{k/(k-1)}",
            r"A = \frac{W}{K_d\,K_b\,K_c\,P_1}\sqrt{\frac{Z\,R\,T}{k\,M}}\left(\frac{k+1}{2}\right)^{\frac{k+1}{2(k-1)}}"
            r"\quad (P_2 \le P_{cf})",
            r"A = \frac{W}{F_2\,K_d\,K_c}\sqrt{\frac{Z\,R\,T}{2\,M\,P_1\,(P_1 - P_2)}}\quad (P_2 > P_{cf})",
            r"F_2 = \sqrt{\frac{k}{k-1}\,r^{2/k}\,\frac{1 - r^{(k-1)/k}}{1 - r}};\quad r = \frac{P_2}{P_1}",
        ],
    },
    "mechanical/P-902": {
        "group": "pressure-relief",
        "slug": "p-902-relief-valve-steam",
        "guidance": (
            "Use this for the orifice area of a relief valve on steam. Give the absolute relieving pressure. "
            "For superheated steam look up the superheat correction and enter it, otherwise the valve comes out "
            "too small. Take the result to P-905 for the standard orifice."
        ),
        "formulas_latex": [
            r"A = \frac{190.5\,W}{P_1\,K_d\,K_b\,K_c\,K_N\,K_{SH}}",
            r"K_N = 1\ (P_1 \le 10339\ \mathrm{kPa});\quad K_N = \frac{0.02764\,P_1 - 1000}{0.03324\,P_1 - 1061}"
            r"\ (P_1 \le 22057\ \mathrm{kPa})",
        ],
    },
    "mechanical/P-903": {
        "group": "pressure-relief",
        "slug": "p-903-relief-valve-liquid",
        "guidance": (
            "Use this for the orifice area of a relief valve on a liquid that does not flash. Give the "
            "relieving pressure and back pressure on the same basis. Add the viscosity for thick liquids to get "
            "the viscosity correction. Take the result to P-905 for the standard orifice. For blocked-in "
            "liquid heated from outside, get the rate from P-911 first."
        ),
        "formulas_latex": [
            r"A = \frac{Q}{K_d\,K_w\,K_c\,K_v}\sqrt{\frac{\rho}{2\,(P_1 - P_2)}}",
            r"Re = \frac{2\,\rho\,Q}{\mu\,\sqrt{\pi A}}",
            r"K_v = \left(1 + \frac{170}{Re}\right)^{-1/2}",
        ],
    },
    "mechanical/P-905": {
        "group": "pressure-relief",
        "slug": "p-905-relief-orifice-selection",
        "guidance": (
            "Use this after P-901, P-902 or P-903 to turn a required area into a standard relief valve orifice "
            "letter (D to T). The letter is given in the note. If one valve is not enough, raise the number of "
            "valves. The purchased valve must still be checked against the maker's certified capacity."
        ),
        "formulas_latex": [
            r"A_o = \min\{A_{\mathrm{std}} : A_{\mathrm{std}} \ge A/n\}",
        ],
    },
    "mechanical/P-909": {
        "group": "pressure-relief",
        "slug": "p-909-fire-relief-load",
        "guidance": (
            "Use this for the fire case of a vessel that holds liquid: the heat a pool fire puts into the "
            "wetted surface and the vapour rate the relief valve must pass. Give the wetted area up to 7.6 m "
            "above grade and say whether drainage and firefighting are adequate. Size the valve with P-901 "
            "using the relief rate."
        ),
        "formulas_latex": [
            r"Q = C\,F\,A_w^{0.82};\quad C = 43200\ \text{or}\ 70900\ \mathrm{W/m^{1.64}}",
            r"W = \frac{Q}{\lambda}",
        ],
    },
    "mechanical/P-911": {
        "group": "pressure-relief",
        "slug": "p-911-thermal-relief-rate",
        "guidance": (
            "Use this for a pipe or vessel that can be blocked in full of liquid and then warmed by the sun, "
            "heat tracing or a hot stream. It gives the small volume rate that must be relieved to stop the "
            "pressure rising. Size the valve with P-903."
        ),
        "formulas_latex": [
            r"q = \frac{\alpha_v\,\Phi}{\rho\,c_p}",
            r"\frac{dT}{dt} = \frac{\Phi}{\rho\,c_p\,V}",
        ],
    },
    "mechanical/P-912": {
        "group": "pressure-relief",
        "slug": "p-912-tube-rupture-relief-load",
        "guidance": (
            "Use this for the tube rupture case of a shell and tube heat exchanger. It gives the flow from "
            "the high-pressure side into the low-pressure side through one broken tube, for a liquid that "
            "does not flash or for a gas. Size the relief device for that load with P-901 or P-903."
        ),
        "formulas_latex": [
            r"A = 2\,\frac{\pi d^2}{4}",
            r"\dot{m}_{liquid} = C_d\,A\,\sqrt{2\rho\,(p_h - p_l)}",
            r"\dot{m}_{gas} = C_d\,A\,p_h \sqrt{\frac{2M}{ZRT}\,\frac{k}{k-1}\left(r^{2/k} - r^{(k+1)/k}\right)},\quad r = \frac{p_l}{p_h} \ge \left(\frac{2}{k+1}\right)^{k/(k-1)}",
        ],
    },
    "mechanical/P-913": {
        "group": "pressure-relief",
        "slug": "p-913-relief-inlet-loss",
        "guidance": (
            "Use this to check the line between a vessel and its relief valve against the 3 % inlet loss rule. "
            "Use the valve's rated capacity, not the required rate, and add up the entrance, pipe friction and "
            "fittings into one resistance coefficient."
        ),
        "formulas_latex": [
            r"v = \frac{W}{\rho\,\pi d^2/4}",
            r"\Delta p_{\mathrm{in}} = K\,\frac{\rho\,v^2}{2}",
            r"x = 100\,\frac{\Delta p_{\mathrm{in}}}{P_{\mathrm{set}}}",
            r"K_{\max} = K\,\frac{\Delta p_{\mathrm{allow}}}{\Delta p_{\mathrm{in}}}",
        ],
    },
    "mechanical/P-906": {
        "group": "pressure-relief",
        "slug": "p-906-iso4126-safety-valve",
        "guidance": (
            "Use this to size a safety valve the ISO 4126 way, with the maker's certified derated coefficient "
            "K_dr and the actual flow area. Pressures are absolute. Choose gas, vapour by specific volume "
            "(steam) or liquid. For API 520 effective areas and orifice letters use P-901 to P-905 instead; "
            "do not mix the two systems."
        ),
        "formulas_latex": [
            r"A = \frac{Q_m\,\sqrt{p_0\,v}}{p_0\,K_{dr}\,K_b\,\sqrt{k\left(\frac{2}{k+1}\right)^{\frac{k+1}{k-1}}}}",
            r"p_0\,v = \frac{Z\,R\,T_0}{M}",
            r"C = 3.948\sqrt{k\left(\frac{2}{k+1}\right)^{\frac{k+1}{k-1}}}",
            r"K_b = \sqrt{\frac{\frac{2k}{k-1}\left[\left(\frac{p_b}{p_0}\right)^{2/k} - \left(\frac{p_b}{p_0}\right)^{(k+1)/k}\right]}{k\left(\frac{2}{k+1}\right)^{\frac{k+1}{k-1}}}}",
            r"r_c = \left(\frac{2}{k+1}\right)^{\frac{k}{k-1}}",
            r"A = \frac{Q_m}{K_{dr}\,K_v\,\sqrt{2\,\rho\,(p_0 - p_b)}}",
            r"Re = \frac{4\,Q_m}{\pi\,\mu\,\sqrt{4A'/\pi}}",
        ],
    },
    "mechanical/P-907": {
        "group": "pressure-relief",
        "slug": "p-907-gb-safety-valve",
        "guidance": (
            "Use this to size a safety valve or bursting disc on a pressure vessel designed to Chinese "
            "standards, with the equations and constants of GB/T 150.1 Annex B. Pressures are absolute. For "
            "ISO 4126 use P-906, for API 520 use P-901 to P-905."
        ),
        "formulas_latex": [
            r"A = \frac{W_s}{1000\,C_g\,K\,K_b\,K_c\,p_f}\sqrt{\frac{Z\,(273 + T_f)}{M}}",
            r"C_g = 0.03948\sqrt{k\left(\frac{2}{k+1}\right)^{\frac{k+1}{k-1}}}",
            r"A = \frac{1.79\times10^{-2}\,W_s}{C_s\,K\,K_c}\sqrt{\frac{Z\,(273 + T_f)}{M\,(p_f - p_o)\,p_f}}",
            r"C_s = \sqrt{\frac{k}{k-1}\,r^{2/k}\,\frac{1 - r^{(k-1)/k}}{1 - r}},\quad r = \frac{p_o}{p_f}",
            r"r_c = \left(\frac{2}{k+1}\right)^{\frac{k}{k-1}}",
            r"A = \frac{0.19\,W_s}{p_f\,K\,K_b\,K_c\,K_N\,K_{SH}}",
            r"K_N = \frac{27.64\,p_f - 1000}{33.24\,p_f - 1061}\quad (p_f > 10.34\ \text{MPa})",
            r"A = \frac{0.196\,W_s}{K\,K_w\,K_c\,K_V\sqrt{\rho\,(p_f - p_o)}}",
            r"W = 5.102\,A'\,K\,K_w\,K_c\,K_V\sqrt{\rho\,(p_f - p_o)}",
            r"Re = \frac{0.313\,W}{\mu\sqrt{A'}}",
        ],
    },
    "mechanical/P-908": {
        "group": "pressure-relief",
        "slug": "p-908-rupture-disk-sizing",
        "guidance": (
            "Use this for a rupture disk that vents straight to atmosphere through a short, full-size pipe. "
            "Compare the area with the maker's minimum net flow area. For a disk in a longer line or feeding "
            "a header, the whole line must be sized by the flow resistance method instead."
        ),
        "formulas_latex": [
            r"A = \frac{W}{K_d P_1}\sqrt{\frac{Z R T}{k M}}\left(\frac{k+1}{2}\right)^{\frac{k+1}{2(k-1)}}",
            r"A = \frac{W}{K_d F_2}\sqrt{\frac{Z R T}{2 M P_1 (P_1 - P_2)}}",
            r"A = \frac{Q}{K_d}\sqrt{\frac{\rho}{2 (P_1 - P_2)}}",
            r"d = \sqrt{\frac{4A}{\pi}}",
        ],
    },
    "mechanical/P-916": {
        "group": "pressure-relief",
        "slug": "p-916-storage-tank-venting",
        "guidance": (
            "Use this for the breathing of an atmospheric storage tank: how much air must flow out when it is "
            "filled or warms up, and in when it is emptied or cools down. Results are normal cubic metres of "
            "air per hour. Add the wetted area to get the emergency venting for fire. Size the breather valve "
            "from the maker's curves."
        ),
        "formulas_latex": [
            r"V_{op} = V_{pf}\ \text{(nonvolatile)},\quad 2\,V_{pf}\ \text{(volatile)}",
            r"V_{OT} = Y\,V_{tk}^{0.9}\,R_i",
            r"V_{ip} = V_{pe}",
            r"V_{IT} = C\,V_{tk}^{0.7}\,R_i",
            r"V_{\mathrm{out}} = V_{op} + V_{OT}",
            r"V_{\mathrm{in}} = V_{ip} + V_{IT}",
            r"Q = 63150\,A_w;\ 224200\,A_w^{0.566};\ 630400\,A_w^{0.338};\ 43200\,A_w^{0.82}\ \text{or}\ 4129700",
            r"q = 907\,\frac{Q\,F}{L}\sqrt{\frac{T}{M}}",
        ],
    },
    "mechanical/P-910": {
        "group": "pressure-relief",
        "slug": "p-910-fire-relief-gas-vessel",
        "guidance": (
            "Use this for the fire case of a vessel with no liquid inside, such as a gas receiver or a "
            "vapour-filled drum. Then size the valve with P-901 at the relieving temperature. Remember that "
            "a relief valve alone does not protect a dry wall from overheating."
        ),
        "formulas_latex": [
            r"T_1 = T_n\,\frac{P_1}{P_n}",
            r"W = 0.2772\sqrt{M P_1}\;\frac{A_s (T_w - T_1)^{1.25}}{T_1^{1.1506}}",
        ],
    },
    "mechanical/P-914": {
        "group": "pressure-relief",
        "slug": "p-914-relief-outlet-back-pressure",
        "guidance": (
            "Use this to check a relief valve tail pipe: it gives the back pressure the flow builds up at the "
            "valve outlet. Enter the valve's rated capacity, not the required load. Above 10 % of set "
            "pressure a conventional valve can chatter or lose capacity."
        ),
        "formulas_latex": [
            r"G = \frac{4W}{\pi D^2}",
            r"p_2 = \max\left(p_a,\; G\sqrt{\frac{Z R T}{M}}\right)",
            r"p_1^2 - p_2^2 = G^2\,\frac{Z R T}{M}\left(\frac{f L}{D} + \Sigma K + 2\ln\frac{p_1}{p_2}\right)",
            r"\Delta p_b = p_1 - p_a",
            r"\mathrm{Ma} = \frac{G}{p}\sqrt{\frac{Z R T}{k M}}",
        ],
    },
    "mechanical/P-915": {
        "group": "pressure-relief",
        "slug": "p-915-relief-reaction-force",
        "guidance": (
            "Use this for the thrust on a relief valve and its supports when it discharges gas or vapour "
            "straight to atmosphere. Give the diameter at the point of discharge and the valve's rated "
            "capacity. The design force includes a dynamic load factor for the sudden opening."
        ),
        "formulas_latex": [
            r"F = W\,v_e + (p_e - p_{\mathrm{atm}})\,A",
            r"v_e = \sqrt{\frac{2\,k\,R\,T_0}{(k + 1)\,M}}, \quad p_e = \frac{W}{A}\sqrt{\frac{2\,R\,T_0}{k\,(k + 1)\,M}} \quad \text{(sonic exit)}",
            r"\frac{W}{A} = \frac{p_{\mathrm{atm}}\,M\,v_e}{R\,T_e}, \quad T_e = T_0 - \frac{v_e^2\,(k - 1)\,M}{2\,k\,R} \quad \text{(subsonic exit)}",
            r"F_d = DLF\cdot F",
        ],
    },
    "mechanical/P-917": {
        "group": "pressure-relief",
        "slug": "p-917-depressuring-orifice",
        "guidance": (
            "Use this for a first size of the restriction orifice downstream of a blowdown valve and for the "
            "peak flow it sends to the flare. It treats a gas-only section at constant temperature. Sections "
            "with liquid, and the low temperatures of blowdown, need a dynamic simulation."
        ),
        "formulas_latex": [
            r"\Gamma = \left(\frac{2}{k + 1}\right)^{\frac{k + 1}{2 (k - 1)}}",
            r"A = \frac{V \ln(p_0/p_1)}{C_d\,\Gamma\,\sqrt{k Z R T / M}\;t}",
            r"W_0 = C_d\,A\,p_0\,\Gamma\,\sqrt{\frac{k M}{Z R T}}",
            r"m_0 = \frac{p_0 V M}{Z R T}",
            r"p(t) = p_0\,e^{-t/t_c},\quad t_c = \frac{t}{\ln(p_0/p_1)}",
        ],
    },
    "mechanical/P-920": {
        "group": "pressure-relief",
        "slug": "p-920-vent-noise",
        "guidance": (
            "Use this to estimate how loud a relief vent or flare tip is at a given distance while it "
            "discharges. Enter the relieving flow, the pressure upstream of the device and the speed of "
            "sound in the gas. Compare the result with the noise limit for the area."
        ),
        "formulas_latex": [
            r"PR = \frac{p_1}{p_2}",
            r"L = \min\left(87.9084\,\lg PR + 12.7647,\ 4.8239\,\lg PR + 51.6217\right)",
            r"L_{30} = L + 10\,\lg\left(0.5\,\dot{m}\,c^2\right)",
            r"L_p = L_{30} - 20\,\lg\frac{r}{30\ \text{m}}",
        ],
    },
    "mechanical/P-919": {
        "group": "pressure-relief",
        "slug": "p-919-flare-radiation-stack-height",
        "guidance": (
            "Use this for a first estimate of flare stack height or of the radiation at a given spot. Take "
            "the flame length and wind deflection from the standard's figures or the flare maker first. Near "
            "the flame the point-source method is too severe; ask the maker for a detailed model."
        ),
        "formulas_latex": [
            r"Q = W\cdot LHV",
            r"D = \sqrt{\frac{\tau F Q}{4\pi K}}",
            r"D^2 = (R - x_c)^2 + (H + y_c - h_r)^2",
            r"K = \frac{\tau F Q}{4\pi D^2}",
            r"K_{\max} = \frac{\tau F Q}{4\pi\,(H + y_c - h_r)^2}",
        ],
    },
    "mechanical/P-918": {
        "group": "pressure-relief",
        "slug": "p-918-flare-header-back-pressure",
        "guidance": (
            "Use this to size a flare or vent header for one relief scenario: list the sections from the "
            "flare end back to the device, each with the flow it carries. The result is the pressure the "
            "device's tail pipe discharges into, and where the Mach number is highest."
        ),
        "formulas_latex": [
            r"G_i = \frac{4 W_i}{\pi D_i^2}",
            r"p_{\mathrm{out},i} = \max\left(p_{\mathrm{in},i-1},\; G_i\sqrt{\frac{Z R T}{M}}\right),\quad p_{\mathrm{in},0} = p_0",
            r"p_{\mathrm{in},i}^2 - p_{\mathrm{out},i}^2 = G_i^2\,\frac{Z R T}{M}\left(\frac{f_i L_i}{D_i} + \Sigma K_i + 2\ln\frac{p_{\mathrm{in},i}}{p_{\mathrm{out},i}}\right)",
            r"\mathrm{Ma} = \frac{G_i}{p}\sqrt{\frac{Z R T}{k M}}",
            r"\Delta p = p_{\mathrm{in},N} - p_0",
        ],
    },
}

CALCULATIONS.update(PIPING)
CALCULATIONS.update(STEEL)
CALCULATIONS.update(LOADS)
CALCULATIONS.update(FLUID_POWER)
GROUPS.update(FLUID_POWER_GROUPS)
SYMBOLS.update(FLUID_POWER_SYMBOLS)
GROUPS.update(LOAD_GROUPS)
SYMBOLS.update(LOAD_SYMBOLS)
CALCULATIONS.update(MACHINE)
GROUPS.update(MACHINE_GROUPS)
SYMBOLS.update({k: v for k, v in MACHINE_SYMBOLS.items() if k not in SYMBOLS})
CALCULATIONS.update(PROCESS)
GROUPS.update(PROCESS_GROUPS)
SYMBOLS.update({k: v for k, v in PROCESS_SYMBOLS.items() if k not in SYMBOLS})
CALCULATIONS.update(FOUNDATIONS)
GROUPS.update(FOUNDATION_GROUPS)
CALCULATIONS.update(CONCRETES)
GROUPS.update(CONCRETE_GROUPS)
CALCULATIONS.update(TANKS)
GROUPS.update(TANK_GROUPS)
CALCULATIONS.update(ALUMINIUM)
GROUPS.update(ALUMINIUM_GROUPS)
CALCULATIONS.update(CRANES)
GROUPS.update(CRANE_GROUPS)
GROUPS.update(STEEL_GROUPS)
SYMBOLS.update(STEEL_SYMBOLS)
SYMBOLS.update(VESSEL_SYMBOLS)
GROUPS.update(VESSEL_GROUPS)
CALCULATIONS.update(VESSELS)
SYMBOLS.update({k: v for k, v in CRANE_SYMBOLS.items() if k not in SYMBOLS})
SYMBOLS.update({k: v for k, v in TANK_SYMBOLS.items() if k not in SYMBOLS})
SYMBOLS.update({k: v for k, v in FOUNDATION_SYMBOLS.items() if k not in SYMBOLS})
SYMBOLS.update({k: v for k, v in ALUMINIUM_SYMBOLS.items() if k not in SYMBOLS})
CALCULATIONS.update(COLUMNS)
GROUPS.update(COLUMN_GROUPS)
SYMBOLS.update({k: v for k, v in COLUMN_SYMBOLS.items() if k not in SYMBOLS})
CALCULATIONS.update(ROTATING)
GROUPS.update(ROTATING_GROUPS)
SYMBOLS.update({k: v for k, v in ROTATING_SYMBOLS.items() if k not in SYMBOLS})
SYMBOLS.update({k: v for k, v in CONCRETE_SYMBOLS.items() if k not in SYMBOLS})
CALCULATIONS.update(MASONRY)
GROUPS.update(MASONRY_GROUPS)
SYMBOLS.update({k: v for k, v in MASONRY_SYMBOLS.items() if k not in SYMBOLS})
CALCULATIONS.update(CONVEYING)
GROUPS.update(CONVEYING_GROUPS)
SYMBOLS.update({k: v for k, v in CONVEYING_SYMBOLS.items() if k not in SYMBOLS})
CALCULATIONS.update(MANUFACTURING)
GROUPS.update(MANUFACTURING_GROUPS)
SYMBOLS.update({k: v for k, v in MANUFACTURING_SYMBOLS.items() if k not in SYMBOLS})
CALCULATIONS.update(TIMBER)
GROUPS.update(TIMBER_GROUPS)
SYMBOLS.update({k: v for k, v in TIMBER_SYMBOLS.items() if k not in SYMBOLS})
CALCULATIONS.update(UNITOPS)
GROUPS.update(UNITOPS_GROUPS)
SYMBOLS.update({k: v for k, v in UNITOPS_SYMBOLS.items() if k not in SYMBOLS})
CALCULATIONS.update(REACTORS)
GROUPS.update(REACTOR_GROUPS)
SYMBOLS.update({k: v for k, v in REACTOR_SYMBOLS.items() if k not in SYMBOLS})
CALCULATIONS.update(HEAT)
GROUPS.update(HEAT_GROUPS)
SYMBOLS.update({k: v for k, v in HEAT_SYMBOLS.items() if k not in SYMBOLS})
CALCULATIONS.update(HVAC)
GROUPS.update(HVAC_GROUPS)
SYMBOLS.update({k: v for k, v in HVAC_SYMBOLS.items() if k not in SYMBOLS})

for _entry in CALCULATIONS.values():
    _entry["symbols_latex"] = SYMBOLS

CATALOG_PRESENTATION = {"groups": GROUPS, "calculations": CALCULATIONS}

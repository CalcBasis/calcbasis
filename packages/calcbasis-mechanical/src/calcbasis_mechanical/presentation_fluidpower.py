"""Catalog presentation of the fluid power calculations (IDs F-1xxx to F-9xxx).

Kept apart from presentation.py, which merges it in, so that the fluid power batches do not collide with
edits to the other domains.
"""

FLUID_POWER_GROUPS = {
    "fluid-power-basics": {
        "name": "Fluid power basics",
        "name_zh": "流体动力基础",
        "description": "Power, viscosity over temperature and pressure, viscosity grades, blends and the temperature window of an oil, density, compressibility, measured or estimated, dissolved air, water content, specific heat and thermal conductivity of hydraulic oil, force between pistons, air bubbles under pressure and the gas laws: the relations "
        "that pumps, cylinders, valves and accumulators share.",
    },
    "hydraulic-pumps-motors": {
        "name": "Hydraulic pumps and motors",
        "name_zh": "液压泵与液压马达",
        "description": "Size, true displacement from a test, flow, torque, power and efficiency of positive-displacement pumps and hydraulic "
        "motors, starting under load, case drain, side load on the shaft, power limiters, the two together as a hydrostatic drive and its range, flow "
        "ripple, progressing cavity pumps, vane pumps from their geometry, motors in series and in parallel, high-low double pumps, pumps at variable speed, hand pumps, winches, braking and vehicle "
        "drives, the motion of the pistons, the load on the gears and bearings of gear pumps, the pv value of pistons and slippers, charge pumps and loop flushing, the pressure settings of a closed loop, friction losses and the noise.",
    },
    "hydraulic-cylinders": {
        "name": "Hydraulic cylinders",
        "name_zh": "液压缸",
        "description": "Bore, port size, force, speed and return flow of single-rod hydraulic cylinders, the regenerative "
        "connection, friction and efficiency, accelerating, cushioning, tilting, lifting and holding a load, impact at the end of the stroke, stick-slip at low speed, volume and mass, heads, flanges, wire rings and trunnions, stop tubes, wall and expansion of the "
        "barrel, strength, bending and buckling of the rod, the joint of piston and rod, plunger, double-rod, tandem and "
        "telescopic cylinders with the strength of their sleeves, cylinders in series and pressure boosters.",
    },
    "hydraulic-valves-leakage": {
        "name": "Hydraulic valves, orifices and leakage",
        "name_zh": "液压阀、孔口与缝隙泄漏",
        "description": "Flow and pressure drop of orifices, also with thick oil, short holes, narrow bores and valves, speed control by throttling and its drift with the oil temperature, "
        "openings of spools, notches and poppets, flow forces, solenoids, direct and pilot-operated relief, reducing, sequence, check, flow control, servo, three-way, cartridge and hose burst valves, flow dividers and priority valves, the signal and ramp of proportional valves, opening and reseating of relief valves, the size of directional valves, passages of manifolds, losses at idle, the frequency response a servo valve needs, cavitation, pressure drop curves, leakage, friction and side force in narrow "
        "gaps, and the pressures that hold a load.",
    },
    "hydraulic-accumulators": {
        "name": "Hydraulic accumulators",
        "name_zh": "蓄能器",
        "description": "Usable oil volume, size and precharge pressure of gas-charged accumulators, nitrogen as a real gas and its adiabatic exponent, gas bottles, weight and spring accumulators, accumulators against "
        "shocks, pulsation and thermal expansion, for emergencies, pressure compensators under water, the largest flow, the time to empty, the switching cycle of the pump, and the hydropneumatic spring.",
    },
    "hydraulic-heat-balance": {
        "name": "Heating and cooling of hydraulic systems",
        "name_zh": "液压系统发热与冷却",
        "description": "Heat set free in a hydraulic system, the temperature the oil settles at, the cooler or tank "
        "surface it needs, air and water coolers, a cooler in its own circuit, and the heater for a cold start with the load on its surface.",
    },
    "hydraulic-filters": {
        "name": "Hydraulic filters",
        "name_zh": "液压过滤器",
        "description": "How well a filter element holds back dirt, the pressure drop of housing and element at your "
        "flow and viscosity, the size and the life of the element, the cleanliness code of the oil, its target and the older NAS class, the old and new scale of particle sizes, the breather of the tank, and the time an offline filter needs to clean a tank.",
    },
    "hydraulic-lines": {
        "name": "Hydraulic lines and hoses",
        "name_zh": "液压管路与软管",
        "description": "Bore and pressure drop of hydraulic pipes, hoses and quick couplings, also with cold oil, the pressure that reaches the pump inlet, "
        "the wall of steel tubes, the narrow ends of hoses, the distance between tube clamps, the length of a hose, its change and swelling under pressure, its pressure rating and its reaction when it bursts, and the flow that flushes a pipe clean.",
    },
    "hydraulic-system-sizing": {
        "name": "Loads, pump flow and reservoir of hydraulic systems",
        "name_zh": "液压系统负载、流量与油箱",
        "description": "The force or torque a load asks for, the pressure the pump must reach, two pressure levels compared, the pressure, flow and power of a "
        "work cycle, the efficiency of the whole circuit and of the way it is supplied, filling a press, and the size of the reservoir, its walls, its level, its air cushion and how well it lets air out, the reliability of valves in safety functions, and the B10 life from a life test.",
    },
    "hydraulic-dynamics": {
        "name": "Pressure build-up and dynamics of hydraulic drives",
        "name_zh": "液压系统建压、冲击与固有频率",
        "description": "What the springiness of the oil does: the time to build up, to hold and to let out a "
        "pressure, the peaks when a load or the flow in a line is stopped, the natural frequency of lines, cylinder and "
        "motor drives, alone or on an elastic frame, the speed lost under load, cylinders that move together, run ahead of the pump or work in a closed circuit, the shortest ramp, and the gain of a position loop and its error from the load and from the valve.",
    },
    "pneumatics": {
        "name": "Pneumatics",
        "name_zh": "气动",
        "description": "Force, bore, load ratio and air consumption of pneumatic cylinders, with or without a spring, the energy at the end "
        "of the stroke, the speed with a throttled exhaust, the stiffness of the air, cylinders with an oil brake, rotary actuators, air motors, pneumatic muscles, the guide of rodless cylinders, the delay before a cylinder starts, and the force of grippers.",
    },
    "compressed-air": {
        "name": "Compressed air supply and flow",
        "name_zh": "压缩空气供给与流量",
        "description": "Free and reference air flows, flow and size of pneumatic valves, also from a flow test, their coefficients C, b, S, Cv and Kv, pressure boosters, "
        "parts in series and in parallel, plastic tubes, pipe fittings, filters, regulators and lubricators, ring mains, blow nozzles, leaks, leak tests, size, power and yearly "
        "cost of the compressor, receiver size, time and temperature of filling and emptying tanks, dew point, condensate, aftercoolers and dryers, heat recovery, and the effect of altitude.",
    },
    "vacuum-handling": {
        "name": "Vacuum handling",
        "name_zh": "真空搬运",
        "description": "Vacuum levels, holding force, number and size of suction cups, also under a load off centre, grippers that hold without contact, the suction rate, the time to evacuate and to release a vacuum gripper, the loss in the lines, and the reservoir.",
    },
}

FLUID_POWER_SYMBOLS = {
    "V_g": r"V_g",
    "η_t": r"\eta_t",
    "η_v": r"\eta_v",
    "η_hm": r"\eta_{hm}",
    "P_in": r"P_{in}",
    "P_out": r"P_{out}",
    "Q_th": r"Q_{th}",
    "T_th": r"T_{th}",
    "n_th": r"n_{th}",
    "Q_r1": r"Q_{r1}",
    "Q_r2": r"Q_{r2}",
    "Δp_L": r"\Delta p_L",
    "F_1,max": r"F_{1,max}",
    "F_2,max": r"F_{2,max}",
    "η_max": r"\eta_{max}",
    "p_atm": r"p_{atm}",
    "x_V": r"x_V",
    "C_H": r"C_H",
    "K_e": r"K_e",
    "k_K": r"k_K",
    "Q_max": r"Q_{max}",
    "k_ε": r"k_\varepsilon",
    "Δp_N": r"\Delta p_N",
    "S_req": r"S_{req}",
    "F_all": r"F_{all}",
    "ΔV_iso": r"\Delta V_{iso}",
    "V_oil": r"V_{oil}",
    "V_0,iso": r"V_{0,iso}",
    "ΔT_100": r"\Delta T_{100}",
    "V_c": r"V_c",
    "ν_1": r"\nu_1",
    "ν_2": r"\nu_2",
    "ν_t": r"\nu_t",
    "V_L1": r"V_{L1}",
    "V_L2": r"V_{L2}",
    "ω_min": r"\omega_{min}",
    "c_min": r"c_{min}",
    "f_min": r"f_{min}",
    "x_min": r"x_{min}",
    "A_min": r"A_{min}",
    "P_max": r"P_{max}",
    "p_L,opt": r"p_{L,opt}",
    "p_2,cr": r"p_{2,cr}",
    "η_c": r"\eta_c",
    "v_all": r"v_{all}",
    "T_d2": r"T_{d2}",
    "T_f2": r"T_{f2}",
    "V_ac": r"V_{ac}",
    "Δp_v": r"\Delta p_v",
    "θ_1": r"\theta_1",
    "θ_2": r"\theta_2",
    "k_Q": r"k_Q",
    "Δp_c": r"\Delta p_c",
    "η_g": r"\eta_g",
    "η_vp": r"\eta_{vp}",
    "η_vm": r"\eta_{vm}",
    "η_hp": r"\eta_{hp}",
    "φ": r"\varphi",
    "ψ": r"\psi",
    "C_eff": r"C_{eff}",
    "p_all": r"p_{all}",
    "p_av": r"p_{av}",
    "p_0T": r"p_{0T}",
    "Δp_10": r"\Delta p_{10}",
    "η_p": r"\eta_p",
    "η_a": r"\eta_a",
    "η_s": r"\eta_s",
    "T_max": r"T_{max}",
    "m_max": r"m_{max}",
    "τ": r"\tau",
    "ΣK": r"\Sigma K",
    "p_abs": r"p_{abs}",
    "Δp_m": r"\Delta p_m",
    "σ_all": r"\sigma_{all}",
    "R_min": r"R_{min}",
    "V_max": r"V_{max}",
    "V_min": r"V_{min}",
    "P_rms": r"P_{rms}",
    "F_th": r"F_{th}",
    "η_L": r"\eta_L",
    "Δp_f": r"\Delta p_f",
    "Δp_K": r"\Delta p_K",
    "Δp_J": r"\Delta p_J",
    "λ_c": r"\lambda_c",
    "p_max": r"p_{max}",
    "ΔV": r"\Delta V",
    "Δh": r"\Delta h",
    "p_min": r"p_{min}",
    "Δp_c0": r"\Delta p_{c0}",
    "Δp_all": r"\Delta p_{all}",
    "Δp_o": r"\Delta p_o",
    "Δp_r": r"\Delta p_r",
    "N_0": r"N_0",
    "N_t": r"N_t",
    "N_s": r"N_s",
    "P_1p": r"P_{1p}",
    "P_M": r"P_M",
    "T_M": r"T_M",
    "φ_L": r"\varphi_L",
    "p_0min": r"p_{0,min}",
    "p_0max": r"p_{0,max}",
    "p_0c": r"p_{0c}",
    "p_0r": r"p_{0r}",
    "r_all": r"r_{all}",
    "r_max": r"r_{max}",
    "D_2s": r"D_{2s}",
    "A_r1": r"A_{r1}",
    "ΔD": r"\Delta D",
    "ΔD_o": r"\Delta D_o",
    "σ_t": r"\sigma_t",
    "g_all": r"g_{all}",
    "s_all": r"s_{all}",
    "Q_all": r"Q_{all}",
    "t_ad": r"t_{ad}",
    "2α": r"2 \alpha",
    "K_q0": r"K_{q0}",
    "η_G": r"\eta_G",
    "η_i": r"\eta_i",
    "Δs": r"\Delta s",
    "R_h": r"R_h",
    "C_h": r"C_h",
    "L_h": r"L_h",
    "t_w": r"t_w",
    "f_4": r"f_4",
    "f_2": r"f_2",
    "z_p": r"z_p",
    "f_p": r"f_p",
    "f_z": r"f_z",
    "ΔQ": r"\Delta Q",
    "q_max": r"q_{max}",
    "q_min": r"q_{min}",
    "D_f": r"D_f",
    "V_w": r"V_w",
    "Δp_1": r"\Delta p_1",
    "Δp_2": r"\Delta p_2",
    "V_Mmin": r"V_{M,min}",
    "n_max": r"n_{max}",
    "σ_b": r"\sigma_b",
    "x_σ": r"x_\sigma",
    "z_max": r"z_{max}",
    "K_v": r"K_v",
    "v_max": r"v_{max}",
    "F_max": r"F_{max}",
    "F_min": r"F_{min}",
    "p_2a": r"p_{2a}",
    "p_1a": r"p_{1a}",
    "p_1e": r"p_{1e}",
    "p_2e": r"p_{2e}",
    "α_p": r"\alpha_p",
    "r_2": r"r_2",
    "f_ν": r"f_\nu",
    "p_d": r"p_d",
    "F_f": r"F_f",
    "T_f": r"T_f",
    "P_f": r"P_f",
    "h_b": r"h_b",
    "λ_1": r"\lambda_1",
    "k_λ": r"k_\lambda",
    "P_LS": r"P_{LS}",
    "Δp_LS": r"\Delta p_{LS}",
    "h_K": r"h_K",
    "e_K": r"e_K",
    "T_b": r"T_b",
    "r_v": r"r_v",
    "r_A": r"r_A",
    "r_s": r"r_s",
    "v_a": r"v_a",
    "v_e": r"v_e",
    "c_V": r"c_V",
    "p_V": r"p_V",
    "ΔV_S": r"\Delta V_S",
    "K_S": r"K_S",
    "f_K": r"f_K",
    "l_e": r"l_e",
    "ΔV_T": r"\Delta V_T",
    "x_f": r"x_f",
    "x_r": r"x_r",
    "m_u": r"m_u",
    "η_P": r"\eta_P",
    "η_A": r"\eta_A",
    "η_E": r"\eta_E",
    "η_C": r"\eta_C",
    "P_VP": r"P_{VP}",
    "P_Vp": r"P_{Vp}",
    "P_VQ": r"P_{VQ}",
    "P_VA": r"P_{VA}",
    "Q_L1": r"Q_{L1}",
    "p_L1": r"p_{L1}",
    "x_v": r"x_v",
    "k_v": r"k_v",
    "k_n": r"k_n",
    "p_st": r"p_{st}",
    "r_m": r"r_m",
    "Δm": r"\Delta m",
    "C_L": r"C_L",
    "k_L": r"k_L",
    "ν_0": r"\nu_0",
    "η_1": r"\eta_1",
    "ΔL": r"\Delta L",
    "ΔL_1": r"\Delta L_1",
    "ΔQ_L": r"\Delta Q_L",
    "Δs_all": r"\Delta s_{all}",
    "Δs_1": r"\Delta s_1",
    "Δs_2": r"\Delta s_2",
    "Δs_3": r"\Delta s_3",
    "ΔF": r"\Delta F",
    "Δx": r"\Delta x",
    "η_2": r"\eta_2",
    "ΔT_C": r"\Delta T_C",
    "η_B": r"\eta_B",
    "Δh_R": r"\Delta h_R",
    "Δh_T": r"\Delta h_T",
    "Δh_all": r"\Delta h_{all}",
    "Δt": r"\Delta t",
    "Δp_h": r"\Delta p_h",
    "Δc": r"\Delta c",
    "ε": r"\varepsilon",
    "μ": r"\mu",
    "Δp_s": r"\Delta p_s",
    "Δp_u": r"\Delta p_u",
    "Δp_V": r"\Delta p_V",
    "Δp_0": r"\Delta p_0",
    "Δp_min": r"\Delta p_{\min}",
    "ΔQ_r": r"\Delta Q_r",
    "ΔV_a": r"\Delta V_a",
    "ΔV_e": r"\Delta V_e",
    "ΔP": r"\Delta P",
    "η_3": r"\eta_3",
    "t_σ": r"t_{\sigma}",
    "p_1min": r"p_{1,\min}",
    "p_0n": r"p_{0,n}",
    "η_0": r"\eta_0",
    "η_vP": r"\eta_{vP}",
    "η_vM": r"\eta_{vM}",
    "η_vC": r"\eta_{vC}",
    "Δp_S": r"\Delta p_S",
    "Δp_i": r"\Delta p_i",
    "ΔT": r"\Delta T",
    "α_x": r"\alpha_x",
    "α_H": r"\alpha_H",
    "μ_1": r"\mu_1",
    "μ_2": r"\mu_2",
    "α_G": r"\alpha_G",
    "θ_0": r"\theta_0",
    "ε_1": r"\varepsilon_1",
    "ε_max": r"\varepsilon_{max}",
    "τ_w": r"\tau_w",
    "τ_l": r"\tau_l",
    "σ_p": r"\sigma_p",
    "σ_z": r"\sigma_z",
    "σ_a": r"\sigma_a",
    "σ_v": r"\sigma_v",
    "Δd": r"\Delta d",
    "Δl": r"\Delta l",
    "pv_S": r"(pv)_S",
    "pv_B": r"(pv)_B",
    "pv_all": r"(pv)_{all}",
    "x_pv": r"x_{pv}",
    "Q_HP": r"Q_{HP}",
    "Re_95": r"Re_{95}",
    "p_95": r"p_{95}",
    "l_F": r"l_F",
    "k_μ": r"k_\mu",
    "k_ρ": r"k_\rho",
    "ΔT_m": r"\Delta T_m",
    "ΔT_o": r"\Delta T_o",
    "ΔV_A": r"\Delta V_A",
    "ΔV_i": r"\Delta V_i",
    "ΔV_s": r"\Delta V_s",
    "ρ_15": r"\rho_{15}",
    "ρ_w": r"\rho_w",
    "ρ_2": r"\rho_2",
    "η_m": r"\eta_m",
    "ΔR": r"\Delta R",
    "ΔT_c": r"\Delta T_c",
    "ΔT_w": r"\Delta T_w",
    "Δp_D": r"\Delta p_D",
    "Σα": r"\sum \alpha",
    "ε_2": r"\varepsilon_2",
    "ε_a": r"\varepsilon_a",
    "ε_g": r"\varepsilon_g",
    "M_s1": r"M_{s1}",
    "M_s2": r"M_{s2}",
    "M_s3": r"M_{s3}",
    "M_e1": r"M_{e1}",
    "M_e3": r"M_{e3}",
    "M_1E": r"M_{1E}",
    "M_3E": r"M_{3E}",
    "N_max14": r"N_{max,14}",
    "N_max4": r"N_{max,4}",
    "N_max6": r"N_{max,6}",
    "R_14": r"R_{14}",
    "R_f14": r"R_{f,14}",
    "R_f4": r"R_{f,4}",
    "R_f6": r"R_{f,6}",
    "R_t14": r"R_{t,14}",
    "R_t4": r"R_{t,4}",
    "R_t6": r"R_{t,6}",
    "Re_0": r"Re_0",
    "Re_p": r"Re_p",
    "Re_s": r"Re_s",
    "p_Bn": r"p_{Bn}",
    "p_Li": r"p_{Li}",
    "Δp_R": r"\Delta p_R",
    "Δp_R1": r"\Delta p_{R1}",
    "Δp_X": r"\Delta p_X",
    "Δp_a": r"\Delta p_a",
    "Δp_b": r"\Delta p_b",
    "Δp_d": r"\Delta p_d",
    "Δp_h0": r"\Delta p_{h0}",
    "Δp_w": r"\Delta p_w",
    "η_e": r"\eta_e",
    "C_v1": r"C_{v,1}",
    "K_v1": r"K_{v,1}",
    "Q_n1": r"Q_{n,1}",
    "d_c1": r"d_{c,1}",
    "f_bmax": r"f_{b,max}",
    "f_nmax": r"f_{n,max}",
    "f_nn": r"f_{n,n}",
    "f_vn": r"f_{v,n}",
    "p_1b": r"p_{1b}",
    "p_2Q": r"p_{2Q}",
    "p_2b": r"p_{2b}",
    "p_2min": r"p_{2,min}",
    "p_z1": r"p_{z,1}",
    "Δp_Q": r"\Delta p_Q",
    "Δp_max": r"\Delta p_{max}",
    "d_min": r"d_{min}",
    "p_a0": r"p_{a,0}",
    "p_vmin": r"p_{v,min}",
    "Δp_P": r"\Delta p_P",
    "Δp_T": r"\Delta p_T",
    "Δp_e": r"\Delta p_e",
}

FLUID_POWER = {
    "mechanical/F-2111": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2111-swash-plate-moment",
        "guidance": (
            "Use this to size the control piston and spring of a variable piston pump, or to see why a plate "
            "tilts by itself. The angle over which the pressure rises after the dead centre decides most of "
            "the mean moment. For the displacement itself take mechanical/F-2104. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/F-2112": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2112-slipper-hydrostatic-balance",
        "guidance": (
            "Use this when you lay out or judge the slippers of an axial piston pump or motor. A ratio a "
            "little below 1 is usual: the oil carries nearly all of the force and the film of the moving "
            "slipper the rest. Sliding speed and wear are in mechanical/F-2110. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/F-3207": {
        "group": "hydraulic-cylinders",
        "slug": "f-3207-cylinder-load-capacity",
        "guidance": (
            "Use this for long cylinders that lie level or push off centre: weight, eccentric pins and worn "
            "guides bend the rod long before the buckling load is reached. It gives the pushing force at "
            "which the rod starts to yield. The elastic buckling load for other mountings is in "
            "mechanical/F-3208. It is part of the hosted service."
        ),
    },
    "mechanical/F-3208": {
        "group": "hydraulic-cylinders",
        "slug": "f-3208-stepped-cylinder-buckling",
        "guidance": (
            "Use this when the usual check of mechanical/F-3202, which counts the whole length as rod, is "
            "only just missed: the stiff tube raises the buckling load, the play-free length between piston "
            "and gland decides how much. For level cylinders and eccentric loads go on to mechanical/F-3207. "
            "It is part of the hosted service."
        ),
    },
    "mechanical/F-3210": {
        "group": "hydraulic-cylinders",
        "slug": "f-3210-telescopic-cylinder-buckling",
        "guidance": (
            "Use this for tipper and lift cylinders with several stages: list the extended cylinder section "
            "by section, also the short lengths where two stages overlap. For a normal cylinder with one rod "
            "take mechanical/F-3208. It is part of the hosted service."
        ),
    },
    "mechanical/F-3309": {
        "group": "hydraulic-cylinders",
        "slug": "f-3309-constant-deceleration-cushion",
        "guidance": (
            "Use this to shape a cushion spear or to place a row of holes so that the piston is braked "
            "evenly. The cushion pressure is then the lowest that can stop the load in the given length. A "
            "plain fixed orifice is in mechanical/F-3304. It is part of the hosted service."
        ),
    },
    "mechanical/F-3407": {
        "group": "hydraulic-cylinders",
        "slug": "f-3407-cylinder-pivot-position",
        "guidance": (
            "Use this early in the design of a boom, tipper or lifting arm: give the space where the pins "
            "may sit and it finds the place with the smallest peak force. Then round the position and check "
            "single angles with mechanical/F-3401. It is part of the hosted service."
        ),
    },
    "mechanical/F-4113": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-4113-relief-valve-chatter",
        "guidance": (
            "Use this when a direct-acting relief valve squeals or chatters, or while its damping piston is "
            "being designed. More oil in front of the valve makes it worse, more damping makes it better. "
            "Spring and lift come from mechanical/F-4101. It is part of the hosted service."
        ),
    },
    "mechanical/F-4308": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-4308-load-sensing-flow-sharing",
        "guidance": (
            "Use this for mobile machines in which several movements run on one load-sensing pump. It shows "
            "which one slows down when the pump is too small, and how much power the light sections waste. "
            "The compensator spring itself is in mechanical/F-4206. It is part of the hosted service."
        ),
    },
    "mechanical/F-4413": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-4413-nozzle-flapper-pilot",
        "guidance": (
            "Use this to lay out or check the pilot stage of a servo valve: the fixed orifice that gives the "
            "highest gain, the oil it uses all the time and the force the torque motor has to hold. The main "
            "spool is in mechanical/F-4402. It is part of the hosted service."
        ),
    },
    "mechanical/F-4505": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-4505-cross-bore-stress",
        "guidance": (
            "Use this for drilled manifolds and pump heads under pulsating pressure, where cracks start at "
            "the edge of two crossing bores. For the wall between two bores that do not meet take "
            "mechanical/F-3102, for the losses in the bores mechanical/F-4503. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/F-6120": {
        "group": "hydraulic-accumulators",
        "slug": "f-6120-accumulator-heat-loss",
        "guidance": (
            "Use this when an accumulator stores braking or lowering energy, or when the pressure drops "
            "while it holds. The time constant decides the result: ask the maker, or measure how fast the "
            "pressure falls after a quick charge. For the size of the accumulator start with "
            "mechanical/F-6103. It is part of the hosted service."
        ),
    },
    "mechanical/F-8310": {
        "group": "hydraulic-dynamics",
        "slug": "f-8310-servo-load-locus",
        "guidance": (
            "Use this for test rigs, shakers and other drives that move a load back and forth. It finds the "
            "cylinder area that needs the smallest valve and shows whether a given valve is enough over the "
            "whole cycle. For a single point of force and speed take mechanical/F-4403. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/F-8311": {
        "group": "hydraulic-dynamics",
        "slug": "f-8311-pump-controlled-drive",
        "guidance": (
            "Use this for closed circuits in which the stroke of the pump sets the speed of a motor or "
            "cylinder. Such drives waste little power but are softer than valve drives, because only one oil "
            "side works as a spring. For a valve-controlled motor take mechanical/F-8303. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/F-8312": {
        "group": "hydraulic-dynamics",
        "slug": "f-8312-force-control",
        "guidance": (
            "Use this for presses, test rigs and load simulators whose cylinder has to hold a force instead "
            "of a position. Start with half of the gain limit. When the loaded part moves, look at "
            "speed_error: it is often larger than the steady error. For position loops take "
            "mechanical/F-8306. It is part of the hosted service."
        ),
    },
    "mechanical/F-8313": {
        "group": "hydraulic-dynamics",
        "slug": "f-8313-servo-cylinder-step-response",
        "guidance": (
            "Use this when the linear rules are too rough: a large step with a saturated valve, a single-rod "
            "cylinder, or the question whether a chamber runs empty while braking. Find a first gain with "
            "mechanical/F-8306 and then try it here. It is part of the hosted service."
        ),
    },
    "mechanical/F-8314": {
        "group": "hydraulic-dynamics",
        "slug": "f-8314-long-line-dynamics",
        "guidance": (
            "Use this when a line is long against the wave length: pump pulsation that shakes a far valve, a "
            "pressure sensor at the end of a thin tube, or a servo valve far from its cylinder. For slow "
            "changes the lumped values of mechanical/F-1413 are enough. It is part of the hosted service."
        ),
    },
    "mechanical/F-9118": {
        "group": "pneumatics",
        "slug": "f-9118-air-cylinder-stroke-time",
        "guidance": (
            "Use this when the stroke time or the speed at the end stop matters and the quick rules are too "
            "rough. Put valve, tube and fittings together into one conductance first, with "
            "mechanical/F-9206. For a first choice of the valve take mechanical/F-9205. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/F-1002": {
        "group": "fluid-power-basics",
        "slug": "f-1002-pascal-press",
        "featured_case": "F-1002-V1",
        "guidance": (
            "Use this to see what a hydraulic jack or press does with a small force, and what a difference in "
            "height does to the pressure. Every 10 m of oil are about 0.85 bar. For a lever pump with its strokes "
            "use mechanical/F-2017."
        ),
        "formulas_latex": [
            r"A_1 = \frac{\pi d_1^2}{4}, \quad A_2 = \frac{\pi d_2^2}{4}, \quad i_A = \frac{A_2}{A_1}",
            r"\Delta p_h = \rho\, g\, h",
            r"p_1 = \eta\, \frac{F_1}{A_1}, \quad p_2 = p_1 - \Delta p_h",
            r"F_L = \eta\, p_2\, A_2, \quad i_F = \frac{F_L}{F_E}",
            r"p_2 = \frac{F_2}{\eta\, A_2}, \quad p_1 = p_2 + \Delta p_h, \quad F_E = \frac{p_1\, A_1}{\eta}",
            r"s_2 = s_1\, \frac{A_1}{A_2}",
        ],
    },
    "mechanical/F-1003": {
        "group": "fluid-power-basics",
        "slug": "f-1003-hydraulic-power",
        "featured_case": "F-1003-V1",
        "guidance": (
            "Use this for the power carried by a flow of oil, or for the pressure or flow that a given power "
            "allows: give any two of the three. With the overall efficiency of the pump it also gives the shaft "
            "power. Use the pressure drop of a valve instead of the pump pressure to get the heat it releases. "
            "For a pump known by its displacement use mechanical/F-2003."
        ),
        "formulas_latex": [
            r"P = \Delta p\, Q \quad \left( P\,[\text{kW}] = \frac{\Delta p\,[\text{bar}]\; Q\,[\text{L/min}]}{600} \right)",
            r"P_{in} = \frac{P}{\eta_t}",
        ],
    },
    "mechanical/F-1102": {
        "group": "fluid-power-basics",
        "slug": "f-1102-iso-viscosity-grade",
        "featured_case": "F-1102-V1",
        "guidance": (
            "Use this to name an oil whose viscosity was measured, or to see whether a used oil has left its "
            "grade. The grade says nothing about cold or hot oil: the viscosity at other temperatures is in "
            "mechanical/F-1103 and the window of a pump in mechanical/F-1107."
        ),
        "formulas_latex": [
            r"\nu_m = \mathrm{round}_2 \left( 10^{k/6} \right), \quad k = 2 \dots 21",
            r"k: \ \left| \ln \frac{\nu_{40}}{\nu_m} \right| \to \min",
            r"VG = \mathrm{round}(\nu_m)",
            r"\nu_1 = 0.9\, \nu_m, \quad \nu_2 = 1.1\, \nu_m",
            r"\delta = \frac{\nu_{40}}{\nu_m} - 1",
        ],
    },
    "mechanical/F-1103": {
        "group": "fluid-power-basics",
        "slug": "f-1103-oil-viscosity-temperature",
        "featured_case": "F-1103-V1",
        "guidance": (
            "Use this for the viscosity at start-up in the cold or at the working temperature, with the two "
            "values of the data sheet. Give a target viscosity to find the temperature range in which a pump may "
            "run: its maker states the lowest and the highest viscosity. The result feeds the leakage and "
            "pressure drop calculations."
        ),
        "formulas_latex": [
            r"B = \frac{\lg\lg(\nu_1 + 0.7) - \lg\lg(\nu_2 + 0.7)}{\lg T_2 - \lg T_1} \quad (T \text{ in kelvin})",
            r"A = \lg\lg(\nu_1 + 0.7) + B \lg T_1",
            r"\nu = 10^{10^{A - B \lg T}} - 0.7",
            r"T_t = 10^{\left[ A - \lg\lg(\nu_t + 0.7) \right] / B}",
            r"\mu = \nu\, \rho",
        ],
    },
    "mechanical/F-1105": {
        "group": "fluid-power-basics",
        "slug": "f-1105-viscosity-under-pressure",
        "featured_case": "F-1105-V1",
        "guidance": (
            "Use this above about 200 bar, where the thicker oil raises pressure drops and lowers leakage. Take "
            "the viscosity at the working temperature first, from mechanical/F-1103: warming by a few degrees "
            "changes the oil as much as 50 bar do."
        ),
        "formulas_latex": [
            r"\alpha = \frac{\ln r_2}{p_2} \quad \text{or} \quad \alpha = \alpha_p",
            r"f_\nu = e^{\alpha\, p}",
            r"\nu = \nu_0\, f_\nu",
            r"p_d = \frac{\ln 2}{\alpha}",
        ],
    },
    "mechanical/F-1106": {
        "group": "fluid-power-basics",
        "slug": "f-1106-roelands-viscosity",
        "featured_case": "F-1106-V1",
        "guidance": (
            "Use this for oil in highly loaded gaps and for very high pressures, where the simple exponential law "
            "thickens the oil too much. Take kinematic viscosity times density for the two given values. For the "
            "usual pressures of a hydraulic system mechanical/F-1105 is enough."
        ),
        "formulas_latex": [
            r"H = \log_{10} \frac{\eta}{\mathrm{mPa \cdot s}} + 1.2",
            r"S_0 = \frac{\ln (H_1 / H_2)}{\ln \frac{135 + t_2}{135 + t_1}}",
            r"H_0 = H_1 \left( \frac{135 + t_1}{135 + t} \right)^{S_0}",
            r"H_p = H_0 \left( 1 + \frac{p}{p_r} \right)^{Z_0}, \quad p_r = 1961.33\ \mathrm{bar}",
            r"\eta_0 = 10^{H_0 - 1.2}, \quad \eta = 10^{H_p - 1.2}, \quad k_p = \frac{\eta}{\eta_0}",
            r"\alpha = \ln 10\, \frac{H_0\, Z_0}{p_r}",
        ],
    },
    "mechanical/F-1107": {
        "group": "fluid-power-basics",
        "slug": "f-1107-oil-temperature-window",
        "featured_case": "F-1107-V1",
        "guidance": (
            "Use this to choose the oil grade for a machine that starts in the cold and works warm: try the "
            "grades one after the other until both ends fit. The limits are in the data sheet of the pump; the "
            "preset ones belong to one axial piston pump. The power for warming up is in mechanical/F-7207."
        ),
        "formulas_latex": [
            r"W(\nu) = \lg \lg (\nu + 0.7)",
            r"B = \frac{W(\nu_1) - W(\nu_2)}{\lg T_2 - \lg T_1}",
            r"\lg T(\nu) = \lg T_1 + \frac{W(\nu_1) - W(\nu)}{B}",
            r"T_s = T(\nu_s), \ T_a = T(\nu_a), \ T_b = T(\nu_b), \ T_h = T(\nu_h)",
            r"W(\nu_c) = W(\nu_1) - B \left( \lg T_c - \lg T_1 \right)",
        ],
    },
    "mechanical/F-1108": {
        "group": "fluid-power-basics",
        "slug": "f-1108-oil-blend-viscosity",
        "featured_case": "F-1108-V1",
        "guidance": (
            "Use this when a tank is topped up with another grade, or to mix a grade that is not in stock. Both "
            "oils must be of the same kind and allowed to mix: ask the oil maker about their additives. Name the "
            "grade of the blend with mechanical/F-1102."
        ),
        "formulas_latex": [
            r"Z(\nu) = \nu + 0.7 + e^{-1.47 - 1.84 \nu - 0.51 \nu^2}, \quad W(\nu) = \lg \lg Z(\nu)",
            r"W(\nu) = (1 - x)\, W(\nu_A) + x\, W(\nu_B)",
            r"x_B = \frac{W(\nu_t) - W(\nu_A)}{W(\nu_B) - W(\nu_A)}",
            r"\nu_l = (1 - x)\, \nu_A + x\, \nu_B",
            r"V_B = V_A\, \frac{x}{1 - x}, \quad V = \frac{V_A}{1 - x}",
        ],
    },
    "mechanical/F-1201": {
        "group": "fluid-power-basics",
        "slug": "f-1201-oil-density",
        "featured_case": "F-1201-V1",
        "guidance": (
            "Use this when the data sheet gives the density at 15 °C and you need it at the working temperature, "
            "for line losses or the weight of a filling. Enter the oil volume to see how much the level in the "
            "tank rises when the oil warms up. The pressure matters only above about 100 bar."
        ),
        "formulas_latex": [
            r"r_V = \left[ 1 + \beta_T\, (T - T_0) \right] \left( 1 - \frac{p}{K} \right)",
            r"\rho = \frac{\rho_0}{r_V}",
            r"V = V_0\, r_V",
            r"\Delta V = V_0\, (r_V - 1)",
        ],
    },
    "mechanical/F-1202": {
        "group": "fluid-power-basics",
        "slug": "f-1202-bulk-modulus-forms",
        "featured_case": "F-1202-V1",
        "guidance": (
            "Use this when a data sheet gives one bulk modulus and your calculation needs another. Take the "
            "secant modulus for the volume lost while the pressure builds up, mechanical/F-1203, and the "
            "isentropic tangent modulus for pressure waves and natural frequencies. Then correct it for free air "
            "with mechanical/F-1204."
        ),
        "formulas_latex": [
            r"B_0 = B_k - m\, p_k",
            r"B = B_0 + m\, p",
            r"K_T = \frac{B\, (B - p)}{B_0}",
            r"K_S = \kappa\, K_T",
            r"\varepsilon = \frac{p}{B}",
        ],
    },
    "mechanical/F-1203": {
        "group": "fluid-power-basics",
        "slug": "f-1203-oil-compression-volume",
        "featured_case": "F-1203-V1",
        "guidance": (
            "Use this for the oil a press or a long line takes up before anything moves, for the shock when it is "
            "let off, or for the pressure rise when oil is trapped. Give the pressure rise or the extra volume. "
            "The bulk modulus is the one of oil, air and walls together: get it from mechanical/F-1204 and "
            "mechanical/F-1205."
        ),
        "formulas_latex": [
            r"\Delta V = \frac{V\, \Delta p}{K}",
            r"\Delta p = \frac{K\, \Delta V}{V}",
            r"x_V = \frac{\Delta V}{V}",
            r"C_H = \frac{V}{K}",
        ],
    },
    "mechanical/F-1204": {
        "group": "fluid-power-basics",
        "slug": "f-1204-effective-bulk-modulus-air",
        "featured_case": "F-1204-V1",
        "guidance": (
            "Use this when a drive feels soft or its natural frequency is wanted and the oil carries air. Use n = "
            "1.4 for fast pressure changes and n = 1 for slow ones. The air fraction is given at atmospheric "
            "pressure, as it is measured. For the stretch of pipes and hoses pass the result on to "
            "mechanical/F-1205."
        ),
        "formulas_latex": [
            r"V_g = X_0 \left( \frac{p_{atm}}{p + p_{atm}} \right)^{1/n}, \quad V_l = (1 - X_0) \left( 1 - \frac{p}{K} \right)",
            r"K_g = n\, (p + p_{atm})",
            r"K_e = \frac{V_l + V_g}{V_l / K + V_g / K_g}",
            r"X = \frac{V_g}{V_l + V_g}",
            r"k_K = \frac{K_e}{K}",
        ],
    },
    "mechanical/F-1205": {
        "group": "fluid-power-basics",
        "slug": "f-1205-bulk-modulus-pipe-hose",
        "featured_case": "F-1205-V1",
        "guidance": (
            "Use this for oil in a pipe, a cylinder barrel or a hose. For pipe and barrel give the inside "
            "diameter and the wall; for a hose give the modulus of its maker, because the braid cannot be "
            "calculated from the size. Take the result to mechanical/F-1203 for the compression volume."
        ),
        "formulas_latex": [
            r"K_c = \frac{E}{2 \left( \dfrac{D_o^2 + D_i^2}{D_o^2 - D_i^2} + \nu \right)}, \quad D_o = D_i + 2t",
            r"\frac{1}{K_e} = \frac{1}{K} + \frac{1}{K_c}",
            r"k_K = \frac{K_e}{K}",
        ],
    },
    "mechanical/F-1206": {
        "group": "fluid-power-basics",
        "slug": "f-1206-oil-bulk-modulus-estimate",
        "featured_case": "F-1206-V1",
        "guidance": (
            "Use this when the data sheet of an oil gives no bulk modulus. Go on with the result in "
            "mechanical/F-1203 for compressed volumes, or in mechanical/F-1204 when the oil carries free air. The "
            "viscosity at another temperature is in mechanical/F-1103."
        ),
        "formulas_latex": [
            r"\log_{10} \frac{B_0}{\mathrm{GPa}} = 0.3766\, (\log_{10} \nu)^{0.3307} - 0.2766",
            r"m = 5.851 - 0.01382\, t",
            r"B = B_0 + m\, p",
            r"K_T = \frac{B\, (B - p)}{B_0}, \quad K_S = \kappa\, K_T",
            r"\varepsilon = \frac{p}{B}, \quad \rho = \frac{\rho_0}{1 - \varepsilon}",
        ],
    },
    "mechanical/F-1207": {
        "group": "fluid-power-basics",
        "slug": "f-1207-dissolved-air-in-oil",
        "featured_case": "F-1207-V1",
        "guidance": (
            "Use this to judge a suction line, or a return line in which the pressure falls suddenly. Air in "
            "solution does no harm; it is the bubbles that make the oil soft and the pump loud. How bubbles "
            "soften the oil is in mechanical/F-1204."
        ),
        "formulas_latex": [
            r"V_1 = \alpha V \frac{p_1}{p_n}",
            r"V_n = \alpha V \frac{p_1 - p_2}{p_n}, \quad V_s = V_1 - V_n",
            r"V_2 = V_n \frac{p_n}{p_2} \cdot \frac{T}{T_n}",
            r"x = \frac{V_2}{V_2 + V}",
            r"p_{min} = \frac{\alpha\, p_1 \tau}{\alpha\, \tau + x_a / (1 - x_a)}, \quad \tau = \frac{T}{T_n}",
        ],
    },
    "mechanical/F-1211": {
        "group": "fluid-power-basics",
        "slug": "f-1211-oil-thermal-properties",
        "featured_case": "F-1211-V1",
        "guidance": (
            "Use this when the data sheet gives only the density and the viscosity, for heaters, coolers and "
            "warm-up times. For a first estimate 1900 J/(kg·K) and 0.13 W/(m·K) are close at working temperature. "
            "The heater itself is in mechanical/F-7207."
        ),
        "formulas_latex": [
            r"s = \frac{\rho_{15}}{999\ \mathrm{kg/m^3}}, \quad t_F = 1.8\, t + 32",
            r"c = 4186.8\, \frac{0.388 + 0.00045\, t_F}{\sqrt{s}}",
            r"\lambda = 0.144228 \cdot 0.813\, \frac{1 - 0.0003\, (t_F - 32)}{s}",
            r"c_V = \rho_{15}\, c, \quad Pr = \frac{\mu\, c}{\lambda}",
            r"c_m = c\left( \frac{t + t_2}{2} \right)",
            r"q = \rho_{15}\, c_m (t_2 - t)",
        ],
    },
    "mechanical/F-1213": {
        "group": "fluid-power-basics",
        "slug": "f-1213-water-in-oil",
        "featured_case": "F-1213-V1",
        "guidance": (
            "Use this to read a water sensor, which shows relative saturation, or a laboratory report, which "
            "gives mg/kg. Look at the coldest state: oil that is clear at work can carry free water after a night "
            "in the cold. Ask the supplier for two saturation points of the oil; additives raise them a lot."
        ),
        "formulas_latex": [
            r"\log_{10} w_s = A_x - \frac{B_x}{T}, \quad T = t + 273.15",
            r"\varphi_x = \frac{w_x}{w_s}",
            r"w_f = \max(0,\, w_x - w_s)",
            r"t_c = \frac{B_x}{A_x - \log_{10} w_x} - 273.15",
            r"B_x = \frac{\log_{10} (w_2 / w_1)}{1/T_1 - 1/T_2}, \quad A_x = \log_{10} w_1 + \frac{B_x}{T_1}",
            r"m_w = w_x\, \rho\, V, \quad m_f = \max(w_f, w_k)\, \rho\, V",
        ],
    },
    "mechanical/F-1301": {
        "group": "hydraulic-filters",
        "slug": "f-1301-oil-cleanliness-code",
        "featured_case": "F-1301-V1",
        "guidance": (
            "Use this to turn the counts of a laboratory or a particle counter into a code and to compare it with "
            "the target of the component maker. One code more means up to twice as many particles. The filter "
            "that brings the code down is in mechanical/F-1305 and the time for it in mechanical/F-1310."
        ),
        "formulas_latex": [
            r"N_{max}(R) \approx 0.01 \cdot 2^R",
            r"R: \ N_{max}(R - 1) < N \le N_{max}(R)",
            r"\Delta R = \max(0,\, R - R_t)",
            r"k = \max \frac{N}{N_{max}(R_t)}",
        ],
    },
    "mechanical/F-1302": {
        "group": "hydraulic-filters",
        "slug": "f-1302-nas-1638-class",
        "featured_case": "F-1302-V1",
        "guidance": (
            "Use this to read an old specification that still asks for a NAS class, or to turn the class of an "
            "old report into an ISO code. A finer look at the oil needs the counts of all five ranges: large "
            "particles alone point to wear or to a dirty sample bottle."
        ),
        "formulas_latex": [
            r"N_{max,i}(K) \approx B_i \cdot 2^K, \quad B = 250;\ 44.5;\ 7.91;\ 1.41;\ 0.25",
            r"K_i: \ N_{max,i}(K_i - 1) < N_i \le N_{max,i}(K_i)",
            r"K = \max(K_i)",
            r"R_4 = K + 11, \quad R_6 = K + 9, \quad R_{14} = K + 6",
        ],
    },
    "mechanical/F-1303": {
        "group": "hydraulic-filters",
        "slug": "f-1303-particle-size-scales",
        "featured_case": "F-1303-V1",
        "guidance": (
            "Use this when a machine book from before about 2000 names a filter in plain micrometres and the new "
            "element is given in µm(c). The two scales cross near 10 µm: below, the new number is larger; above, "
            "it is smaller."
        ),
        "formulas_latex": [
            r"d_{c,1} = \left[ 4.14^{2.25} + \left( 1.24\, d^{0.875} \right)^{2.25} \right]^{1/2.25}",
            r"d_1 = \left[ \frac{\left( d_c^{2.25} - 4.14^{2.25} \right)^{1/2.25}}{1.24} \right]^{1/0.875}",
            r"k = \frac{d_{c,1}}{d_1}",
        ],
    },
    "mechanical/F-1304": {
        "group": "hydraulic-filters",
        "slug": "f-1304-target-oil-cleanliness",
        "featured_case": "F-1304-V1",
        "guidance": (
            "Use this before you choose a filter: the target decides how fine it must be, see mechanical/F-1305. "
            "New oil from the drum is often dirtier than the target of a servo system, so fill it in through a "
            "filter."
        ),
        "formulas_latex": [
            r"R_t = R_s - k",
            r"R_f = R_t - 1",
            r"\Delta R = \max(R - R_t)",
            r"x_N = 2^{\Delta R}",
        ],
    },
    "mechanical/F-1305": {
        "group": "hydraulic-filters",
        "slug": "f-1305-filter-beta-ratio",
        "featured_case": "F-1305-V1",
        "guidance": (
            "Use this to compare filter elements whose data sheets state β in one place and percent in the other. "
            "Compare only values for the same particle size. Above β = 75 the percentages differ little, but the "
            "number of particles that pass still halves when β doubles."
        ),
        "formulas_latex": [
            r"\beta = \frac{N_u}{N_d}",
            r"\eta = \frac{\beta - 1}{\beta}",
            r"x_p = \frac{1}{\beta}",
        ],
    },
    "mechanical/F-1306": {
        "group": "hydraulic-filters",
        "slug": "f-1306-filter-pressure-drop",
        "featured_case": "F-1306-V1",
        "guidance": (
            "Use this to choose the size of a filter. Take the largest flow through it: a return filter can see "
            "more than the pump flow, see mechanical/F-3004. Read the housing curve at that flow. Then work it "
            "out again with the viscosity at a cold start, from mechanical/F-1103."
        ),
        "formulas_latex": [
            r"\Delta p_e = Y\, Q\, \frac{\nu}{\nu_0}",
            r"\Delta p_c = \Delta p_{c0}\, \frac{\rho}{\rho_0}",
            r"\Delta p = \Delta p_e + \Delta p_c",
            r"x = \frac{\Delta p}{\Delta p_{all}}",
        ],
    },
    "mechanical/F-1307": {
        "group": "hydraulic-filters",
        "slug": "f-1307-hydraulic-filter-size",
        "featured_case": "F-1307-V1",
        "guidance": (
            "Use this to choose the length of the element once its fineness is fixed: any element with a factor "
            "below the largest one will do. A larger one lasts longer. The drop of one given filter is in "
            "mechanical/F-1306."
        ),
        "formulas_latex": [
            r"\Delta p_h = \Delta p_{h0} \left( \frac{Q}{Q_h} \right)^2 \frac{\rho}{\rho_0}",
            r"Y_{max} = \frac{(\Delta p_{all} - \Delta p_h)\, \nu_0}{Q\, \nu}",
            r"\Delta p = \Delta p_h + Y Q \frac{\nu}{\nu_0}, \quad x = \frac{\Delta p}{\Delta p_{all}}",
            r"Q_{max} = \frac{2\, \Delta p_{all}}{a + \sqrt{a^2 + 4 b\, \Delta p_{all}}}, \quad a = Y \frac{\nu}{\nu_0}, \ b = \frac{\Delta p_h}{Q^2}",
            r"\nu_b = \frac{\nu_0 (\Delta p_b - \Delta p_h)}{Y Q}",
            r"\Delta p_d = \Delta p_b - \Delta p",
        ],
    },
    "mechanical/F-1308": {
        "group": "hydraulic-filters",
        "slug": "f-1308-filter-element-life",
        "featured_case": "F-1308-V1",
        "guidance": (
            "Use this to compare element sizes and to plan the changes. The dirt that comes in is the weak point: "
            "measure it once from the life of the element you have, then use it for the next size. The pressure "
            "drop at the end of the life is in mechanical/F-1306."
        ),
        "formulas_latex": [
            r"\dot m_d = c\, Q",
            r"\dot m_h = \eta\, \dot m_d",
            r"m_u = x\, m_c",
            r"t = \frac{m_u}{\dot m_h}, \quad t_d = \frac{t}{h_d}",
            r"m_n = \frac{\dot m_h\, t_w}{x}",
        ],
    },
    "mechanical/F-1310": {
        "group": "hydraulic-filters",
        "slug": "f-1310-offline-filtration-time",
        "featured_case": "F-1310-V1",
        "guidance": (
            "Use this to decide how long a filter cart stays on a machine, or whether a kidney loop filter keeps "
            "up with the dirt. Seven tank volumes pass nearly all of the oil through the filter once. Take the β "
            "ratio for the particle size you count, from mechanical/F-1305, and a flow that the filter passes "
            "with the oil cold, from mechanical/F-1306."
        ),
        "formulas_latex": [
            r"\eta = 1 - \frac{1}{\beta}",
            r"t_V = \frac{V}{Q}, \quad t_7 = 7\, t_V",
            r"\tau = \frac{V}{Q\, \eta}",
            r"N_s = \frac{R}{Q\, \eta}",
            r"N = N_s + (N_0 - N_s)\, e^{-t/\tau}",
            r"t_c = \tau \ln \frac{N_0 - N_s}{N_t - N_s}",
        ],
    },
    "mechanical/F-1311": {
        "group": "hydraulic-lines",
        "slug": "f-1311-pipe-flushing-flow",
        "featured_case": "F-1311-V1",
        "guidance": (
            "Use this to choose the pump of a flushing unit and the oil for it. Warm or thin oil helps more than "
            "a larger pump, because the needed flow falls with the viscosity. The cleanliness to reach is in "
            "mechanical/F-1304."
        ),
        "formulas_latex": [
            r"Re = 21221\, \frac{Q}{d\, \nu}",
            r"Re_w = \max(Re_0, Re_s)",
            r"Q_t = \frac{Re_w\, d\, \nu}{21221}",
            r"Q_f = \max(Q_t,\ k\, Q_s)",
            r"v = \frac{4 Q_f}{\pi d^2}",
            r"\Delta p = \left( \frac{0.316}{Re^{0.25}} \cdot \frac{L}{d} + \sum K \right) \frac{\rho v^2}{2}, \quad P = \Delta p\, Q_f",
            r"\nu_{max} = \frac{21221\, Q_p}{d\, Re_w}",
        ],
    },
    "mechanical/F-1312": {
        "group": "hydraulic-filters",
        "slug": "f-1312-tank-breather",
        "featured_case": "F-1312-V1",
        "guidance": (
            "Use this to size the breather of a tank whose level moves with large cylinders, and to see how long "
            "a desiccant cartridge lasts. In damp halls the water that comes in with the air ends up in the oil: "
            "compare it with mechanical/F-1213."
        ),
        "formulas_latex": [
            r"Q_i = Q \left( 1 - \frac{1}{\varphi} \right) + Q_x",
            r"Q_o = Q (\varphi - 1) + Q_x",
            r"Q_n = k \max(Q_i, Q_o), \quad x = \frac{Q_n}{Q_r}",
            r"e = \varphi_a \cdot 6.112\ \mathrm{mbar} \cdot e^{\frac{17.62\, T}{243.12 + T}}",
            r"V_d = V z",
            r"m_d = \frac{V_d\, e\, M_w}{R\, T_K}",
            r"t = \frac{m_w}{m_d}",
        ],
    },
    "mechanical/F-1401": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-1401-hydraulic-orifice-flow",
        "featured_case": "F-1401-V1",
        "guidance": (
            "Use this for a damping orifice, a fixed throttle or the opening of a valve. Give two of diameter, "
            "pressure difference and flow. Give the viscosity too: a small orifice with cold oil can fall below "
            "the Reynolds number at which the coefficient holds. For a long narrow bore use mechanical/F-1403, "
            "for a catalogue valve mechanical/F-4002, and for the heating of the oil mechanical/F-7103."
        ),
        "formulas_latex": [
            r"Q = C_d\, A \sqrt{\frac{2\, \Delta p}{\rho}}, \quad A = \frac{\pi d^2}{4}",
            r"\Delta p = \frac{\rho}{2} \left( \frac{Q}{C_d\, A} \right)^2",
            r"d = \sqrt{\frac{4\, Q}{\pi\, C_d \sqrt{2\, \Delta p / \rho}}}",
            r"P_v = Q\, \Delta p",
            r"Re = \frac{\rho\, v\, d}{\mu}, \quad v = \frac{Q}{A}",
        ],
    },
    "mechanical/F-1402": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-1402-orifice-low-reynolds",
        "featured_case": "F-1402-V1",
        "guidance": (
            "Use this for cold oil, pilot orifices and small damping holes, where the flow turns out lower than "
            "the usual equation says. Look at the pressure above which the coefficient settles: below it the flow "
            "changes with the oil temperature. With thin oil and a larger hole mechanical/F-1401 gives the same "
            "result."
        ),
        "formulas_latex": [
            r"Q = C_d\, \frac{\pi d^2}{4} \sqrt{\frac{2\, \Delta p}{\rho}}",
            r"C_d = C_t \left[ 1 - e^{-\delta \sqrt{Re} / C_t} \right]",
            r"Re = \frac{4 \rho\, Q}{\pi d\, \mu}",
            r"Q_t = C_t\, \frac{\pi d^2}{4} \sqrt{\frac{2\, \Delta p}{\rho}}, \quad x_Q = \frac{Q}{Q_t}",
            r"Re_{95} = \left( \frac{C_t \ln 20}{\delta} \right)^2",
            r"p_{95} = \frac{\rho}{2} \left( \frac{Re_{95}\, \mu}{0.95\, C_t\, \rho\, d} \right)^2",
        ],
    },
    "mechanical/F-1403": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-1403-capillary-oil-flow",
        "featured_case": "F-1403-V1",
        "guidance": (
            "Use this for pilot lines, drillings and capillary restrictors, where the length is many times the "
            "bore. The flow follows the viscosity, so check it at the coldest and the hottest oil. When the "
            "result warns that the flow is not laminar, treat the bore as a pipe with friction, or as an orifice "
            "(mechanical/F-1401) when it is short."
        ),
        "formulas_latex": [
            r"Q = \frac{\pi\, d^4\, \Delta p}{128\, \mu\, L}",
            r"\Delta p = \frac{128\, \mu\, L\, Q}{\pi\, d^4}",
            r"v = \frac{4\, Q}{\pi\, d^2}",
            r"Re = \frac{\rho\, v\, d}{\mu}",
        ],
    },
    "mechanical/F-1404": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-1404-short-tube-orifice",
        "featured_case": "F-1404-V1",
        "guidance": (
            "Use this for drilled damping holes and throttles with a length of a few to some tens of diameters. "
            "The capillary law alone gives far too much flow there, because it leaves out the pressure that "
            "speeds the oil up. For a thin plate use mechanical/F-1402, for a long bore mechanical/F-1403."
        ),
        "formulas_latex": [
            r"Q = C_d\, \frac{\pi d^2}{4} \sqrt{\frac{2\, \Delta p}{\rho}}, \quad v = C_d \sqrt{\frac{2\, \Delta p}{\rho}}",
            r"Re = \frac{\rho\, v\, d}{\mu}, \quad Z = \frac{Re\, d}{L}",
            r"Z \ge 50: \ C_d = \frac{1}{\sqrt{1.5 + 13.74 / \sqrt{Z}}}",
            r"Z < 50: \ C_d = \frac{1}{\sqrt{2.28 + 64 / Z}}",
            r"Q_{HP} = \frac{\pi d^4\, \Delta p}{128\, \mu\, L}, \quad x_Q = \frac{Q}{Q_{HP}}",
        ],
    },
    "mechanical/F-1405": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-1405-flat-gap-leakage",
        "featured_case": "F-1405-V1",
        "guidance": (
            "Use this for the leakage over a flat land: side plates of gear pumps, vane tips, slide valves. Give "
            "the speed of the moving wall when there is one, negative when it runs against the pressure. The gap "
            "counts with its cube, so use the largest gap the tolerances allow. For a spool or a piston use "
            "mechanical/F-1406."
        ),
        "formulas_latex": [
            r"Q_p = \frac{b\, h^3\, \Delta p}{12\, \mu\, L}",
            r"Q_U = \frac{U\, b\, h}{2}",
            r"Q = Q_p + Q_U",
            r"P_v = Q_p\, \Delta p",
        ],
    },
    "mechanical/F-1406": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-1406-annular-clearance-leakage",
        "featured_case": "F-1406-V1",
        "guidance": (
            "Use this for the leakage past a valve spool, a pump plunger or a piston with a clearance seal. The "
            "clearance is radial, half the difference of the diameters. Without an eccentricity the result is for "
            "a spool lying against the bore, the largest leakage; the centred value is given next to it."
        ),
        "formulas_latex": [
            r"Q_0 = \frac{\pi\, D\, c^3\, \Delta p}{12\, \mu\, L}",
            r"k_\varepsilon = 1 + 1.5\, \varepsilon^2",
            r"Q = k_\varepsilon\, Q_0",
            r"Q_{max} = 2.5\, Q_0",
            r"P_v = Q\, \Delta p",
        ],
    },
    "mechanical/F-1408": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-1408-radial-gap-flow",
        "featured_case": "F-1408-V1",
        "guidance": (
            "Use this for a slipper pad, a valve plate, a face seal or a flat part that lies on a pressure hole. "
            "The force tells you how hard the faces must be pressed together so that they do not lift. For a "
            "straight gap use mechanical/F-1405, for a piston in a bore mechanical/F-1406."
        ),
        "formulas_latex": [
            r"Q = \frac{\pi\, h^3\, \Delta p}{6\, \mu \ln(d_2/d_1)}",
            r"F = \frac{\pi\, \Delta p\, (d_2^2 - d_1^2)}{8 \ln(d_2/d_1)}",
            r"P = Q\, \Delta p",
            r"v_1 = \frac{Q}{\pi\, d_1 h}",
            r"\varepsilon = \frac{\rho\, h^4 \Delta p}{36\, \mu^2 d_1^2 \ln(d_2/d_1)}",
        ],
    },
    "mechanical/F-1409": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-1409-hydraulic-lock",
        "featured_case": "F-1409-V1",
        "guidance": (
            "Use this to judge a taper from grinding or wear. A gap that is wide at the high pressure centres the "
            "spool; the other way round it sticks. Three or more grooves around the land take most of the side "
            "force away. The leakage of the gap is in mechanical/F-1406."
        ),
        "formulas_latex": [
            r"\Delta c = c_h - c_n, \quad S = c_h + c_n, \quad e = \varepsilon\, \min(c_h, c_n)",
            r"k(e) = \frac{\pi\, \Delta c}{4\, e} \left( \frac{S}{\sqrt{S^2 - 4 e^2}} - 1 \right)",
            r"F_r = k(e)\, \Delta p\, d\, l",
            r"k_F = k(\min(c_h, c_n)), \quad F_w = k_F\, \Delta p\, d\, l",
            r"F_s = \mu\, \max(0,\, -F_w)",
        ],
    },
    "mechanical/F-1410": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-1410-oil-film-friction",
        "featured_case": "F-1410-V1",
        "guidance": (
            "Use this to see how much heat a fast spool, piston or valve plate makes, and to choose a clearance. "
            "A wider gap rubs less but leaks more: near the best gap both losses change little, so round up for "
            "dirt and heat. The leakage of an off-centre piston is in mechanical/F-1406."
        ),
        "formulas_latex": [
            r"F_f = \frac{\mu\, \pi\, d\, l\, v}{h}, \quad P_f = F_f\, v \quad \text{(piston)}",
            r"v = \pi\, d\, n, \quad F_f = \frac{\mu\, \pi\, d\, l\, v}{h}, \quad T_f = \frac{F_f\, d}{2} \quad \text{(shaft)}",
            r"T_f = \frac{\pi\, \mu \cdot 2 \pi\, n\, (d^4 - d_i^4)}{32\, h}, \quad P_f = 2 \pi\, n\, T_f \quad \text{(disc)}",
            r"P_L = \frac{\pi\, d\, h^3\, \Delta p^2}{12\, \mu\, l}",
            r"h_b = \sqrt{\frac{2\, \mu\, l\, v}{\Delta p}}",
        ],
    },
    "mechanical/F-1412": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-1412-combined-orifices",
        "featured_case": "F-1412-V1",
        "guidance": (
            "Use this to replace one tiny hole, which would clog, by several larger ones in series, or to add up "
            "holes side by side. The equivalent diameter goes into any calculation for a single orifice, such as "
            "mechanical/F-1401. The drop of the smallest stage tells you where cavitation is most likely."
        ),
        "formulas_latex": [
            r"A_i = z_i\, \frac{\pi}{4}\, d_i^2",
            r"\frac{1}{A_e^2} = \sum \frac{1}{A_i^2} \ \text{(series)}, \quad A_e = \sum A_i \ \text{(parallel)}",
            r"d_e = \sqrt{\frac{4\, A_e}{\pi}}",
            r"Q = C_d\, A_e \sqrt{\frac{2\, \Delta p}{\rho}}",
            r"x_{max} = \left( \frac{A_e}{A_{min}} \right)^2 \ \text{(series)}, \quad \frac{A_{max}}{A_e} \ \text{(parallel)}",
            r"\Delta p_{max} = x_{max}\, \Delta p",
        ],
    },
    "mechanical/F-1413": {
        "group": "hydraulic-dynamics",
        "slug": "f-1413-hydraulic-line-impedance",
        "featured_case": "F-1413-V1",
        "guidance": (
            "Use this to build a circuit model of a line, or to see whether the pulses of a pump can make a line "
            "sing: compare the pulse frequency from mechanical/F-2011 with the natural frequencies here. Air in "
            "the oil and hoses lower the bulk modulus and with it all frequencies."
        ),
        "formulas_latex": [
            r"R_h = \frac{128\, \mu\, l}{\pi\, d^4}",
            r"C_h = \frac{\pi\, d^2 l}{4\, K}",
            r"L_h = \frac{4\, \rho\, l}{\pi\, d^2}",
            r"c = \sqrt{\frac{K}{\rho}}, \quad t_w = \frac{l}{c}",
            r"f_4 = \frac{c}{4\, l}, \quad f_2 = \frac{c}{2\, l}",
            r"\Delta p = R_h\, Q",
        ],
    },
    "mechanical/F-1414": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-1414-orifice-cavitation-index",
        "featured_case": "F-1414-V1",
        "guidance": (
            "Use this when a throttle or valve hisses or its edges wear away. A higher pressure behind it is the "
            "simplest cure; if that is not possible, share the drop between several throttles. Their openings are "
            "in mechanical/F-1412."
        ),
        "formulas_latex": [
            r"\sigma = \frac{p_2 - p_v}{p_1 - p_2}",
            r"S = \frac{\sigma}{\sigma_c}",
            r"p_{2,min} = \frac{\sigma_c\, p_1 + p_v}{1 + \sigma_c}",
            r"\Delta p_{max} = \frac{p_2 - p_v}{\sigma_c}",
            r"z \ge \frac{\ln \left[ (p_1 - p_v) / (p_2 - p_v) \right]}{\ln \left[ (1 + \sigma_c) / \sigma_c \right]}",
            r"p_{z,1} = p_v + (p_1 - p_v) \left( \frac{p_2 - p_v}{p_1 - p_v} \right)^{1/z}",
            r"v = \sqrt{\frac{2\, (p_1 - p_2)}{\rho}}",
        ],
    },
    "mechanical/F-2001": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2001-hydraulic-pump-flow",
        "featured_case": "F-2001-V1",
        "guidance": (
            "Use this to get the flow a hydraulic pump delivers at a shaft speed. Give the displacement per "
            "revolution and the volumetric efficiency at the working pressure from the data sheet. The result "
            "feeds the cylinder speed, mechanical/F-3003, or the motor speed, mechanical/F-2201. For the power "
            "and torque of the drive use mechanical/F-2003."
        ),
        "formulas_latex": [
            r"Q_{th} = V_g\, n",
            r"Q = Q_{th}\, \eta_v",
            r"Q_L = Q_{th} - Q",
        ],
    },
    "mechanical/F-2002": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2002-hydraulic-pump-efficiency",
        "featured_case": "F-2002-V1",
        "guidance": (
            "Use this to evaluate a pump test or to judge whether a pump is worn: give the displacement, the "
            "speed, the pressure difference, the measured flow and the shaft torque, all at the same working "
            "point. A volumetric efficiency well below the data sheet points to internal leakage. A result above "
            "1 is refused, because the measured values then cannot belong together."
        ),
        "formulas_latex": [
            r"\eta_v = \frac{Q}{V_g\, n}",
            r"\eta_{hm} = \frac{V_g\, \Delta p}{2 \pi T}",
            r"\eta_t = \eta_v\, \eta_{hm} = \frac{\Delta p\, Q}{2 \pi n T}",
            r"P_L = 2 \pi n T - \Delta p\, Q",
        ],
    },
    "mechanical/F-2003": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2003-hydraulic-pump-torque-power",
        "featured_case": "F-2003-V1",
        "guidance": (
            "Use this to choose the electric motor, engine or coupling for a hydraulic pump: it gives the shaft "
            "torque and the input power at a pressure and speed. Take both efficiencies from the data sheet at "
            "that working point. Torque depends on the hydromechanical efficiency only; the volumetric "
            "efficiency lowers the flow."
        ),
        "formulas_latex": [
            r"T = \frac{V_g\, \Delta p}{2 \pi\, \eta_{hm}}",
            r"P_{in} = 2 \pi n T = \frac{\Delta p\, Q}{\eta_v\, \eta_{hm}}",
            r"Q = V_g\, n\, \eta_v",
        ],
    },
    "mechanical/F-2005": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2005-hydraulic-pump-size",
        "featured_case": "F-2005-V1",
        "guidance": (
            "Use this at the start of a power pack, when the flow is known from the cylinders (mechanical/F-3003) "
            "and a pump has to be chosen. Take the volumetric efficiency at the working pressure from the data "
            "sheet. Give the pump you picked to see its real flow, and pressure with overall efficiency for the "
            "motor. For a pump that is already there use mechanical/F-2001 and mechanical/F-2003."
        ),
        "formulas_latex": [
            r"V_g = \frac{Q}{n\, \eta_v}",
            r"Q_c = V_c\, n\, \eta_v, \quad k_Q = \frac{Q_c}{Q}",
            r"P_{in} = \frac{\Delta p\, Q}{\eta_t} \quad (Q_c \text{ in place of } Q \text{ when a pump is chosen})",
        ],
    },
    "mechanical/F-2007": {
        "group": "hydraulic-lines",
        "slug": "f-2007-pump-inlet-pressure",
        "featured_case": "F-2007-V1",
        "guidance": (
            "Use this for a pump above its tank, a long suction line, or a cold start. Work it out twice, at the "
            "working temperature and with the viscosity at start-up from mechanical/F-1103. The maker of the pump "
            "states the lowest inlet pressure. If it is not reached, use a larger bore, put the tank higher, or "
            "start slowly."
        ),
        "formulas_latex": [
            r"v = \frac{4\, Q}{\pi\, d^2}, \quad Re = \frac{v\, d}{\nu}",
            r"\lambda = \frac{64}{Re} \ (Re \le 2300), \quad \frac{0.316}{Re^{0.25}} \ (Re > 2300)",
            r"\Delta p = \left( \lambda \frac{L}{d} + \Sigma K \right) \frac{\rho\, v^2}{2}",
            r"p_s = p_t + \rho\, g\, h - \Delta p - \frac{\rho\, v^2}{2}",
            r"p_{abs} = p_s + p_{atm}",
            r"\Delta p_m = p_s - p_{min}",
        ],
    },
    "mechanical/F-2008": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2008-volumetric-efficiency-change",
        "featured_case": "F-2008-V1",
        "guidance": (
            "Use this when the data sheet shows one efficiency and your pump works at another pressure, with "
            "hotter oil or slower. It explains why a worn pump first fails when the oil is hot and the engine "
            "idles. To work out the efficiency from a measurement use mechanical/F-2002."
        ),
        "formulas_latex": [
            r"\lambda_1 = 1 - \eta_1 \ \text{(pump)}, \quad \lambda_1 = \frac{1}{\eta_1} - 1 \ \text{(motor)}",
            r"k_\lambda = \frac{\Delta p}{\Delta p_1} \cdot \frac{\nu_1}{\nu} \cdot \frac{n_1}{n} \cdot \frac{1}{\varepsilon}",
            r"\lambda = k_\lambda\, \lambda_1",
            r"\eta_v = 1 - \lambda \ \text{(pump)}, \quad \eta_v = \frac{1}{1 + \lambda} \ \text{(motor)}",
            r"k_Q = \frac{\Delta p}{\Delta p_1} \cdot \frac{\nu_1}{\nu}",
        ],
    },
    "mechanical/F-2009": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2009-torque-loss-model",
        "featured_case": "F-2009-V1",
        "guidance": (
            "Use this when the data sheet gives the efficiency at the rated point only, but the machine runs at "
            "low pressure or with cold oil, where friction takes a much larger share. Read both tests from the "
            "same curve. The leakage side is in mechanical/F-2008."
        ),
        "formulas_latex": [
            r"L_i = p_i \left( \frac{1}{\eta_i} - 1 \right) \ \text{(pump)}, \quad L_i = p_i\, (1 - \eta_i) \ \text{(motor)}",
            r"c_p = \frac{L_2 - L_1}{p_2 - p_1}, \quad L_0 = L_1 - c_p\, p_1",
            r"p_f = L_0 \left[ 1 - x_s + x_s\, \frac{n\, \nu}{n_1\, \nu_1} \right]",
            r"T_L = \frac{V_g}{2 \pi} (p_f + c_p\, \Delta p), \quad T_0 = \frac{V_g}{2 \pi}\, p_f, \quad P_L = 2 \pi\, n\, T_L",
            r"T = \frac{V_g\, \Delta p}{2 \pi} + T_L, \quad \eta_{hm} = \frac{V_g\, \Delta p}{2 \pi\, T} \quad \text{(pump)}",
            r"T = \frac{V_g\, \Delta p}{2 \pi} - T_L, \quad \eta_{hm} = \frac{2 \pi\, T}{V_g\, \Delta p} \quad \text{(motor)}",
        ],
    },
    "mechanical/F-2010": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2010-displacement-from-test",
        "featured_case": "F-2010-V1",
        "guidance": (
            "Use this to find out whether a pump is worn or whether its name plate is right. Run it at a small "
            "pressure difference and at three speeds or more. A large flow lost at every speed is leakage; a "
            "slope below the rating is a smaller displacement or poor filling."
        ),
        "formulas_latex": [
            r"n_m = \frac{\sum n_i}{z}, \quad Q_m = \frac{\sum Q_i}{z}",
            r"V_i = \frac{\sum (n_i - n_m)(Q_i - Q_m)}{\sum (n_i - n_m)^2}",
            r"Q_L = V_i\, n_m - Q_m",
            r"e_i = Q_i + Q_L - V_i\, n_i, \quad e_{max} = \max |e_i|",
            r"R^2 = 1 - \frac{\sum e_i^2}{\sum (Q_i - Q_m)^2}",
            r"V_e = \frac{Q_z}{n_z}, \quad x_V = \frac{V_i}{V_N} - 1",
        ],
    },
    "mechanical/F-2011": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2011-piston-pump-ripple",
        "featured_case": "F-2011-V1",
        "guidance": (
            "Use this to compare pumps, and to get the frequency that a line, a damper or a structure must stay "
            "away from. The pressure pulses from the compression of the oil come once per piston, so also check "
            "the frequency of the pistons. For the damping accumulator see mechanical/F-6004."
        ),
        "formulas_latex": [
            r"\beta = \frac{\pi}{2\, z}, \quad z_p = 2\, z \quad (z\ \text{odd})",
            r"\beta = \frac{\pi}{z}, \quad z_p = z \quad (z\ \text{even})",
            r"\delta = \beta \tan\frac{\beta}{2}",
            r"q_{max} = \frac{\beta}{\sin\beta}, \quad q_{min} = \frac{\beta}{\tan\beta}",
            r"f_p = z_p\, n, \quad f_z = z\, n",
            r"Q_m = V_g\, n, \quad \Delta Q = \delta\, Q_m",
        ],
    },
    "mechanical/F-2013": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2013-pump-power-limiter",
        "featured_case": "F-2013-V1",
        "guidance": (
            "Use this to choose the power setting of a variable pump on a small engine. The corner power shows "
            "what the drive would need without the limiter. If several consumers share the pump, work out each "
            "one: load sensing sets the pressure for the heaviest load, and the others throttle the rest."
        ),
        "formulas_latex": [
            r"Q_{max} = V_g\, n\, \eta_v",
            r"p = p_L + \Delta p_{LS}",
            r"Q_a = \min\left( Q_{max},\, \frac{P_{max}\, \eta_t}{p} \right) \quad (p < p_c)",
            r"p_s = \min\left( \frac{P_{max}\, \eta_t}{Q_{max}},\, p_c \right), \quad Q_c = \min\left( Q_{max},\, \frac{P_{max}\, \eta_t}{p_c} \right)",
            r"P = \frac{p\, Q}{\eta_t}, \quad P_{LS} = \Delta p_{LS}\, Q, \quad P_c = \frac{p_c\, Q_{max}}{\eta_t}",
        ],
    },
    "mechanical/F-2016": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2016-high-low-pump",
        "featured_case": "F-2016-V1",
        "guidance": (
            "Use this when a press or a clamp moves fast without load and then pushes hard but slowly. Enter the "
            "flow and pressure of both phases. Add the unloading pressure: for a moment both pumps work at it, "
            "and that point often sets the motor. Then size each pump with mechanical/F-2005."
        ),
        "formulas_latex": [
            r"Q_1 = Q_f - Q_s, \quad Q_2 = Q_s",
            r"P_f = \frac{p_f\, Q_f}{\eta_t}",
            r"P_s = \frac{p_s\, Q_s + p_i\, Q_1}{\eta_t}",
            r"P_u = \frac{p_u\, Q_f}{\eta_t}",
            r"P_M = \max(P_f,\, P_s,\, P_u)",
            r"P_{1p} = \frac{p_s\, Q_f}{\eta_t}, \quad x_P = 1 - \frac{P_M}{P_{1p}}",
            r"P_w = p_s\, (Q_f - Q_s)",
        ],
    },
    "mechanical/F-2017": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2017-hand-pump",
        "featured_case": "F-2017-V1",
        "guidance": (
            "Use this for a jack, a test pump or a hand pump for emergency lowering. Count the lever ratio from "
            "the pivot, to the hand and to the pump piston. A small pump piston gives a high pressure but needs "
            "many strokes. For a pump driven by a motor use mechanical/F-2005."
        ),
        "formulas_latex": [
            r"p = \frac{4\, F_h\, i\, \eta}{\pi\, d^2}",
            r"V_s = \frac{\pi}{4}\, d^2 s",
            r"F = p\, \frac{\pi}{4}\, D^2",
            r"h = s \left( \frac{d}{D} \right)^2",
            r"N = \frac{H}{h}",
        ],
    },
    "mechanical/F-2018": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2018-case-drain-pressure",
        "featured_case": "F-2018-V1",
        "guidance": (
            "Use this to size the drain line of a piston pump or motor and to judge its wear: a case drain flow "
            "far above the calculated one means worn parts. The cold start is the worst case for the case "
            "pressure, so repeat it with the viscosity of the cold oil. The leakage of gaps is in "
            "mechanical/F-1405."
        ),
        "formulas_latex": [
            r"\text{pump:} \ Q_L = V_g\, n\, (1 - \eta_v)",
            r"\text{motor:} \ Q_L = V_g\, n \left( \frac{1}{\eta_v} - 1 \right)",
            r"Q_D = x\, Q_L + Q_f",
            r"P_L = \Delta p\, x\, Q_L, \quad \Delta T = \frac{\Delta p}{\rho\, c}",
            r"\Delta p_D = \left( \lambda \frac{L}{d} + \sum K \right) \frac{\rho v^2}{2}, \quad v = \frac{4 Q_D}{\pi d^2}",
            r"\lambda = \frac{64}{Re} \ (Re \le 2300), \quad \lambda = \frac{0.316}{Re^{0.25}} \ (Re > 2300)",
            r"p_C = p_T + \Delta p_D, \quad x_C = \frac{p_C}{p_{max}}",
        ],
    },
    "mechanical/F-2020": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2020-pump-shaft-side-load",
        "featured_case": "F-2020-V1",
        "guidance": (
            "Use this before a gear or pulley goes straight onto the shaft of a pump or motor. The data sheet "
            "gives the allowed moment or force and its distance; many pumps allow none at all. The torque comes "
            "from mechanical/F-2002."
        ),
        "formulas_latex": [
            r"F_t = \frac{2 T}{d}",
            r"\text{gear:} \ F_r = \frac{F_t}{\cos \alpha}, \quad \text{belt:} \ F_r = k\, F_t",
            r"M = F_r\, L",
            r"R_e = \frac{M_e}{L}, \quad x = \frac{M}{M_e}",
            r"d_{min} = d\, \frac{M}{M_e}, \quad L_{max} = \frac{M_e}{F_r}",
        ],
    },
    "mechanical/F-2021": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2021-pump-noise-sum",
        "featured_case": "F-2021-V1",
        "guidance": (
            "Use this to estimate a power pack before it is built. Take away the loudest machine first: silencing "
            "the others changes almost nothing. Ten equal machines are 10 dB louder than one. The pulsation "
            "frequencies of a pump, which make the tone, are in mechanical/F-2011."
        ),
        "formulas_latex": [
            r"L = 10 \lg \sum N_i \cdot 10^{L_i/10}",
            r"\Delta L_1 = L - L_m, \quad x_1 = 10^{(L_m - L)/10}",
            r"L_2 = L - 20 \lg \frac{r_2}{r_1}",
            r"\Delta L = \max(0,\, L_2 - L_a) \quad \text{(or with } L \text{)}",
        ],
    },
    "mechanical/F-2022": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2022-variable-speed-pump",
        "featured_case": "F-2022-V1",
        "guidance": (
            "Use this to see what a servo or converter drive saves, above all in cycles with long holding times. "
            "Check the holding speed: a worn pump or hot oil raises it. The speed also has to stay above the "
            "lowest one the pump maker allows under pressure."
        ),
        "formulas_latex": [
            r"Q_L = V_g\, n_N (1 - \eta_v) \frac{p}{p_N}",
            r"n_h = \frac{Q_L}{V_g}",
            r"n = \max\left( \frac{Q + Q_L}{V_g},\, n_{min} \right)",
            r"Q_x = V_g\, n - Q_L - Q",
            r"T = \frac{V_g\, p}{2 \pi\, \eta_{hm}}",
            r"P = 2 \pi n T, \quad P_N = 2 \pi n_N T, \quad x_P = 1 - \frac{P}{P_N}",
            r"\eta = \frac{p\, Q}{P}",
        ],
    },
    "mechanical/F-2101": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2101-gear-pump-displacement",
        "featured_case": "F-2101-V1",
        "guidance": (
            "Use this to find the displacement of a gear pump without a type plate, or for a first design. "
            "Measure the outside diameter and the centre distance; the inside diameter is twice the centre "
            "distance less the outside diameter. Then take the next listed size of the maker. For flow, torque "
            "and power go on with mechanical/F-2001 and mechanical/F-2003."
        ),
        "formulas_latex": [
            r"V_g = \frac{\pi}{4} \left( D_o^2 - D_i^2 \right) b",
            r"Q = V_g\, n\, \eta_v",
        ],
    },
    "mechanical/F-2102": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2102-gerotor-orbital-displacement",
        "featured_case": "F-2102-V1",
        "guidance": (
            "Use this to find the displacement of a rotor set without a type plate, or the width of a new one. In "
            "an orbital motor each turn of the shaft fills the chambers many times, so a small motor gives a "
            "large torque at low speed. For gear pumps with external teeth use mechanical/F-2101."
        ),
        "formulas_latex": [
            r"j = z \ \text{(gerotor)}, \quad j = z\, (z + 1) \ \text{(orbital)}",
            r"V_g = j\, (A_{max} - A_{min})\, b_r",
            r"b_r = \frac{V_w}{j\, (A_{max} - A_{min})} \quad \text{or} \quad b_r = b",
            r"T_b = \frac{V_g}{2 \pi}",
            r"Q = V_g\, n\, \eta_v",
        ],
    },
    "mechanical/F-2103": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2103-vane-pump-displacement",
        "featured_case": "F-2103-V1",
        "guidance": (
            "Use this to find the size of a pump without a name plate from its worn parts, or to see how the flow "
            "of a variable pump follows the offset of its ring. A measured flow is the better check, see "
            "mechanical/F-2010."
        ),
        "formulas_latex": [
            r"V_g = z b \left\{ 2 \left[ u \sqrt{\frac{D^2}{4} - u^2} + \frac{D^2}{4} \arcsin \frac{2u}{D} \right] - 2 s e \cos \frac{\pi}{z} \right\}, \quad u = e \sin \frac{\pi}{z}",
            r"V_0 = 2 b e\, (\pi D - z s)",
            r"\text{balanced:} \ V_g = V_0 = 2 b \left[ \pi (R^2 - r^2) - z s (R - r) \right]",
            r"h = 2 e \quad \text{or} \quad h = R - r",
            r"Q_t = V_g n, \quad Q = \eta_v Q_t",
        ],
    },
    "mechanical/F-2104": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2104-axial-piston-displacement",
        "featured_case": "F-2104-V1",
        "guidance": (
            "Use this for the displacement of an opened pump, or for the angle a variable pump needs for a "
            "smaller flow. The flow of a variable pump goes with the tangent of the angle. Measure the pitch "
            "circle through the centres of the pistons. For flow, torque and power go on with mechanical/F-2001 "
            "and mechanical/F-2003."
        ),
        "formulas_latex": [
            r"h = D \tan\alpha",
            r"V_g = z\, \frac{\pi d^2}{4}\, h",
            r"\alpha = \arctan \frac{4\, V_w}{\pi\, d^2\, z\, D}",
            r"Q = V_g\, n\, \eta_v",
        ],
    },
    "mechanical/F-2105": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2105-bent-axis-displacement",
        "featured_case": "F-2105-V1",
        "guidance": (
            "Use this to check a displacement from measured parts, or to find the angle of a variable machine. "
            "Measure the circle of the ball joints on the drive flange, not that of the bores. Then get the flow "
            "with mechanical/F-2001 and the torque with mechanical/F-2202."
        ),
        "formulas_latex": [
            r"h = D_f \sin\beta",
            r"V_g = z\, \frac{\pi}{4}\, d^2 h",
            r"\beta = \arcsin \frac{4\, V_w}{\pi\, d^2 z\, D_f}",
            r"Q = V_g\, n\, \eta_v",
        ],
    },
    "mechanical/F-2106": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2106-radial-piston-displacement",
        "featured_case": "F-2106-V1",
        "guidance": (
            "Use this to check a displacement from measured parts. For a cam motor count the lobes of the ring "
            "and enter them as strokes per turn, with the lobe height as the stroke. Many low-speed motors can "
            "switch half of their pistons off: enter the pistons that work."
        ),
        "formulas_latex": [
            r"h_K = 2\, e \quad \text{or} \quad h_K = h",
            r"V_g = x\, j\, z\, \frac{\pi}{4}\, d^2\, h_K",
            r"h_K = \frac{4\, V_w}{\pi\, d^2\, x\, j\, z}, \quad e_K = \frac{h_K}{2}",
            r"T_b = \frac{V_g}{2 \pi}",
            r"Q = V_g\, n\, \eta_v",
        ],
    },
    "mechanical/F-2107": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2107-progressing-cavity-pump",
        "featured_case": "F-2107-V1",
        "guidance": (
            "Use this for pumps with one steel rotor in a rubber stator, for thick or dirty liquids and for "
            "borehole pumps. Measure the eccentricity as half the difference of the largest width of the turning "
            "rotor and its diameter. More pitches bring pressure, not flow."
        ),
        "formulas_latex": [
            r"A = 4\, e\, d",
            r"V = A\, P_s",
            r"Q_i = V n, \quad Q = \eta_v\, Q_i",
            r"v = P_s\, n",
            r"b = 4 e + d",
            r"T = \frac{\Delta p\, V}{2 \pi\, \eta_m}",
            r"z = \frac{\Delta p}{p_1}, \quad L_n = z\, P_s",
        ],
    },
    "mechanical/F-2108": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2108-axial-piston-kinematics",
        "featured_case": "F-2108-V1",
        "guidance": (
            "Use this to see what limits the speed and the angle of a piston pump. The side force grows with the "
            "angle and wears the bore; the holding force grows with the square of the speed and must come from "
            "the case pressure, the boost pressure or a retaining plate. The displacement is in "
            "mechanical/F-2104."
        ),
        "formulas_latex": [
            r"\omega = 2 \pi\, n, \quad R = \frac{D_p}{2}",
            r"h = 2 R \tan \alpha, \quad s = R \tan \alpha\, (1 - \cos \varphi)",
            r"v = R\, \omega \tan \alpha \sin \varphi, \quad v_{max} = R\, \omega \tan \alpha",
            r"a = R\, \omega^2 \tan \alpha \cos \varphi, \quad a_{max} = R\, \omega^2 \tan \alpha",
            r"v_G = R\, \omega \sqrt{\frac{\sin^2 \varphi}{\cos^2 \alpha} + \cos^2 \varphi}",
            r"Q_K = \frac{\pi}{4}\, d^2\, v",
            r"F_K = p\, \frac{\pi}{4}\, d^2, \quad F_Q = F_K \tan \alpha, \quad F_N = \frac{F_K}{\cos \alpha}",
            r"F_H = m\, a_{max}, \quad p_H = \frac{4\, F_H}{\pi\, d^2}",
        ],
    },
    "mechanical/F-2109": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2109-gear-pump-radial-force",
        "featured_case": "F-2109-V1",
        "guidance": (
            "Use this for the bearings and shafts of a gear pump, and to see how much a longer sealed arc or a "
            "narrower gear helps. The driven gear carries more, because the force between the teeth adds to that "
            "of the pressure. The displacement is in mechanical/F-2101."
        ),
        "formulas_latex": [
            r"r_a = \frac{d_a}{2}, \quad r_w = \frac{a}{2}, \quad \varphi_e = 2\pi - \varphi_d, \quad q = \Delta p\, b",
            r"F_x = -q\, r_a\, \frac{\cos\varphi_e - \cos\varphi_s}{\varphi_e - \varphi_s}",
            r"F_y = -q \left[ r_a\, \frac{\sin\varphi_e - \sin\varphi_s}{\varphi_e - \varphi_s} - r_w \right]",
            r"F_p = \sqrt{F_x^2 + F_y^2}",
            r"F_t = \frac{q\, (r_a^2 - r_w^2)}{2\, r_w}, \quad F_z = \frac{F_t}{\cos\alpha}",
            r"F_1 = \sqrt{(F_x - F_t \tan\alpha)^2 + (F_y - F_t)^2}",
            r"F_2 = \sqrt{(F_x - F_t \tan\alpha)^2 + (F_y + F_t)^2}",
            r"T = 2\, F_t\, r_w, \quad p_L = \frac{\max(F_1, F_2)}{2\, d_L\, b_L}",
        ],
    },
    "mechanical/F-2110": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2110-piston-slipper-pv",
        "featured_case": "F-2110-V1",
        "guidance": (
            "Use this to compare a pump design or a change of pressure and speed with what the material pair can "
            "stand. Take the position with the shortest guide length, where the edge pressure is highest. The "
            "kinematics of the piston is in mechanical/F-2108."
        ),
        "formulas_latex": [
            r"F = p\, \frac{\pi d^2}{4}, \quad F_N = \frac{F}{\cos\alpha}, \quad F_s = F \tan\alpha",
            r"p_S = \frac{4 (1 - x_h)\, F_N}{\pi (d_a^2 - d_i^2)}",
            r"v_S = \pi D n, \quad v_K = v_S \tan\alpha",
            r"p_B = \frac{F_s}{d\, l_F}, \quad p_E = p_B \left( 4 + \frac{6 a}{l_F} \right)",
            r"(pv)_S = p_S\, v_S, \quad (pv)_B = p_B\, v_K",
            r"x_{pv} = \frac{\max((pv)_S,\, (pv)_B)}{(pv)_{all}}",
        ],
    },
    "mechanical/F-2201": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2201-hydraulic-motor-speed",
        "featured_case": "F-2201-V1",
        "guidance": (
            "Use this for the shaft speed of a hydraulic motor fed with a known flow. Give the displacement per "
            "revolution and the volumetric efficiency of the motor. For the torque at that speed use "
            "mechanical/F-2202."
        ),
        "formulas_latex": [
            r"n = \frac{Q\, \eta_v}{V_g}",
            r"n_{th} = \frac{Q}{V_g}",
            r"Q_L = Q\, (1 - \eta_v)",
        ],
    },
    "mechanical/F-2202": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2202-hydraulic-motor-torque",
        "featured_case": "F-2202-V1",
        "guidance": (
            "Use this for the torque a hydraulic motor gives at a pressure difference across its ports; subtract "
            "the back pressure in the return line first. Give the speed as well to get the output power. The "
            "result is the running torque; a motor starts with less."
        ),
        "formulas_latex": [
            r"T_{th} = \frac{V_g\, \Delta p}{2 \pi}",
            r"T = T_{th}\, \eta_{hm}",
            r"P_{out} = 2 \pi n T",
        ],
    },
    "mechanical/F-2203": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2203-hydraulic-motor-efficiency",
        "featured_case": "F-2203-V1",
        "guidance": (
            "Use this to judge a motor on a test bench or in the machine, new or worn. Measure flow, pressure at "
            "both ports, speed and torque at the same moment. A low volumetric efficiency means leakage, a low "
            "hydromechanical one means friction. For a pump use mechanical/F-2002."
        ),
        "formulas_latex": [
            r"\eta_v = \frac{V_g\, n}{Q}",
            r"\eta_{hm} = \frac{2 \pi\, T}{V_g\, \Delta p}",
            r"\eta_t = \eta_v\, \eta_{hm} = \frac{2 \pi\, n\, T}{\Delta p\, Q}",
            r"P_{out} = 2 \pi\, n\, T, \quad P_L = \Delta p\, Q - P_{out}",
        ],
    },
    "mechanical/F-2204": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2204-hydraulic-motor-size",
        "featured_case": "F-2204-V1",
        "guidance": (
            "Use this for a winch, a conveyor or a mixer: give torque and speed at the load and the gearbox if "
            "there is one. Use the pressure that is left after valves and lines. Then enter the next larger motor "
            "of the catalogue to get its working pressure and its flow. Check the starting torque separately when "
            "it starts under load."
        ),
        "formulas_latex": [
            r"T = \frac{T_L}{i\, \eta_g}, \quad n = i\, n_L",
            r"V_g = \frac{2 \pi\, T}{\Delta p\, \eta_{hm}}",
            r"\Delta p_c = \frac{2 \pi\, T}{V_c\, \eta_{hm}}",
            r"Q = \frac{V_g\, n}{\eta_v} \quad (V_c \text{ in place of } V_g \text{ when a motor is chosen})",
            r"P_{out} = 2 \pi\, n\, T",
        ],
    },
    "mechanical/F-2205": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2205-motor-starting-torque",
        "featured_case": "F-2205-V1",
        "guidance": (
            "Use this for winches, conveyors and swing drives that must start under full load. If the motor does "
            "not start, a larger displacement or a larger gear ratio helps more than a higher pressure. The "
            "running torque without a load is in mechanical/F-2202."
        ),
        "formulas_latex": [
            r"T_1 = \frac{V_g}{2 \pi}",
            r"T_i = T_1\, \Delta p, \quad T_0 = \eta_0\, T_i, \quad T_r = \eta_m\, T_i",
            r"T_M = \frac{k_0\, T_L}{i\, \eta_G}",
            r"S_0 = \frac{T_0}{T_M}",
            r"\Delta p_0 = \frac{T_M}{\eta_0\, T_1}, \quad \Delta p_r = \frac{T_L}{i\, \eta_G\, \eta_m\, T_1}",
            r"V_n = V_g\, \frac{T_M}{T_0}",
        ],
    },
    "mechanical/F-2206": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2206-motor-braking",
        "featured_case": "F-2206-V1",
        "guidance": (
            "Use this for a slewing drive, a winch or a conveyor that is stopped by closing the valve. Refer the "
            "inertia of the load to the motor: divide it by the square of the gear ratio. If the load stops too "
            "hard, lower the brake valve; if it turns too far, raise it. The start of the same load is worked out "
            "in mechanical/F-8002."
        ),
        "formulas_latex": [
            r"T_M = \frac{V_g\, \Delta p}{2 \pi\, \eta_{hm}}",
            r"T_b = T_M + T_f - T_d",
            r"\alpha = \frac{T_b}{J}, \quad t_b = \frac{2 \pi\, n}{\alpha}",
            r"z = \frac{n\, t_b}{2}, \quad \varphi_L = \frac{360^\circ z}{i}",
            r"E_k = \frac{J\, (2 \pi\, n)^2}{2}",
            r"W = V_g\, \Delta p\, z, \quad P_h = V_g\, n\, \Delta p",
        ],
    },
    "mechanical/F-2208": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2208-two-hydraulic-motors",
        "featured_case": "F-2208-V1",
        "guidance": (
            "Use this for wheel drives that switch between series and parallel, or for two motors on one "
            "conveyor. Series gives speed, parallel gives torque. If the pressure in series comes out above the "
            "setting of the relief valve, the motors stall: use parallel, or larger motors from "
            "mechanical/F-2204."
        ),
        "formulas_latex": [
            r"\Delta p_i = \frac{2 \pi\, T_i}{V_i\, \eta_{hm}}, \quad p_1 = \Delta p_1 + \Delta p_2 + p_r \quad \text{(series)}",
            r"n_i = \frac{Q\, \eta_v}{V_i}, \quad p_m = \Delta p_2 + p_r \quad \text{(series)}",
            r"\Delta p = \frac{2 \pi\, (T_1 + T_2)}{(V_1 + V_2)\, \eta_{hm}}, \quad p_1 = \Delta p + p_r \quad \text{(parallel)}",
            r"n = \frac{Q\, \eta_v}{V_1 + V_2}, \quad Q_i = Q\, \frac{V_i}{V_1 + V_2} \quad \text{(parallel)}",
            r"P = 2 \pi\, (T_1\, n_1 + T_2\, n_2)",
        ],
    },
    "mechanical/F-2210": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2210-traction-drive",
        "featured_case": "F-2210-V1",
        "guidance": (
            "Use this to choose the wheel motors of a machine. Work out the steepest slope at low speed for the "
            "pressure, and level ground at top speed for the flow. If the wheels slip before the force is "
            "reached, more motor torque does not help. Pump and motor together are covered by mechanical/F-2301."
        ),
        "formulas_latex": [
            r"\theta = \arctan s",
            r"F_r = f_r\, m\, g \cos\theta, \quad F_g = m\, g \sin\theta, \quad F_a = \frac{m\, v}{t_a}",
            r"F_t = F_r + F_g + F_a + F_z",
            r"F_s = \mu\, x_G\, m\, g \cos\theta",
            r"T_w = \frac{F_t\, D}{2\, z}, \quad T_M = \frac{T_w}{i\, \eta_G}",
            r"n_w = \frac{v}{\pi\, D}, \quad n_M = i\, n_w",
            r"\Delta p = \frac{2 \pi\, T_M}{V_g\, \eta_{hm}}, \quad Q = \frac{z\, V_g\, n_M}{\eta_v}",
            r"P = F_t\, v",
        ],
    },
    "mechanical/F-2211": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2211-winch-drive",
        "featured_case": "F-2211-V1",
        "guidance": (
            "Use this for a hydraulic winch or a winder. The outermost layer needs the largest torque and "
            "pressure, the first layer the largest flow for the same rope speed: work out both. Then choose the "
            "motor with mechanical/F-2202 and add the torque for starting from mechanical/F-8002."
        ),
        "formulas_latex": [
            r"D_z = D + d \left[ 1 + 2\, k\, (z - 1) \right]",
            r"T_D = \frac{F\, D_z}{2}",
            r"T_M = \frac{T_D}{i\, \eta_G}",
            r"n_D = \frac{v}{\pi\, D_z}, \quad n_M = i\, n_D",
            r"\Delta p = \frac{2 \pi\, T_M}{V_g\, \eta_{hm}}",
            r"Q = \frac{V_g\, n_M}{\eta_v}",
            r"P = F\, v",
            r"F_1 = F\, \frac{D_z}{D + d}",
        ],
    },
    "mechanical/F-2301": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2301-hydrostatic-drive-speed-torque",
        "featured_case": "F-2301-V1",
        "guidance": (
            "Use this for a closed-circuit drive, or for any motor that takes all the oil of one pump. Enter the "
            "displacements at the present setting; a pump swivelled to half gives half the speed. The "
            "efficiencies belong to the working point. To choose the motor from a load use mechanical/F-2204."
        ),
        "formulas_latex": [
            r"Q = V_p\, n\, \eta_{vp}",
            r"n_m = \frac{Q\, \eta_{vm}}{V_m}, \quad i = \frac{n_m}{n}",
            r"T_m = \frac{V_m\, \Delta p\, \eta_{hm}}{2 \pi}",
            r"T_p = \frac{V_p\, \Delta p}{2 \pi\, \eta_{hp}}",
            r"P_{out} = 2 \pi\, n_m\, T_m, \quad P_{in} = 2 \pi\, n\, T_p",
            r"\eta_t = \eta_{vp}\, \eta_{vm}\, \eta_{hp}\, \eta_{hm}",
        ],
    },
    "mechanical/F-2303": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2303-charge-pump-flushing",
        "featured_case": "F-2303-V1",
        "guidance": (
            "Use this when the main pump and the motor are chosen. Check the lowest working speed too: the charge "
            "pump then delivers least, while the leakage hardly falls. A loop that runs hot needs more flushing, "
            "not a higher charge pressure."
        ),
        "formulas_latex": [
            r"Q_0 = V_P\, n, \quad Q_L = Q_0 (1 - \eta_{vP}) + Q_0\, \eta_{vP} (1 - \eta_{vM})",
            r"Q_S = \max\left( 0,\, \frac{P_V}{\rho\, c\, \Delta T} - Q_L \right)",
            r"Q_C = Q_L + Q_S + Q_x",
            r"V_1 = \frac{Q_C}{n\, i\, \eta_{vC}}, \quad V_2 = x_C (V_P + V_M)",
            r"V = V_C \ \text{or} \ \max(V_1, V_2), \quad Q_n = V n\, i\, \eta_{vC}, \quad P_C = p_c V n\, i",
            r"P_L = Q_L\, \rho\, c\, \Delta T, \quad Q_R = Q_n - Q_C",
        ],
    },
    "mechanical/F-2305": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2305-hydrostatic-drive-range",
        "featured_case": "F-2305-V1",
        "guidance": (
            "Use this to choose pump, motor and engine of a drive that needs both pull and speed. Below the base "
            "speed the pump sets the speed and the full torque is there; above it the motor goes to a smaller "
            "displacement and the torque falls. A smaller engine only cuts the corner between the two."
        ),
        "formulas_latex": [
            r"Q = V_P\, n_P\, \eta_v",
            r"T_{max} = \frac{V_M\, \Delta p\, \eta_{hm}}{2 \pi}",
            r"n_b = \frac{Q}{V_M}, \quad n_{max} = \frac{Q}{V_{M,min}}",
            r"P_c = 2 \pi\, n_b\, T_{max}",
            r"P_o = \min(P_c,\, P_D\, \eta_v\, \eta_{hm})",
            r"n_T = \frac{P_o}{2 \pi\, T_{max}}, \quad T_n = \frac{P_o}{2 \pi\, n_{max}}",
            r"T = \min\left( T_{max},\, \frac{P_o}{2 \pi\, n} \right)",
        ],
    },
    "mechanical/F-2307": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2307-closed-loop-pressures",
        "featured_case": "F-2307-V1",
        "guidance": (
            "Use this when you set up a hydrostatic drive. With the two settings too close together the relief "
            "valve opens before the pump has cut its flow, and the whole power of the drive heats the oil. The "
            "charge pump is in mechanical/F-2301."
        ),
        "formulas_latex": [
            r"p_R = p_L + \Delta p_{R1}, \quad \Delta p_{R1} = 70\ \mathrm{bar} \ \text{or} \ 35\ \mathrm{bar}",
            r"p_{Li} = p_L + 35\ \mathrm{bar}",
            r"\Delta p = p_L - p_S, \quad \Delta p_w = p_L - p_w",
            r"x_N = \frac{p_R}{p_N}",
            r"P_R = (p_R - p_S)\, Q, \quad P_L = (p_L - p_S)\, Q_L",
            r"T_M = \frac{\Delta p\, V_M\, \eta_m}{2 \pi}",
        ],
    },
    "mechanical/F-3001": {
        "group": "hydraulic-cylinders",
        "slug": "f-3001-hydraulic-cylinder-area-ratio",
        "featured_case": "F-3001-V1",
        "guidance": (
            "Use this for the areas of a cylinder from its bore and rod diameter. The area ratio decides how "
            "much faster and weaker the cylinder is when it retracts. Give the stroke to get the oil volumes: "
            "the rod volume is what the oil level in the tank changes by over a stroke. For force use "
            "mechanical/F-3002, for speed mechanical/F-3003."
        ),
        "formulas_latex": [
            r"A_1 = \frac{\pi D^2}{4}",
            r"A_2 = \frac{\pi (D^2 - d^2)}{4}",
            r"A_r = \frac{\pi d^2}{4}",
            r"\varphi = \frac{A_1}{A_2}",
            r"V_1 = A_1 L, \quad V_2 = A_2 L, \quad V_r = A_r L",
        ],
    },
    "mechanical/F-3002": {
        "group": "hydraulic-cylinders",
        "slug": "f-3002-hydraulic-cylinder-force",
        "featured_case": "F-3002-V1",
        "guidance": (
            "Use this for the force of a hydraulic cylinder at a pressure, or for the pressure a load needs; "
            "give one of the two. Back pressure in the outlet side takes force away, and counts more when the "
            "cylinder pulls. The default efficiency of 1.0 gives the theoretical force; enter the efficiency of "
            "the cylinder for the force that reaches the load. Check a long rod in compression for buckling."
        ),
        "formulas_latex": [
            r"F_1 = (p\, A_1 - p_b\, A_2)\, \eta",
            r"F_2 = (p\, A_2 - p_b\, A_1)\, \eta",
            r"p_1 = \frac{F/\eta + p_b\, A_2}{A_1}",
            r"p_2 = \frac{F/\eta + p_b\, A_1}{A_2}",
        ],
    },
    "mechanical/F-3003": {
        "group": "hydraulic-cylinders",
        "slug": "f-3003-hydraulic-cylinder-speed",
        "featured_case": "F-3003-V1",
        "guidance": (
            "Use this to get the speed of a cylinder from the flow it receives, or the flow for a wanted speed; "
            "give one of the two. Give the stroke for the time out and back. The cylinder retracts faster than "
            "it extends on the same flow. The flow that comes back is in mechanical/F-3004."
        ),
        "formulas_latex": [
            r"v_1 = \frac{Q}{A_1}, \quad v_2 = \frac{Q}{A_2}",
            r"Q_1 = v\, A_1, \quad Q_2 = v\, A_2",
            r"t_1 = \frac{L}{v_1}, \quad t_2 = \frac{L}{v_2}",
        ],
    },
    "mechanical/F-3004": {
        "group": "hydraulic-cylinders",
        "slug": "f-3004-hydraulic-cylinder-return-flow",
        "featured_case": "F-3004-V1",
        "guidance": (
            "Use this before choosing the return filter, the return line and the directional valve of a cylinder "
            "with a single rod. When it retracts, the piston side pushes out more oil than the pump puts in, by "
            "the area ratio. Give the rated flow of the component to have it compared."
        ),
        "formulas_latex": [
            r"\varphi = \frac{D^2}{D^2 - d^2}",
            r"Q_{r1} = \frac{Q}{\varphi}",
            r"Q_{r2} = Q\, \varphi",
        ],
    },
    "mechanical/F-3005": {
        "group": "hydraulic-cylinders",
        "slug": "f-3005-regenerative-cylinder-circuit",
        "featured_case": "F-3005-V1",
        "guidance": (
            "Use this for rapid advance with a small pump: the rod side is connected to the piston side and only "
            "the rod area counts, for speed and for force. A rod area of half the piston area makes the cylinder "
            "go out as fast as it comes back. Size the regeneration valve for the loop flow, not for the pump "
            "flow, and give its pressure loss, which takes force away."
        ),
        "formulas_latex": [
            r"v_d = \frac{Q}{A_r}",
            r"F_d = (p\, A_r - \Delta p_L\, A_2)\, \eta",
            r"v_1 = \frac{Q}{A_1}, \quad F_1 = p\, A_1\, \eta, \quad v_2 = \frac{Q}{A_2}",
            r"Q_c = Q\, \frac{A_1}{A_r}, \quad Q_a = Q\, \frac{A_2}{A_r}",
            r"p_a = p + \Delta p_L",
            r"k = \frac{A_1}{A_r}",
        ],
    },
    "mechanical/F-3006": {
        "group": "hydraulic-cylinders",
        "slug": "f-3006-hydraulic-cylinder-bore-size",
        "featured_case": "F-3006-V1",
        "guidance": (
            "Use this to choose a cylinder. Give the force with friction and the pressure that reaches the "
            "cylinder, then take the next larger bore of the maker and enter it to see the pressure really "
            "needed. The area ratio is that of the series you want. Check a long pushing stroke for buckling with "
            "mechanical/F-3202 and the speed with mechanical/F-3003."
        ),
        "formulas_latex": [
            r"A_1 = \frac{F}{\eta \left( p - p_b / \varphi \right)} \quad \text{(extending)}",
            r"A_1 = \frac{\varphi\, F}{\eta \left( p - \varphi\, p_b \right)} \quad \text{(retracting)}",
            r"D = \sqrt{\frac{4\, A_1}{\pi}}",
            r"d = D \sqrt{1 - \frac{1}{\varphi}}",
            r"p_c = \frac{F}{\eta\, A_c} + \frac{p_b}{\varphi} \ \text{(extending)}, \quad p_c = \frac{\varphi\, F}{\eta\, A_c} + \varphi\, p_b \ \text{(retracting)}, \quad A_c = \frac{\pi D_c^2}{4}",
        ],
    },
    "mechanical/F-3009": {
        "group": "hydraulic-cylinders",
        "slug": "f-3009-cylinder-acceleration-pressure",
        "featured_case": "F-3009-V1",
        "guidance": (
            "Use this for the pressure at the start of a stroke, when a heavy mass has to be brought up to speed. "
            "Give the time or the distance of the ramp, and the steady load as weight, friction and process force "
            "together. For the load at constant speed alone use mechanical/F-3002, and for the flow at the final "
            "speed mechanical/F-3003."
        ),
        "formulas_latex": [
            r"a = \frac{v}{t} \quad \text{or} \quad a = \frac{v^2}{2\, s}",
            r"F_a = m\, a, \quad F = F_a + F_L",
            r"p = \frac{F}{\eta\, A} + p_b\, \frac{A_b}{A}",
            r"p_a = \frac{F_a}{\eta\, A}",
            r"t = \frac{v}{a}, \quad s = \frac{v\, t}{2}",
        ],
    },
    "mechanical/F-3010": {
        "group": "hydraulic-cylinders",
        "slug": "f-3010-plunger-double-rod-cylinder",
        "featured_case": "F-3010-V1",
        "guidance": (
            "Use this for lifts, jacks and presses with a plunger, and for steering or table cylinders that must "
            "be equally fast both ways. For a plunger enter only its diameter: the bore around it does not count. "
            "The common cylinder with one rod is in mechanical/F-3002."
        ),
        "formulas_latex": [
            r"A = \frac{\pi}{4}\, d^2 \quad \text{(plunger)}",
            r"A = \frac{\pi}{4} \left( D^2 - d^2 \right) \quad \text{(double rod)}",
            r"F = (p - p_b)\, A\, \eta",
            r"p = \frac{F_L}{A\, \eta} + p_b",
            r"v = \frac{Q}{A}, \quad V = A\, s, \quad t = \frac{V}{Q}",
        ],
    },
    "mechanical/F-3011": {
        "group": "hydraulic-cylinders",
        "slug": "f-3011-telescopic-cylinder",
        "featured_case": "F-3011-V1",
        "guidance": (
            "Use this for a tipper, a lift or any place where a long stroke has to fit into a short cylinder. "
            "Enter the stages from thick to thin. The last stage needs the highest pressure for the same load, so "
            "check it first. The oil volume goes into the size of the reservoir, mechanical/F-7002."
        ),
        "formulas_latex": [
            r"A_i = \frac{\pi}{4}\, d_i^2",
            r"p_i = \frac{F}{A_i}",
            r"F_i = p\, A_i",
            r"v_i = \frac{Q}{A_i}",
            r"V = \sum A_i\, s_i, \quad s = \sum s_i, \quad t = \frac{V}{Q}",
            r"r_A = \frac{A_1}{A_n}",
        ],
    },
    "mechanical/F-3012": {
        "group": "hydraulic-cylinders",
        "slug": "f-3012-tandem-cylinder",
        "featured_case": "F-3012-V1",
        "guidance": (
            "Use this when there is no room for a larger bore but enough length, in a clamp or a small press. Two "
            "pistons give a little less than twice the pushing force, because the rod takes a part of the second "
            "piston, and need as much more oil or air. Check the rod for the full force."
        ),
        "formulas_latex": [
            r"A_1 = \frac{\pi}{4} \left[ D^2 + (n - 1) \left( D^2 - d^2 \right) \right]",
            r"A_2 = n\, \frac{\pi}{4} \left( D^2 - d^2 \right)",
            r"F_1 = p\, A_1\, \eta, \quad F_2 = p\, A_2\, \eta",
            r"v_1 = \frac{Q}{A_1}, \quad v_2 = \frac{Q}{A_2}",
            r"i_F = \frac{A_1}{\pi D^2/4}, \quad D_1 = \sqrt{\frac{4\, A_1}{\pi}}",
        ],
    },
    "mechanical/F-3013": {
        "group": "hydraulic-cylinders",
        "slug": "f-3013-pressure-booster",
        "featured_case": "F-3013-V1",
        "guidance": (
            "Use this when one tool of a machine needs a much higher pressure than the rest, or when compressed "
            "air has to make a high oil pressure. Check that one stroke of the booster is enough for the movement "
            "and for the compression of the oil, mechanical/F-1203."
        ),
        "formulas_latex": [
            r"i = \left( \frac{D_1}{D_2} \right)^2",
            r"p_2 = p_1\, i\, \eta",
            r"Q_2 = \frac{Q_1}{i}",
            r"V_2 = \frac{\pi}{4}\, D_2^2\, s, \quad V_1 = i\, V_2",
            r"F = p_2\, \frac{\pi}{4}\, D_3^2",
        ],
    },
    "mechanical/F-3014": {
        "group": "hydraulic-cylinders",
        "slug": "f-3014-cylinder-friction-efficiency",
        "featured_case": "F-3014-V1",
        "guidance": (
            "Use this when a cylinder has to press with a known force at low pressure, or when you want to judge "
            "worn or new seals. Push the empty cylinder and read the pressure: that gives the first value."
        ),
        "formulas_latex": [
            r"F_R = F_0 + (F_t - F_0) \frac{p_1}{p_t}",
            r"p_R = \frac{F_R}{A_1}, \quad p_i = \frac{F_0}{A_1}",
            r"F_h = p_1 A_1 - p_2 A_2",
            r"F = F_h - F_R, \quad \eta_m = 1 - \frac{F_R}{F_h}",
            r"F_b = k_b F_R, \quad P_R = F_R\, v",
        ],
    },
    "mechanical/F-3015": {
        "group": "hydraulic-cylinders",
        "slug": "f-3015-cylinder-drift",
        "featured_case": "F-3015-V1",
        "guidance": (
            "Use this when a raised load sinks slowly, or to decide whether a spool valve alone may hold it. Take "
            "the leakage from the data sheet of the valve at the load pressure. To find the fault on a machine, "
            "measure the drift and compare the leakage with what the valve and the seals may lose."
        ),
        "formulas_latex": [
            r"A = \frac{\pi}{4}\, D^2 \ \text{(piston side)}, \quad \frac{\pi}{4} \left( D^2 - d^2 \right) \ \text{(rod side)}",
            r"v_s = \frac{Q_L}{A}",
            r"s = v_s\, t",
            r"Q_{all} = \frac{A\, s_{all}}{t}",
        ],
    },
    "mechanical/F-3016": {
        "group": "hydraulic-cylinders",
        "slug": "f-3016-cylinder-volume-mass",
        "featured_case": "F-3016-V1",
        "guidance": (
            "Use this for the first filling, for the size of the tank and for the load on a crane or a mount. The "
            "level in the tank follows the volume of the rod, not the whole stroke: see mechanical/F-7005."
        ),
        "formulas_latex": [
            r"A_1 = \frac{\pi D^2}{4}, \quad A_2 = \frac{\pi (D^2 - d^2)}{4}",
            r"V_1 = A_1\, s, \quad V_2 = A_2\, s, \quad V_K = V_1 - V_2",
            r"V_c = z\, (V_1 + V_2)",
            r"V_i = z\, (V_2 + V_d), \quad V_a = z\, (V_1 + V_d)",
            r"m_B = \rho_s\, \frac{\pi}{4} (D_a^2 - D^2)\, L_B, \quad m_K = \rho_s\, \frac{\pi}{4}\, d^2\, L_K",
            r"m_t = m_B + m_K + m_x, \quad m_a = m_t + \rho\, (V_1 + V_d)",
        ],
    },
    "mechanical/F-3018": {
        "group": "hydraulic-cylinders",
        "slug": "f-3018-stick-slip",
        "featured_case": "F-3018-V1",
        "guidance": (
            "Use this when a feed drive or a press judders at low speed. The best remedy is a smaller step "
            "between the friction at rest and in motion: other seals or guides. A shorter oil column between "
            "valve and piston and less air in the oil make the drive stiffer."
        ),
        "formulas_latex": [
            r"\omega = \sqrt{\frac{c}{m}}, \quad f_0 = \frac{\omega}{2\pi}, \quad \Delta F = F_H - F_G",
            r"v_k = s_k(D)\, \frac{\Delta F}{\sqrt{c\, m}}",
            r"z'' + 2 D z' + z = 0, \quad z'(0) = s, \quad z''(0) = -1",
            r"s_k: \ s = \max z' \ \text{after the first swing}",
            r"s_k \approx \frac{1}{\sqrt{4 \pi D}} \quad \text{for a small damping}",
            r"s_j = \frac{\Delta F}{c} \left[ 1 + e^{-\pi D / \sqrt{1 - D^2}} \right], \quad s_H = \frac{F_H}{c}",
            r"t_H = \frac{s_j}{v}, \quad c_w = c \left( \frac{v_k}{v} \right)^2",
        ],
    },
    "mechanical/F-3102": {
        "group": "hydraulic-cylinders",
        "slug": "f-3102-cylinder-barrel-wall",
        "featured_case": "F-3102-V1",
        "guidance": (
            "Use this for the tube of a cylinder you design or replace. Take the highest pressure that can occur, "
            "also the intensified one from mechanical/F-4110, and the yield strength over your safety factor. The "
            "wall after the maximum shear stress is the safer one. For the other stresses in the wall use "
            "mechanical/P-209."
        ),
        "formulas_latex": [
            r"t = \frac{D}{2} \left( \sqrt{\frac{\sigma_{all}}{\sigma_{all} - 2\, p}} - 1 \right)",
            r"t_M = \frac{D}{2} \left( \sqrt{\frac{\sigma_{all}}{\sigma_{all} - \sqrt{3}\, p}} - 1 \right)",
            r"t_0 = \frac{p\, D}{2\, \sigma_{all}}",
            r"\sigma_T = \frac{2\, p\, k^2}{k^2 - 1}, \quad k = 1 + \frac{2\, t_c}{D}",
            r"\sigma_M = \frac{\sqrt{3}\, p\, k^2}{k^2 - 1}",
            r"\sigma_h = p\, \frac{k^2 + 1}{k^2 - 1}",
        ],
    },
    "mechanical/F-3105": {
        "group": "hydraulic-cylinders",
        "slug": "f-3105-barrel-expansion",
        "featured_case": "F-3105-V1",
        "guidance": (
            "Use this to check that the gap behind a piston seal stays within the limit of the seal maker at the "
            "highest pressure. Thin barrels of large bore open up the most. Choose the wall for strength first "
            "with mechanical/F-3102, then check the gap here."
        ),
        "formulas_latex": [
            r"k = \frac{D + 2\, t}{D}",
            r"\sigma_t = p\, \frac{k^2 + 1}{k^2 - 1}",
            r"\sigma_z = \frac{p}{k^2 - 1} \ \text{(in the barrel)}, \quad 0 \ \text{(tie rods)}",
            r"\Delta D = \frac{D}{E} \left[ \sigma_t - \nu\, (\sigma_z - p) \right]",
            r"\Delta D_o = \frac{D + 2\, t}{E} \left[ \frac{2\, p}{k^2 - 1} - \nu\, \sigma_z \right]",
            r"g = g_0 + \Delta D",
        ],
    },
    "mechanical/F-3107": {
        "group": "hydraulic-cylinders",
        "slug": "f-3107-head-flange",
        "featured_case": "F-3107-V1",
        "guidance": (
            "Use this for a first thickness of the flange that is welded to or turned on the barrel. Keep the "
            "bolts as close to the barrel as the wrench allows: the arm counts fully, the thickness only with its "
            "square root. Tie rods are in mechanical/F-3108, a screwed head in mechanical/F-3109."
        ),
        "formulas_latex": [
            r"F_p = p\, \frac{\pi D_s^2}{4}, \quad F_A = \frac{F_p}{z}",
            r"F_B = F_V + F_A, \quad \sigma_B = \frac{F_B}{A_S}",
            r"M = z\, F_B\, \frac{D_L - D_a}{2}",
            r"\sigma_F = \frac{6\, M}{\pi D_a h^2}",
            r"h_w = h \sqrt{\frac{\sigma_F}{\sigma_{all}}}",
            r"t_B = D_L \sin\frac{\pi}{z}, \quad k_V = \frac{F_V}{F_A}, \quad S_B = \frac{R_e}{\sigma_B}",
        ],
    },
    "mechanical/F-3108": {
        "group": "hydraulic-cylinders",
        "slug": "f-3108-tie-rod-cylinder",
        "featured_case": "F-3108-V1",
        "guidance": (
            "Use this to set the tightening of the tie rods: enough that no head lifts off at the pressure peaks, "
            "and not so much that the rods yield. Long thin rods feel little of the pressure and are safer "
            "against fatigue. The torque for the preload follows from mechanical/B-02-long."
        ),
        "formulas_latex": [
            r"F = p\, \frac{\pi D^2}{4}",
            r"c_S = \frac{n\, E_S\, A_s}{L_S}, \quad c_B = \frac{E_B\, \pi\, (D_a^2 - D^2)}{4\, L_B}, \quad \Phi = \frac{c_S}{c_S + c_B}",
            r"\Phi_p = \Phi\, (1 - 2 \nu)",
            r"F_S = F_V + \frac{\Phi_p\, F}{n}, \quad \sigma_S = \frac{F_S}{A_s}, \quad \sigma_a = \frac{\Phi_p\, F}{2\, n\, A_s}",
            r"F_K = n\, F_V - (1 - \Phi_p)\, F",
            r"p_{ab} = p\, \frac{n\, F_V}{(1 - \Phi_p)\, F}, \quad F_{min} = \frac{(1 - \Phi_p)\, F}{n}",
            r"S_F = \frac{R_e}{\sigma_S}",
        ],
    },
    "mechanical/F-3109": {
        "group": "hydraulic-cylinders",
        "slug": "f-3109-cylinder-head-thread",
        "featured_case": "F-3109-V1",
        "guidance": (
            "Use this for screwed glands and heads. The wall behind the thread is usually weaker than the thread "
            "itself, so a longer thread does not help: the length for equal strength shows it. A head held by a "
            "ring in a groove is in mechanical/F-3111."
        ),
        "formulas_latex": [
            r"F = p\, \frac{\pi D_s^2}{4}",
            r"D_1 = D_G - 1.0825\, P, \quad d_3 = D_G - 1.2269\, P",
            r"A_z = \frac{\pi}{4} (D_a^2 - D_G^2) \ \text{(inside)}, \quad A_z = \frac{\pi}{4} (d_3^2 - D^2) \ \text{(outside)}",
            r"\sigma_z = \frac{F}{A_z}",
            r"\tau_e = \frac{F}{0.75\, \pi\, D_1\, l_G}, \quad \tau_i = \frac{F}{0.875\, \pi\, D_G\, l_G}",
            r"S_B = \frac{R_e}{\sigma_z}, \quad S_G = \min\left( \frac{R_{ext}}{\sqrt{3}\, \tau_e},\, \frac{R_{int}}{\sqrt{3}\, \tau_i} \right)",
            r"l_g = l_G\, \frac{S_B}{S_G}",
        ],
    },
    "mechanical/F-3111": {
        "group": "hydraulic-cylinders",
        "slug": "f-3111-split-ring-joint",
        "featured_case": "F-3111-V1",
        "guidance": (
            "Use this for heads that must come off without a thread or bolts. The contact in the groove and the "
            "wall behind it are the weak places; a deeper groove helps the first and hurts the second. Start from "
            "a wall chosen with mechanical/F-3102."
        ),
        "formulas_latex": [
            r"F = p\, \frac{\pi D^2}{4}",
            r"\tau_R = \frac{F}{\pi\, D\, b}",
            r"p_c = \frac{4\, F}{\pi\, (D_n^2 - D^2)}",
            r"\sigma_z = \frac{4\, F}{\pi\, (D_a^2 - D_n^2)}",
            r"\tau_a = \frac{F}{\pi\, D_n\, a}",
            r"S_R = \frac{R_R}{\sqrt{3}\, \tau_R}, \quad S_c = \frac{\min(R_R, R_e)}{p_c}, \quad S_B = \frac{R_e}{\sigma_z}, \quad S_a = \frac{R_e}{\sqrt{3}\, \tau_a}",
        ],
    },
    "mechanical/F-3112": {
        "group": "hydraulic-cylinders",
        "slug": "f-3112-wire-ring-joint",
        "featured_case": "F-3112-V1",
        "guidance": (
            "Use this for light cylinders whose head is locked by a wire pushed into a groove. The contact on the "
            "side of the groove is usually the weakest point; a thicker wire helps there most. For a split ring "
            "with a rectangular section use mechanical/F-3111."
        ),
        "formulas_latex": [
            r"F = p\, \frac{\pi D^2}{4}, \quad D_N = D + 2 h",
            r"s_w = 2 \sqrt{h (d_w - h)}, \quad \tau_w = \frac{F}{\pi D\, s_w}",
            r"\sigma_p = \frac{4 F}{\pi (D_N^2 - D^2)}",
            r"\sigma_z = \frac{4 F}{\pi (D_a^2 - D_N^2)}",
            r"\tau_l = \frac{F}{\pi D\, l}",
            r"S_w = \frac{R_w}{\sqrt{3}\, \tau_w}, \quad S_p = \frac{\min(R_w, R_e)}{\sigma_p}, \quad S_z = \frac{R_e}{\sigma_z}, \quad S_l = \frac{R_e}{\sqrt{3}\, \tau_l}",
            r"S_{min} = \min(S_w, S_p, S_z, S_l), \quad p_y = S_{min}\, p",
        ],
    },
    "mechanical/F-3113": {
        "group": "hydraulic-cylinders",
        "slug": "f-3113-piston-rod-strength",
        "featured_case": "F-3113-V1",
        "guidance": (
            "Use this for a cylinder that pulls: the thread at the rod end or at the piston is mostly the weakest "
            "place. Take the force from mechanical/F-3002. Give the thread only if the force runs through it. For "
            "a rod that pushes over a long stroke, buckling decides, see mechanical/F-3204."
        ),
        "formulas_latex": [
            r"\sigma_r = \frac{4\, F}{\pi \left( d^2 - d_i^2 \right)}",
            r"A_s = \frac{\pi}{4} \left[ (d_t - 0.9382\, P)^2 - d_i^2 \right]",
            r"\sigma_t = \frac{F}{A_s}",
            r"S = \frac{R_e}{\max(\sigma_r,\, \sigma_t)}",
            r"F_{all} = F\, \frac{S}{S_{req}}",
        ],
    },
    "mechanical/F-3114": {
        "group": "hydraulic-cylinders",
        "slug": "f-3114-piston-rod-joint",
        "featured_case": "F-3114-V1",
        "guidance": (
            "Use this for pistons that sit on a spigot of the rod and are held by a nut. The shoulder is often "
            "the weak place, because the rod is only a little thicker than the spigot. Tighten the nut to more "
            "than the pull force, or the piston hammers. The torque follows from mechanical/B-02-long."
        ),
        "formulas_latex": [
            r"F_z = p_2\, \frac{\pi}{4} (D^2 - d^2), \quad F_D = p_1\, \frac{\pi}{4} (D^2 - d_Z^2)",
            r"d_3 = d_G - 1.2269\, P, \quad D_1 = d_G - 1.0825\, P",
            r"\sigma_z = \frac{4\, F_z}{\pi\, d_3^2}, \quad \tau_e = \frac{F_z}{0.75\, \pi\, D_1\, l_G}",
            r"p_c = \frac{4\, F_D}{\pi\, (d^2 - d_Z^2)}",
            r"F_V = F_z",
            r"S_F = \frac{R_e}{\sigma_z}, \quad S_G = \frac{R_e}{\sqrt{3}\, \tau_e}, \quad S_c = \frac{\min(R_e, R_K)}{p_c}",
        ],
    },
    "mechanical/F-3115": {
        "group": "hydraulic-cylinders",
        "slug": "f-3115-trunnion-mount",
        "featured_case": "F-3115-V1",
        "guidance": (
            "Use this for swinging cylinders. Keep the bearings narrow and close to the barrel: a wide gap raises "
            "the bending stress at once. Take the force at the highest pressure, on the side that gives more. The "
            "geometry of a swinging cylinder is in mechanical/F-3401."
        ),
        "formulas_latex": [
            r"F_T = \frac{F}{2}, \quad F = p\, \frac{\pi D^2}{4}",
            r"M = F_T \left( a + \frac{b}{2} \right)",
            r"\sigma_b = \frac{32\, M}{\pi\, d_T^3}",
            r"\tau = \frac{4}{3} \cdot \frac{4\, F_T}{\pi\, d_T^2}",
            r"p_L = \frac{F_T}{d_T\, b}",
            r"U = \frac{\max(\sigma_b,\, \sqrt{3}\, \tau)}{\sigma_{all}}",
            r"d_{min} = \max\left( \sqrt[3]{\frac{32\, M}{\pi\, \sigma_{all}}},\, \sqrt{\frac{16 \sqrt{3}\, F_T}{3 \pi\, \sigma_{all}}} \right)",
        ],
    },
    "mechanical/F-3118": {
        "group": "hydraulic-cylinders",
        "slug": "f-3118-rod-side-load",
        "featured_case": "F-3118-V1",
        "guidance": (
            "Use this for a cylinder that lies flat with a long stroke, or whose rod is pushed sideways. The "
            "guide distance matters most: a stop tube that keeps the piston away from the rod bearing lowers the "
            "bearing force. Compare the pressure on the bearing with the limit of its maker."
        ),
        "formulas_latex": [
            r"I = \frac{\pi}{64} \left( d^4 - d_i^4 \right), \quad A = \frac{\pi}{4} \left( d^2 - d_i^2 \right), \quad w = \rho\, g\, A",
            r"M = F_s\, L + \frac{w\, L^2}{2}",
            r"\sigma_b = \frac{M\, d}{2\, I}, \quad \sigma = \sigma_b + \frac{F_a}{A}",
            r"R_1 = \frac{F_s\, (L + a) + w\, (L + a)^2 / 2}{a}",
            r"R_2 = R_1 - F_s - w\, (L + a)",
            r"y = \frac{1}{E\, I} \left[ \frac{F_s\, L^2 (L + a)}{3} + \frac{w\, L\, (3\, L^3 + 4\, L^2 a - a^3)}{24} \right]",
            r"p_B = \frac{R_1}{d\, b}",
        ],
    },
    "mechanical/F-3119": {
        "group": "hydraulic-cylinders",
        "slug": "f-3119-cylinder-port-size",
        "featured_case": "F-3119-V1",
        "guidance": (
            "Use this to check the ports in a cylinder catalog against the flow, above all at the cap end, where "
            "the returning oil is faster than the pump flow. Values of 5 m/s are common for pressure lines; "
            "return lines take less. The line itself is in mechanical/F-5002."
        ),
        "formulas_latex": [
            r"\varphi = \frac{D^2}{D^2 - d^2}",
            r"\text{both strokes:} \ Q_c = \varphi\, Q, \quad Q_r = Q",
            r"\text{extending only:} \ Q_c = Q, \quad Q_r = \frac{Q}{\varphi}",
            r"d_c = \sqrt{\frac{4 Q_c}{\pi v_a}}, \quad d_r = \sqrt{\frac{4 Q_r}{\pi v_a}}",
            r"v_c = \frac{4 Q_c}{\pi d_p^2}, \quad v_r = \frac{4 Q_r}{\pi d_p^2}",
            r"Q_{max} = \frac{\pi d_p^2}{4}\, v_a\, \frac{Q}{\max(Q_c, Q_r)}",
            r"v_1 = \frac{Q}{A}, \quad v_2 = \frac{\varphi\, Q}{A}",
        ],
    },
    "mechanical/F-3120": {
        "group": "hydraulic-cylinders",
        "slug": "f-3120-telescopic-sleeve-strength",
        "featured_case": "F-3120-V1",
        "guidance": (
            "Use this to check the tubes of a telescopic cylinder at full extension, when each stage runs against "
            "its stop. Give the relief valve pressure, because at the stop the pressure rises to it. The forces "
            "and speeds of the stages are in mechanical/F-3011."
        ),
        "formulas_latex": [
            r"\sigma_t = p\, \frac{D_i^2 + d_i^2}{D_i^2 - d_i^2}, \quad \sigma_r = -p",
            r"F_s = \max\left( 0,\, k_s\, p\, \frac{\pi d_i^2}{4} - F_L \right)",
            r"\sigma_a = \frac{4 F_s}{\pi (D_i^2 - d_i^2)}",
            r"\sigma_v = \sqrt{\frac{(\sigma_t - \sigma_r)^2 + (\sigma_t - \sigma_a)^2 + (\sigma_a - \sigma_r)^2}{2}}, \quad i: \ \sigma_v = \max",
            r"S = \frac{R_e}{\sigma_v}",
            r"\Delta d = \frac{d_i \left[ \sigma_t - 0.3 (\sigma_a + \sigma_r) \right]}{E}",
        ],
    },
    "mechanical/F-3202": {
        "group": "hydraulic-cylinders",
        "slug": "f-3202-cylinder-rod-buckling",
        "featured_case": "F-3202-V1",
        "guidance": (
            "Use this for a cylinder that pushes with a long stroke. The length runs from mounting to mounting "
            "with the rod fully out, and the end condition follows from the mounting and from how the load is "
            "guided; without a guide use fixed_free. The push force comes from mechanical/F-3002. The result also "
            "gives the longest length for the load, which sets the largest stroke."
        ),
        "formulas_latex": [
            r"\lambda = \frac{4\, k\, L}{d}, \quad \lambda_c = \pi \sqrt{\frac{2\, E}{R_e}}",
            r"\sigma_{cr} = \frac{\pi^2 E}{\lambda^2} \quad (\lambda \ge \lambda_c)",
            r"\sigma_{cr} = R_e \left( 1 - \frac{R_e\, \lambda^2}{4\, \pi^2 E} \right) \quad (\lambda < \lambda_c)",
            r"F_{cr} = \sigma_{cr}\, \frac{\pi d^2}{4}",
            r"F_{all} = \frac{F_{cr}}{S_{req}}, \quad S = \frac{F_{cr}}{F}",
            r"L_{max} = L \ \text{at which} \ S = S_{req}",
        ],
    },
    "mechanical/F-3204": {
        "group": "hydraulic-cylinders",
        "slug": "f-3204-rod-diameter-buckling",
        "featured_case": "F-3204-V1",
        "guidance": (
            "Use this to choose the rod of a long pushing cylinder before you look into the catalogue. The length "
            "runs from mounting to mounting with the rod out. Then take the next larger rod and check it with "
            "mechanical/F-3202, which also gives the longest length it allows."
        ),
        "formulas_latex": [
            r"L_e = k\, L, \quad \lambda = \frac{4\, L_e}{d}, \quad \lambda_c = \pi \sqrt{\frac{2\, E}{R_e}}",
            r"d = \left( \frac{64\, S_{req}\, F\, L_e^2}{\pi^3\, E} \right)^{1/4} \quad (\lambda \ge \lambda_c)",
            r"d = \sqrt{d_0^2 + \frac{4\, R_e\, L_e^2}{\pi^2\, E}} \quad (\lambda < \lambda_c)",
            r"d_0 = \sqrt{\frac{4\, S_{req}\, F}{\pi\, R_e}}",
        ],
    },
    "mechanical/F-3205": {
        "group": "hydraulic-cylinders",
        "slug": "f-3205-eccentric-rod-stress",
        "featured_case": "F-3205-V1",
        "guidance": (
            "Use this when the load does not push along the centre of the rod, for example with worn bearings, a "
            "bracket beside the axis or a rod that is already bent. A rod with a good Euler safety can still bend "
            "for good here. Work out the buckling length and the plain buckling check with mechanical/F-3202."
        ),
        "formulas_latex": [
            r"A = \frac{\pi}{4} (d^2 - d_i^2), \quad I = \frac{\pi}{64} (d^4 - d_i^4)",
            r"F_E = \frac{\pi^2 E\, I}{l_K^2}",
            r"y_m = \frac{e}{\cos\left( \frac{\pi}{2} \sqrt{F/F_E} \right)} + \frac{w_0}{1 - F/F_E}, \quad y = y_m - e - w_0",
            r"M = F\, y_m, \quad \sigma_0 = \frac{F}{A}",
            r"\sigma_{max} = \sigma_0 + \frac{M\, d}{2\, I}",
            r"\sigma_{max}(F_y) = R_e",
            r"S_y = \frac{F_y}{F}, \quad S_E = \frac{F_E}{F}",
        ],
    },
    "mechanical/F-3206": {
        "group": "hydraulic-cylinders",
        "slug": "f-3206-stop-tube",
        "featured_case": "F-3206-V1",
        "guidance": (
            "Use this for cylinders with more than about 1 m of stroke, above all when they lie flat. The stop "
            "tube makes the cylinder longer by its own length, so check the space and the buckling again. Bending "
            "and sag of the rod are in mechanical/F-3118."
        ),
        "formulas_latex": [
            r"l_r = \max\left[ 0,\, 0.1\, (s - 1016\ \mathrm{mm}) \right]",
            r"l_s = l_c \ \text{or} \ l_r, \quad b = a + l_s",
            r"F_{B0} = F_q \left( 1 + \frac{l}{a} \right)",
            r"F_B = F_q \left( 1 + \frac{l}{b} \right), \quad F_K = F_q\, \frac{l}{b}",
            r"x_B = 1 - \frac{F_B}{F_{B0}}, \quad \Delta l = l_s",
            r"l_n = \max\left[ 0,\, \frac{l\, F_q}{F_{all} - F_q} - a \right]",
        ],
    },
    "mechanical/F-3301": {
        "group": "hydraulic-cylinders",
        "slug": "f-3301-cylinder-cushioning-energy",
        "featured_case": "F-3301-P1",
        "guidance": (
            "Use this to see whether the built-in cushion of a cylinder can stop the load. Compare the catalogue "
            "energy with the curve of the maker at the driving pressure. The inclination is positive when the "
            "load moves downwards into the cushion. Give the cushion area for the mean pressure; the peak is "
            "higher. When the energy is too large, slow down before the end or use an outside shock absorber."
        ),
        "formulas_latex": [
            r"E_k = \frac{m\, v^2}{2}",
            r"E_g = m\, g\, s\, \sin\alpha",
            r"E_d = F_d\, s",
            r"E = E_k + E_g + E_d, \quad E_c = \frac{E}{C_{eff}}",
            r"F_m = \frac{E}{s}, \quad p_m = \frac{F_m}{A_c}",
            r"a = \frac{v^2}{2\, s}, \quad t = \frac{2\, s}{v}",
        ],
    },
    "mechanical/F-3304": {
        "group": "hydraulic-cylinders",
        "slug": "f-3304-fixed-orifice-cushion",
        "featured_case": "F-3304-V1",
        "guidance": (
            "Use this to choose the cushion screw or the orifice of a shock absorber. If the end speed is still "
            "high, make the cushion longer rather than the orifice smaller, because the peak pressure grows "
            "quickly. The mean cushion pressure from the energy alone is in mechanical/F-3301."
        ),
        "formulas_latex": [
            r"A_0 = \frac{\pi}{4}\, d_K^2, \quad k = \frac{\rho}{2} \left( \frac{A}{C_d\, A_0} \right)^2",
            r"p = k\, v^2, \quad p_{max} = k\, v_0^2, \quad p_e = k\, v_e^2",
            r"v_c = \sqrt{\frac{F}{k\, A}}, \quad l_b = \frac{m}{k\, A}",
            r"v^2 = v_c^2 + (v_0^2 - v_c^2)\, e^{-2 x / l_b}, \quad v_e = v(s)",
            r"a_{max} = \frac{p_{max}\, A - F}{m}",
            r"E_e = \frac{m\, v_e^2}{2}, \quad x_E = \left( \frac{v_e}{v_0} \right)^2",
            r"A_0 = \frac{A\, v_0}{C_d} \sqrt{\frac{\rho}{2\, p_{all}}}",
            r"Q_0 = A\, v_0",
        ],
    },
    "mechanical/F-3305": {
        "group": "hydraulic-cylinders",
        "slug": "f-3305-plunger-gap-cushion",
        "featured_case": "F-3305-V1",
        "guidance": (
            "Use this to see how a plain cylindrical plunger brakes with cold and with warm oil. If the "
            "difference is too large, add an adjustable orifice: its flow hardly depends on the viscosity, see "
            "mechanical/F-3304."
        ),
        "formulas_latex": [
            r"k = \frac{12\, \mu\, A}{\pi\, d_K\, h^3\, (1 + 1.5\, e^2)}, \quad c = \frac{k\, A}{m}, \quad y = L_0 + x",
            r"p = k\, y\, v",
            r"v = v_0 - \frac{c}{2} (y^2 - L_0^2)",
            r"x_0 = \sqrt{\frac{2\, v_0}{c} + L_0^2} - L_0",
            r"y(p_{max}) = \sqrt{\frac{1}{3} \left( \frac{2\, v_0}{c} + L_0^2 \right)}, \quad L_0 \le y \le L_0 + s",
            r"x_E = \left( \frac{v_e}{v_0} \right)^2, \quad p_e = k\, (L_0 + s)\, v_e",
            r"v_c = \frac{F}{k\, A\, (L_0 + s)}",
            r"Re = \frac{2\, \rho\, A\, v_0}{\pi\, d_K\, \mu}",
        ],
    },
    "mechanical/F-3306": {
        "group": "hydraulic-cylinders",
        "slug": "f-3306-end-stop-impact",
        "featured_case": "F-3306-V1",
        "guidance": (
            "Use this to decide whether a cylinder needs cushioning or an outside stop. The stiffer the parts, "
            "the higher the peak: a steel end cover on a stiff frame is the worst case, a rubber pad helps a lot. "
            "Check the cover and its bolts with the peak force, not with the pressure force."
        ),
        "formulas_latex": [
            r"E_k = \frac{m\, v^2}{2}",
            r"F_{max} = F + \sqrt{F^2 + c\, m\, v^2}, \quad x = \frac{F_{max}}{c}, \quad f_F = \frac{F_{max}}{F}",
            r"a_{max} = \frac{\sqrt{F^2 + c\, m\, v^2}}{m}",
            r"t_a = \sqrt{\frac{m}{c}} \left( \frac{\pi}{2} + \arctan \frac{F}{v \sqrt{c\, m}} \right)",
            r"F_m = F + \frac{E_k}{s_a}, \quad a_m = \frac{v^2}{2\, s_a}",
            r"v_{all} = \sqrt{\frac{F_{all}\, (F_{all} - 2 F)}{c\, m}} \quad (F_{all} > 2 F)",
        ],
    },
    "mechanical/F-3401": {
        "group": "hydraulic-cylinders",
        "slug": "f-3401-tilting-cylinder-force",
        "featured_case": "F-3401-V1",
        "guidance": (
            "Use this for a tipper, a boom, a flap or a scissor arm driven by one cylinder. Measure the angle "
            "inside the triangle of the three pins. The force is greatest where the lever arm is short, mostly at "
            "one end, so give both ends and try an angle in between. Then size the cylinder with "
            "mechanical/F-3006 and check the rod with mechanical/F-3202."
        ),
        "formulas_latex": [
            r"L = \sqrt{a^2 + c^2 - 2\, a\, c \cos\theta}",
            r"h = \frac{a\, c \sin\theta}{L}",
            r"F_1 = \frac{M_1}{h_1}, \quad F_2 = \frac{M_2}{h_2}",
            r"M = F\, h_1",
            r"s = \left| L_2 - L_1 \right|",
            r"\Delta = \min(L_1, L_2) - s - L_f",
        ],
    },
    "mechanical/F-3403": {
        "group": "hydraulic-cylinders",
        "slug": "f-3403-scissor-lift-cylinder",
        "featured_case": "F-3403-V1",
        "guidance": (
            "Use this for lifting tables and work platforms. Run it for the lowest, a middle and the highest "
            "position. A cylinder between the feet needs an enormous force when the table is down; with one eye "
            "far up the opposite arm the start becomes much easier. Then choose the bore with mechanical/F-3001."
        ),
        "formulas_latex": [
            r"\theta = \arcsin \frac{h}{n\, L}",
            r"W = g \left( m + \frac{m_A}{2} \right)",
            r"l = \sqrt{\left[ (L - a - b) \cos \theta \right]^2 + \left[ (b - a) \sin \theta \right]^2}",
            r"F = \frac{W\, n\, L\, l}{z \sin \theta \left[ (b - a)^2 - (L - a - b)^2 \right]}",
            r"i = \frac{z\, |F|}{W}, \quad v_Z = \frac{v_h}{i}",
        ],
    },
    "mechanical/F-4002": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-4002-hydraulic-valve-pressure-drop",
        "featured_case": "F-4002-V1",
        "guidance": (
            "Use this when the catalogue gives one point of a valve and the flow in the circuit is another. Mind "
            "whether the rated pressure drop is for one edge or for the whole valve, and use the larger return "
            "flow of a cylinder (mechanical/F-3004) for the outlet side. For an opening of known size use "
            "mechanical/F-1401."
        ),
        "formulas_latex": [
            r"\Delta p = \Delta p_N\, \frac{\rho}{\rho_N} \left( \frac{Q}{Q_N} \right)^2",
            r"Q = Q_N \sqrt{\frac{\Delta p}{\Delta p_N}\, \frac{\rho_N}{\rho}}",
            r"k_Q = \frac{Q}{Q_N}",
            r"P_v = Q\, \Delta p",
        ],
    },
    "mechanical/F-4005": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-4005-valve-curve-fit",
        "featured_case": "F-4005-V1",
        "guidance": (
            "Use this to read a catalog curve at a flow between its points, or for oil that is thicker than the "
            "30 to 40 mm²/s most curves are drawn for. A large laminar share means that the drop follows the "
            "viscosity closely. It works for valves, filters and coolers alike."
        ),
        "formulas_latex": [
            r"\Delta p = a\, Q + b\, Q^2, \quad \sum (a Q_i + b Q_i^2 - \Delta p_i)^2 \to \min",
            r"a = \frac{\sum Q_i \Delta p_i \sum Q_i^4 - \sum Q_i^2 \Delta p_i \sum Q_i^3}{\sum Q_i^2 \sum Q_i^4 - (\sum Q_i^3)^2}",
            r"b = \frac{\sum Q_i^2 \sum Q_i^2 \Delta p_i - \sum Q_i^3 \sum Q_i \Delta p_i}{\sum Q_i^2 \sum Q_i^4 - (\sum Q_i^3)^2}",
            r"\Delta p = k_\mu\, a\, Q + k_\rho\, b\, Q^2",
            r"Q_{all} = \frac{2\, \Delta p_{all}}{k_\mu a + \sqrt{(k_\mu a)^2 + 4 k_\rho b\, \Delta p_{all}}}",
            r"x_a = \frac{a\, Q_m}{a\, Q_m + b\, Q_m^2}, \quad Q_m = \max Q_i",
            r"e_{max} = \max |a Q_i + b Q_i^2 - \Delta p_i|",
        ],
    },
    "mechanical/F-4006": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-4006-spool-opening-area",
        "featured_case": "F-4006-V1",
        "guidance": (
            "Use this to turn the travel of a spool into a flow area. Put the area, or the equivalent diameter, "
            "into the orifice equation of mechanical/F-1401 to get the flow. Round holes open slowly at first, "
            "slots open evenly, and a port around the whole spool opens fastest."
        ),
        "formulas_latex": [
            r"x = y - x_0",
            r"A = \pi\, D\, x, \quad w = \pi\, D \quad \text{(full ring)}",
            r"A = n\, b\, x, \quad w = n\, b \quad \text{(slots)}",
            r"\theta = 2 \arccos \left( 1 - \frac{2\, x}{d} \right)",
            r"A = \frac{n\, d^2}{8} (\theta - \sin\theta), \quad w = 2\, n \sqrt{x\, (d - x)} \quad \text{(holes)}",
            r"d_e = \sqrt{\frac{4\, A}{\pi}}",
        ],
    },
    "mechanical/F-4007": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-4007-spool-notch-area",
        "featured_case": "F-4007-V1",
        "guidance": (
            "Use this for spools with a soft start of the flow. Take the area at several openings to draw the "
            "curve of the valve, then find the flow with mechanical/F-1401. A V notch opens with the square of "
            "the travel, a U notch almost in proportion to it."
        ),
        "formulas_latex": [
            r"\text{V:} \ h_x = x \tan\beta, \quad b_x = 2 h_x \tan\frac{\theta}{2}, \quad A_1 = \frac{b_x h_x \cos\beta}{2}",
            r"\text{U:} \ r = \frac{b}{2}, \quad b_x = 2 \sqrt{x (b - x)} \ (x \le r), \ \text{then} \ b",
            r"\text{U:} \ A_s = r^2 \arccos\left( 1 - \frac{x}{r} \right) - (r - x) \sqrt{x (b - x)} \quad (x \le r)",
            r"\text{U:} \ A_s = \frac{\pi r^2}{2} + b (x - r) \quad (x > r)",
            r"\text{U:} \ A_1 = \frac{A_s\, b_x h}{\sqrt{A_s^2 + (b_x h)^2}}",
            r"\text{disc:} \ k = R - h, \quad l = \sqrt{R^2 - k^2}, \quad h_x = \sqrt{R^2 - (l - x)^2} - k",
            r"\text{disc:} \ A_1 = b \left\{ R - \sqrt{k^2 + (l - x)^2} \right\}",
            r"A = n A_1, \quad A_q = n\, b_x h_x \ (\text{V:} \ n\, b_x h_x / 2), \quad d_e = \sqrt{\frac{4 A}{\pi}}",
        ],
    },
    "mechanical/F-4008": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-4008-poppet-flow-area",
        "featured_case": "F-4008-V1",
        "guidance": (
            "Use this for check valves, relief valves and logic elements, whose opening grows with the lift. A "
            "flat disc is fully open at a lift of a quarter of the seat diameter, a cone needs more. The "
            "equivalent diameter goes into any calculation for a single orifice. For spools use "
            "mechanical/F-4006."
        ),
        "formulas_latex": [
            r"A = \pi\, h \sin\alpha\, (d - h \sin\alpha \cos\alpha) \quad \text{(cone)}",
            r"L = \sqrt{\left( \sqrt{r_b^2 - r^2} + h \right)^2 + r^2}, \quad A = \pi\, r\, \frac{L^2 - r_b^2}{L} \quad \text{(ball)}",
            r"A = \pi\, d\, h \quad \text{(disc)}",
            r"A \le A_s = \frac{\pi}{4}\, d^2, \quad x_A = \frac{A}{A_s}",
            r"d_e = \sqrt{\frac{4\, A}{\pi}}",
            r"Q = C_d\, A \sqrt{\frac{2\, \Delta p}{\rho}}",
        ],
    },
    "mechanical/F-4101": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-4101-relief-valve-spring",
        "featured_case": "F-4101-V1",
        "guidance": (
            "Use this to find the spring of a simple relief or check valve, or to see how far the pressure rises "
            "above the opening point. A soft spring with a long compression keeps the pressure steadier. The "
            "setting for a cylinder drive follows from mechanical/F-8004."
        ),
        "formulas_latex": [
            r"A = \frac{\pi}{4}\, d_s^2",
            r"p_o = p_b + \frac{c\, x_0}{A}",
            r"p_f = p_b + \frac{c\, (x_0 + h)}{A}",
            r"c = \frac{(p_f - p_o)\, A}{h}",
            r"x_0 = \frac{(p_o - p_b)\, A}{c}",
            r"\Delta p_o = p_f - p_o, \quad x_o = \frac{\Delta p_o}{p_f}",
        ],
    },
    "mechanical/F-4102": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-4102-pilot-relief-valve",
        "featured_case": "F-4102-V1",
        "guidance": (
            "Use this to see where the pressure rise of a pilot-operated valve comes from. A soft pilot spring "
            "and a small orifice keep the curve flat; a very small orifice clogs and makes the valve slow. For a "
            "valve without a pilot stage use mechanical/F-4101."
        ),
        "formulas_latex": [
            r"A_x = \frac{\pi d_x^2}{4}, \quad A_H = \frac{\pi d_H^2}{4}, \quad p_{x0} = \frac{F_x}{A_x}",
            r"p_x A_x = F_x + c_x\, x",
            r"Q_x = C_d\, \pi d_x\, x \sin\alpha_x \sqrt{\frac{2 p_x}{\rho}} = C_d\, \frac{\pi d_D^2}{4} \sqrt{\frac{2 (p - p_x)}{\rho}}",
            r"(p - p_x)\, A_H = F_H + c_H\, y + 2\, C_d\, A_y\, p \cos\alpha_H",
            r"A_y = \pi d_H\, y \sin\alpha_H, \quad Q = Q_x + C_d\, A_y \sqrt{\frac{2 p}{\rho}}",
            r"y = 0: \ p_{H0} = p_x + \frac{F_H}{A_H}",
            r"\Delta p_S = p - p_{x0}, \quad x_S = \frac{p}{p_{x0}} - 1",
        ],
    },
    "mechanical/F-4104": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-4104-relief-valve-reseat",
        "featured_case": "F-4104-V1",
        "guidance": (
            "Use this to choose the setting of the relief valve once the working pressure is known. Too close to "
            "the working pressure the valve opens at every peak and may not close again; too far above, every "
            "part has to carry more."
        ),
        "formulas_latex": [
            r"p_o = p_v - \Delta p_o, \quad k_o = \frac{p_o}{p_v}",
            r"p_r = k_r\, p_o, \quad \Delta p_c = p_v - p_r",
            r"m_o = p_o - p_w, \quad m_r = p_r - p_w",
            r"p_{v,min} = \frac{p_w}{k_r} + \Delta p_o",
            r"P = p_v Q, \quad x = \frac{p_v}{p_N}",
        ],
    },
    "mechanical/F-4106": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-4106-pressure-reducing-valve",
        "featured_case": "F-4106-V1",
        "guidance": (
            "Use this for a branch that needs less pressure than the main circuit, such as clamping. All of the "
            "difference becomes heat, so a large flow at a large difference is better served by its own pump. The "
            "warming of the oil is in mechanical/F-7103."
        ),
        "formulas_latex": [
            r"\Delta p_o = \Delta p_N \left( \frac{Q}{Q_N} \right)^2",
            r"p_2 = \min(p_s,\, p_1 - \Delta p_o), \quad \Delta p = p_1 - p_2",
            r"p_{1,\min} = p_s + \Delta p_o",
            r"P_D = \Delta p\, Q, \quad P_x = p_1\, Q_x, \quad P_V = P_D + P_x",
            r"Q_1 = Q + Q_x, \quad \eta = \frac{p_2\, Q}{p_1\, Q_1}",
            r"Q_{Nw} = Q \sqrt{\frac{\Delta p_N}{p_1 - p_s}}",
        ],
    },
    "mechanical/F-4107": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-4107-sequence-valve",
        "featured_case": "F-4107-V1",
        "guidance": (
            "Use this to set the valve in circuits such as clamp first, then drill. Take the lowest setting that "
            "works: each bar above the second load is lost as heat. If the window is empty, change the relief "
            "setting or the bore of the first cylinder with mechanical/F-3006."
        ),
        "formulas_latex": [
            r"p_{min} = \max(p_A, p_K) + \Delta p_s",
            r"p_{max} = p_R - \Delta p_u - \Delta p_s",
            r"p_P = \max(p_e + \Delta p_u,\, p_B + \Delta p_o)",
            r"\Delta p_V = p_P - p_B",
            r"P_V = \Delta p_V\, Q, \quad x_V = \frac{\Delta p_V}{p_P}",
        ],
    },
    "mechanical/F-4108": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-4108-counterbalance-valve-setting",
        "featured_case": "F-4108-V1",
        "guidance": (
            "Use this for a boom, a winch or a lift that must hold its load and come down under control. Take the "
            "highest load pressure at the valve and set the valve to 1.3 times that. The pilot pressure tells "
            "what the pump must give to lower the load. For a pilot-operated check valve use mechanical/F-4109."
        ),
        "formulas_latex": [
            r"p_s = 1.3\, p_L \quad \text{(if no setting is given)}",
            r"p_o = p_s + p_b\, (1 + R)",
            r"p_x = \frac{p_o - p_L}{R + a}, \quad a = \frac{1}{\varphi} \ \text{(piston side)}, \ \varphi \ \text{(rod side)}, \ 1 \ \text{(motor)}",
            r"p_1 = p_L + a\, p_x",
        ],
    },
    "mechanical/F-4109": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-4109-pilot-check-valve-pressure",
        "featured_case": "F-4109-V1",
        "guidance": (
            "Use this when a cylinder locked by a pilot-operated check valve does not come down, or to choose the "
            "pilot ratio. The usual pilot line from the other side also pushes on the piston and raises the "
            "locked pressure, so the valve needs more than load pressure over pilot ratio. A throttle behind the "
            "valve raises the back pressure and makes it worse. The locked pressure without a pilot follows from "
            "mechanical/F-4110 or mechanical/F-3002."
        ),
        "formulas_latex": [
            r"\psi = \frac{1}{\varphi} \ \text{(piston side held)}, \quad \psi = \varphi \ \text{(rod side held)}, \quad \psi = 0 \ \text{(separate pilot supply)}",
            r"p_x = \frac{p_L + p_c + (R - 1)\, p_b}{R - \psi}",
            r"p_2 = p_L + \psi\, p_x",
        ],
    },
    "mechanical/F-4110": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-4110-cylinder-pressure-intensification",
        "featured_case": "F-4110-V1",
        "guidance": (
            "Use this whenever the oil cannot leave the rod side freely: a flow control in the outlet, a "
            "counterbalance valve, a blocked line. The pressure there can be far above the pump pressure, most of "
            "all with a thick rod and a load that pulls. Enter such a load as negative. Give the rated pressure "
            "of hoses and seals to have it checked."
        ),
        "formulas_latex": [
            r"\varphi = \frac{A_1}{A_2} = \frac{D^2}{D^2 - d^2}",
            r"p_2 = \frac{p_1\, A_1 - F}{A_2}",
            r"k_p = \frac{p_2}{p_1}",
        ],
    },
    "mechanical/F-4111": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-4111-hose-burst-valve",
        "featured_case": "F-4111-V1",
        "guidance": (
            "Use this to set the valve that sits in the port of a lifting cylinder and shuts when the hose "
            "bursts. Check it with the smallest load too: an empty platform may push too little oil out to close "
            "it. A valve that holds the load all the time is in mechanical/F-4108."
        ),
        "formulas_latex": [
            r"Q_c = (1 + x)\, Q_w",
            r"Q_b = Q_N \sqrt{\frac{p_L}{\Delta p_N}}",
            r"k = \frac{Q_b}{Q_c}",
            r"p_{min} = \Delta p_N \left( \frac{Q_c}{Q_N} \right)^2",
            r"v_w = \frac{4 Q_w}{\pi D^2}, \quad v_c = \frac{4 Q_c}{\pi D^2}",
        ],
    },
    "mechanical/F-4203": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-4203-cylinder-speed-control",
        "featured_case": "F-4203-V1",
        "guidance": (
            "Use this to choose between a throttle in the inlet, in the outlet or in a bypass, and to size it. "
            "The inlet suits loads that always push back, the outlet also loads that pull, and the bypass wastes "
            "the least power but holds the speed worst. Take the valve from its curve at the opening you use. "
            "When the speed must not change with the load, use a pressure-compensated valve."
        ),
        "formulas_latex": [
            r"p_L = \frac{F}{A_1}",
            r"\Delta p = p_s - p_L \ \text{(meter-in)}, \quad \frac{p_s\, A_1 - F}{A_2} \ \text{(meter-out)}, \quad p_L \ \text{(bleed-off)}",
            r"Q_v = Q_N \sqrt{\frac{\Delta p}{\Delta p_N}}",
            r"v = \frac{Q_v}{A_1} \ \text{(meter-in)}, \quad \frac{Q_v}{A_2} \ \text{(meter-out)}, \quad \frac{Q_p - Q_v}{A_1} \ \text{(bleed-off)}",
            r"\eta_c = \frac{F\, v}{p_s\, Q_p} \ \text{(meter-in, meter-out)}, \quad \frac{F\, v}{p_L\, Q_p} \ \text{(bleed-off)}",
            r"k_v = \frac{2 \left( p_s\, A_1 - F \right)}{v} \ \text{(meter-in, meter-out)}, \quad \frac{2\, F\, A_1}{Q_v} \ \text{(bleed-off)}",
        ],
    },
    "mechanical/F-4206": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-4206-pressure-compensator",
        "featured_case": "F-4206-V1",
        "guidance": (
            "Use this to see how well a flow control valve holds its flow and how much pressure it needs for "
            "that. A soft spring and a wide slot keep the flow even; a strong spring gives a high drop and more "
            "flow from the same orifice. A plain throttle is in mechanical/F-4203."
        ),
        "formulas_latex": [
            r"A_K = \frac{\pi d_K^2}{4}, \quad \Delta p = p_1 - p_2",
            r"\Delta p_m = \Delta p\, \frac{(w x)^2}{A_m^2 + (w x)^2}, \quad \Delta p_K = \Delta p - \Delta p_m",
            r"\Delta p_m\, A_K + 2\, C_d \cos\theta\, w\, x\, \Delta p_K = F_0 + c\, (x_0 - x)",
            r"Q = C_d\, A_m \sqrt{\frac{2\, \Delta p_m}{\rho}}",
            r"\Delta p_0 = \frac{F_0}{A_K}, \quad Q_0 = C_d\, A_m \sqrt{\frac{2\, \Delta p_0}{\rho}}, \quad \Delta Q_r = \frac{Q}{Q_0} - 1",
            r"\Delta p_{\min} = \frac{F_0 \left[ A_m^2 + (w x_0)^2 \right]}{(w x_0)^2 A_K + 2\, C_d \cos\theta\, w\, x_0\, A_m^2}",
            r"P_V = \Delta p\, Q",
        ],
    },
    "mechanical/F-4207": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-4207-flow-divider-error",
        "featured_case": "F-4207-V1",
        "guidance": (
            "Use this to see whether a flow divider keeps two cylinders level enough. The error adds up over the "
            "stroke, so let both cylinders run to their stop in each cycle. For cylinders in series see "
            "mechanical/F-8106."
        ),
        "formulas_latex": [
            r"\delta = s\, \frac{2 \varepsilon}{1 + \varepsilon}, \quad \delta_r = \frac{\delta}{s}",
            r"s_{max} = \delta_a\, \frac{1 + \varepsilon}{2 \varepsilon}",
            r"\varepsilon_a = \frac{\delta_a}{2 s - \delta_a}",
            r"\tan \theta = \frac{\delta}{b}",
            r"V = \frac{\pi D^2}{4}\, \delta",
            r"t_c = \frac{V}{Q (1 - \varepsilon)}, \quad t_1 = \frac{\pi D^2 s}{4\, Q (1 + \varepsilon)}",
        ],
    },
    "mechanical/F-4208": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-4208-priority-valve-split",
        "featured_case": "F-4208-V1",
        "guidance": (
            "Use this for one pump that feeds steering or brakes first and a loader or a fan with the rest. Look "
            "at the lowest engine speed: there the other functions slow down or stop. For two equal halves see "
            "mechanical/F-4207."
        ),
        "formulas_latex": [
            r"Q_1 = \min(Q_p, Q_w), \quad Q_2 = Q_p - Q_1",
            r"Q_2 > 0: \ p_p = \max(p_1 + \Delta p_c,\ p_2)",
            r"Q_2 = 0: \ p_p = p_1 + \Delta p_c \left( \frac{Q_1}{Q_w} \right)^2",
            r"P_p = p_p Q_p, \quad P_u = p_1 Q_1 + p_2 Q_2",
            r"P_1 = (p_p - p_1)\, Q_1, \quad P_2 = (p_p - p_2)\, Q_2",
            r"\eta = \frac{P_u}{P_p}",
            r"n_{min} = \frac{Q_w}{V_g\, \eta_v}",
        ],
    },
    "mechanical/F-4209": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-4209-throttle-temperature-drift",
        "featured_case": "F-4209-V1",
        "guidance": (
            "Use this when a cylinder runs slowly in the morning and faster once the oil is warm. A sharp edge "
            "and a larger pressure drop make the flow less sensitive. If the opening is smaller than what the "
            "filter lets through, take a smaller cylinder area or a different way to control the speed."
        ),
        "formulas_latex": [
            r"Q_i = C_d(Re_i)\, \frac{\pi d^2}{4} \sqrt{\frac{2\, \Delta p}{\rho}}, \quad Re_i = \frac{4 \rho\, Q_i}{\pi d\, \mu_i}",
            r"\text{sharp edge:} \ C_d = 0.61 \left[ 1 - e^{-0.2 \sqrt{Re} / 0.61} \right]",
            r"\text{drilled hole:} \ Z = \frac{Re}{l_d} \ge 50: \ C_d = \frac{1}{\sqrt{1.5 + 13.74 / \sqrt{Z}}}",
            r"\text{drilled hole:} \ Z < 50: \ C_d = \frac{1}{\sqrt{2.28 + 64 / Z}}",
            r"d: \ Q_1(d) = Q_1",
            r"x_Q = \frac{Q_2}{Q_1} - 1, \quad x_l = \frac{\mu_1}{\mu_2} - 1",
            r"Q_m = Q(d_m,\, \mu_1)",
        ],
    },
    "mechanical/F-4301": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-4301-directional-valve-size",
        "featured_case": "F-4301-V1",
        "guidance": (
            "Use this for both directions of the cylinder: the way back is nearly always the worse one. If only "
            "the return path is too narrow, a second valve or a pilot-operated check valve that dumps the return "
            "flow is cheaper than the next size."
        ),
        "formulas_latex": [
            r"\text{extending:} \ Q_T = \frac{Q_p}{\varphi}, \quad w = \frac{1}{\varphi}",
            r"\text{retracting:} \ Q_T = \varphi\, Q_p, \quad w = \varphi",
            r"Q_{max} = \max(Q_p, Q_T), \quad x = \frac{Q_{max}}{Q_g}",
            r"\Delta p_1 = \Delta p_P \left( \frac{Q_p}{Q_N} \right)^2 \frac{\rho}{\rho_N}, \quad \Delta p_2 = \Delta p_T \left( \frac{Q_T}{Q_N} \right)^2 \frac{\rho}{\rho_N}",
            r"\Delta p = \Delta p_1 + w\, \Delta p_2, \quad P = \Delta p\, Q_p",
            r"Q_a = Q_p \sqrt{\frac{\Delta p_a}{\Delta p}}, \quad Q_n = Q_N \sqrt{\frac{\Delta p}{\Delta p_a}}",
        ],
    },
    "mechanical/F-4302": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-4302-check-valve",
        "featured_case": "F-4302-V1",
        "guidance": (
            "Use this to choose a spring, for example for a check valve that keeps a pilot pressure in the return "
            "line. The drop rises only a little with the flow until the poppet reaches its stop. For a bought "
            "valve use its curve and mechanical/F-4002."
        ),
        "formulas_latex": [
            r"A = \frac{\pi d^2}{4}, \quad \Delta p_0 = \frac{F_0}{A}",
            r"A_x = \pi\, x \sin\alpha\, (d - x \sin\alpha \cos\alpha)",
            r"\Delta p\, (A - 2\, C_d\, A_x \cos\alpha) = F_0 + c\, x",
            r"Q = C_d\, A_x \sqrt{\frac{2\, \Delta p}{\rho}}",
            r"p_1 = p_2 + \Delta p, \quad P_V = \Delta p\, Q",
            r"x = x_{max}: \ \Delta p = \frac{\rho}{2} \left( \frac{Q}{C_d\, A_x(x_{max})} \right)^2",
        ],
    },
    "mechanical/F-4303": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-4303-spool-flow-force",
        "featured_case": "F-4303-V1",
        "guidance": (
            "Use this to see whether a solenoid or a spring can move a spool at full flow. The force pulls the "
            "spool closed and grows with flow and pressure difference. Add the friction and the return spring. "
            "When the force is too high, the usual way out is a pilot-operated valve."
        ),
        "formulas_latex": [
            r"Q = C_d\, A \sqrt{\frac{2\, \Delta p}{\rho}}",
            r"v = C_v \sqrt{\frac{2\, \Delta p}{\rho}}",
            r"F = z\, \rho\, Q\, v \cos\theta = 2\, z\, C_d\, C_v\, A\, \Delta p \cos\theta",
            r"c_f = \frac{F}{x}",
        ],
    },
    "mechanical/F-4305": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-4305-spool-solenoid-force",
        "featured_case": "F-4305-V1",
        "guidance": (
            "Use this when a directional valve sometimes fails to switch or to return. Take the force of a warm "
            "solenoid at the lowest voltage. The flow force often decides: get it from mechanical/F-4303 at the "
            "highest flow of the valve. Dirt between spool and bore adds friction that no data sheet shows."
        ),
        "formulas_latex": [
            r"F_c = F_0 + c\, s, \quad F_{st} = F_c + F_R + F_S",
            r"F_a = \frac{2\, m\, s}{t^2}",
            r"F_t = \frac{\rho\, L\, Q}{t}",
            r"F_n = F_{st} + F_a + F_t",
            r"S_M = \frac{F_M}{F_n}, \quad \Delta F = F_M - F_n, \quad S_R = \frac{F_0}{F_R}",
        ],
    },
    "mechanical/F-4307": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-4307-valve-idle-loss",
        "featured_case": "F-4307-V1",
        "guidance": (
            "Use this to compare a circuit that lets the pump run free with one that holds its pressure, and to "
            "see what the idle hours cost. Also check that enough pressure is left to shift pilot-operated "
            "valves. Unloading a pump with an accumulator is in mechanical/F-6112."
        ),
        "formulas_latex": [
            r"\text{open centre:} \ p_0 = z\, \Delta p_N \left( \frac{Q}{Q_N} \right)^2 + p_T, \quad Q_0 = Q",
            r"\text{closed centre:} \ p_0 = p_S, \quad Q_0 = Q_L",
            r"P_0 = p_0 Q_0, \quad P_V = (p_0 - p_T)\, Q_0",
            r"P_1 = \frac{P_0}{\eta_p}",
            r"\Delta p_X = p_0 - p_X",
            r"W = \frac{P_1 t}{\eta_e}, \quad C = c\, W",
        ],
    },
    "mechanical/F-4402": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-4402-servo-valve-flow",
        "featured_case": "F-4402-V1",
        "guidance": (
            "Use this to see what flow a servo or proportional valve still gives under load. Check how the maker "
            "rates the valve: over both edges, or over one edge only, in which case the drop has to be doubled. "
            "Keep the load pressure at or below two thirds of the supply. To choose a valve use "
            "mechanical/F-4403."
        ),
        "formulas_latex": [
            r"\Delta p_v = p_s - p_t - p_L",
            r"Q_L = y\, Q_N \sqrt{\frac{\Delta p_v}{\Delta p_N}}",
            r"Q_0 = y\, Q_N \sqrt{\frac{p_s - p_t}{\Delta p_N}}",
            r"P_L = p_L\, Q_L",
            r"p_{L,opt} = \frac{2}{3} (p_s - p_t) \quad \text{from} \quad \frac{dP_L}{dp_L} = 0",
        ],
    },
    "mechanical/F-4403": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-4403-servo-valve-size",
        "featured_case": "F-4403-V1",
        "guidance": (
            "Use this to choose the valve of a servo axis. Take the point of the movement with the greatest speed "
            "and the force that acts there, with the force for acceleration from mechanical/F-3009. Then take the "
            "next larger valve of the maker, not a much larger one: a valve that hardly opens is hard to control. "
            "Check the natural frequency with mechanical/F-8301."
        ),
        "formulas_latex": [
            r"p_L = \frac{F}{A}",
            r"Q_L = A\, v",
            r"Q_N = (1 + x)\, Q_L \sqrt{\frac{\Delta p_N}{p_s - p_t - p_L}}",
            r"Q_0 = Q_L \sqrt{\frac{p_s - p_t}{p_s - p_t - p_L}}",
            r"A_{min} = \frac{3\, F}{2\, (p_s - p_t)}",
            r"y = \frac{Q_L}{Q_c} \sqrt{\frac{\Delta p_N}{p_s - p_t - p_L}}",
        ],
    },
    "mechanical/F-4404": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-4404-servo-valve-coefficients",
        "featured_case": "F-4404-V1",
        "guidance": (
            "Use this for the block diagram of a servo drive. The flow gain sets the gain of the position loop: "
            "take it without load, where it is largest. The flow-pressure coefficient gives damping. The area "
            "gradient of round or slotted ports comes from mechanical/F-4006, the natural frequency from "
            "mechanical/F-8301."
        ),
        "formulas_latex": [
            r"w = \pi\, d \quad \text{(port around the spool)}",
            r"Q_L = C_d\, w\, x \sqrt{\frac{p_s - p_L}{\rho}}",
            r"K_q = C_d\, w \sqrt{\frac{p_s - p_L}{\rho}}, \quad K_{q0} = C_d\, w \sqrt{\frac{p_s}{\rho}}",
            r"K_c = \frac{Q_L}{2\, (p_s - p_L)}",
            r"K_p = \frac{K_q}{K_c} = \frac{2\, (p_s - p_L)}{x}",
        ],
    },
    "mechanical/F-4405": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-4405-single-rod-cylinder-valve",
        "featured_case": "F-4405-V1",
        "guidance": (
            "Use this when a single-rod cylinder on a servo valve jerks as it reverses, or when a pulling load "
            "makes it cavitate. A spool whose openings have the area ratio of the cylinder takes the jump away. "
            "Size the valve with mechanical/F-4402 and check the natural frequency with mechanical/F-8301."
        ),
        "formulas_latex": [
            r"r_A = 1 - \frac{d^2}{D^2}, \quad k = \left( \frac{r_A}{r_v} \right)^2, \quad A_1 = \frac{\pi D^2}{4}",
            r"p_{1a} = \frac{F_L/A_1 + r_A\, (p_T + k\, p_S)}{1 + r_A\, k}, \quad p_{2a} = p_T + k\, (p_S - p_{1a})",
            r"p_{1e} = \frac{F_L/A_1 + r_A\, (p_S + k\, p_T)}{1 + r_A\, k}, \quad p_{2e} = p_S - k\, (p_{1e} - p_T)",
            r"\Delta p_1 = p_{1e} - p_{1a}, \quad \Delta p_2 = p_{2e} - p_{2a}",
            r"v_a = \frac{Q_N}{A_1} \sqrt{\frac{p_S - p_{1a}}{\Delta p_N}}, \quad v_e = \frac{Q_N}{A_1} \sqrt{\frac{p_{1e} - p_T}{\Delta p_N}}",
            r"r_s = \frac{v_e}{v_a}",
        ],
    },
    "mechanical/F-4407": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-4407-servo-valve-bandwidth",
        "featured_case": "F-4407-V1",
        "guidance": (
            "Use this once the size of the valve is known from mechanical/F-4403 and the frequency of the axis "
            "from mechanical/F-8301. If the axis limits, a faster valve does not help: shorten the oil column or "
            "take a larger cylinder. The gain of the loop is in mechanical/F-8306."
        ),
        "formulas_latex": [
            r"f_{v,n} = k\, f_n, \quad r = \frac{f_v}{f_n}",
            r"f_{n,max} = \frac{f_v}{k}",
            r"f_l = \min(f_v, f_n)",
            r"f_{b,max} = 2\, \zeta f_n \quad (f_v \ge f_n)",
            r"f_{n,n} = \frac{f_b}{2\, \zeta}, \quad x = \frac{f_b}{f_{b,max}}",
        ],
    },
    "mechanical/F-4408": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-4408-three-way-valve-cylinder",
        "featured_case": "F-4408-V1",
        "guidance": (
            "Use this for simple position controls with one control edge pair, as in copying machines and in pump "
            "controls. With a rod side of half the piston area both directions are equally fast without load. A "
            "four-way valve with the same cylinder is in mechanical/F-4405."
        ),
        "formulas_latex": [
            r"A_1 = \frac{\pi D^2}{4}, \quad A_2 = \frac{\pi (D^2 - d^2)}{4}, \quad r_A = \frac{A_2}{A_1}",
            r"p_C = \frac{p_S\, A_2 + F}{A_1}",
            r"v_a = \frac{Q_N}{A_1} \sqrt{\frac{p_S - p_C}{\Delta p_N}}, \quad v_e = \frac{Q_N}{A_1} \sqrt{\frac{p_C - p_T}{\Delta p_N}}, \quad r_s = \frac{v_e}{v_a}",
            r"F_a = p_S\, (A_1 - A_2), \quad F_e = p_S\, A_2 - p_T\, A_1",
            r"F_g = \frac{p_S + p_T}{2}\, A_1 - p_S\, A_2",
            r"Q_S = v_a\, (A_1 - A_2)",
        ],
    },
    "mechanical/F-4409": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-4409-open-centre-valve",
        "featured_case": "F-4409-V1",
        "guidance": (
            "Use this to compare an open-centre valve with a closed-centre one: it has twice the flow gain around "
            "the centre and damps well, but it wastes power all the time and holds a load less stiffly. Valves "
            "with closed edges are in mechanical/F-4402 and mechanical/F-4403."
        ),
        "formulas_latex": [
            r"Q_1 = C_d\, w\, (U + x) \sqrt{\frac{p_S - p_L}{\rho}}, \quad Q_2 = C_d\, w\, (U - x) \sqrt{\frac{p_S + p_L}{\rho}}",
            r"Q_L = Q_1 - Q_2, \quad Q_S = Q_1 + Q_2",
            r"Q_c = 2\, C_d\, w\, U \sqrt{\frac{p_S}{\rho}}, \quad P_c = p_S\, Q_c",
            r"K_q = 2\, C_d\, w \sqrt{\frac{p_S}{\rho}}, \quad K_c = \frac{C_d\, w\, U}{\sqrt{p_S\, \rho}}, \quad K_p = \frac{2\, p_S}{U}",
            r"p_{L0} = p_S\, \frac{2\, U\, x}{U^2 + x^2}",
        ],
    },
    "mechanical/F-4410": {
        "group": "hydraulic-dynamics",
        "slug": "f-4410-valve-position-error",
        "featured_case": "F-4410-V1",
        "guidance": (
            "Use this to see whether a proportional valve is good enough for a positioning task or a servo valve "
            "is needed. A higher loop gain makes every one of these errors smaller, up to the limit of the "
            "natural frequency. The error under an outside force is in mechanical/F-8308."
        ),
        "formulas_latex": [
            r"v_m = \frac{Q_m}{A}",
            r"e_h = \frac{x_h}{2}\, \frac{v_m}{K_v}",
            r"e_j = x_j\, \frac{v_m}{K_v} \quad (j = r,\, a,\, n,\, o)",
            r"e_{max} = e_h + e_r + e_a + e_n + e_o + e_s",
            r"e_g = \sqrt{e_h^2 + e_r^2 + e_a^2 + e_n^2 + e_o^2 + e_s^2}",
            r"e_1 = 0.01\, \frac{v_m}{K_v}",
            r"K_n = K_v\, \frac{e_{max} - e_s}{e_{all} - e_s}",
        ],
    },
    "mechanical/F-4411": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-4411-proportional-valve-signal",
        "featured_case": "F-4411-V1",
        "guidance": (
            "Use this to set up the amplifier of a proportional valve: first the jump, then the largest signal, "
            "then the ramps. The distance tells you where the slow-down before the end of the stroke must begin. "
            "The size of the valve is in mechanical/F-4403."
        ),
        "formulas_latex": [
            r"U_0 = x_0\, U_{max}",
            r"U = U_0 + (U_{max} - U_0)\, \frac{v}{v_{max}}",
            r"K_v = \frac{v_{max}}{U_{max} - U_0}",
            r"\dot U = \frac{a}{K_v} \quad \text{or} \quad \dot U = \frac{U_R}{t_R}",
            r"\text{jump:} \ U_R = U_{max} - U_0, \quad \text{no jump:} \ U_R = U_{max}",
            r"t_r = \frac{U_R}{\dot U}, \quad a_r = K_v\, \dot U",
            r"t_v = \frac{v}{a_r}, \quad s_v = \frac{v\, t_v}{2}",
            r"\text{jump:} \ t_0 = 0, \quad \text{no jump:} \ t_0 = \frac{U_0}{\dot U}, \quad t_t = t_0 + t_v",
        ],
    },
    "mechanical/F-4501": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-4501-cartridge-valve-opening",
        "featured_case": "F-4501-V1",
        "guidance": (
            "Use this to check every working state of a cartridge valve: list the pressures at A, B and X for "
            "each step of the cycle and see that the valve is open or closed as it should be. Watch the moment "
            "when the pilot supply drops. The switching time is in mechanical/F-4502."
        ),
        "formulas_latex": [
            r"F_F = p_F\, A_A",
            r"F_o = p_A A_A + p_B A_B",
            r"F_c = p_X A_X + F_F + F_s, \quad A_X = A_A + A_B",
            r"F_R = F_c - F_o, \quad \varphi = \frac{A_X}{A_A}",
            r"p_{Ao} = \max\left( 0,\, \frac{F_c - p_B A_B}{A_A} \right)",
            r"p_{Bo} = \max\left( 0,\, \frac{F_c - p_A A_A}{A_B} \right), \quad p_{FB} = \frac{F_F}{A_B}",
            r"p_{Xh} = \max\left( 0,\, \frac{F_o - F_F - F_s}{A_X} \right)",
        ],
    },
    "mechanical/F-4502": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-4502-cartridge-switching-time",
        "featured_case": "F-4502-V1",
        "guidance": (
            "Use this to choose the first orifices for the cover of a cartridge valve. An orifice in the line to "
            "X slows both directions; separate orifices or check valves in the cover set opening and closing "
            "apart. A slower valve makes softer pressure changes."
        ),
        "formulas_latex": [
            r"V_x = A_X\, s",
            r"Q_c = C_d\, \frac{\pi d^2}{4} \sqrt{\frac{2 (p_p - p_c)}{\rho}}",
            r"Q_o = C_d\, \frac{\pi d^2}{4} \sqrt{\frac{2 (p_c - p_T)}{\rho}}",
            r"t_c = \frac{V_x}{Q_c} + t_p, \quad t_o = \frac{V_x}{Q_o} + t_p",
            r"v_c = \frac{s}{t_c - t_p}, \quad v_o = \frac{s}{t_o - t_p}",
            r"d_c = d \sqrt{\frac{t_c - t_p}{t_s - t_p}}, \quad d_o = d \sqrt{\frac{t_o - t_p}{t_s - t_p}}",
        ],
    },
    "mechanical/F-4503": {
        "group": "hydraulic-valves-leakage",
        "slug": "f-4503-manifold-passage-loss",
        "featured_case": "F-4503-V1",
        "guidance": (
            "Use this while you lay out a manifold: each sharp turn costs about as much as thirty bores of "
            "straight hole. Lines outside the block are in mechanical/F-5003, their bore in mechanical/F-5002."
        ),
        "formulas_latex": [
            r"v = \frac{4 Q}{\pi d^2}, \quad Re = \frac{v\, d}{\nu}",
            r"f = \frac{64}{Re} \ (Re \le 2300), \quad f = \frac{0.316}{Re^{0.25}} \ (Re > 2300)",
            r"\Delta p_L = f\, \frac{L}{d} \cdot \frac{\rho v^2}{2}, \quad \Delta p_b = n K_b \frac{\rho v^2}{2}",
            r"\Delta p = \Delta p_L + \Delta p_b + \sum K\, \frac{\rho v^2}{2}, \quad P = \Delta p\, Q",
            r"d_{min} = d \sqrt{\frac{v}{v_a}}",
        ],
    },
    "mechanical/F-5002": {
        "group": "hydraulic-lines",
        "slug": "f-5002-hydraulic-line-bore",
        "featured_case": "F-5002-V1",
        "guidance": (
            "Use this to choose the size of a pipe or hose. Take the flow that really runs in the line: the "
            "return line of a cylinder can carry more than the pump, see mechanical/F-3004. Then take the next "
            "larger size, enter its inside diameter, and check the pressure drop with mechanical/F-5003."
        ),
        "formulas_latex": [
            r"d = \sqrt{\frac{4\, Q}{\pi\, v}}",
            r"v_c = \frac{4\, Q}{\pi\, d_c^2}",
        ],
    },
    "mechanical/F-5003": {
        "group": "hydraulic-lines",
        "slug": "f-5003-line-pressure-drop",
        "featured_case": "F-5003-V1",
        "guidance": (
            "Use this for the loss between pump, valve and cylinder, and for the back pressure of a return line. "
            "Take the viscosity at the working temperature and again at start-up, when the loss can be many times "
            "higher. For a rough pipe or a Reynolds number above 100,000 use mechanical/P-304."
        ),
        "formulas_latex": [
            r"v = \frac{4\, Q}{\pi\, d^2}",
            r"Re = \frac{v\, d}{\nu}",
            r"\lambda = \frac{64}{Re} \ (Re \le 2300), \quad \frac{0.316}{Re^{0.25}} \ (Re > 2300)",
            r"\Delta p_f = \lambda\, \frac{L}{d} \cdot \frac{\rho\, v^2}{2}, \quad \Delta p_K = \Sigma K\, \frac{\rho\, v^2}{2}",
            r"\Delta p = \Delta p_f + \Delta p_K",
            r"P = \Delta p\, Q",
        ],
    },
    "mechanical/F-5006": {
        "group": "hydraulic-lines",
        "slug": "f-5006-cold-start-line",
        "featured_case": "F-5006-V1",
        "guidance": (
            "Use this for the first start on a cold day. The suction line is the critical one, because only the "
            "air pressure pushes the oil through it. If the flow does not pass, start at low speed, warm the oil "
            "in the tank first or take an oil of a lower viscosity grade. The normal pressure drop is in "
            "mechanical/F-5003."
        ),
        "formulas_latex": [
            r"\Delta p = \frac{128\, \nu\, \rho\, L\, Q}{\pi\, d^4}",
            r"Q_v = \min\left( Q,\, Q\, \frac{\Delta p_v}{\Delta p} \right), \quad x_Q = \frac{Q_v}{Q}",
            r"\nu_{max} = \nu\, \frac{\Delta p_v}{\Delta p} \quad \text{(laminar)}",
            r"d_{min} = \sqrt[4]{\frac{128\, \nu\, \rho\, L\, Q}{\pi\, \Delta p_v}}",
            r"Re = \frac{4\, Q}{\pi\, d\, \nu}",
        ],
    },
    "mechanical/F-5007": {
        "group": "hydraulic-lines",
        "slug": "f-5007-hydraulic-tube-wall",
        "featured_case": "F-5007-V1",
        "guidance": (
            "Use this to choose the wall of a steel tube before you bend it. Fix the bore first with "
            "mechanical/F-5002. For piping under a code take the formula of that code instead, such as "
            "mechanical/P-206."
        ),
        "formulas_latex": [
            r"t_0 = t\, (1 - c_1) - c_2, \quad D_i = D_a - 2 t",
            r"t_b = t\, (1 - c_1)\, k - c_2, \quad k = \frac{R}{R + D_a / 2}",
            r"p_a = \frac{R_e}{S \sqrt{3}} \left[ 1 - \left( 1 - \frac{2 t_b}{D_a} \right)^2 \right]",
            r"x = \frac{p}{p_a}",
            r"t_n = \frac{\dfrac{D_a}{2} \left[ 1 - \sqrt{1 - \dfrac{\sqrt{3}\, p\, S}{R_e}} \right] + c_2}{(1 - c_1)\, k}",
        ],
    },
    "mechanical/F-5011": {
        "group": "hydraulic-lines",
        "slug": "f-5011-tube-clamp-spacing",
        "featured_case": "F-5011-V1",
        "guidance": (
            "Use this when a tube swings although it is clamped as the table of the clamp maker says, or for a "
            "tube near a pump. The pump shakes with the shaft speed times the number of pistons and its "
            "multiples: keep the natural frequency away from them. Steel pipes in general are in "
            "mechanical/P-701."
        ),
        "formulas_latex": [
            r"I = \frac{\pi (D^4 - d^4)}{64}, \quad d = D - 2 s",
            r"m = \frac{\pi}{4} \left[ (D^2 - d^2) \rho_t + d^2 \rho \right] + m_x",
            r"f_1 = \frac{\pi}{2 L^2} \sqrt{\frac{E I}{m}}",
            r"L_{max} = \sqrt{\frac{\pi}{2 f_w} \sqrt{\frac{E I}{m}}}",
            r"y = \frac{5\, m g L^4}{384\, E I}",
            r"\sigma_b = \frac{m g L^2 D}{16\, I}",
        ],
    },
    "mechanical/F-5104": {
        "group": "hydraulic-lines",
        "slug": "f-5104-hose-pressure-rating",
        "featured_case": "F-5104-V1",
        "guidance": (
            "Use this to choose the pressure class of a hose, or to see whether a hose may stay in a system whose "
            "pressure was raised. Peaks come from valves that shut and loads that hit a stop: see "
            "mechanical/F-8201. The bore is in mechanical/F-5002."
        ),
        "formulas_latex": [
            r"p_{max} = \max(p_w, p_s)",
            r"p_n = \frac{p_{max}}{k_T}",
            r"p_{Bn} = k_B\, p_n",
            r"x = \frac{p_n}{p_N}, \quad p_a = k_T\, p_N",
            r"k = \frac{k_T\, p_B}{p_{max}}, \quad p_B = k_B\, p_N \ \text{(if not given)}",
        ],
    },
    "mechanical/F-5106": {
        "group": "hydraulic-lines",
        "slug": "f-5106-hose-assembly-length",
        "featured_case": "F-5106-V1",
        "guidance": (
            "Use this to order a hose for a corner or a moving loop. Take the straight ends from the data sheet "
            "of the fittings, with the free length the maker asks for behind them. For a loop that follows a "
            "moving part, enter the travel. Choose the bend radius well above the smallest one of the hose."
        ),
        "formulas_latex": [
            r"L_B = \frac{\pi\, R\, \theta}{180^\circ}",
            r"L_0 = l_1 + l_2 + L_B + T",
            r"L_H = L_0\, (1 + z)",
        ],
    },
    "mechanical/F-5107": {
        "group": "hydraulic-lines",
        "slug": "f-5107-hose-length-change",
        "featured_case": "F-5107-V1",
        "guidance": (
            "Use this for the length of a hose between two fixed fittings before you order it. A hose cut to the "
            "exact distance pulls on its fittings when it gets shorter under pressure. For a hose that follows a "
            "moving part use mechanical/F-5109."
        ),
        "formulas_latex": [
            r"L_{min} = \frac{a}{1 - \varepsilon_1}",
            r"L_1 = (1 - \varepsilon_1)\, L_h, \quad L_2 = (1 + \varepsilon_2)\, L_h",
            r"\Delta L = L_h - a",
            r"\frac{\sin \beta}{\beta} = \frac{a}{L}",
            r"h = \frac{L (1 - \cos \beta)}{2 \beta}",
        ],
    },
    "mechanical/F-5108": {
        "group": "hydraulic-lines",
        "slug": "f-5108-hose-fitting-loss",
        "featured_case": "F-5108-V1",
        "guidance": (
            "Use this for short hoses with a high flow, such as between a pump and its first valve. If the ends "
            "take most of the loss, a hose one size larger helps far more than a shorter one. Quick couplings are "
            "in mechanical/F-5205."
        ),
        "formulas_latex": [
            r"v = \frac{4 Q}{\pi d^2}, \quad v_i = \frac{4 Q}{\pi d_i^2}",
            r"f = \frac{64}{Re} \ (Re \le 2300), \quad f = \frac{0.316}{Re^{0.25}} \ (Re > 2300)",
            r"\Delta p_h = f\, \frac{L}{d} \cdot \frac{\rho v^2}{2}",
            r"m = \frac{d_i^2}{d^2}, \quad K = 0.5\, (1 - m) + (1 - m)^2",
            r"\Delta p_e = n \left( K + K_e + f_i \frac{l_i}{d_i} \right) \frac{\rho v_i^2}{2}",
            r"\Delta p = \Delta p_h + \Delta p_e, \quad x_e = \frac{\Delta p_e}{\Delta p}",
            r"L_e = L\, \frac{\Delta p_e}{\Delta p_h}, \quad P = \Delta p\, Q, \quad x = \frac{\Delta p}{\Delta p_a}",
        ],
    },
    "mechanical/F-5109": {
        "group": "hydraulic-lines",
        "slug": "f-5109-hose-volumetric-expansion",
        "featured_case": "F-5109-V1",
        "guidance": (
            "Use this when a drive with long hoses feels soft or a pressure builds up too slowly. The data sheet "
            "gives the expansion in mL per metre at a stated pressure. Put the effective modulus into "
            "mechanical/F-8102 or mechanical/F-8301, or enter the length of stiff pipe there."
        ),
        "formulas_latex": [
            r"V = \frac{\pi}{4}\, d^2\, l",
            r"K_S = \frac{p_V\, V}{c_V\, l}",
            r"\frac{1}{K_e} = \frac{1}{K} + \frac{1}{K_S}",
            r"\Delta V = \frac{V\, p}{K_e}, \quad \Delta V_S = \frac{V\, p}{K_S}",
            r"f_K = \frac{K}{K_e}, \quad l_e = l\, f_K",
        ],
    },
    "mechanical/F-5112": {
        "group": "hydraulic-lines",
        "slug": "f-5112-hose-burst-reaction",
        "featured_case": "F-5112-V1",
        "guidance": (
            "Use this to choose a whip restraint or to see why a hose behind an accumulator is far more dangerous "
            "than one behind a pump: the pump alone gives only a slow stream, the accumulator a jet with up to "
            "twice the pressure force. Fit line rupture valves where people work."
        ),
        "formulas_latex": [
            r"A = \frac{\pi}{4}\, d^2, \quad F_p = p\, A",
            r"v_1 = \sqrt{\frac{2\, p}{\rho\, (1 + \zeta)}}, \quad Q_1 = A\, v_1, \quad F_1 = \rho\, A\, v_1^2",
            r"v_2 = \frac{Q_P}{A}, \quad F_2 = \rho\, A\, v_2^2",
            r"v_0 = \sqrt{\frac{2\, p}{\rho}}, \quad Q_0 = C_d\, \frac{\pi}{4}\, d_0^2\, v_0, \quad F_0 = \rho\, Q_0\, v_0",
            r"F_{max} = \max(F_p,\, F_1), \quad S_R = \frac{F_R}{F_{max}}",
        ],
    },
    "mechanical/F-5205": {
        "group": "hydraulic-lines",
        "slug": "f-5205-quick-coupling-loss",
        "featured_case": "F-5205-V1",
        "guidance": (
            "Use this for attachments and test hoses: a coupling chosen by the thread of the hose is often the "
            "narrowest place of the whole circuit. Hoses and fittings are in mechanical/F-5003."
        ),
        "formulas_latex": [
            r"\Delta p_1 = \Delta p_N \left( \frac{Q}{Q_N} \right)^2 \frac{\rho}{\rho_N}",
            r"\Delta p = z\, \Delta p_1, \quad P = \Delta p\, Q",
            r"Q_1 = \frac{Q_N}{\sqrt{\Delta p_N}}",
            r"Q_{max} = Q \sqrt{\frac{\Delta p_a}{\Delta p}}, \quad Q_n = Q_N \sqrt{\frac{\Delta p}{\Delta p_a}}",
            r"v = \frac{4 Q}{\pi d^2}",
        ],
    },
    "mechanical/F-6001": {
        "group": "fluid-power-basics",
        "slug": "f-6001-gas-change-of-state",
        "featured_case": "F-6001-V1",
        "guidance": (
            "Use this for the gas side of an accumulator, a closed air cylinder or a bottle that warms up in the "
            "sun. Take the exponent 1 when the change lasts minutes and 1.4 when it lasts seconds. For the oil "
            "volume of an accumulator use mechanical/F-6101, and for its precharge mechanical/F-6005."
        ),
        "formulas_latex": [
            r"\frac{p_1\, V_1}{T_1} = \frac{p_2\, V_2}{T_2}",
            r"p_2 = p_1 \left( \frac{V_1}{V_2} \right)^n, \quad T_2 = T_1 \left( \frac{V_1}{V_2} \right)^{n - 1}",
            r"W = \frac{p_1\, V_1 - p_2\, V_2}{n - 1} \ (n \ne 1), \quad p_1\, V_1 \ln \frac{V_2}{V_1} \ (n = 1)",
            r"r = \frac{V_1}{V_2}",
        ],
    },
    "mechanical/F-6002": {
        "group": "hydraulic-accumulators",
        "slug": "f-6002-nitrogen-adiabatic-exponent",
        "featured_case": "F-6002-V1",
        "guidance": (
            "Use this when a formula or a program asks for the exponent n of an accumulator that empties fast. At "
            "20 °C and 300 bar it lies well above the 1.4 of the tables. To get the oil volume itself without an "
            "exponent use mechanical/F-6003."
        ),
        "formulas_latex": [
            r"p = p(v, T)",
            r"c_v = \frac{5 R}{2} + \frac{6 C_0}{T^3 v} - \frac{3 c}{\gamma\, T^3} \left( 2 - 2 w - \frac{\gamma w}{v^2} \right), \quad w = e^{-\gamma / v^2}",
            r"c_p = c_v - T\, \frac{(\partial p / \partial T)_v^2}{(\partial p / \partial v)_T}",
            r"\gamma_c = \frac{c_p}{c_v}",
            r"\kappa = -\frac{v}{p} \left( \frac{\partial p}{\partial v} \right)_T \gamma_c",
            r"s(v_2, T_2) = s(v_1, T_1)",
            r"n = \frac{\ln (p_2 / p_1)}{\ln (v_1 / v_2)}",
        ],
    },
    "mechanical/F-6003": {
        "group": "hydraulic-accumulators",
        "slug": "f-6003-nitrogen-real-gas",
        "featured_case": "F-6003-V1",
        "guidance": (
            "Use this above about 200 bar, where the ideal gas law promises more oil than the accumulator gives. "
            "The error is largest for a fast discharge at high pressure. For lower pressures mechanical/F-6101 is "
            "enough."
        ),
        "formulas_latex": [
            r"p = \frac{R T}{v} + \frac{B_0 R T - A_0 - C_0 / T^2}{v^2} + \frac{b R T - a}{v^3} + \frac{a \alpha}{v^6} + \frac{c \left( 1 + \gamma / v^2 \right)}{v^3 T^2}\, e^{-\gamma / v^2}",
            r"v_0 = v(p_0, T_0), \quad v_2 = v(p_2, T_2), \quad w = e^{-\gamma / v^2}",
            r"\text{slow:} \ T_1 = T_2, \quad \text{fast:} \ s(v_1, T_1) = s(v_2, T_2)",
            r"s = \frac{5 R \ln T}{2} + R \ln v - \frac{B_0 R + 2 C_0 / T^3}{v} - \frac{b R}{2 v^2} + \frac{c \left( 2 - 2 w - \gamma w / v^2 \right)}{\gamma\, T^3}",
            r"v_1 = v(p_1, T_1), \quad V_1 = V_0\, \frac{v_1}{v_0}, \quad V_2 = V_0\, \frac{v_2}{v_0}",
            r"\Delta V = V_1 - V_2, \quad C_g = \frac{\Delta V}{\Delta V_i}",
            r"\Delta V_i = V_0\, \frac{p_0}{p_2}\, \frac{T_2}{T_0} \left[ \left( \frac{p_2}{p_1} \right)^{1/n} - 1 \right]",
            r"m = \frac{M V_0}{v_0}, \quad \rho_2 = \frac{M}{v_2}, \quad Z = \frac{p\, v}{R\, T}",
        ],
    },
    "mechanical/F-6004": {
        "group": "hydraulic-accumulators",
        "slug": "f-6004-accumulator-precharge",
        "featured_case": "F-6004-V1",
        "guidance": (
            "Use this as the first step when you choose an accumulator. The precharge holds at the working "
            "temperature; mechanical/F-6005 gives the pressure to fill at another temperature. Then work out the "
            "size with mechanical/F-6101 or mechanical/F-6102. If the pressure ratio is too large for a bladder, "
            "take a piston accumulator."
        ),
        "formulas_latex": [
            r"p_0 = 0.9\, p_w \quad \text{(energy storage)}",
            r"p_0 = (0.6 \ldots 0.9)\, p_w \quad \text{(shock absorption)}",
            r"p_0 = (0.6 \ldots 0.8)\, p_w \quad \text{(pulsation damping)}",
            r"r = \frac{p_2}{p_0}, \quad p_{0r} = \frac{p_2}{r_{all}}",
        ],
    },
    "mechanical/F-6005": {
        "group": "hydraulic-accumulators",
        "slug": "f-6005-accumulator-precharge-temperature",
        "featured_case": "F-6005-V1",
        "guidance": (
            "Use this to fill an accumulator in the workshop so that the precharge is right at the working "
            "temperature, or to see what is left of it in the cold. Give gauge pressures. Use the temperature of "
            "the gas, which follows the shell and the oil after a while. Then size the accumulator with "
            "mechanical/F-6102 at the working temperature."
        ),
        "formulas_latex": [
            r"k_T = \frac{T_1 + 273.15}{T_0 + 273.15}",
            r"p_{0T} = (p_0 + p_{atm})\, k_T - p_{atm}",
            r"\Delta p = p_{0T} - p_0",
            r"\Delta p_{10} = 10\,\text{K} \cdot \frac{p_0 + p_{atm}}{T_0 + 273.15}",
        ],
    },
    "mechanical/F-6101": {
        "group": "hydraulic-accumulators",
        "slug": "f-6101-accumulator-usable-volume",
        "featured_case": "F-6101-V1",
        "guidance": (
            "Use this to check how much oil an accumulator you have gives between two pressures. All pressures "
            "are gauge pressures; the atmosphere is added inside. Use n = 1.4 for a discharge of seconds and n = "
            "1 for one of many minutes. To find the size for a wanted volume use mechanical/F-6102."
        ),
        "formulas_latex": [
            r"\Delta V = V_0 \left[ \left( \frac{p_0}{p_1} \right)^{1/n} - \left( \frac{p_0}{p_2} \right)^{1/n} \right] \quad \text{(absolute pressures)}",
            r"\Delta V_{iso} = V_0 \left( \frac{p_0}{p_1} - \frac{p_0}{p_2} \right)",
            r"k_V = \frac{\Delta V}{V_0}",
            r"V_{oil} = V_0 \left[ 1 - \left( \frac{p_0}{p_2} \right)^{1/n} \right]",
        ],
    },
    "mechanical/F-6102": {
        "group": "hydraulic-accumulators",
        "slug": "f-6102-accumulator-size",
        "featured_case": "F-6102-V1",
        "guidance": (
            "Use this to choose an accumulator that covers a short peak in the flow or holds a pressure. Set the "
            "precharge near 0.9 × the lowest working pressure for a bladder, at the working temperature. Take the "
            "next larger size of the maker and check it with mechanical/F-6101."
        ),
        "formulas_latex": [
            r"V_0 = \frac{\Delta V}{\left( \dfrac{p_0}{p_1} \right)^{1/n} - \left( \dfrac{p_0}{p_2} \right)^{1/n}} \quad \text{(absolute pressures)}",
            r"V_{0,iso} = \frac{\Delta V}{p_0 / p_1 - p_0 / p_2}",
            r"k_V = \frac{\Delta V}{V_0}",
        ],
    },
    "mechanical/F-6103": {
        "group": "hydraulic-accumulators",
        "slug": "f-6103-emergency-accumulator",
        "featured_case": "F-6103-V1",
        "guidance": (
            "Use this for emergency lowering, blow-out preventers, fast clamps and starters. The oil from a fast "
            "discharge is much less than a slow test of the same accumulator shows. If the gas gets very cold, "
            "check the temperature limit of the bladder. For equal speed both ways use mechanical/F-6102."
        ),
        "formulas_latex": [
            r"x = \frac{p_0 + p_{atm}}{p_2 + p_{atm}} \left[ \left( \frac{p_2 + p_{atm}}{p_1 + p_{atm}} \right)^{1/n} - 1 \right]",
            r"V_0 = \frac{V_n}{x}, \quad \Delta V = x\, V_0",
            r"V_2 = V_0\, \frac{p_0 + p_{atm}}{p_2 + p_{atm}}",
            r"E = \frac{(p_2 + p_{atm})\, V_2}{n - 1} \left[ 1 - \left( \frac{p_1 + p_{atm}}{p_2 + p_{atm}} \right)^{(n-1)/n} \right] - p_{atm}\, \Delta V",
            r"T_1 = T_2 \left( \frac{p_1 + p_{atm}}{p_2 + p_{atm}} \right)^{(n-1)/n}",
            r"\Delta V_T = V_0 \left( \frac{p_0 + p_{atm}}{p_1 + p_{atm}} - \frac{p_0 + p_{atm}}{p_2 + p_{atm}} \right), \quad x_f = \frac{\Delta V}{\Delta V_T}",
            r"Q_m = \frac{\Delta V}{t}, \quad P_m = \frac{E}{t}",
        ],
    },
    "mechanical/F-6107": {
        "group": "hydraulic-accumulators",
        "slug": "f-6107-thermal-expansion-accumulator",
        "featured_case": "F-6107-V1",
        "guidance": (
            "Use this for a line between two shut valves that stands in the sun or runs next to a heater. The "
            "pressure without an accumulator shows how fast it becomes dangerous. A low precharge makes the "
            "accumulator larger: set it just below the pressure of the cold line."
        ),
        "formulas_latex": [
            r"\Delta V = V\, (\beta - 3\, \alpha)\, (T_2 - T_1)",
            r"x_V = \left( \frac{p_0 + p_{atm}}{p_1 + p_{atm}} \right)^{1/n} - \left( \frac{p_0 + p_{atm}}{p_2 + p_{atm}} \right)^{1/n}",
            r"V_0 = \frac{\Delta V}{x_V}",
            r"p_x = p_1 + K\, (\beta - 3\, \alpha)\, (T_2 - T_1)",
        ],
    },
    "mechanical/F-6108": {
        "group": "hydraulic-accumulators",
        "slug": "f-6108-pulsation-damper",
        "featured_case": "F-6108-V1",
        "guidance": (
            "Use this for plunger, metering and high-pressure water pumps. Fit the damper right at the pump with "
            "a short, wide connection. A suction line needs one too, and there the pulsation must stay small "
            "enough to keep the pump filled. More cylinders make a much smaller damper: three are better than "
            "four."
        ),
        "formulas_latex": [
            r"\Delta V = m_u\, q",
            r"V_0 = \frac{\Delta V}{\left( \frac{\Phi}{1 - x} \right)^{1/n} - \left( \frac{\Phi}{1 + x} \right)^{1/n}}",
            r"p_0 = \Phi\, (p_m + p_{atm}) - p_{atm}",
            r"p_1 = (1 - x)(p_m + p_{atm}) - p_{atm}, \quad p_2 = (1 + x)(p_m + p_{atm}) - p_{atm}",
        ],
    },
    "mechanical/F-6109": {
        "group": "hydraulic-accumulators",
        "slug": "f-6109-shock-absorber-accumulator",
        "featured_case": "F-6109-V1",
        "guidance": (
            "Use this when a valve at the end of a long line shuts fast. First see with mechanical/F-8201 how "
            "high the peak would be without an accumulator. Put the accumulator as close to the valve as you can. "
            "Take the size with the supply pressure, unless the pump is cut off at the same moment."
        ),
        "formulas_latex": [
            r"A = \frac{\pi}{4}\, d^2, \quad v = \frac{Q}{A}, \quad m = \rho\, A\, l",
            r"E = \frac{m\, v^2}{2}",
            r"r = \frac{p_2 + p_{atm}}{p_1 + p_{atm}}",
            r"w = \frac{r^{(n-1)/n} - 1}{n - 1}",
            r"V_1 = \frac{E}{(p_1 + p_{atm}) \left[ w - \left( 1 - r^{-1/n} \right) \right]}",
            r"V_0 = V_1 \left( \frac{p_1 + p_{atm}}{p_0 + p_{atm}} \right)^{1/n}",
            r"V_E = \frac{E}{(p_1 + p_{atm})\, w} \left( \frac{p_1 + p_{atm}}{p_0 + p_{atm}} \right)^{1/n}",
            r"\Delta V = V_1 \left( 1 - r^{-1/n} \right)",
        ],
    },
    "mechanical/F-6111": {
        "group": "hydraulic-accumulators",
        "slug": "f-6111-accumulator-discharge-time",
        "featured_case": "F-6111-V1",
        "guidance": (
            "Use this when an accumulator must empty quickly, for an emergency stroke or a press, or safely "
            "before work on the system. A small drain valve can take minutes. The oil volume alone is in "
            "mechanical/F-6101."
        ),
        "formulas_latex": [
            r"V(p) = V_0 \left( \frac{p_0 + p_{atm}}{p + p_{atm}} \right)^{1/n}",
            r"\Delta V = V(p_1) - V(p_2)",
            r"Q(p) = Q_N \sqrt{\frac{p - p_b}{\Delta p_N}}, \quad Q_1 = Q(p_1), \quad Q_2 = Q(p_2)",
            r"t = \int_{p_1}^{p_2} \frac{V(p)}{n\, (p + p_{atm})\, Q(p)}\, dp",
            r"Q_m = \frac{\Delta V}{t}, \quad t_L = \frac{\Delta V}{Q_P}",
            r"Q_{Nw} = Q_N\, \frac{t}{t_w}",
        ],
    },
    "mechanical/F-6112": {
        "group": "hydraulic-accumulators",
        "slug": "f-6112-pump-cut-in-cycle",
        "featured_case": "F-6112-V1",
        "guidance": (
            "Use this for clamping units and brake circuits, where a small pump keeps an accumulator full. If the "
            "pump switches too often, widen the pressure band or take a larger accumulator. The highest rate "
            "occurs when the demand is half of the pump flow, so size for that if the demand varies."
        ),
        "formulas_latex": [
            r"\Delta V = V_0 \left[ \left( \frac{p_0 + p_{atm}}{p_1 + p_{atm}} \right)^{1/n} - \left( \frac{p_0 + p_{atm}}{p_2 + p_{atm}} \right)^{1/n} \right]",
            r"t_1 = \frac{\Delta V}{Q_P - Q_D}, \quad t_2 = \frac{\Delta V}{Q_D}",
            r"t = t_1 + t_2, \quad z_h = \frac{1}{t}, \quad x_t = \frac{Q_D}{Q_P}",
            r"z_{max} = \frac{Q_P}{4\, \Delta V}",
            r"V_a = V_0\, \frac{Q_P}{4\, \Delta V\, z_a}",
        ],
    },
    "mechanical/F-6113": {
        "group": "hydraulic-accumulators",
        "slug": "f-6113-hydropneumatic-suspension",
        "featured_case": "F-6113-V1",
        "guidance": (
            "Use this for a cab or axle suspension or to soften the boom of a loader. A larger gas volume makes "
            "the spring softer, a higher precharge leaves less oil in the accumulator. Work it out for the empty "
            "and the loaded machine, because the stiffness changes with the load."
        ),
        "formulas_latex": [
            r"A = \frac{\pi}{4}\, D^2",
            r"p_s = \frac{m\, g}{A}",
            r"V_s = V_0\, \frac{p_0 + p_{atm}}{p_s + p_{atm}}",
            r"c = \frac{n\, (p_s + p_{atm})\, A^2}{V_s}",
            r"f = \frac{1}{2 \pi} \sqrt{\frac{c}{m}}",
            r"p_b = (p_s + p_{atm}) \left( \frac{V_s}{V_s - A\, s} \right)^n - p_{atm}, \quad F_b = p_b\, A",
            r"s_r = \frac{V_0 - V_s}{A}",
        ],
    },
    "mechanical/F-6114": {
        "group": "hydraulic-accumulators",
        "slug": "f-6114-accumulator-gas-bottles",
        "featured_case": "F-6114-V1",
        "guidance": (
            "Use this when much oil is wanted over a small change of pressure, as in presses, tensioners and "
            "heave compensation. Bottles cost less than accumulators, but the accumulator must still hold all the "
            "oil. Without bottles use mechanical/F-6101."
        ),
        "formulas_latex": [
            r"V_G = V_A + z\, V_B",
            r"y = \left( \frac{p_0}{p_1} \right)^{1/n} - \left( \frac{p_0}{p_2} \right)^{1/n}, \quad h = 1 - \left( \frac{p_0}{p_2} \right)^{1/n}",
            r"\Delta V = y\, V_G, \quad \Delta V_A = y\, V_A",
            r"V_f = h\, V_G \le x_f V_A, \quad x_2 = \frac{V_f}{V_A}",
            r"V_{Bmax} = \frac{x_f V_A}{h} - V_A",
            r"V_{Bs} = \frac{\Delta V_s}{y} - V_A, \quad V_{As} = \frac{h\, \Delta V_s}{y\, x_f}",
        ],
    },
    "mechanical/F-6115": {
        "group": "hydraulic-accumulators",
        "slug": "f-6115-pressure-compensator",
        "featured_case": "F-6115-V1",
        "guidance": (
            "Use this for the bladder, bellows or spring-loaded piston that keeps an oil-filled housing at the "
            "pressure of the sea, and for sealed reservoirs on land. Think of storage on deck in the sun and in "
            "the cold, not only of the work at depth. An accumulator in a closed line is in mechanical/F-6107."
        ),
        "formulas_latex": [
            r"\beta_n = \beta - 3 \alpha_G",
            r"V_w = V \beta_n (t_2 - t_0), \quad V_k = V \beta_n (t_0 - t_1)",
            r"V_p = \frac{V\, p_u}{K}",
            r"V_x = V_a\, \frac{p_u}{p_u + p_{atm}}",
            r"V_K = (V_w + V_k + V_p + V_x + V_z + V_l)(1 + x_r)",
            r"x_V = \frac{V_K}{V}, \quad x_0 = 1 - \frac{V_w (1 + x_r)}{V_K}",
        ],
    },
    "mechanical/F-6116": {
        "group": "hydraulic-accumulators",
        "slug": "f-6116-accumulator-discharge-flow",
        "featured_case": "F-6116-V1",
        "guidance": (
            "Use this after the volume of the accumulator is fixed by mechanical/F-6101: short strokes ask for "
            "more flow than one accumulator of that volume may give. Several smaller ones side by side then do "
            "better than a large one."
        ),
        "formulas_latex": [
            r"Q_1 = Q \quad \text{or} \quad Q_1 = k\, \frac{\Delta V}{t}",
            r"Q_z = \frac{Q_1}{z}, \quad x = \frac{Q_z}{Q_a}",
            r"v_p = \frac{4 Q_z}{\pi D^2}, \quad Q_p = \frac{\pi D^2}{4}\, v_a",
            r"v = \frac{4 Q_z}{\pi d^2}, \quad \Delta p_1 = K \frac{\rho v^2}{2}",
            r"z_n \ge \max \left( \frac{Q_1}{Q_a},\ \frac{Q_1}{Q_p} \right)",
        ],
    },
    "mechanical/F-6117": {
        "group": "hydraulic-accumulators",
        "slug": "f-6117-weight-spring-accumulator",
        "featured_case": "F-6117-V1",
        "guidance": (
            "Use a weight where the pressure must stay the same to the last drop, as in old presses and test "
            "stands, and a spring for small volumes at low pressure, as in gearboxes. For the same energy a gas- "
            "charged accumulator is much smaller: see mechanical/F-6101."
        ),
        "formulas_latex": [
            r"A = \frac{\pi}{4}\, D^2, \quad V = A\, s",
            r"p_1 = p_2 = \frac{m\, g}{A} \quad \text{(weight)}",
            r"p_1 = \frac{F_0}{A}, \quad p_2 = \frac{F_0 + c\, s}{A} \quad \text{(spring)}",
            r"E = V\, \frac{p_1 + p_2}{2}",
            r"t = \frac{V}{Q}, \quad P = \frac{E}{t}",
        ],
    },
    "mechanical/F-7002": {
        "group": "hydraulic-system-sizing",
        "slug": "f-7002-hydraulic-reservoir-volume",
        "featured_case": "F-7002-V1",
        "guidance": (
            "Use this for the first size of a tank and for the marks of the highest and lowest oil level. Choose "
            "the minutes by the kind of system: more for fire-resistant fluids and for dirt and air to settle. "
            "Then check with mechanical/F-7105 whether the tank stays cool enough."
        ),
        "formulas_latex": [
            r"V_{max} = Q\, t_v",
            r"V_T = V_{max}\, (1 + x_a)",
            r"V_r = z\, \frac{\pi}{4}\, d^2 H",
            r"\Delta V = V_r + V_x, \quad V_{min} = V_{max} - \Delta V",
            r"\Delta h = \frac{\Delta V}{A_t}",
        ],
    },
    "mechanical/F-7003": {
        "group": "hydraulic-system-sizing",
        "slug": "f-7003-reservoir-dwell-time",
        "featured_case": "F-7003-V1",
        "guidance": (
            "Use this when the oil foams or the pump is noisy. Warm, thin oil lets bubbles go much faster than "
            "cold oil. A shallow, wide tank is better than a tall one, and a sloping screen helps small bubbles "
            "to join. Choose the size of the tank with mechanical/F-7002."
        ),
        "formulas_latex": [
            r"t = \frac{x_V\, V}{Q}, \quad z_h = \frac{Q}{V}",
            r"w = \frac{\rho\, g\, d^2}{18\, \mu}, \quad Re = \frac{\rho\, w\, d}{\mu}",
            r"t_B = \frac{h}{w}, \quad S_t = \frac{t}{t_B}",
            r"d_{min} = \sqrt{\frac{18\, \mu\, h}{\rho\, g\, t}}",
            r"V_n = \frac{V}{S_t}",
        ],
    },
    "mechanical/F-7005": {
        "group": "hydraulic-system-sizing",
        "slug": "f-7005-reservoir-level-swing",
        "featured_case": "F-7005-V1",
        "guidance": (
            "Use this to place the level switches and the suction pipe: the lowest level must still cover the "
            "suction pipe, and the highest must stay below the lid. Large single-rod cylinders and discharged "
            "accumulators move far more oil than heat does. Choose the size of the tank with mechanical/F-7002."
        ),
        "formulas_latex": [
            r"V_R = z\, \frac{\pi}{4}\, d^2\, s, \quad V_T = \beta\, V\, \Delta T",
            r"\Delta V = V_R + V_T + V_S",
            r"\Delta h = \frac{\Delta V}{l\, b}, \quad \Delta h_R = \frac{V_R}{l\, b}, \quad \Delta h_T = \frac{V_T}{l\, b}",
            r"A_n = \frac{\Delta V}{\Delta h_{all}}",
            r"Q_B = \frac{V_R}{t}",
        ],
    },
    "mechanical/F-7007": {
        "group": "hydraulic-system-sizing",
        "slug": "f-7007-reservoir-wall",
        "featured_case": "F-7007-V1",
        "guidance": (
            "Use this for the side walls of a welded tank and for the distance of its stiffeners. Halving the "
            "length of a long panel helps much more than a slightly thicker plate. Check the leak test with air "
            "too: a few hundred mbar load a tank far more than the oil does."
        ),
        "formulas_latex": [
            r"q(y) = p_L + \rho\, g\, (h_0 + y), \quad p_u = q(b)",
            r"D = \frac{E\, t^3}{12\, (1 - \nu^2)}",
            r"\frac{\partial^4 w}{\partial x^4} + 2\, \frac{\partial^4 w}{\partial x^2 \partial y^2} + \frac{\partial^4 w}{\partial y^4} = \frac{q}{D}, \quad w = M = 0 \ \text{at the edges}",
            r"M_x = -D \left( \frac{\partial^2 w}{\partial x^2} + \nu\, \frac{\partial^2 w}{\partial y^2} \right), \quad M_y = -D \left( \frac{\partial^2 w}{\partial y^2} + \nu\, \frac{\partial^2 w}{\partial x^2} \right)",
            r"\sigma_b = \frac{6\, \max(M_x, M_y)}{t^2}",
            r"t_{\sigma} = t \sqrt{\frac{\sigma_b}{\sigma_{all}}}, \quad t_w = t \sqrt[3]{\frac{w}{w_{all}}}",
            r"F = \left[ p_L + \rho\, g \left( h_0 + \frac{b}{2} \right) \right] a\, b",
        ],
    },
    "mechanical/F-7008": {
        "group": "hydraulic-system-sizing",
        "slug": "f-7008-pressurized-reservoir",
        "featured_case": "F-7008-V1",
        "guidance": (
            "Use this for mobile and aircraft-like systems where the pump needs a pressure at its inlet. Set the "
            "start pressure at a known level, warm and with the cylinders in one position. The level itself is in "
            "mechanical/F-7005, the pressure the pump sees in mechanical/F-2007."
        ),
        "formulas_latex": [
            r"p_u + p_{atm} = (p_0 + p_{atm}) \left( \frac{V_0}{V_0 + \Delta V_a} \right)^n",
            r"p_o + p_{atm} = (p_0 + p_{atm}) \left( \frac{V_0}{V_0 - \Delta V_e} \right)^n",
            r"V_n \ge \frac{\Delta V_a}{\left( \frac{p_0 + p_{atm}}{p_{min} + p_{atm}} \right)^{1/n} - 1}",
            r"V_n \ge \frac{\Delta V_e}{1 - \left( \frac{p_0 + p_{atm}}{p_{max} + p_{atm}} \right)^{1/n}}",
            r"p_{0,n} + p_{atm} = (p_{min} + p_{atm}) \left( \frac{V_0 + \Delta V_a}{V_0} \right)^n",
        ],
    },
    "mechanical/F-7101": {
        "group": "hydraulic-heat-balance",
        "slug": "f-7101-hydraulic-system-heat",
        "featured_case": "F-7101-V1",
        "guidance": (
            "Use this for the heat load of a power pack before choosing a cooler. Give averages over the working "
            "cycle: the share of the oil that runs over the relief valve counts most. Leave a share out when it "
            "does not apply. Take the result to mechanical/F-7105 for the oil temperature and the cooler."
        ),
        "formulas_latex": [
            r"P_{in} = \frac{p\, Q}{\eta_p}, \quad P_p = P_{in} - p\, Q",
            r"P_r = x_r\, p\, Q",
            r"P_l = x_l\, (1 - x_r)\, p\, Q",
            r"P_a = (1 - \eta_a)(p\, Q - P_r - P_l)",
            r"P_h = P_p + P_r + P_l + P_a",
            r"P_u = P_{in} - P_h, \quad \eta_s = \frac{P_u}{P_{in}}",
        ],
    },
    "mechanical/F-7103": {
        "group": "hydraulic-heat-balance",
        "slug": "f-7103-oil-temperature-rise-throttling",
        "featured_case": "F-7103-V1",
        "guidance": (
            "Use this to see how hot the oil gets when it runs over a relief valve, a throttle or a leak. Give "
            "the inlet temperature for the temperature behind the valve and the flow for the heat. It is the rise "
            "of one pass; when the same oil comes round again, the tank and the cooler decide."
        ),
        "formulas_latex": [
            r"\Delta T = \frac{\Delta p}{\rho\, c}",
            r"\Delta T_{100} = \frac{100\,\text{bar}}{\rho\, c}",
            r"T_2 = T_1 + \Delta T",
            r"P_v = Q\, \Delta p",
        ],
    },
    "mechanical/F-7105": {
        "group": "hydraulic-heat-balance",
        "slug": "f-7105-hydraulic-oil-temperature",
        "featured_case": "F-7105-V1",
        "guidance": (
            "Use this to see whether the tank alone keeps the oil cool. The heat comes from mechanical/F-7101. "
            "Give the highest oil temperature you accept to get the cooler power, and the oil volume to see how "
            "fast the oil warms up. The heat transfer coefficient is only a rough value: try the low and the high "
            "end of the range."
        ),
        "formulas_latex": [
            r"T_s = T_a + \frac{P_h - P_c}{U\, A}",
            r"P_t = U\, A\, (T_{max} - T_a), \quad P_k = P_h - P_t",
            r"A_k = \frac{P_h}{U\, (T_{max} - T_a)}",
            r"\tau = \frac{\rho\, c\, V}{U\, A}",
            r"T_t = T_s - (T_s - T_a)\, e^{-t/\tau}",
        ],
    },
    "mechanical/F-7202": {
        "group": "hydraulic-heat-balance",
        "slug": "f-7202-air-oil-cooler",
        "featured_case": "F-7202-V1",
        "guidance": (
            "Use this to pick an air-oil cooler: work out the kW per degree, then look for a cooler whose curve "
            "lies above it at your oil flow. Take the air temperature at the cooler on the hottest day, not that "
            "of the hall. The heat comes from mechanical/F-7101 and the share of the tank from mechanical/F-7105."
        ),
        "formulas_latex": [
            r"\Delta T = T_o - T_a",
            r"P_n = \frac{P (1 + x_r)}{\Delta T}",
            r"\Delta T_o = \frac{P}{\rho\, c\, Q}",
            r"P_c = P_s\, \Delta T, \quad x_P = \frac{P_s}{P_n}",
            r"T_s = T_a + \frac{P}{P_s}",
            r"T_{amax} = T_o - \frac{P}{P_s}",
        ],
    },
    "mechanical/F-7204": {
        "group": "hydraulic-heat-balance",
        "slug": "f-7204-water-oil-cooler",
        "featured_case": "F-7204-V1",
        "guidance": (
            "Use this for a first size of a water-cooled plate or tube cooler and to see what more water would "
            "bring. When the water outlet comes close to the oil temperature the surface grows without end. For "
            "air as the coolant use mechanical/F-7202."
        ),
        "formulas_latex": [
            r"C_o = \rho\, c\, Q_o, \quad C_w = \rho_w\, c_w\, Q_w",
            r"T_2 = T_1 - \frac{P}{C_o}, \quad t_2 = t_1 + \frac{P}{C_w}",
            r"\text{counterflow:} \ \delta_1 = T_1 - t_2, \ \delta_2 = T_2 - t_1",
            r"\text{parallel flow:} \ \delta_1 = T_1 - t_1, \ \delta_2 = T_2 - t_2",
            r"\Delta T_m = F\, \frac{\delta_1 - \delta_2}{\ln (\delta_1 / \delta_2)}",
            r"A = \frac{P (1 + x_r)}{k\, \Delta T_m}, \quad kA = \frac{P}{\Delta T_m}",
            r"P_s = \frac{P}{T_1 - t_1}, \quad \varepsilon = \frac{P}{\min(C_o, C_w) (T_1 - t_1)}",
        ],
    },
    "mechanical/F-7206": {
        "group": "hydraulic-heat-balance",
        "slug": "f-7206-offline-cooling-loop",
        "featured_case": "F-7206-V1",
        "guidance": (
            "Use this for a cooler with its own pump, which works at any load of the main pumps. Check it for the "
            "hottest day. If the settled temperature is too high, a larger cooler helps; more flow alone helps "
            "only as far as the data sheet of the cooler shows it."
        ),
        "formulas_latex": [
            r"T_1 = T_a + \frac{P_H}{k_C}",
            r"\Delta T_C = \frac{P_H}{\rho\, c\, Q}, \quad T_2 = T_1 - \Delta T_C",
            r"\varepsilon = \frac{k_C}{\rho\, c\, Q}",
            r"k_n = \frac{P_H}{T_{max} - T_a}, \quad Q_{min} = \frac{k_n}{\rho\, c}",
            r"z_h = \frac{Q}{V}",
        ],
    },
    "mechanical/F-7207": {
        "group": "hydraulic-heat-balance",
        "slug": "f-7207-hydraulic-tank-heater",
        "featured_case": "F-7207-V1",
        "guidance": (
            "Use this for a machine that starts in a cold hall or outdoors. Give the time you can wait, or the "
            "power of a heater you have. Keep the surface load low: a small, hot element burns the oil. Add the "
            "heat the tank loses meanwhile when it stands in the cold; mechanical/F-7105 describes that loss."
        ),
        "formulas_latex": [
            r"E = \rho\, c\, V\, (T_2 - T_1)",
            r"P = \frac{E}{t} + P_v",
            r"t = \frac{E}{P - P_v}",
            r"A_h = \frac{P}{q}",
        ],
    },
    "mechanical/F-7208": {
        "group": "hydraulic-heat-balance",
        "slug": "f-7208-heater-surface-load",
        "featured_case": "F-7208-V1",
        "guidance": (
            "Use this before a water heater is put into an oil tank: its rods carry far too much power for oil. "
            "More length, more rods or less power bring the surface load down. The power for the warm-up is in "
            "mechanical/F-7207."
        ),
        "formulas_latex": [
            r"A = z\, \pi\, d\, l",
            r"q = \frac{P}{A}, \quad x_q = \frac{q}{q_{all}}",
            r"P_{max} = q_{all}\, A",
            r"l_n = \frac{P}{z\, \pi\, d\, q_{all}}",
            r"T_w = T_o + \frac{q}{h}",
        ],
    },
    "mechanical/F-8001": {
        "group": "hydraulic-system-sizing",
        "slug": "f-8001-cylinder-load-force",
        "featured_case": "F-8001-V1",
        "guidance": (
            "Use this first when you size a cylinder. Work out the start with static friction and acceleration, "
            "and the steady move. A negative force means the load runs ahead of the cylinder and has to be held "
            "back. Then size the cylinder with mechanical/F-3006, or a pneumatic one with mechanical/F-9102."
        ),
        "formulas_latex": [
            r"F_g = \pm\, m\, g \sin\theta \quad (+ \text{ up}, - \text{ down})",
            r"F_r = \mu\, m\, g \cos\theta",
            r"F_a = m\, a",
            r"F_s = F_g + F_r + F_e",
            r"F = F_s + F_a",
        ],
    },
    "mechanical/F-8002": {
        "group": "hydraulic-system-sizing",
        "slug": "f-8002-rotating-load",
        "featured_case": "F-8002-V1",
        "guidance": (
            "Use this for a slewing drive, a turntable or a drum that is started by a hydraulic motor. The start "
            "mostly needs more pressure than the steady turning. If it asks for too much, allow a longer time. To "
            "stop the load in the same time, the same torque acts the other way, less the friction."
        ),
        "formulas_latex": [
            r"\omega = 2 \pi\, n_L, \quad \alpha = \frac{\omega}{t_a}",
            r"T_a = J\, \alpha",
            r"T_r = T_L + T_f, \quad T_s = T_a + T_r",
            r"T_M = \frac{T_s}{i\, \eta_G}, \quad n_M = i\, n_L",
            r"\Delta p = \frac{2 \pi\, T}{V_g\, \eta_{hm}\, i\, \eta_G}",
            r"P_{max} = \frac{T_s\, \omega}{\eta_G}",
            r"E_k = \frac{J\, \omega^2}{2}, \quad z = \frac{n_L\, t_a}{2}",
        ],
    },
    "mechanical/F-8003": {
        "group": "hydraulic-system-sizing",
        "slug": "f-8003-work-cycle-power",
        "featured_case": "F-8003-V1",
        "guidance": (
            "Use this for a press, a lift or a clamping unit with a repeating cycle. List every phase with its "
            "flow and pressure, also the pauses. If the mean flow is far below the pump flow, an accumulator can "
            "make the pump smaller, see mechanical/F-6101. Then size the pump with mechanical/F-2005."
        ),
        "formulas_latex": [
            r"Q_p = (1 + x_l)\, \max(Q_i)",
            r"P_i = \frac{(1 + x_l)\, p_i\, Q_i}{\eta}, \quad P_{max} = \max(P_i)",
            r"P_{rms} = \sqrt{\frac{\sum P_i^2\, t_i}{t_c}}",
            r"P_m = \frac{\sum P_i\, t_i}{t_c}",
            r"Q_m = (1 + x_l)\, \frac{\sum Q_i\, t_i}{t_c}",
            r"t_c = \sum t_i, \quad V_z = \sum Q_i\, t_i",
        ],
    },
    "mechanical/F-8004": {
        "group": "hydraulic-system-sizing",
        "slug": "f-8004-cylinder-pump-pressure",
        "featured_case": "F-8004-V1",
        "guidance": (
            "Use this after you have chosen the cylinder. Take the load from mechanical/F-8001 and the line "
            "losses from mechanical/F-5003, for the return line with the flow from mechanical/F-3004. Work out "
            "extending and retracting. The result goes into the power of the pump, mechanical/F-2005."
        ),
        "formulas_latex": [
            r"A_1 = \frac{\pi}{4}\, D^2, \quad A_2 = \frac{\pi}{4} \left( D^2 - d^2 \right)",
            r"p_1 = \frac{F}{\eta\, A_1} + \Delta p_2\, \frac{A_2}{A_1} \quad \text{(extend)}",
            r"p_1 = \frac{F}{\eta\, A_2} + \Delta p_2\, \frac{A_1}{A_2} \quad \text{(retract)}",
            r"p_P = p_1 + \Delta p_1",
            r"p_{set} = k\, p_P",
            r"x_u = \frac{F}{A\, p_P}",
        ],
    },
    "mechanical/F-8005": {
        "group": "hydraulic-system-sizing",
        "slug": "f-8005-cylinder-load-cycle",
        "featured_case": "F-8005-V1",
        "guidance": (
            "Use this at the start of a design: the table shows at once whether one pump fits all phases. A small "
            "mean power against a large corner power points to two pumps, a variable pump or an accumulator. "
            "Compare them with mechanical/F-2016 and mechanical/F-6112."
        ),
        "formulas_latex": [
            r"A_1 = \frac{\pi D^2}{4}, \quad A_2 = \frac{\pi (D^2 - d^2)}{4}",
            r"s_i \ge 0: \ A = A_1, \ A_b = A_2; \quad s_i < 0: \ A = A_2, \ A_b = A_1",
            r"p_i = \max\left( 0,\, \frac{F_i / \eta_c + p_b A_b}{A} \right)",
            r"Q_i = \frac{A\, |s_i|}{t_i}, \quad V_i = A\, |s_i|",
            r"p_{max} = \max p_i, \quad Q_{max} = \max Q_i, \quad P_{max} = \max(p_i Q_i), \quad P_e = p_{max} Q_{max}",
            r"t_z = \sum t_i, \quad V_z = \sum V_i, \quad W = \sum p_i V_i",
            r"P_m = \frac{W}{t_z}, \quad Q_m = \frac{V_z}{t_z}, \quad x_e = \frac{P_m}{P_e}",
        ],
    },
    "mechanical/F-8006": {
        "group": "hydraulic-system-sizing",
        "slug": "f-8006-pressure-level-comparison",
        "featured_case": "F-8006-V1",
        "guidance": (
            "Use this at the start of a design, before pump and cylinder are chosen. A higher pressure makes "
            "everything smaller, but the drive gets softer in proportion and the gaps leak more. The spring of "
            "the oil and the natural frequency are worked out in mechanical/F-8301."
        ),
        "formulas_latex": [
            r"A = \frac{F}{x_p\, p}, \quad D = \sqrt{\frac{4 A}{\pi}}",
            r"Q = A v, \quad V = A s",
            r"d = \sqrt{\frac{4 Q}{\pi v_l}}",
            r"P = \frac{F v}{x_p}",
            r"k_D = \sqrt{\frac{p_1}{p_2}}, \quad k_Q = \frac{p_1}{p_2}",
            r"k_c = \frac{p_1}{p_2}, \quad k_f = \sqrt{\frac{p_1}{p_2}}, \quad k_L = \frac{p_2}{p_1}",
        ],
    },
    "mechanical/F-8008": {
        "group": "hydraulic-system-sizing",
        "slug": "f-8008-circuit-efficiency",
        "featured_case": "F-8008-V1",
        "guidance": (
            "Use this to compare circuits before buying: the two circuit losses show whether a load-sensing or a "
            "speed-controlled pump would pay. The heat into the oil is the starting point for the cooler in "
            "mechanical/F-7105."
        ),
        "formulas_latex": [
            r"\eta_C = \frac{p_L\, Q_L}{p_P\, Q_P}, \quad \eta = \eta_E\, \eta_P\, \eta_C\, \eta_A",
            r"P_1 = \frac{p_P\, Q_P}{\eta_P\, \eta_E}, \quad P_L = \eta\, P_1",
            r"P_{VP} = p_P\, Q_P \left( \frac{1}{\eta_P} - 1 \right)",
            r"P_{Vp} = (p_P - p_L)\, Q_L",
            r"P_{VQ} = p_P\, (Q_P - Q_L)",
            r"P_{VA} = p_L\, Q_L\, (1 - \eta_A)",
            r"P_H = P_{VP} + P_{Vp} + P_{VQ} + P_{VA}",
        ],
    },
    "mechanical/F-8101": {
        "group": "hydraulic-dynamics",
        "slug": "f-8101-pressure-holding-leakage",
        "featured_case": "F-8101-V1",
        "guidance": (
            "Use this for clamping, pressing and testing with the pump switched off. Get the leakage from the "
            "data sheet of the valve or from mechanical/F-1406 for a spool. A few cubic centimetres a minute "
            "already take the pressure off a small volume, so use a seat valve, or an accumulator sized with "
            "mechanical/F-6102, when the pressure must hold."
        ),
        "formulas_latex": [
            r"r_0 = \frac{K\, Q_l}{V}",
            r"\tau = \frac{p_0}{r_0}",
            r"p = p_0\, e^{-t/\tau} \ \text{(laminar)}, \quad p_0 \left( 1 - \frac{t}{\tau} \right) \ \text{(constant)}",
            r"t_h = \tau \ln \frac{p_0}{p_{min}} \ \text{(laminar)}, \quad \tau \left( 1 - \frac{p_{min}}{p_0} \right) \ \text{(constant)}",
            r"\Delta p = p_0 - p",
        ],
    },
    "mechanical/F-8102": {
        "group": "hydraulic-dynamics",
        "slug": "f-8102-pressure-build-up",
        "featured_case": "F-8102-V1",
        "guidance": (
            "Use this for the dead time of a press or of a long hose line before the force builds up. Count all "
            "the oil that comes under pressure. Use the effective bulk modulus: air and hoses make it much lower "
            "than that of the oil alone, see mechanical/F-1204 and mechanical/F-1205."
        ),
        "formulas_latex": [
            r"\Delta V = \frac{V\, \Delta p}{K}",
            r"t = \frac{\Delta V}{Q - Q_l}",
            r"Q = \frac{\Delta V}{t_w} + Q_l",
            r"r_p = \frac{\Delta p}{t}",
        ],
    },
    "mechanical/F-8103": {
        "group": "hydraulic-dynamics",
        "slug": "f-8103-oil-decompression",
        "featured_case": "F-8103-V1",
        "guidance": (
            "Use this for presses, clamps and large cylinders that bang when the valve opens for the return. Let "
            "the oil out through a small orifice first. Choose an orifice whose first flow the return line can "
            "take. The pressure build-up in the same volume is in mechanical/F-8102."
        ),
        "formulas_latex": [
            r"\Delta V = \frac{V\, (p_1 - p_2)}{K}",
            r"E = \frac{V\, p_1^2}{2\, K}",
            r"t = \frac{2\, V}{K\, C_d\, A} \sqrt{\frac{\rho}{2}} \left( \sqrt{p_1} - \sqrt{p_2} \right)",
            r"A = \frac{\pi}{4}\, d^2",
            r"Q_1 = C_d\, A \sqrt{\frac{2\, p_1}{\rho}}, \quad Q_m = \frac{\Delta V}{t}",
        ],
    },
    "mechanical/F-8105": {
        "group": "hydraulic-dynamics",
        "slug": "f-8105-synchronising-error",
        "featured_case": "F-8105-V1",
        "guidance": (
            "Use this to decide whether a flow divider is good enough or the lift needs position control. The "
            "part from the divider dominates for long strokes; let the cylinders run against a stop on every "
            "cycle so that the error does not add up. The pressure peaks of a gear flow divider are in "
            "mechanical/F-2210."
        ),
        "formulas_latex": [
            r"A = \frac{\pi}{4} (D^2 - d^2), \quad t = \frac{A\, s}{Q\, (1 + \varepsilon)}",
            r"\Delta s_1 = \frac{2\, \varepsilon\, s}{1 + \varepsilon}",
            r"\Delta s_2 = \frac{\Delta Q_L\, t}{A}",
            r"\Delta s_3 = \frac{(A\, s + V_L)\, \Delta p}{K\, A}",
            r"\Delta s = \Delta s_1 + \Delta s_2 + \Delta s_3, \quad x_s = \frac{\Delta s}{s}",
            r"\gamma = \arctan \frac{\Delta s}{b}, \quad f_s = \frac{\Delta s}{\Delta s_{all}}",
        ],
    },
    "mechanical/F-8106": {
        "group": "hydraulic-cylinders",
        "slug": "f-8106-cylinders-in-series",
        "featured_case": "F-8106-V1",
        "guidance": (
            "Use this when two cylinders have to move together without a flow divider. The first cylinder feeds "
            "the second from its rod side, so its ring area must equal the piston area of the second. The pump "
            "has to lift both loads, which needs a higher pressure than two cylinders side by side."
        ),
        "formulas_latex": [
            r"A_1 = \frac{\pi}{4}\, D_1^2, \quad A_2 = \frac{\pi}{4}\, D_2^2",
            r"A_{r1} = A_1 - \frac{\pi}{4}\, d_1^2, \quad A_{r2} = A_2 - \frac{\pi}{4}\, d_2^2",
            r"p_2 = \frac{F_2 + p_3\, A_{r2}}{A_2}",
            r"p_1 = \frac{F_1 + p_2\, A_{r1}}{A_1}",
            r"r_v = \frac{A_{r1}}{A_2}, \quad v_1 = \frac{Q}{A_1}, \quad v_2 = r_v\, v_1",
            r"D_{2s} = \sqrt{D_1^2 - d_1^2}",
            r"\Delta s = s\, (r_v - 1)",
        ],
    },
    "mechanical/F-8107": {
        "group": "hydraulic-dynamics",
        "slug": "f-8107-speed-droop",
        "featured_case": "F-8107-V1",
        "guidance": (
            "Use this for closed-loop drives and presses whose speed must hold when the load comes on. Add up the "
            "leakage of all parts at one pressure. If the loss is too large, take a larger area or displacement: "
            "the stiffness grows with its square, while a larger pump flow only lowers the share."
        ),
        "formulas_latex": [
            r"C = \frac{Q_{L1}}{p_{L1}}",
            r"p = \frac{F}{A} \quad \text{or} \quad p = \frac{2 \pi\, T}{V_M}",
            r"Q_L = C\, p, \quad x_v = \frac{Q_L}{Q_P}, \quad p_{st} = \frac{Q_P}{C}",
            r"v = \frac{Q_P - Q_L}{A}, \quad v_0 = \frac{Q_P}{A}",
            r"n = \frac{Q_P - Q_L}{V_M}, \quad n_0 = \frac{Q_P}{V_M}",
            r"k_v = \frac{A^2}{C}, \quad k_n = \frac{V_M^2}{2 \pi\, C}",
        ],
    },
    "mechanical/F-8109": {
        "group": "hydraulic-system-sizing",
        "slug": "f-8109-supply-system-efficiency",
        "featured_case": "F-8109-V1",
        "guidance": (
            "Use this early, when the kind of pump is still open. Enter the consumers of one working phase and "
            "repeat it for the others. Load sensing pays when the flow changes a lot and the loads are alike; "
            "with one heavy and many light loads it helps little."
        ),
        "formulas_latex": [
            r"Q = \sum Q_i, \quad P_L = \sum p_i\, Q_i",
            r"P_1 = \frac{p_S\, Q_P}{\eta_P}",
            r"P_2 = \frac{p_S\, Q}{\eta_P}",
            r"p_{LS} = \min\left( \max(p_i) + \Delta p_{LS},\, p_S \right), \quad P_3 = \frac{p_{LS}\, Q}{\eta_P}",
            r"\eta_k = \frac{P_L}{P_k}, \quad \Delta P = P_1 - P_3",
        ],
    },
    "mechanical/F-8111": {
        "group": "hydraulic-dynamics",
        "slug": "f-8111-pump-controlled-cylinder",
        "featured_case": "F-8111-V1",
        "guidance": (
            "Use this for compact drives with a speed-controlled pump and no valve. The charge circuit or an "
            "accumulator must take the oil of the rod, and the speed jumps where the load changes the loaded "
            "side. Run both directions and the largest and the smallest load."
        ),
        "formulas_latex": [
            r"A_1 = \frac{\pi D^2}{4}, \quad A_2 = \frac{\pi (D^2 - d^2)}{4}, \quad A_K = A_1 - A_2",
            r"F_w = p_L\, A_K",
            r"F \ge F_w: \ p_1 = \frac{F + p_L\, A_2}{A_1}, \quad p_2 = p_L, \quad Q = A_1\, v, \quad r_v = \frac{A_1}{A_2}",
            r"F < F_w: \ p_2 = \frac{p_L\, A_1 - F}{A_2}, \quad p_1 = p_L, \quad Q = A_2\, v, \quad r_v = \frac{A_2}{A_1}",
            r"Q_K = A_K\, v, \quad V_K = A_K\, s",
            r"P = \pm (p_h - p_L)\, Q",
        ],
    },
    "mechanical/F-8112": {
        "group": "hydraulic-system-sizing",
        "slug": "f-8112-press-prefill",
        "featured_case": "F-8112-V1",
        "guidance": (
            "Use this for presses whose ram falls or is pulled down quickly by side cylinders. Place the tank "
            "above the ram and keep the filling line short and wide. Before the ram goes up again the pressure "
            "must be let down first: see mechanical/F-8103."
        ),
        "formulas_latex": [
            r"A = \frac{\pi D^2}{4}, \quad Q_K = A\, v, \quad Q_F = Q_K - Q_P",
            r"\Delta p = \Delta p_N \left( \frac{Q_F}{Q_N} \right)^2",
            r"p_K = p_T + \rho\, g\, h - \Delta p",
            r"Q_{Nw} = Q_F \sqrt{\frac{\Delta p_N}{p_T + \rho\, g\, h + p_V}}",
            r"v_{max} = \frac{1}{A} \left( Q_N \sqrt{\frac{p_T + \rho\, g\, h + p_V}{\Delta p_N}} + Q_P \right)",
            r"F_V = -p_K\, A, \quad v_P = \frac{Q_P}{A}, \quad p = \frac{F}{A}",
        ],
    },
    "mechanical/F-8201": {
        "group": "hydraulic-dynamics",
        "slug": "f-8201-valve-closing-surge",
        "featured_case": "F-8201-V1",
        "guidance": (
            "Use this for a long pressure or return line in which a valve closes fast. The length runs back to "
            "the next place that holds the pressure, such as an accumulator or the tank. Use the effective bulk "
            "modulus with the hose, which makes the surge smaller. If a moving mass pushes the oil, use "
            "mechanical/F-8203."
        ),
        "formulas_latex": [
            r"v = \frac{4\, Q}{\pi\, d^2}",
            r"c = \sqrt{\frac{K}{\rho}}",
            r"t_r = \frac{2\, L}{c}",
            r"\Delta p_J = \rho\, c\, v",
            r"\Delta p = \Delta p_J \ (t_c \le t_r), \quad \Delta p_J\, \frac{t_r}{t_c} \ (t_c > t_r)",
            r"p_{max} = p_0 + \Delta p",
        ],
    },
    "mechanical/F-8203": {
        "group": "hydraulic-dynamics",
        "slug": "f-8203-stopping-pressure-peak",
        "featured_case": "F-8203-V1",
        "guidance": (
            "Use this to see whether a directional valve may close at once on a moving load. Take the oil volume "
            "between piston and valve at the position where the load is stopped: the smaller it is, the higher "
            "the peak. Give the allowable pressure to get the speed that is still safe. A valve that closes "
            "slowly, a brake valve or a cushion (mechanical/F-3301) lowers the peak."
        ),
        "formulas_latex": [
            r"E_k = \frac{m\, v^2}{2} = \frac{V\, \Delta p^2}{2\, K}",
            r"\Delta p = v \sqrt{\frac{K\, m}{V}}",
            r"p_{max} = p_0 + \Delta p",
            r"v_{all} = v\, \frac{p_{all} - p_0}{\Delta p}",
            r"s = \frac{V\, \Delta p}{K\, A}",
            r"t = \frac{\pi}{2\, A} \sqrt{\frac{m\, V}{K}}",
        ],
    },
    "mechanical/F-8204": {
        "group": "hydraulic-dynamics",
        "slug": "f-8204-overrunning-load",
        "featured_case": "F-8204-V1",
        "guidance": (
            "Use this for lowering movements and for loads that swing over their highest point. If the cylinder "
            "runs ahead, throttle the oil that leaves it, not the oil that enters. A counterbalance valve does "
            "this by itself: set it with mechanical/F-4108."
        ),
        "formulas_latex": [
            r"\text{extend: } A_e = \frac{\pi D^2}{4}, \quad A_a = \frac{\pi (D^2 - d^2)}{4}",
            r"v_P = \frac{Q_P}{A_e}, \quad Q_a = Q_P\, \frac{A_a}{A_e}",
            r"p_a = p_T + \Delta p_N \left( \frac{Q_a}{Q_N} \right)^2, \quad p_e = \frac{p_a\, A_a - F}{A_e}, \quad v = v_P",
            r"p_e < 0: \ p_e = 0, \quad p_a = \frac{F}{A_a}, \quad v = \frac{Q_N}{A_a} \sqrt{\frac{p_a - p_T}{\Delta p_N}}, \quad Q_f = A_e\, v - Q_P",
            r"Q_{Nw} = Q_a \sqrt{\frac{\Delta p_N}{(p_w\, A_e + F) / A_a - p_T}}",
        ],
    },
    "mechanical/F-8205": {
        "group": "fluid-power-basics",
        "slug": "f-8205-air-bubble-compression",
        "featured_case": "F-8205-V1",
        "guidance": (
            "Use this to explain black oil and charred seals. The remedy is less air in the oil, not a lower "
            "temperature: bleed the cylinder, seal the suction line and give the oil time in the tank, see "
            "mechanical/F-7003."
        ),
        "formulas_latex": [
            r"r_p = \frac{p_2 + p_{atm}}{p_1 + p_{atm}}",
            r"T_2 = T_1\, r_p^{(n - 1)/n}",
            r"x_V = r_p^{-1/n}, \quad x_d = x_V^{1/3}",
            r"p_Z + p_{atm} = (p_1 + p_{atm}) \left( \frac{T_Z}{T_1} \right)^{n/(n - 1)}",
        ],
    },
    "mechanical/F-8301": {
        "group": "hydraulic-dynamics",
        "slug": "f-8301-cylinder-natural-frequency",
        "featured_case": "F-8301-V1",
        "guidance": (
            "Use this for a servo axis or for a cylinder that shakes. The lowest value over the stroke counts. A "
            "larger bore, a shorter stroke, less mass and a valve right on the cylinder raise it. Makers of "
            "motion controllers advise a natural frequency of three to four times that of the wanted movement. "
            "Areas come from mechanical/F-3001."
        ),
        "formulas_latex": [
            r"V_1 = V_{L1} + A_1\, x, \quad V_2 = V_{L2} + A_2\, (H - x)",
            r"c = K \left( \frac{A_1^2}{V_1} + \frac{A_2^2}{V_2} \right)",
            r"x_{min} = \frac{A_1^{1.5} (V_{L2} + A_2 H) - A_2^{1.5}\, V_{L1}}{A_2^{1.5} A_1 + A_1^{1.5} A_2}, \quad 0 \le x_{min} \le H",
            r"\omega = \sqrt{\frac{c}{m}}, \quad f = \frac{\omega}{2 \pi}",
        ],
    },
    "mechanical/F-8303": {
        "group": "hydraulic-dynamics",
        "slug": "f-8303-hydraulic-motor-frequency",
        "featured_case": "F-8303-V1",
        "guidance": (
            "Use this for a slewing gear, a winch or a spindle that has to start and stop fast. Count the oil "
            "from the valve to the motor on one side; long hoses lower the frequency most. A gearbox reduces the "
            "inertia at the motor with the square of the ratio. For a cylinder use mechanical/F-8301."
        ),
        "formulas_latex": [
            r"J = J_m + \frac{J_L}{i^2}",
            r"c_t = \frac{2\, K}{V_0} \left( \frac{V_g}{2 \pi} \right)^2",
            r"\omega = \sqrt{\frac{c_t}{J}}, \quad f = \frac{\omega}{2 \pi}",
        ],
    },
    "mechanical/F-8306": {
        "group": "hydraulic-dynamics",
        "slug": "f-8306-position-loop-gain",
        "featured_case": "F-8306-V1",
        "guidance": (
            "Use this early in the design of a servo axis, to see whether the wanted accuracy is possible at all. "
            "Work out the natural frequency at the weakest position of the piston with mechanical/F-8301. If the "
            "errors are too large, make the drive stiffer: a thicker cylinder or shorter lines help more than a "
            "better controller."
        ),
        "formulas_latex": [
            r"K_c = 2\, \delta \cdot 2 \pi\, f_0",
            r"K_v = \min\left( \frac{K_c}{g},\, 2.39\, f_v \right)",
            r"T_v = \frac{1}{K_u}, \quad g_u = \frac{K_c}{K_u}",
            r"e_f = \frac{v}{K_u}",
            r"e_p = \frac{x_v\, v_{max}}{K_u}",
        ],
    },
    "mechanical/F-8307": {
        "group": "hydraulic-dynamics",
        "slug": "f-8307-shortest-ramp",
        "featured_case": "F-8307-V1",
        "guidance": (
            "Use this to choose the ramp in the axis controller. Take the lowest frequency, with the heaviest "
            "load and the piston near the middle: see mechanical/F-8301. If the ramp gets too long, a stiffer "
            "drive helps more than a stronger one."
        ),
        "formulas_latex": [
            r"\omega = 2 \pi f_0, \quad T_0 = \frac{1}{f_0}",
            r"t_{min} = \frac{2\, v}{\omega^2\, s_a}",
            r"a = \frac{v}{t_r}, \quad s_n = \frac{a}{\omega^2}",
            r"s_{max} = \frac{2\, a}{\omega^2}, \quad s_R = s_{max} \left| \sin \frac{\omega\, t_r}{2} \right|",
            r"t_b = \frac{1}{D\, \omega} \ln \frac{s_{max}}{s_a} \ge 0",
            r"s \ge v\, t_r: \ t_s = \frac{s}{v} + t_r + t_b; \quad s < v\, t_r: \ t_s = 2 \sqrt{\frac{s\, t_r}{v}} + t_b",
        ],
    },
    "mechanical/F-8308": {
        "group": "hydraulic-dynamics",
        "slug": "f-8308-load-position-error",
        "featured_case": "F-8308-V1",
        "guidance": (
            "Use this when a servo axis must hold its place against a steady force, as in presses and test rigs. "
            "The stiffness grows with the square of the piston area, so a larger cylinder helps more than a "
            "higher gain. The gain that stays stable follows from mechanical/F-8306."
        ),
        "formulas_latex": [
            r"p_L = \frac{F}{A}",
            r"Q_L = Q_{L1}\, \frac{p_L}{p_{L1}}, \quad v_d = \frac{Q_L}{A}",
            r"e_F = \frac{v_d}{K_v}",
            r"c_F = \frac{K_v\, A^2\, p_{L1}}{Q_{L1}}",
            r"K_{vn} = \frac{v_d}{e_{all}}, \quad Q_{Lz} = Q_{L1}\, \frac{e_{all}}{e_F}",
        ],
    },
    "mechanical/F-8309": {
        "group": "hydraulic-dynamics",
        "slug": "f-8309-combined-natural-frequency",
        "featured_case": "F-8309-V1",
        "guidance": (
            "Use this before the gain of a servo axis is set: a soft bracket or a light frame can pull the "
            "frequency far below that of the oil. If the share is small, stiffen the machine instead of buying a "
            "larger cylinder. The gain that stays stable follows from mechanical/F-8306."
        ),
        "formulas_latex": [
            r"\frac{1}{c_1} = \frac{1}{c_H} + \frac{1}{c_A}",
            r"f_H = \frac{1}{2 \pi} \sqrt{\frac{c_H}{m}}, \quad f_F = \frac{1}{2 \pi} \sqrt{\frac{c_F}{m_F}}",
            r"f_1 = \frac{1}{2 \pi} \sqrt{\frac{c_1}{m}} \quad \text{(without a frame)}",
            r"\omega^4 - \omega^2 \left[ \frac{c_1}{m} + \frac{c_1 + c_F}{m_F} \right] + \frac{c_1\, c_F}{m\, m_F} = 0 \quad \text{(with a frame)}",
            r"f_{1,2} = \frac{\omega_{1,2}}{2 \pi}, \quad x_f = \frac{f_1}{f_H}",
        ],
    },
    "mechanical/F-8401": {
        "group": "hydraulic-system-sizing",
        "slug": "f-8401-mttfd-from-b10d",
        "featured_case": "F-8401-V1",
        "guidance": (
            "Use this for valves, cylinders with sensors, contactors and other parts that wear with each "
            "operation. A value from 3 to 10 years is usually called low, from 10 to 30 medium and from 30 to 100 "
            "high. Fewer operations help as much as a better part."
        ),
        "formulas_latex": [
            r"n_{op} = \frac{d_a\, h_d \cdot 3600}{t_z}",
            r"B_d = B_{10d} \ \text{or} \ \frac{B_{10}}{x_d}",
            r"MTTF_d = \frac{B_d}{0.1\, n_{op}}",
            r"MTTF_c = \min(MTTF_d,\, 100\ \mathrm{a})",
            r"T_{10d} = \frac{B_d}{n_{op}}",
            r"\lambda_d = \frac{1}{MTTF_d \cdot 8760\ \mathrm{h}}",
        ],
    },
    "mechanical/F-8402": {
        "group": "hydraulic-system-sizing",
        "slug": "f-8402-weibull-life-test",
        "featured_case": "F-8402-V1",
        "guidance": (
            "Use this for the results of a life test on valves, cylinders, seals or hoses. Units that have not "
            "failed yet count as tested units. The B10 life can go into mechanical/F-8401, once a standard allows "
            "it for safety parts."
        ),
        "formulas_latex": [
            r"F_i = \frac{i - 0.3}{n + 0.4}, \quad t_1 \le t_2 \le \dots",
            r"x_i = \ln t_i, \quad y_i = \ln\left[ -\ln (1 - F_i) \right]",
            r"\beta = \frac{\sum (x_i - x_m)(y_i - y_m)}{\sum (x_i - x_m)^2}",
            r"\eta = \exp\left( x_m - \frac{y_m}{\beta} \right)",
            r"B_{10} = \eta\, (-\ln 0.9)^{1/\beta}, \quad B_{50} = \eta\, (\ln 2)^{1/\beta}",
            r"t_m = \eta\, \Gamma\left( 1 + \frac{1}{\beta} \right)",
            r"R_s = e^{-(t_s / \eta)^\beta}, \quad R^2 = \frac{\left[ \sum (x_i - x_m)(y_i - y_m) \right]^2}{\sum (x_i - x_m)^2 \sum (y_i - y_m)^2}",
        ],
    },
    "mechanical/F-9001": {
        "group": "compressed-air",
        "slug": "f-9001-free-air-flow",
        "featured_case": "F-9001-V1",
        "guidance": (
            "Use this to compare a compressor, which is rated in free air, with tools and valves, which are rated "
            "in litres ANR or normal litres. Enter the real pressure and temperature at the intake for a site at "
            "altitude or a hot room. For other reference states and for gases other than air use "
            "mechanical/P-401."
        ),
        "formulas_latex": [
            r"\frac{Q_a}{Q_b} = \frac{p_b}{p_a} \cdot \frac{T_a}{T_b}",
            r"\text{ANR: } 1\,\text{bar},\ 293.15\,\text{K}; \quad \text{normal: } 1.01325\,\text{bar},\ 273.15\,\text{K}",
            r"r = \frac{Q_{FAD}}{Q_p}",
        ],
    },
    "mechanical/F-9003": {
        "group": "compressed-air",
        "slug": "f-9003-pressure-dew-point",
        "featured_case": "F-9003-V1",
        "guidance": (
            "Use this to compare dryers, whose data sheets give a pressure dew point, with instruments that read "
            "the dew point of expanded air. The pipes must stay warmer than the pressure dew point. Below 0 °C "
            "ask whether a value means the dew point over water or the frost point over ice. The amount of water "
            "follows from mechanical/F-9004."
        ),
        "formulas_latex": [
            r"e_1 = 6.112\,\text{mbar} \cdot \exp \frac{17.62\, T_d}{243.12 + T_d}",
            r"e_2 = e_1\, \frac{p_2 + p_{atm}}{p_1 + p_{atm}}",
            r"T_{d2} = \frac{243.12\, x}{17.62 - x}, \quad x = \ln \frac{e_2}{6.112\,\text{mbar}}",
            r"T_{f2} = \frac{272.62\, x}{22.46 - x}",
            r"a = \frac{e_2\, M_w}{R\, T_{d2}} \quad (T_{d2} \text{ in kelvin})",
        ],
    },
    "mechanical/F-9004": {
        "group": "compressed-air",
        "slug": "f-9004-compressed-air-condensate",
        "featured_case": "F-9004-V1",
        "guidance": (
            "Use this to choose drains and an oil-water separator. Take a hot, humid summer day for the intake. "
            "Work out the aftercooler first and then the dryer with its dew point as the outlet temperature: the "
            "difference is the water the dryer takes out. What stays in the air falls out wherever a pipe is "
            "colder than the dew point."
        ),
        "formulas_latex": [
            r"e_s(T) = 6.112\,\text{mbar} \cdot \exp \frac{17.62\, T}{243.12 + T}",
            r"a_1 = \frac{\varphi\, e_s(T_1)\, M_w}{R\, T_1}",
            r"a_2 = \frac{\left( p_{atm} - \varphi\, e_s(T_1) \right) e_s(T_2)}{p + p_{atm} - e_s(T_2)} \cdot \frac{M_w}{R\, T_1} \le a_1",
            r"W_1 = Q\, a_1, \quad W_2 = Q\, a_2",
            r"W_c = Q\, (a_1 - a_2)",
            r"W_d = W_c\, h_d",
        ],
    },
    "mechanical/F-9006": {
        "group": "compressed-air",
        "slug": "f-9006-tank-filling-temperature",
        "featured_case": "F-9006-V1",
        "guidance": (
            "Use this to see why the pressure of a freshly filled tank falls without a leak, before a leak test "
            "with mechanical/F-9308. To end at a certain pressure when cold, fill a little higher. The filling "
            "time is in mechanical/F-9210."
        ),
        "formulas_latex": [
            r"P_i = p_i + p_{atm}",
            r"r_m = 1 + \left( \frac{P_2}{P_1} - 1 \right) \frac{T_1}{1.4\, T_s}, \quad T_2 = \frac{T_1\, P_2}{P_1\, r_m} \quad \text{(fill)}",
            r"T_2 = T_1 \left( \frac{P_2}{P_1} \right)^{0.4/1.4}, \quad r_m = \left( \frac{P_2}{P_1} \right)^{1/1.4} \quad \text{(empty)}",
            r"P_3 = \frac{P_2\, T_1}{T_2}, \quad \Delta p = P_3 - P_2",
            r"\Delta m = \left| r_m - 1 \right| \frac{P_1\, V\, M}{R\, T_1}",
        ],
    },
    "mechanical/F-9101": {
        "group": "pneumatics",
        "slug": "f-9101-pneumatic-cylinder-force",
        "featured_case": "F-9101-V1",
        "guidance": (
            "Use this to choose or check the bore of an air cylinder. Give the load and the kind of work: the "
            "load should stay well below the theoretical force, because the pressure in a moving air cylinder "
            "is lower than the supply. When the load is pulled, look at the pull side. For the air it uses go "
            "on to mechanical/F-9103."
        ),
        "formulas_latex": [
            r"F_1 = p\, \frac{\pi D^2}{4}",
            r"F_2 = p\, \frac{\pi (D^2 - d^2)}{4}",
            r"\eta_1 = \frac{F}{F_1}, \quad \eta_2 = \frac{F}{F_2}",
            r"F_{1,max} = \eta_{max} F_1, \quad F_{2,max} = \eta_{max} F_2",
        ],
    },
    "mechanical/F-9102": {
        "group": "pneumatics",
        "slug": "f-9102-pneumatic-cylinder-bore",
        "featured_case": "F-9102-V1",
        "guidance": (
            "Use this to choose a pneumatic cylinder. Take the force from mechanical/F-8001 and the lowest "
            "pressure at the machine. A load ratio of 0.5 leaves enough force for the speed. Then enter the next "
            "larger bore of the catalogue to see its load ratio, and get the air use from mechanical/F-9103."
        ),
        "formulas_latex": [
            r"F_{th} = \frac{F}{\eta_L}",
            r"D = \sqrt{\frac{4\, F_{th}}{\pi\, p} + d^2}, \quad d = 0 \ \text{when pushing}",
            r"F_c = p\, \frac{\pi}{4} \left( D_c^2 - d^2 \right)",
            r"\eta_c = \frac{F}{F_c}",
        ],
    },
    "mechanical/F-9103": {
        "group": "pneumatics",
        "slug": "f-9103-pneumatic-cylinder-air-consumption",
        "featured_case": "F-9103-V1",
        "guidance": (
            "Use this for the compressed air a cylinder uses at a cycle rate, as free air, to add up the load on "
            "a compressor or the cost of a machine. Give the length and inside diameter of the tubes as well: "
            "they are filled and vented on every stroke. The result is an average; the valve and the tubes have "
            "to pass the higher flow during the stroke."
        ),
        "formulas_latex": [
            r"V_s = (A_1 + A_2)\, L \quad \text{(single-acting: } A_1 L\text{)}",
            r"r = \frac{p + p_{atm}}{p_{atm}}",
            r"V_c = V_s\, r",
            r"V_t = 2\, \frac{\pi d_t^2}{4}\, l\, \frac{p}{p_{atm}} \quad \text{(single-acting: one tube)}",
            r"V = V_c + V_t",
            r"Q = V\, N\, z",
        ],
    },
    "mechanical/F-9104": {
        "group": "pneumatics",
        "slug": "f-9104-end-of-stroke-energy",
        "featured_case": "F-9104-V1",
        "guidance": (
            "Use this before you set the speed of a pneumatic cylinder. Take the speed at the end of the stroke: "
            "it is higher than stroke over time, because the cylinder has to speed up first. Compare the energy "
            "with the allowable one in the catalogue of the cylinder. For a shock absorber enter its stroke and "
            "the force of the cylinder too."
        ),
        "formulas_latex": [
            r"E_k = \frac{m\, v^2}{2}",
            r"E_f = (F_d + m\, g \sin\alpha)\, s",
            r"E = E_k + E_f",
            r"x_E = \frac{E}{E_{all}}",
            r"v_{all} = \sqrt{\frac{2\, (E_{all} - E_f)}{m}}",
        ],
    },
    "mechanical/F-9105": {
        "group": "pneumatics",
        "slug": "f-9105-gripper-force",
        "featured_case": "F-9105-V1",
        "guidance": (
            "Use this for a part that is held only by the friction of the fingers. For normal handling keep the "
            "safety factor of 4 and no acceleration; for a fast robot enter the acceleration as well. Take the "
            "force of the gripper at your pressure and gripping point from its curve. For suction cups use "
            "mechanical/F-9502."
        ),
        "formulas_latex": [
            r"F_s = m\, (g + a)",
            r"F = \frac{F_s\, S}{n\, \mu}",
            r"k_w = \frac{F}{m\, g}",
            r"S_a = S\, \frac{F_g}{F}",
        ],
    },
    "mechanical/F-9109": {
        "group": "pneumatics",
        "slug": "f-9109-rodless-guide-load",
        "featured_case": "F-9109-V1",
        "guidance": (
            "Use this to choose the size and the guide of a rodless cylinder or a slide table. When the sum is "
            "above 1, look at the largest part: moments from the offset fall when the load sits closer, those "
            "from the impact when the cylinder runs slower."
        ),
        "formulas_latex": [
            r"v_e = k_v\, v_a",
            r"F_E = k_F\, v_e\, m g",
            r"\text{horizontal:} \ M_{s1} = m g X, \quad M_{s2} = m g Y",
            r"\text{wall:} \ M_{s2} = m g Z, \quad M_{s3} = m g X",
            r"M_{e1} = \frac{F_E Z}{3}, \quad M_{e3} = \frac{F_E Y}{3}",
            r"\sum \alpha = \frac{m}{m_{max}} + \sum_i \frac{M_{si}}{M_i} + \sum_i \frac{M_{ei}}{M_{iE}}",
            r"m_a = \frac{m}{\sum \alpha}",
        ],
    },
    "mechanical/F-9110": {
        "group": "pneumatics",
        "slug": "f-9110-rotary-actuator",
        "featured_case": "F-9110-V1",
        "guidance": (
            "Use this for turntables, flaps and swivel units. With a large inertia the energy at the end stop, "
            "not the torque, decides the size. The energy falls with the square of the time, so a little more "
            "time helps a lot."
        ),
        "formulas_latex": [
            r"J = J_1 + m\, r^2",
            r"\omega = \frac{2 \theta}{t}, \quad \varepsilon = \frac{2 \theta}{t^2}",
            r"T_J = J\, \varepsilon",
            r"T = T_s + k_f\, T_f + k_a\, T_J",
            r"E = \frac{J\, \omega^2}{2}, \quad x_E = \frac{E}{E_{all}}",
            r"t_{min} = \theta \sqrt{\frac{2 J}{E_{all}}}, \quad x_T = \frac{T}{T_a}",
        ],
    },
    "mechanical/F-9111": {
        "group": "pneumatics",
        "slug": "f-9111-spring-return-cylinder",
        "featured_case": "F-9111-V1",
        "guidance": (
            "Use this for clamps, stops and ejectors with short strokes. Take preload and rate of the spring from "
            "the data sheet: makers often give the spring force at both ends, and the rate is their difference "
            "over the stroke. For double-acting cylinders use mechanical/F-9101."
        ),
        "formulas_latex": [
            r"A = \frac{\pi}{4}\, D^2 \ \text{(spring returns)}, \quad \frac{\pi}{4} \left( D^2 - d^2 \right) \ \text{(spring extends)}",
            r"F_p = p\, A\, \eta",
            r"F_2 = F_1 + c\, s",
            r"F_s = F_p - F_1, \quad F_e = F_p - F_2, \quad F_r = F_1",
            r"p_{min} = \frac{F_2 + F_L}{A\, \eta}",
            r"V_n = A\, s\, \frac{p + p_{atm}}{p_{atm}}, \quad Q_n = V_n\, z",
        ],
    },
    "mechanical/F-9113": {
        "group": "pneumatics",
        "slug": "f-9113-air-oil-cylinder",
        "featured_case": "F-9113-V1",
        "guidance": (
            "Use this for feeds that need an even speed from compressed air. Give the oil brake a good part of "
            "the force: when the load takes nearly all of it, the speed changes strongly with the load. The speed "
            "of a cylinder with a throttled exhaust is in mechanical/F-9215."
        ),
        "formulas_latex": [
            r"A = \frac{\pi (D^2 - d_1^2)}{4}, \quad A_b = \frac{\pi (D^2 - d_2^2)}{4}, \quad A_O = \frac{\pi (D_O^2 - d_O^2)}{4}",
            r"F_L = p\, A - p_b\, A_b",
            r"F_O = F_L - x_R\, p\, A - F, \quad p_O = \frac{F_O}{A_O}",
            r"v_1 = C_d\, \frac{A_D}{A_O} \sqrt{\frac{2 p_O}{\rho}}, \quad A_D = \frac{\pi d_D^2}{4} \ \text{or} \ A_w",
            r"A_w = \frac{v\, A_O}{C_d \sqrt{2 p_O / \rho}}, \quad d_w = \sqrt{\frac{4 A_w}{\pi}}",
            r"p_{O0} = \frac{F_O + F}{A_O}, \quad x_v = \sqrt{\frac{p_{O0}}{p_O}} - 1",
            r"Q_O = v_1\, A_O",
        ],
    },
    "mechanical/F-9114": {
        "group": "pneumatics",
        "slug": "f-9114-air-motor",
        "featured_case": "F-9114-V1",
        "guidance": (
            "Use this to choose an air motor for a mixer, winch or tool. Take a motor whose greatest power is "
            "above the need, and a gear that lets it run a little faster than half its free speed. Always check "
            "the least starting torque if the load is there from the start."
        ),
        "formulas_latex": [
            r"T_P = \frac{P_{max}}{2 \pi (n_0 / 2)}, \quad T_H = 2\, T_P",
            r"T = \frac{T_L}{i\, \eta_G}, \quad x_T = \frac{T}{T_H}",
            r"n = n_0 (1 - x_T), \quad n_L = \frac{n}{i}",
            r"P = 2 \pi n T, \quad x_P = \frac{P}{P_{max}}",
            r"i_o = \frac{T_L}{T_P\, \eta_G}",
            r"Q = Q_s + (Q_0 - Q_s) \frac{n}{n_0}, \quad q = \frac{Q}{P}",
        ],
    },
    "mechanical/F-9116": {
        "group": "pneumatics",
        "slug": "f-9116-pneumatic-muscle",
        "featured_case": "F-9116-V1",
        "guidance": (
            "Use this for a first choice of a pneumatic muscle. It pulls several times as hard as a cylinder of "
            "the same diameter, but only at the start; the force falls to nothing after a quarter to a third of its "
            "length. Final figures come from the curves of the maker."
        ),
        "formulas_latex": [
            r"D_{90} = \frac{d_0}{\sin\theta_0}, \quad b = \frac{L_0}{\cos\theta_0}",
            r"L = b \cos\theta, \quad D = D_{90} \sin\theta, \quad \varepsilon_1 = 1 - \frac{L}{L_0}, \quad s = L_0 - L",
            r"V = \frac{\pi (D - 2 t_w)^2 L}{4}",
            r"F = -p\, \frac{dV}{dL} = \frac{\pi p}{4} (D - 2 t_w) \left[ \frac{2 D_{90} \cos^2\theta}{\sin\theta} - (D - 2 t_w) \right]",
            r"t_w = 0: \ F = \frac{\pi D_{90}^2\, p}{4} (3 \cos^2\theta - 1)",
            r"F_0 = F(\theta_0), \quad F(\varepsilon_{max}) = 0",
            r"x_F = \frac{4 F}{\pi d_0^2\, p}",
        ],
    },
    "mechanical/F-9117": {
        "group": "pneumatics",
        "slug": "f-9117-pneumatic-spring-stiffness",
        "featured_case": "F-9117-V1",
        "guidance": (
            "Use this to see why a pneumatic axis is hard to stop between its ends: at 6 bar air is about a "
            "thousand times softer than oil. The stiffness is lowest near the middle. Higher pressure on both "
            "sides, a larger bore and short tubes help. The hydraulic counterpart is in mechanical/F-8301."
        ),
        "formulas_latex": [
            r"A_1 = \frac{\pi D^2}{4}, \quad A_2 = \frac{\pi (D^2 - d^2)}{4}",
            r"V_1 = A_1\, x + V_{01}, \quad V_2 = A_2\, (s - x) + V_{02}",
            r"c_1 = \frac{n\, (p_1 + p_{atm})\, A_1^2}{V_1}, \quad c_2 = \frac{n\, (p_2 + p_{atm})\, A_2^2}{V_2}, \quad c = c_1 + c_2",
            r"f_0 = \frac{1}{2 \pi} \sqrt{\frac{c}{m}}",
            r"\Delta x = \frac{\Delta F}{c}",
            r"F = p_1\, A_1 - p_2\, A_2",
        ],
    },
    "mechanical/F-9201": {
        "group": "compressed-air",
        "slug": "f-9201-pneumatic-valve-flow",
        "featured_case": "F-9201-V1",
        "guidance": (
            "Use this with the C and b of a data sheet to get the flow of a valve, or with a flow to find the C a "
            "valve needs. The flow a cylinder needs follows from mechanical/F-9103 and its stroke time. Below the "
            "critical outlet pressure a lower outlet pressure brings no more flow, only a higher inlet pressure "
            "does."
        ),
        "formulas_latex": [
            r"r = \frac{p_2 + p_{atm}}{p_1 + p_{atm}}",
            r"\psi = 1 \ (r \le b), \quad \psi = \left[ 1 - \left( \frac{r - b}{1 - b} \right)^2 \right]^m \ (r > b)",
            r"Q = C\, (p_1 + p_{atm}) \sqrt{\frac{293.15\,\text{K}}{T}}\; \psi",
            r"Q_{max} = C\, (p_1 + p_{atm}) \sqrt{\frac{293.15\,\text{K}}{T}}",
            r"p_{2,cr} = b\, (p_1 + p_{atm}) - p_{atm}",
        ],
    },
    "mechanical/F-9202": {
        "group": "compressed-air",
        "slug": "f-9202-pneumatic-flow-coefficients",
        "featured_case": "F-9202-V1",
        "guidance": (
            "Use this to compare valves of makers that print different coefficients. Go on with C and b in "
            "mechanical/F-9201, which gives the flow at any pair of pressures. With a small pressure drop two "
            "valves of the same Cv behave alike; near the largest flow they do not."
        ),
        "formulas_latex": [
            r"S = 5\, C",
            r"K_v = 3.6\, C \sqrt{\frac{2 \rho_0}{\rho_w (1 - b)}}",
            r"C_v = 1.1561\, K_v",
            r"Q_n = 60\, C \cdot 7\, \sqrt{1 - \left( \frac{6/7 - b}{1 - b} \right)^2}",
            r"Q_{max} = 60\, C \cdot 7",
            r"k_S = \frac{S}{C_v}",
        ],
    },
    "mechanical/F-9204": {
        "group": "compressed-air",
        "slug": "f-9204-air-leak-cost",
        "featured_case": "F-9204-V1",
        "guidance": (
            "Use this to show what a leak costs before repairing it, or to turn a list of leaks into a yearly "
            "sum. Take the hours the network is under pressure, not only the working hours. The specific power of "
            "your compressor is on its data sheet; the default is a usual value. A price in any currency gives "
            "the cost in that currency."
        ),
        "formulas_latex": [
            r"r = \max \left( \frac{p_{atm}}{p + p_{atm}},\ 0.5283 \right)",
            r"\psi = \sqrt{\frac{2 \kappa}{\kappa - 1} \left( r^{2/\kappa} - r^{(\kappa + 1)/\kappa} \right)}, \quad \kappa = 1.4",
            r"Q = z\, C_d\, \frac{\pi d^2}{4}\, \frac{p + p_{atm}}{p_{atm}}\, \psi \sqrt{R_a T}",
            r"P = e\, Q",
            r"E = P\, t",
            r"C_a = k\, E",
        ],
    },
    "mechanical/F-9205": {
        "group": "compressed-air",
        "slug": "f-9205-cylinder-valve-size",
        "featured_case": "F-9205-V1",
        "guidance": (
            "Use this to choose a directional valve for the stroke time you need. A small pressure drop keeps the "
            "force, a large one allows a smaller valve; about 1 bar is a common start. Compare C with the data "
            "sheet and leave some room for tubes and fittings. The flow of a valve you already have follows from "
            "mechanical/F-9201."
        ),
        "formulas_latex": [
            r"v = \frac{H}{t}",
            r"p_2 = p + p_{atm} - \Delta p",
            r"Q = A\, v\, \frac{p_2}{1\,\text{bar}}, \quad A = \frac{\pi}{4} \left( D^2 - d^2 \right), \quad d = 0 \ \text{when pushing}",
            r"r = \frac{p_2}{p + p_{atm}}",
            r"\psi = 1 \ (r \le b), \quad \sqrt{1 - \left( \frac{r - b}{1 - b} \right)^2} \ (r > b)",
            r"C = \frac{Q}{(p + p_{atm})\, \psi}",
        ],
    },
    "mechanical/F-9206": {
        "group": "compressed-air",
        "slug": "f-9206-combined-sonic-conductance",
        "featured_case": "F-9206-V1",
        "guidance": (
            "Use this when a valve that is large enough on paper still fills the cylinder too slowly: fittings, "
            "tubing and the silencer are in the same path. Enter all parts in the direction of the flow. The "
            "result goes into mechanical/F-9201 or mechanical/F-9210 like the data of a single part."
        ),
        "formulas_latex": [
            r"q = C_i\, p_i \sqrt{1 - \left( \frac{r_i - b_i}{1 - b_i} \right)^2}, \quad r_i = \frac{p_{i+1}}{p_i}",
            r"p_{i+1} = p_i \left[ b_i + (1 - b_i) \sqrt{1 - \left( \frac{q}{C_i\, p_i} \right)^2} \right] \quad \text{(series)}",
            r"C = \frac{q_{max}}{p_1}, \quad b = \frac{p_{out}}{p_1} \ \text{at}\ q_{max} \quad \text{(series)}",
            r"C = \sum C_i, \quad b = 1 - \left( \frac{C}{\sum C_i / \sqrt{1 - b_i}} \right)^2 \quad \text{(parallel)}",
            r"Q = q \sqrt{\frac{293.15\,\text{K}}{T}}",
        ],
    },
    "mechanical/F-9208": {
        "group": "compressed-air",
        "slug": "f-9208-air-tube-conductance",
        "featured_case": "F-9208-V1",
        "guidance": (
            "Use this to see how much a long or thin tube takes from a valve. Combine the result with the valve "
            "and the fittings in mechanical/F-9206, then size the valve with mechanical/F-9205."
        ),
        "formulas_latex": [
            r"k = 2.35 \cdot 10^{-3}\, d^{-0.31} \ \text{(plastic)}, \quad k = 3.61 \cdot 10^{-3}\, d^{-0.31} \ \text{(steel)}",
            r"C = \frac{\pi d^2}{2 \cdot 10^3 \sqrt{k \frac{L}{d} + 1}}",
            r"b = 4.8 \cdot 10^2\, \frac{C}{d^2}",
            r"Q = C\, p_1 \sqrt{\frac{293.15}{T}} \quad \left( \frac{p_2}{p_1} \le b \right)",
            r"Q = C\, p_1 \sqrt{\frac{293.15}{T}} \left[ 1 - \left( \frac{p_2 / p_1 - b}{1 - b} \right)^2 \right]^m, \quad m = 0.58 - 0.1\, b",
            r"L_{max} = \left[ \left( \frac{C_0}{C_w} \right)^2 - 1 \right] \frac{d}{k}, \quad C_0 = \frac{\pi d^2}{2 \cdot 10^3}",
        ],
    },
    "mechanical/F-9209": {
        "group": "compressed-air",
        "slug": "f-9209-blow-nozzle",
        "featured_case": "F-9209-V1",
        "guidance": (
            "Use this to size a blow-off station or to see what an open tube costs. Measure the pressure right at "
            "the nozzle: a long thin hose takes much of it. Halving the time that the nozzle blows saves as much "
            "air as halving its area. The yearly cost follows from mechanical/F-9307."
        ),
        "formulas_latex": [
            r"p_s = p + p_{atm}",
            r"p_e = \max(0.528\, p_s,\, p_{atm})",
            r"T_e = T \left( \frac{p_e}{p_s} \right)^{0.4/1.4}",
            r"v_e = \sqrt{7\, R\, (T - T_e)}",
            r"A = z\, C_d\, \frac{\pi}{4}\, d^2, \quad q_m = \frac{A\, p_e\, v_e}{R\, T_e}",
            r"F = q_m\, v_e + (p_e - p_{atm})\, A",
            r"m = \frac{F}{\mu\, g}",
        ],
    },
    "mechanical/F-9210": {
        "group": "compressed-air",
        "slug": "f-9210-air-tank-time",
        "featured_case": "F-9210-V1",
        "guidance": (
            "Use this to see how long a machine takes to vent, or how fast a tank fills through a given valve. "
            "Take C and b from the data sheet of the valve, or from mechanical/F-9201 for a wanted flow. A "
            "silencer or a long tube in the line lowers C. For the size of the receiver itself use "
            "mechanical/F-9303."
        ),
        "formulas_latex": [
            r"\tau = \frac{V}{C \cdot 1\,\text{bar} \cdot \sqrt{T/T_0}}, \quad T_0 = 293.15\,\text{K}, \ \text{absolute pressures below}",
            r"t = \tau\, \frac{\Delta p}{p_o} \quad (\text{fill},\ p \le b\, p_o)",
            r"t = \tau\, (1 - b)\, \Delta \arcsin \frac{p/p_o - b}{1 - b} \quad (\text{fill},\ p > b\, p_o)",
            r"t = \tau \ln \frac{p_a}{p_e} \quad (\text{empty},\ p \ge p_o/b)",
            r"t = \tau \int \frac{(1 - b)\, d\theta}{b + (1 - b) \sin\theta}, \quad \frac{p_o}{p} = b + (1 - b) \sin\theta \quad (\text{empty},\ p < p_o/b)",
            r"t_{ad} = \frac{t}{1.4}, \quad V_n = V\, \frac{|p_e - p_a|}{1\,\text{bar}} \cdot \frac{T_0}{T}",
        ],
    },
    "mechanical/F-9212": {
        "group": "compressed-air",
        "slug": "f-9212-conductance-from-test",
        "featured_case": "F-9212-V1",
        "guidance": (
            "Use this when the data sheet has no C and b, or for a whole branch of valve, fittings and tube "
            "measured together. Measure one or two points with the outlet open and several with a small pressure "
            "drop. The flow at other pressures follows from mechanical/F-9201."
        ),
        "formulas_latex": [
            r"r_i = \frac{p_{2i}}{p_{1i}}, \quad U_i = p_{1i} \sqrt{\frac{293.15\ \mathrm{K}}{T}}",
            r"\psi_i = 1 \ (r_i \le b), \quad \psi_i = \left[ 1 - \left( \frac{r_i - b}{1 - b} \right)^2 \right]^m \ (r_i > b)",
            r"C = \frac{\sum U_i \psi_i Q_i}{\sum (U_i \psi_i)^2}",
            r"e_i = \frac{C\, U_i \psi_i}{Q_i} - 1",
            r"b: \ \sum e_i^2 \to \min, \quad 0 \le b < \max r_i",
            r"e_m = \sqrt{\frac{\sum e_i^2}{z}}, \quad e_{max} = \max |e_i|",
        ],
    },
    "mechanical/F-9213": {
        "group": "pneumatics",
        "slug": "f-9213-air-cylinder-delay",
        "featured_case": "F-9213-V1",
        "guidance": (
            "Use this when a machine waits for its cylinders: it shows whether the valve, the tube or the "
            "emptying of the other chamber takes the time. A larger exhaust or a quick exhaust valve on the "
            "cylinder helps most. The travel time itself is in mechanical/F-9215."
        ),
        "formulas_latex": [
            r"\frac{dp_A}{dt} = \frac{C_1 p_1}{V_1}\, \psi \! \left( \frac{p_A}{p_1} \right) \sqrt{\frac{T}{T_0}}",
            r"\frac{dp_B}{dt} = -\frac{C_2 p_B}{V_2}\, \psi \! \left( \frac{p_{atm}}{p_B} \right) \sqrt{\frac{T}{T_0}}",
            r"\psi(r) = 1 \ (r \le b), \quad \psi(r) = \sqrt{1 - \left( \frac{r - b}{1 - b} \right)^2} \ (r > b)",
            r"t_p: \ (p_A - p_{atm}) A_1 - (p_B - p_{atm}) A_2 = F",
            r"t_w = \frac{l}{\sqrt{1.4\, R\, T / M}}",
            r"t_s = t_v + t_w + t_p",
            r"x_F = \frac{F}{(p_1 - p_{atm}) A_1}",
        ],
    },
    "mechanical/F-9215": {
        "group": "pneumatics",
        "slug": "f-9215-meter-out-speed",
        "featured_case": "F-9215-V1",
        "guidance": (
            "Use this to choose a one-way flow control valve or to see whether the speed will be even. Throttle "
            "the exhaust, not the supply: as long as the throttle is choked, the load does not change the speed. "
            "Add tube and valve to the C with mechanical/F-9206."
        ),
        "formulas_latex": [
            r"A_1 = \frac{\pi D^2}{4}, \quad A_2 = \frac{\pi (D^2 - d^2)}{4}, \quad P_1 = p_1 + p_{atm}",
            r"P_2 = \frac{P_1\, A_1 - p_{atm}\, (A_1 - A_2) - F}{A_2}, \quad A = A_2 \quad \text{(extend)}",
            r"P_2 = \frac{P_1\, A_2 + p_{atm}\, (A_1 - A_2) - F}{A_1}, \quad A = A_1 \quad \text{(retract)}",
            r"p_2 = P_2 - p_{atm}, \quad r = \frac{p_{atm}}{P_2}",
            r"\psi = 1 \ (r \le b), \quad \psi = \sqrt{1 - \left( \frac{r - b}{1 - b} \right)^2} \ (r > b)",
            r"v = \frac{C_e\, \psi \cdot 1\,\text{bar}}{A} \sqrt{\frac{T + 273.15}{293.15}}, \quad t = \frac{s}{v}",
        ],
    },
    "mechanical/F-9302": {
        "group": "compressed-air",
        "slug": "f-9302-compressor-capacity",
        "featured_case": "F-9302-V1",
        "guidance": (
            "Use this to size the compressor of a workshop or a line. List the machines and tools with the share "
            "of time they really use air. Get the use of cylinders from mechanical/F-9103. The peaks above the "
            "mean come from the receiver, mechanical/F-9303. The load of the chosen compressor shows how much it "
            "runs idle."
        ),
        "formulas_latex": [
            r"Q_a = \sum z_i\, q_i",
            r"Q_m = \sum z_i\, q_i\, u_i",
            r"Q_l = Q_m\, \frac{x_l}{1 - x_l}",
            r"Q_K = (Q_m + Q_l)\, (1 + x_g)",
            r"x_L = \frac{Q_m + Q_l}{Q_c}",
        ],
    },
    "mechanical/F-9303": {
        "group": "compressed-air",
        "slug": "f-9303-air-receiver-volume",
        "featured_case": "F-9303-V1",
        "guidance": (
            "Use this for a buffer that covers a short, large use of air, or for a compressor that loads and "
            "unloads too often. For a compressor take the cycles its maker allows; half load is the worst case. "
            "The pipes count as part of the volume. Look at the pressure the machines need after filters and "
            "pipes when you set the lowest pressure."
        ),
        "formulas_latex": [
            r"V_a = (Q_d - Q_s)\, t \quad \text{(demand)}",
            r"V_a = \frac{Q_c\, x\, (1 - x)}{f} \quad \text{(compressor cycle)}",
            r"V = \frac{V_a\, p_{atm}}{p_1 - p_2}",
            r"V_{ac} = \frac{V_c\, (p_1 - p_2)}{p_{atm}}",
            r"t_c = \frac{V_{ac}}{Q_d - Q_s}",
            r"f_c = f\, \frac{V}{V_c}",
        ],
    },
    "mechanical/F-9304": {
        "group": "compressed-air",
        "slug": "f-9304-compressor-power",
        "featured_case": "F-9304-V1",
        "guidance": (
            "Use this to check the power on a compressor data sheet, or to see what a lower pressure would save. "
            "Take the free air delivery from mechanical/F-9302. Compare one and two stages: cooling between them "
            "brings the power closer to the isothermal limit. The specific power is the number to compare between "
            "offers."
        ),
        "formulas_latex": [
            r"r = \frac{p_2 + p_1}{p_1}, \quad r_z = r^{1/z}",
            r"P_{it} = p_1\, Q \ln r",
            r"P_{is} = z\, \frac{\kappa}{\kappa - 1}\, p_1\, Q \left[ r_z^{(\kappa - 1)/\kappa} - 1 \right]",
            r"P_s = \frac{P_{is}}{\eta_c}, \quad P_e = \frac{P_s}{\eta_m}",
            r"e = \frac{P_e}{Q}",
            r"T_2 = T_1\, r_z^{(\kappa - 1)/\kappa}",
        ],
    },
    "mechanical/F-9306": {
        "group": "compressed-air",
        "slug": "f-9306-dryer-correction",
        "featured_case": "F-9306-V1",
        "guidance": (
            "Use this with the correction tables of the dryer maker. In summer the inlet air is warmer and the "
            "room hotter at the same time, so both factors fall together: size for that day. The water that comes "
            "out is in mechanical/F-9004."
        ),
        "formulas_latex": [
            r"f = f_A f_B f_C f_D",
            r"Q_n = \frac{Q}{f}",
            r"Q_c = f\, Q_N, \quad x_Q = \frac{Q}{Q_c}",
        ],
    },
    "mechanical/F-9307": {
        "group": "compressed-air",
        "slug": "f-9307-compressed-air-cost",
        "featured_case": "F-9307-V1",
        "guidance": (
            "Use this to put a price on compressed air before you invest in leak repair, a lower pressure or a "
            "speed-controlled compressor. Read loaded and total hours from the controller of the compressor. A "
            "high share of unloaded running points to a compressor that is too large. Single leaks are priced in "
            "mechanical/F-9204."
        ),
        "formulas_latex": [
            r"P_m = \sum \frac{P_v\, y_i\, x_i}{\eta_i}",
            r"E = P_m\, t",
            r"C_a = k\, E",
            r"x_u = \frac{P_m(y_i < 0.5)}{P_m}, \quad C_u = x_u\, C_a",
            r"e = \frac{E}{Q_m\, t}, \quad C_V = 1000\, e\, k",
        ],
    },
    "mechanical/F-9308": {
        "group": "compressed-air",
        "slug": "f-9308-leak-test",
        "featured_case": "F-9308-V1",
        "guidance": (
            "Use this on a weekend, when no machine takes air. Shut off the compressor at the working pressure "
            "and stop the time until the pressure has fallen by about half. Do not forget the volume of the "
            "pipes. Repeat the test after the repair. The size and cost of a single hole follow from "
            "mechanical/F-9204."
        ),
        "formulas_latex": [
            r"Q_m = \frac{V\, (p_1 - p_2)}{p_{atm}\, t}",
            r"Q_L = \frac{V}{t} \cdot \frac{p_1 + p_{atm}}{p_{atm}} \ln \frac{p_1 + p_{atm}}{p_2 + p_{atm}}",
            r"Q_r = 1.25\, Q_m",
            r"k_p = \frac{Q_L}{Q_m}, \quad x_L = \frac{Q_L}{Q_K}",
        ],
    },
    "mechanical/F-9309": {
        "group": "compressed-air",
        "slug": "f-9309-aftercooler-heat-load",
        "featured_case": "F-9309-V1",
        "guidance": (
            "Use this for the cooler behind a compressor and for the water or the fan it needs. On a hot and damp "
            "day about a fifth of the heat comes from the water that condenses. What is left over for heating is "
            "in mechanical/F-9306 and the drain in mechanical/F-9004."
        ),
        "formulas_latex": [
            r"n_a = \frac{Q \left[ p_{atm} - \varphi\, e_s(T_0) \right]}{R\, T_0}, \quad m_a = n_a M_a",
            r"x_1 = \frac{\varphi\, e_s(T_0)}{p_{atm} - \varphi\, e_s(T_0)}, \quad x_2 = \frac{e_s(T_2)}{p + p_{atm} - e_s(T_2)} \le x_1",
            r"P_a = \frac{7}{2} R\, n_a (T_1 - T_2), \quad P_v = 4 R\, n_a x_1 (T_1 - T_2)",
            r"W = n_a M_w (x_1 - x_2)",
            r"r = \frac{R\, T_2^2}{M_w} \cdot \frac{17.62 \cdot 243.12}{(243.12 + t_2)^2}",
            r"P_c = W r, \quad P = P_a + P_v + P_c",
            r"Q_w = \frac{P}{\rho_w c_w\, \Delta T_w}",
        ],
    },
    "mechanical/F-9310": {
        "group": "compressed-air",
        "slug": "f-9310-compressor-heat-recovery",
        "featured_case": "F-9310-V1",
        "guidance": (
            "Use this for a first look at whether heat recovery pays. The hours decide: heat for showers or a "
            "process is wanted all year, space heating only in winter. Ask the maker how much heat the compressor "
            "gives at the water temperature you need. The running cost of the compressor is in mechanical/F-9307."
        ),
        "formulas_latex": [
            r"P_R = x_R\, P, \quad E_R = P_R\, t",
            r"E_B = \frac{E_R}{\eta_B}, \quad K_a = E_B\, c_E",
            r"t_p = \frac{K}{K_a}",
            r"Q_w = \frac{P_R}{c_w\, \Delta T}",
        ],
    },
    "mechanical/F-9403": {
        "group": "compressed-air",
        "slug": "f-9403-air-fitting-length",
        "featured_case": "F-9403-V1",
        "guidance": (
            "Use this before you size a compressed air pipe: enter the total length in mechanical/P-411. A branch "
            "taken off through the side of a tee costs as much as more than two elbows."
        ),
        "formulas_latex": [
            r"L_b = (12\, n_1 + 22\, n_2)\, d",
            r"L_3 = (16\, n_3 + 56\, n_4)\, d",
            r"L_f = L_b + L_3 + k_x d + L_x",
            r"L_t = L + L_f, \quad k = \frac{L_t}{L}",
            r"\Delta p = p_L L_t, \quad x = \frac{\Delta p}{\Delta p_a}",
        ],
    },
    "mechanical/F-9404": {
        "group": "compressed-air",
        "slug": "f-9404-air-tube-rating",
        "featured_case": "F-9404-V1",
        "guidance": (
            "Use this for tubes near ovens, motors or in summer under a roof: at 60 °C a polyurethane tube may "
            "carry less than half of its rating at room temperature."
        ),
        "formulas_latex": [
            r"p_a = p_1 + (p_2 - p_1) \frac{T - T_1}{T_2 - T_1} \ (T > T_1), \quad p_a = p_1 \ (T \le T_1)",
            r"x = \frac{p}{p_a}, \quad k_T = \frac{p_a}{p_1}",
            r"\sigma = \frac{p\, d}{D - d}",
            r"k_R = \frac{R}{R_{min}}",
            r"V_1 = \frac{\pi d^2}{4}",
        ],
    },
    "mechanical/F-9405": {
        "group": "compressed-air",
        "slug": "f-9405-air-preparation-unit",
        "featured_case": "F-9405-V1",
        "guidance": (
            "Use this when the curves of the maker are for another pressure than yours. A set chosen by its "
            "thread alone is often too small, and every bar lost here has to be made by the compressor."
        ),
        "formulas_latex": [
            r"\delta_i = \Delta p_i \left( \frac{Q}{Q_i} \right)^2 \frac{p_i + p_{atm}}{p_{in,i}}",
            r"p_{in,1} = p_1 + p_{atm}, \quad p_{in,i+1} = p_{in,i} - \delta_i",
            r"\Delta p = \sum \delta_i, \quad p_2 = p_1 - \Delta p",
            r"x = \frac{\Delta p}{\Delta p_a}, \quad Q_{max} \approx Q \sqrt{\frac{\Delta p_a}{\Delta p}}",
        ],
    },
    "mechanical/F-9406": {
        "group": "compressed-air",
        "slug": "f-9406-ring-main-flow",
        "featured_case": "F-9406-V1",
        "guidance": (
            "Use this to compare a ring with a single line and to find the place with the lowest pressure. Put "
            "large consumers near the feed or a small receiver next to them. For a single line use "
            "mechanical/P-405."
        ),
        "formulas_latex": [
            r"q_0 = Q_a, \quad q_i = q_{i-1} - Q_i, \quad Q = \sum Q_i, \quad Q_b = Q - Q_a",
            r"\sum l_i\, q_i\, |q_i| = 0",
            r"S = \sum_{x \le x_m} l_i\, q_i^2",
            r"r_L = \frac{S}{S_{open}}, \quad S_{open} = \sum l_i\, q_i^2 \ \text{with } Q_a = Q",
            r"p_{min} = \sqrt{(p_1 + p_{atm})^2 - \frac{16\, \lambda\, R\, T\, \rho_0^2\, S}{\pi^2\, d^5}} - p_{atm}",
            r"\Delta p = p_1 - p_{min}",
        ],
    },
    "mechanical/F-9407": {
        "group": "compressed-air",
        "slug": "f-9407-pressure-regulator-droop",
        "featured_case": "F-9407-V1",
        "guidance": (
            "Use this for a gas bottle that empties while a regulator feeds a process, or for a cylinder whose "
            "force must stay the same whether air flows or not. Two regulators in series multiply their supply "
            "effects and so almost remove the rise."
        ),
        "formulas_latex": [
            r"F = p_2 (A_m - A_s) + p_1 A_s, \quad A = \frac{\pi d^2}{4}",
            r"k_1 = \frac{A_s}{A_m - A_s} = \frac{d_s^2}{d_m^2 - d_s^2} \quad \text{or} \quad k_p",
            r"\Delta p_1 = k_1 (p_1 - p_{1b}), \quad p_{2b} = p_2 + \Delta p_1",
            r"\Delta p_2 = \frac{c\, h}{A_m - A_s} \quad \text{or} \quad \Delta p_Q",
            r"p_{2Q} = p_{2b} - \Delta p_2, \quad \delta = \frac{p_{2Q}}{p_2} - 1",
            r"x = \frac{\max(\Delta p_1, \Delta p_2)}{\Delta p_a}",
        ],
    },
    "mechanical/F-9408": {
        "group": "compressed-air",
        "slug": "f-9408-signal-tube-delay",
        "featured_case": "F-9408-V1",
        "guidance": (
            "Use this when a valve far away reacts late. A shorter tube helps twice: less volume and less "
            "resistance. A wider tube helps only until its own volume becomes the larger part. Get C and b of "
            "valve and tube together from mechanical/F-9206."
        ),
        "formulas_latex": [
            r"V_R = \frac{\pi d^2 L}{4}, \quad V = V_R + V_e",
            r"c = \sqrt{\frac{\kappa R T}{M}}, \quad \kappa = 1.4, \quad t_c = \frac{L}{c}",
            r"t_F = \frac{V}{C} \sqrt{\frac{293.15\ \mathrm{K}}{T}} \int_{p_{atm}}^{p_e} \frac{dp}{p_1\, \psi(p / p_1)}",
            r"t_E = \frac{V}{C} \sqrt{\frac{293.15\ \mathrm{K}}{T}} \int_{p_a}^{p_1} \frac{dp}{p\, \psi(p_{atm} / p)}",
            r"\psi(r) = 1 \ (r \le b), \quad \psi(r) = \sqrt{1 - \left( \frac{r - b}{1 - b} \right)^2} \ (r > b)",
            r"t_{on} = t_c + t_F, \quad t_{off} = t_c + t_E",
            r"V_N = V\, \frac{p_1}{p_{atm}}",
        ],
    },
    "mechanical/F-9409": {
        "group": "compressed-air",
        "slug": "f-9409-air-pressure-booster",
        "featured_case": "F-9409-V1",
        "guidance": (
            "Use this when one cylinder in a machine needs more pressure than the network has. Compare the mean "
            "flow with the curve of the booster; the tank covers the strokes. Boosters draw more air than they "
            "give, so a larger cylinder is often cheaper in the long run."
        ),
        "formulas_latex": [
            r"V_1 = z\, \frac{\pi}{4} \left( D^2 s + d_t^2\, l_t \right) \frac{p_3 + p_{atm}}{p_{atm}}",
            r"Q_m = V_1\, n_s, \quad Q_{max} = \frac{V_1}{t_c}",
            r"V_T = k\, V_1\, \frac{p_{atm}}{p_2 - p_3}",
            r"x_b = \frac{Q_m}{Q_b}",
            r"t_f = \frac{k\, V_1}{Q_b}, \quad t_z = \frac{k}{n_s}",
            r"Q_e = k_e\, Q_m",
        ],
    },
    "mechanical/F-9501": {
        "group": "vacuum-handling",
        "slug": "f-9501-vacuum-level",
        "featured_case": "F-9501-V1",
        "guidance": (
            "Use this when a vacuum pump is rated in mbar absolute, a gauge shows bar below the atmosphere and a "
            "suction cup is rated in percent. Enter the real air pressure of a site at altitude. The holding "
            "force of the cups follows from mechanical/F-9502 with the vacuum in bar."
        ),
        "formulas_latex": [
            r"p_v = p_{atm} - p_{abs}",
            r"x_v = \frac{p_v}{p_{atm}}",
            r"p_{abs} = p_{atm}\, (1 - x_v)",
        ],
    },
    "mechanical/F-9502": {
        "group": "vacuum-handling",
        "slug": "f-9502-suction-cup-force",
        "featured_case": "F-9502-V1",
        "guidance": (
            "Use this to check a vacuum gripper you have. Choose the load case that is worst in the whole "
            "movement; with friction the safe mass falls quickly on wet or oily parts. The diameter is the one "
            "inside the sealing lip. To find the cup size for a part use mechanical/F-9503."
        ),
        "formulas_latex": [
            r"F_1 = \frac{\pi d^2}{4}\, p_u, \quad F = z\, F_1",
            r"F_L = m\, (g + a) \quad \text{(lifting a level part)}",
            r"F_L = m \left( g + \frac{a}{\mu} \right) \quad \text{(moving a level part sideways)}",
            r"F_L = \frac{m}{\mu}\, (g + a) \quad \text{(upright face)}",
            r"S = \frac{F}{F_L}",
            r"m_{max} = \frac{m\, S}{S_{req}}",
        ],
    },
    "mechanical/F-9503": {
        "group": "vacuum-handling",
        "slug": "f-9503-suction-cup-diameter",
        "featured_case": "F-9503-V1",
        "guidance": (
            "Use this to choose suction cups. Work out each load case of the movement and keep the largest "
            "diameter. Then take the next larger cup of the maker and compare its listed force with the force for "
            "each cup. More, smaller cups suit thin sheets. The time to grip follows from mechanical/F-9504."
        ),
        "formulas_latex": [
            r"F = m\, (g + a)\, S \quad \text{(lifting a level part)}",
            r"F = m \left( g + \frac{a}{\mu} \right) S \quad \text{(moving a level part sideways)}",
            r"F = \frac{m}{\mu}\, (g + a)\, S \quad \text{(upright face)}",
            r"F_1 = \frac{F}{z}, \quad A_1 = \frac{F_1}{p_u}",
            r"d = \sqrt{\frac{4\, A_1}{\pi}}",
        ],
    },
    "mechanical/F-9504": {
        "group": "vacuum-handling",
        "slug": "f-9504-vacuum-evacuation-time",
        "featured_case": "F-9504-V1",
        "guidance": (
            "Use this for the cycle time of a vacuum gripper or to choose an ejector or pump. Add up the volume "
            "of cups, fittings, hoses and manifold; long hoses often hold most of it. Take the suction rate near "
            "the vacuum you want, not the largest one in the catalogue. Porous parts need extra suction for the "
            "leakage."
        ),
        "formulas_latex": [
            r"p_e = p_{atm} - p_u",
            r"t = \frac{k\, V}{S} \ln \frac{p_{atm}}{p_e}",
            r"S = \frac{k\, V}{t} \ln \frac{p_{atm}}{p_e}",
            r"V_a = V\, \frac{p_u}{p_{atm}}",
        ],
    },
    "mechanical/F-9505": {
        "group": "vacuum-handling",
        "slug": "f-9505-vacuum-suction-rate",
        "featured_case": "F-9505-V1",
        "guidance": (
            "Use this to pick an ejector or pump from a catalogue. For cardboard, wood or fabric measure the "
            "leakage first: put one cup with a known ejector on the part and read the vacuum. The holding force "
            "of the cups comes from mechanical/F-9502, the evacuation time from mechanical/F-9504."
        ),
        "formulas_latex": [
            r"Q_S = z\, Q_Z(d)",
            r"Q_L = z\, (Q_{L1} + 55.5\, C_L)",
            r"Q_1 = k_L\, Q_L",
            r"Q_t = \frac{3\, V}{T_2} + Q_L",
            r"Q_{max} = \max(Q_S,\, Q_1,\, 2\, Q_t)",
        ],
    },
    "mechanical/F-9507": {
        "group": "vacuum-handling",
        "slug": "f-9507-off-centre-suction-cups",
        "featured_case": "F-9507-V1",
        "guidance": (
            "Use this when a part has its centre of gravity beside the middle of the gripper, or when the same "
            "gripper lifts several parts. Size every cup for the most loaded one. If a cup comes out pressed, "
            "spread the cups wider or move the gripper. For an even load use mechanical/F-9503."
        ),
        "formulas_latex": [
            r"F = m\, (g + a), \quad n = n_x\, n_y",
            r"J_x = n_y\, s_x^2\, \frac{n_x\, (n_x^2 - 1)}{12}, \quad J_y = n_x\, s_y^2\, \frac{n_y\, (n_y^2 - 1)}{12}",
            r"k = \frac{e_x\, (n_x - 1)\, s_x}{2\, J_x} + \frac{e_y\, (n_y - 1)\, s_y}{2\, J_y}",
            r"F_{max} = F \left( \frac{1}{n} + k \right), \quad F_{min} = F \left( \frac{1}{n} - k \right)",
            r"k_e = \frac{n\, F_{max}}{F}",
            r"d_S = \sqrt{\frac{4\, S\, F_{max}}{\pi\, p_u}}",
            r"S_c = \frac{\pi\, d^2\, p_u}{4\, F_{max}}",
        ],
    },
    "mechanical/F-9509": {
        "group": "vacuum-handling",
        "slug": "f-9509-vacuum-line-loss",
        "featured_case": "F-9509-V1",
        "guidance": (
            "Use this when the ejector sits far from the cups or when porous parts let much air through. With "
            "tight parts hardly any air flows and even a thin hose is fine. Find the leakage with "
            "mechanical/F-9505."
        ),
        "formulas_latex": [
            r"\dot m = \rho_0\, Q_n, \quad \rho_0 = \frac{1\,\text{bar}}{R \cdot 293.15\,\text{K}}",
            r"\mu = \frac{1.458 \cdot 10^{-6}\, T^{1.5}}{T + 110.4}",
            r"Re = \frac{4\, \dot m}{\pi\, d\, \mu}, \quad \lambda = \frac{64}{Re} \ \text{or} \ \frac{0.316}{Re^{0.25}}",
            r"P_P = p_{atm} - p_P, \quad P_C^2 = P_P^2 + \lambda\, \frac{L + L_f}{d} \left( \frac{4\, \dot m}{\pi\, d^2} \right)^2 R\, T",
            r"p_C = p_{atm} - P_C, \quad \Delta p = p_P - p_C, \quad x_p = \frac{p_C}{p_P}",
            r"v = \frac{4\, \dot m\, R\, T}{\pi\, d^2\, P_P}, \quad \mathrm{Ma} = \frac{v}{\sqrt{1.4\, R\, T}}",
            r"V_L = \frac{\pi d^2}{4}\, L",
        ],
    },
    "mechanical/F-9510": {
        "group": "vacuum-handling",
        "slug": "f-9510-vacuum-reservoir",
        "featured_case": "F-9510-V1",
        "guidance": (
            "Use this when a gripper must grip quickly or must hold its part when the power fails. Put the valve "
            "close to the cups: the volume behind it costs vacuum at every cycle. The time a pump needs to "
            "evacuate the reservoir is in mechanical/F-9504."
        ),
        "formulas_latex": [
            r"p_V = p_R\, \frac{V_n}{V_n + V_G}",
            r"V_n = \frac{V_G\, p_w}{p_R - p_w} \quad \text{or} \quad V_n = V_R",
            r"x_p = \frac{p_V}{p_R}, \quad V_L = \frac{V_G\, p_V}{p_{atm}}",
            r"t_H = \frac{(V_n + V_G)\, (p_V - p_m)}{p_{atm}\, Q_L}",
        ],
    },
    "mechanical/F-9511": {
        "group": "vacuum-handling",
        "slug": "f-9511-vacuum-release-time",
        "featured_case": "F-9511-V1",
        "guidance": (
            "Use this to get the cycle time of a pick-and-place unit. Without blow-off the last bit of vacuum "
            "goes slowly, because the pressure difference vanishes; a short pulse of compressed air avoids that. "
            "The time to grip is in mechanical/F-9504."
        ),
        "formulas_latex": [
            r"P_a = p_{atm} - p_V, \quad P_e = p_{atm} - p_r, \quad P_1 = p_1 + p_{atm}",
            r"\psi = 1 \ \left( \frac{P}{P_1} \le b \right), \quad \psi = \sqrt{1 - \left( \frac{P / P_1 - b}{1 - b} \right)^2}",
            r"t = \frac{V}{C \cdot 1\,\text{bar}} \sqrt{\frac{293.15}{T + 273.15}} \int_{P_a}^{P_e} \frac{dP}{P_1\, \psi}",
            r"t_0 = t(P_1 = p_{atm}), \quad \Delta t = t_0 - t",
            r"V_n = V\, \frac{P_e - P_a}{1\,\text{bar}} \cdot \frac{293.15}{T + 273.15}",
            r"C_n = C\, \frac{t}{t_w}",
        ],
    },
    "mechanical/F-9512": {
        "group": "compressed-air",
        "slug": "f-9512-altitude-compressor-vacuum",
        "featured_case": "F-9512-V1",
        "guidance": (
            "Use this for plants in the mountains. Suction cups lose force in step with the air pressure, so use "
            "more or larger cups. A compressor delivers less free air there and works harder for the same gauge "
            "pressure. Size the cups with mechanical/F-9502."
        ),
        "formulas_latex": [
            r"\delta = \left( 1 - \frac{0.0065\, h}{288.15} \right)^{5.25588}, \quad p_a = 1.01325\,\text{bar} \cdot \delta",
            r"T_h = 15\,^\circ\text{C} - 0.0065\, h",
            r"Q_n = Q_1\, \frac{p_a}{1\,\text{bar}} \cdot \frac{293.15}{T + 273.15}, \quad T = T_a \ \text{or} \ T_h",
            r"f_S = \delta, \quad p_V = p_{V0}\, \delta",
            r"r_h = \frac{p + p_a}{p_a}, \quad r_0 = \frac{p + 1.01325}{1.01325}",
        ],
    },
    "mechanical/F-9513": {
        "group": "vacuum-handling",
        "slug": "f-9513-bernoulli-gripper",
        "featured_case": "F-9513-V1",
        "guidance": (
            "Use this for wafers, foils and other thin parts that must not be touched. A larger inlet diameter "
            "and more air help; a narrower gap helps only down to the best gap, below it the friction pushes the "
            "part away. Suction cups are in mechanical/F-9502."
        ),
        "formulas_latex": [
            r"q_m = Q_N\, \rho_N, \quad B = \frac{R T}{M}, \quad G_r = \frac{q_m}{2 \pi h}, \quad v = \frac{G_r B}{p\, r}",
            r"Re = \frac{2\, G_r h}{r\, \mu}, \quad f = \max\left( \frac{96}{Re},\, \frac{0.316}{Re^{0.25}} \right)",
            r"\frac{dp}{dr} = \frac{G_r v}{r^2}\, \frac{1 - f r / (4 h)}{1 - v^2 / B}, \quad p(D/2) = p_{atm}",
            r"F = 2 \pi \int_{d/2}^{D/2} (p_{atm} - p)\, r\, dr - F_J",
            r"F_J = \frac{4\, q_m^2 B}{p_{atm}\, \pi d^2} \ \text{for a straight nozzle, else} \ 0",
            r"\Delta p_i = p_{atm} - p(d/2), \quad v_i = v(d/2), \quad Re_i = Re(d/2)",
            r"F_{max} = \max F(h) = F(h_o), \quad F(h_s) = m g, \ h_s < h_o",
        ],
    },
}

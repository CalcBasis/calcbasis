"""Catalog presentation of the fluid power calculations (IDs F-1xxx to F-9xxx).

Kept apart from presentation.py, which merges it in, so that the fluid power batches do not collide with
edits to the other domains.
"""

FLUID_POWER_GROUPS = {
    "fluid-power-basics": {
        "name": "Fluid power basics",
        "name_zh": "流体动力基础",
        "description": "Power, compressibility and heating of hydraulic oil: the relations that pumps, cylinders "
        "and valves share.",
    },
    "hydraulic-pumps-motors": {
        "name": "Hydraulic pumps and motors",
        "name_zh": "液压泵与液压马达",
        "description": "Flow, torque, power and efficiency of positive-displacement pumps and hydraulic motors "
        "from their displacement, speed and pressure.",
    },
    "hydraulic-cylinders": {
        "name": "Hydraulic cylinders",
        "name_zh": "液压缸",
        "description": "Areas, force, speed and return flow of single-rod hydraulic cylinders, the regenerative "
        "connection, the pressure to accelerate a load, and buckling of the rod.",
    },
    "hydraulic-valves-leakage": {
        "name": "Hydraulic valves, orifices and leakage",
        "name_zh": "液压阀、孔口与缝隙泄漏",
        "description": "Flow and pressure drop of orifices, narrow bores and valves, and the leakage through flat "
        "and annular clearances.",
    },
    "hydraulic-accumulators": {
        "name": "Hydraulic accumulators",
        "name_zh": "蓄能器",
        "description": "Usable oil volume and size of gas-charged accumulators from the precharge and the working "
        "pressures.",
    },
    "pneumatics": {
        "name": "Pneumatics",
        "name_zh": "气动",
        "description": "Force, load ratio and air consumption of pneumatic cylinders.",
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
}

FLUID_POWER = {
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
        "slug": "f-1205-effective-bulk-modulus-pipe-hose",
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
    "mechanical/F-7103": {
        "group": "fluid-power-basics",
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
}

"""Catalog presentation of pumps, fans, compressors and vacuum (IDs Q-1xxx to Q-9xxx).

Kept apart from presentation.py, which merges it in, so that the batches of this domain do not collide with
edits to the other domains.
"""

ROTATING_GROUPS = {
    "machine-selection": {
        "name": "Selection, power and test data of pumps and fans",
        "name_zh": "泵与风机选型、功率和实测",
        "description": (
            "Dimensionless coefficients and specific speeds of pumps and fans in five systems, the speed "
            "and diameter numbers of the Cordier diagram, the number of stages, tip speed and Mach "
            "number, the power chain from the fluid to the mains, energy over a load profile, speed "
            "control against throttling and bypass, life cycle cost and payback, the efficiency of a pump "
            "set from site readings or from the rise of the temperature, test points converted to rated "
            "speed, and the stability of a head curve."
        ),
    },
    "centrifugal-pumps": {
        "name": "Centrifugal pumps",
        "name_zh": "离心泵",
        "description": (
            "Speed control and impeller trimming against a system curve, unequal pumps in parallel, "
            "bypass lines for the least flow, the share of a control valve, liquids of other density or "
            "with dissolved gas, height above the water, Thoma number, the largest speed for a suction "
            "head, NPSH at another speed, margins of the rated point, inducers, less NPSH with hot "
            "liquids, the impeller eye, main dimensions of the impeller, vaned diffusers, the wall of the "
            "casing, head from gauge readings and the uncertainty of a test, the least efficiency of the "
            "European Union, the efficiency grades of China, the stage of an axial flow pump, the "
            "centrifugal stress of impellers, theoretical head from the velocity triangles, slip factors, "
            "disc friction, volute sections, leakage of wear rings, slurry pumps, axial and radial "
            "thrust, balance drums, the temperature of bearing housings, seal flush, motor overload over "
            "the curve, and the blade pass frequency."
        ),
    },
    "displacement-pumps": {
        "name": "Positive displacement and metering pumps",
        "name_zh": "容积泵与计量泵",
        "description": (
            "Flow and pulsation of plunger and piston pumps, their volumetric efficiency at high "
            "pressure, valves, rod load and crank torque, the acceleration head in the suction line, slip "
            "of gear, lobe and screw pumps, peristaltic and air operated diaphragm pumps, the time to "
            "prime a suction line, pulsation dampeners, the setting of chemical metering pumps, liquid "
            "jet pumps, air lift pumps, hand pumps, and turbines that recover power from a liquid."
        ),
    },
    "pump-stations": {
        "name": "Pump stations",
        "name_zh": "泵站",
        "description": (
            "Wet wells with their volume and switching levels, storage during a storm, trash racks, model "
            "tests of the intake, starting time and run-down of pumps, pressure tanks, pressure zones of "
            "tall buildings, closed loops with their expansion vessel, primary and secondary pumping, "
            "boiler feed pumps, irrigation and solar pumps, booster stations on long pipelines, and "
            "pumping from tank to tank."
        ),
    },
    "fans-ducts": {
        "name": "Fans and ducts",
        "name_zh": "风机与风道",
        "description": (
            "Total and static pressure of fans, their efficiencies, the least efficiency of the European "
            "Union, the fan energy index and the operating point, power at part load with vanes, dampers "
            "or speed control, fan laws for speed, size and density, blade angles of axial fans, the "
            "thrust of axial fans and on bends and flexible connectors, the correction for altitude, "
            "temperature and compressibility, the heat that a fan gives the air, pressure loss of a duct "
            "run, duct sizes by equal friction and static regain, equivalent diameters, leakage classes, "
            "exhaust hoods, ducts that carry dust, stacks with their draft, air ejectors, and jet fans in "
            "tunnels."
        ),
    },
    "gas-compression": {
        "name": "Gas compression",
        "name_zh": "气体压缩",
        "description": (
            "Work and discharge temperature of a compression, properties of gas mixtures, efficiencies, "
            "the first choice of a centrifugal compressor, flow at actual, normal and standard "
            "conditions, stages with intercooling, heat and condensate of coolers, settle-out pressure, "
            "compressor curves with another gas or speed, surge margin and recycle flow, stability of "
            "compressor and plenum, rotating stall and blade resonance, choke flow, refrigeration "
            "compressors, and aeration blowers with their site conditions."
        ),
    },
    "displacement-compressors": {
        "name": "Reciprocating and rotary compressors, blowers",
        "name_zh": "往复与回转压缩机、鼓风机",
        "description": (
            "Capacity, cylinder size, clearance pockets, valve losses, indicated and shaft power, rod "
            "load and its reversal in reciprocating compressors, displacement, volume ratio and oil "
            "injection of screw compressors, lobe blowers, several air compressors in sequence, acoustic "
            "resonance of the pipes, the least efficiency in the United States, savings from a lower "
            "pressure, and the ventilation of compressor rooms."
        ),
    },
    "vacuum-systems": {
        "name": "Vacuum systems",
        "name_zh": "真空系统",
        "description": (
            "Conductance of vacuum pipes from molecular to laminar flow, pumping speed that a line leaves "
            "at the vessel, Roots pumps with a backing pump, steam and gas ejectors, the time to pump a "
            "vessel down, outgassing and the pressure it leaves, leak rate from the rise of the pressure, "
            "gas ballast against water vapour, seal water of liquid ring pumps, and condensers before "
            "vacuum pumps."
        ),
    },
    "expanders-drives-noise": {
        "name": "Expanders, drives, upkeep and noise",
        "name_zh": "膨胀机、驱动、维护与噪声",
        "description": (
            "Power and outlet temperature of gas expanders, first sizing of radial inflow turbines, power "
            "from the pressure drop at gas stations, steam turbines as drives, pumps that run as "
            "turbines, the load of motors from measurements and their efficiency at part load, voltage "
            "unbalance, the heat of motor starts, motors on frequency converters, fluid couplings for "
            "speed control, the best time to overhaul a worn machine, loads on the base of a machine set, "
            "cooling with expanded air, the noise of pumps, fans, motors and air compressors, the noise "
            "value of fans in the European Union, sound attenuation of ducts and silencers, and the sound "
            "level of several machines outdoors or in a plant room."
        ),
    },
}

ROTATING_SYMBOLS = {
    "λ_P": r"\lambda_P",
    "cos_φ": r"\cos \varphi",
    "Δp_l": r"\Delta p_l",
    "c_u1": r"c_{u1}",
    "c_u2": r"c_{u2}",
    "c_m2": r"c_{m2}",
    "f_2B": r"f_{2B}",
    "f_3B": r"f_{3B}",
    "p_s1": r"p_{s1}",
    "p_s2": r"p_{s2}",
    "p_tF": r"p_{tF}",
    "p_sF": r"p_{sF}",
    "p_d1": r"p_{d1}",
    "p_d2": r"p_{d2}",
    "t_2s": r"t_{2s}",
    "F_gc": r"F_{gc}",
    "F_gt": r"F_{gt}",
    "F_i1": r"F_{i1}",
    "F_i2": r"F_{i2}",
    "Q_15": r"Q_{15}",
    "Q_20": r"Q_{20}",
    "Q_60": r"Q_{60}",
    "FEI": r"\mathrm{FEI}",
    "FEI_w": r"\mathrm{FEI}_w",
    "ΔL_63": r"\Delta L_{63}",
    "ΔL_125": r"\Delta L_{125}",
    "ΔL_250": r"\Delta L_{250}",
    "ΔL_500": r"\Delta L_{500}",
    "ΔL_1000": r"\Delta L_{1000}",
    "ΔL_2000": r"\Delta L_{2000}",
    "ΔL_4000": r"\Delta L_{4000}",
    "ΔL_8000": r"\Delta L_{8000}",
    "L_o63": r"L_{o63}",
    "L_o125": r"L_{o125}",
    "L_o250": r"L_{o250}",
    "L_o500": r"L_{o500}",
    "L_o1000": r"L_{o1000}",
    "L_o2000": r"L_{o2000}",
    "L_o4000": r"L_{o4000}",
    "L_o8000": r"L_{o8000}",
    "ΔL_B": r"\Delta L_B",
    "L_oA": r"L_{oA}",
    "L_Wz": r"L_{Wz}",
    "S_US": r"S_{US}",
    "w_2/w_1": r"w_2/w_1",
    "c_L·σ": r"c_L \sigma",
    "n_q,min": r"n_{q,min}",
    "Δp_max": r"\Delta p_{max}",
    "Δh_max": r"\Delta h_{max}",
    "Δh_0": r"\Delta h_0",
    "ε_lim": r"\varepsilon_{lim}",
    "ΔT_0": r"\Delta T_0",
    "Δt_o": r"\Delta t_o",
    "Δt_z": r"\Delta t_z",
    "ΔL_b": r"\Delta L_b",
    "Δη": r"\Delta \eta",
    "Δh_s": r"\Delta h_s",
    "Δp_j": r"\Delta p_j",
    "ΔV/V_h": r"\Delta V / V_h",
    "ρc": r"\rho c",
    "q_max/Q": r"q_{max}/Q",
    "q_min/Q": r"q_{min}/Q",
    "η_v0": r"\eta_{v0}",
    "P_smax": r"P_{smax}",
}

ROTATING = {
    "mechanical/Q-7005": {
        "group": "gas-compression",
        "slug": "q-7005-real-gas-end-points",
        "guidance": (
            "Read all properties from one reference equation of state. For the three point method begin with "
            "the geometric mean of the absolute temperatures and repeat with next_middle_temperature until "
            "it stays the same. When the methods differ by more than 1 %, prefer the three point result or "
            "Q-7006. It is part of the hosted service."
        ),
    },
    "mechanical/Q-7006": {
        "group": "gas-compression",
        "slug": "q-7006-real-gas-path",
        "guidance": (
            "Give the discharge temperature to find the efficiency of a test, or the efficiency to find the "
            "discharge temperature of a design. Take critical data and heat capacities from a property "
            "database and choose the two temperatures of the heat capacity near the ends of the path. For "
            "acceptance tests use Q-7005 with reference properties. It is part of the hosted service."
        ),
    },
    "mechanical/Q-7207": {
        "group": "gas-compression",
        "slug": "q-7207-recycle-valve-time",
        "guidance": (
            "Take the working point closest to the surge limit and the highest speed. A positive "
            "time_reserve means that the first wave comes before surge. Then check the valve size and its "
            "stroke with a simulation of the station. Q-7203 gives the time to surge from the coast down "
            "alone. It is part of the hosted service."
        ),
    },
    "mechanical/Q-7306": {
        "group": "gas-compression",
        "slug": "q-7306-axial-compressor-layout",
        "guidance": (
            "Start here with flow, pressure ratio and speed, and change the axial velocity and the hub ratio "
            "until tip Mach number, last blade height and number of stages suit. Then check single stages "
            "with Q-7304. Give outlet_axial_velocity to slow the flow towards the diffuser. It is part of "
            "the hosted service."
        ),
    },
    "mechanical/Q-7308": {
        "group": "gas-compression",
        "slug": "q-7308-compressor-turbine-matching",
        "guidance": (
            "Take the two speed lines from the maps of the makers and compare the corrected speeds in the "
            "result with those of the lines. Repeat it for other turbine inlet temperatures to draw the "
            "running line and see how the distance to surge changes. It is part of the hosted service."
        ),
    },
    "mechanical/Q-9003": {
        "group": "expanders-drives-noise",
        "slug": "q-9003-radial-turbine-losses",
        "guidance": (
            "Find diameter and speed with Q-9002 first, then use this to see which loss is largest and what "
            "vane angle, exit diameter and clearance bring. If the rotor exit cannot pass the flow, change "
            "tip_ratio in small steps. It is part of the hosted service."
        ),
    },
    "mechanical/Q-3007": {
        "group": "centrifugal-pumps",
        "slug": "q-3007-axial-pump-stage",
        "featured_case": "Q-3007-V1",
        "guidance": (
            "Aim at a largest diffusion factor of 0.45 to 0.55 for the best efficiency, or up to 0.60 for "
            "few stages. If the hub is overloaded, raise the speed, the hub diameter or the chord. Give a "
            "reaction of 0.5 to share the load equally between rotor and stator."
        ),
        "formulas_latex": [
            r"\varphi = \frac{c_a}{u_t}, \quad \psi = \frac{g H}{u_t^2}",
            r"c_{u2} - c_{u1} = \frac{g H}{\eta_h u}, \quad c_u r = \text{constant}",
            r"DF = 1 - \frac{w_2}{w_1} + \frac{\Delta w_u}{2 \sigma w_1}, \quad \sigma = \frac{z c}{\pi D}",
            r"RF = \frac{w_2}{w_1}",
            r"DF_e = \frac{\cos \beta_2}{\cos \beta_1} \left[ 1.12 + \frac{0.61}{\sigma} \cos^2 \beta_1 (\tan \beta_1 - \tan \beta_2) \right]",
            r"\delta = \left[ 0.23 (2 a_c)^2 + 0.1 \frac{\beta_2}{50} \right] \frac{\theta}{\sqrt{\sigma}}, \quad \theta = \beta_1 - \beta_2 - i + \delta",
        ],
    },
    "mechanical/Q-4203": {
        "group": "displacement-pumps",
        "slug": "q-4203-deep-well-jet-pump",
        "guidance": (
            "Use this to match a jet pump in a well with the pump at the surface. Lower the water level step "
            "by step to see when the flow ends. If the jet cavitates, hang it deeper or take a larger "
            "throat. It is part of the hosted service."
        ),
    },
    "mechanical/Q-5006": {
        "group": "pump-stations",
        "slug": "q-5006-pump-intake-model-test",
        "featured_case": "Q-5006-V1",
        "guidance": (
            "Start with the largest scale and round it down to a handy number. Then add the readings of "
            "the swirl meter and of the velocity probe. Repeat the check for the lowest water level and "
            "for every group of running pumps."
        ),
        "formulas_latex": [
            r"Q_m = \frac{Q}{\lambda^{2.5}}, \quad v_m = \frac{v}{\sqrt{\lambda}}, \quad t_r = \sqrt{\lambda}",
            r"Fr = \frac{v}{\sqrt{g D}}",
            r"Re = \frac{\rho v_m D_m}{\mu} > 30\,000",
            r"We = \frac{\rho v_m^2 D_m}{\sigma} > 120",
            r"\tan \theta = \frac{\pi d_m n_m}{u_m}",
        ],
    },
    "mechanical/Q-5209": {
        "group": "pump-stations",
        "slug": "q-5209-pump-stations-in-network",
        "guidance": (
            "Use this to find the pumps to run for one demand, and repeat it for the demands of a day. Give "
            "running to look at one combination, for example with a station out of service. Set "
            "least_storage when the tanks must fill. It is part of the hosted service."
        ),
    },
    "mechanical/Q-6008": {
        "group": "fans-ducts",
        "slug": "q-6008-fan-part-load-power",
        "featured_case": "Q-6008-V1",
        "guidance": (
            "Put the hours of a year at each flow into the profile to compare the controls. Take the "
            "curve of variable pitch blades from the maker and enter it as own_curve. For the payback of "
            "a frequency converter pass the saved energy on to Q-1108."
        ),
        "formulas_latex": [
            r"y_v = 0.35071223 + 0.30850535 x - 0.54137364 x^2 + 0.87198823 x^3",
            r"y_d = 0.37073425 + 0.97250253 x - 0.34240761 x^2",
            r"y_s = 0.0015302446 + 0.0052080574 x + 1.1086242 x^2 - 0.11635563 x^3",
            r"P = y P_0, \quad E = P_0 \sum y(x_i) t_i",
        ],
    },
    "mechanical/Q-7302": {
        "group": "gas-compression",
        "slug": "q-7302-centrifugal-compressor-losses",
        "guidance": (
            "Use this after the main sizes of the impeller are known, to see which loss is largest and what "
            "a change of width, blades or backsweep brings. Repeat it at other flows and speeds for the "
            "shape of the curve. Give recovery to include the diffuser. It is part of the hosted service."
        ),
    },
    "mechanical/Q-8402": {
        "group": "vacuum-systems",
        "slug": "q-8402-multistage-steam-ejector",
        "guidance": (
            "Use this to compare numbers of stages and to size steam and cooling water of a vacuum set. "
            "Lower the condenser temperature to see how fast the steam falls. Set search to yes for better "
            "pressures between the stages. It is part of the hosted service."
        ),
    },
    "mechanical/Q-2007": {
        "group": "centrifugal-pumps",
        "slug": "q-2007-best-number-of-pumps",
        "guidance": (
            "Use this to set the switching points of a pump group or to see whether speed control pays. Move "
            "the flow up and down to find where the best number changes. Take the limits of the flow for one "
            "pump from its data sheet. It is part of the hosted service."
        ),
    },
    "mechanical/Q-2305": {
        "group": "centrifugal-pumps",
        "slug": "q-2305-pump-efficiency-gb13007",
        "guidance": (
            "Use this for the efficiency to ask for in a pump specification, or for a first shaft power when "
            "no curve of a maker is at hand. Take the end of the range for the lowest efficiency over the "
            "allowable flows. For the legal limit in China use the calculation of GB 19762. It is part of "
            "the hosted service."
        ),
    },
    "mechanical/Q-6108": {
        "group": "fans-ducts",
        "slug": "q-6108-duct-branch-balancing",
        "guidance": (
            "Use this after the duct sizes are chosen. Number the sections from the fan outwards and run it "
            "once for each outlet to get all damper settings. The flows without dampers show how much "
            "balancing the system needs. It is part of the hosted service."
        ),
    },
    "mechanical/Q-6301": {
        "group": "fans-ducts",
        "slug": "q-6301-fan-efficiency-grades",
        "guidance": (
            "Use this to choose a fan for the Chinese market or to rate one from its test. Take flow and "
            "pressure at the point of best efficiency, not at the duty point. Grade 1 is the best and grade "
            "3 is the lowest that the standard allows. It is part of the hosted service."
        ),
    },
    "mechanical/Q-6306": {
        "group": "fans-ducts",
        "slug": "q-6306-blower-efficiency-grades",
        "guidance": (
            "Use this to choose or rate an aeration or process blower for the Chinese market from 1 April "
            "2027. Turbo blowers are rated by their efficiency, Roots and screw blowers by the work per "
            "cubic metre of inlet air. Grade 1 is the best and grade 3 is the lowest that the standard "
            "allows. It is part of the hosted service."
        ),
    },
    "mechanical/Q-8013": {
        "group": "displacement-compressors",
        "slug": "q-8013-piston-compressor-off-design",
        "guidance": (
            "Use this when an existing piston compressor gets another suction or discharge pressure, speed "
            "or cooling. A lower suction pressure moves the pressure ratio to the last stage, so look at its "
            "temperature and rod load first. It is part of the hosted service."
        ),
    },
    "mechanical/Q-8014": {
        "group": "displacement-compressors",
        "slug": "q-8014-piston-compressor-package",
        "guidance": (
            "Use this for the first layout of a piston compressor. Let the discharge temperature set the "
            "number of stages, then round the cylinders to sizes that exist and check the rod load. Change "
            "stroke or speed when the piston speed or the load is too high. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/Q-8201": {
        "group": "displacement-compressors",
        "slug": "q-8201-air-compressor-efficiency-grades",
        "guidance": (
            "Use this to compare offers for air compressors or to write the wanted grade into an order. "
            "Enter the input power of the whole package without a dryer. For a variable speed machine all "
            "three test points are needed, because the point at 70 percent counts half. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/Q-9103": {
        "group": "expanders-drives-noise",
        "slug": "q-9103-motor-efficiency-grades",
        "guidance": (
            "Use this to choose a motor for a pump, fan or compressor in China, or to see what a better "
            "grade saves. The three input powers show the difference at full load. Grade 3 is the lowest "
            "that the standard allows. It is part of the hosted service."
        ),
    },
    "mechanical/Q-1001": {
        "group": "machine-selection",
        "slug": "q-1001-flow-head-power-coefficients",
        "featured_case": "Q-1001-V1",
        "guidance": (
            "Use this to compare machines of different size and speed, or to carry a test of a model over "
            "to a larger machine. To scale one duty point directly use mechanical/P-339."
        ),
        "formulas_latex": [
            r"u_2 = \pi D N",
            r"\varphi = \frac{Q}{\frac{\pi}{4} D^2 u_2}, \quad C_Q = \frac{Q}{\omega D^3}",
            r"Y = g H \ \text{or} \ \frac{\Delta p}{\rho}",
            r"\psi = \frac{2 Y}{u_2^2}, \quad C_H = \frac{Y}{(\omega D)^2}",
            r"\lambda_P = \frac{P}{\frac{\rho}{2} \cdot \frac{\pi}{4} D^2 u_2^3}, \quad C_P = \frac{P}{\rho\, \omega^3 D^5}",
            r"\eta = \frac{\rho\, Q\, Y}{P} = \frac{\varphi \psi}{\lambda_P}",
        ],
    },
    "mechanical/Q-1002": {
        "group": "machine-selection",
        "slug": "q-1002-specific-speed-and-diameter",
        "featured_case": "Q-1002-V1",
        "guidance": (
            "Diagrams use different definitions, so check which one yours has before you compare. Give "
            "speed and diameter to place an existing machine. To size a new one, choose a speed that a "
            "motor offers, read the diameter number at the speed number found here, and enter it as "
            "wanted_diameter_number."
        ),
        "formulas_latex": [
            r"\sigma = \sqrt[4]{2 \pi^2}\, \frac{n \sqrt{q}}{60\, Y_s^{0.75}}, \quad \omega_s = \frac{\omega \sqrt{q}}{Y_s^{0.75}}",
            r"\delta = \sqrt[4]{\frac{\pi^2}{8}}\, \frac{D_2 Y_s^{0.25}}{\sqrt{q}}, \quad D_s = \frac{D_2 Y_s^{0.25}}{\sqrt{q}}",
            r"\varphi = \frac{4 q}{\pi D_2^2 u_2} = \frac{1}{\sigma \delta^3}, \quad \psi = \frac{2 Y_s}{u_2^2} = \frac{1}{\sigma^2 \delta^2}",
            r"Y_s = \frac{g H}{N}, \; \frac{\Delta p}{\rho N} \text{ or } \frac{Y}{N}",
        ],
    },
    "mechanical/Q-1005": {
        "group": "machine-selection",
        "slug": "q-1005-specific-speed-conversion",
        "featured_case": "Q-1005-V1",
        "guidance": (
            "Use this when a data sheet or a book gives the specific speed in another system. To compute "
            "it from flow, head and speed use mechanical/P-340."
        ),
        "formulas_latex": [
            r"n_q = \frac{N \sqrt{Q}}{H^{0.75}}",
            r"n_s = 3.65\, n_q",
            r"N_S = n_q \frac{\sqrt{15850.32}}{3.28084^{0.75}} = 51.645\, n_q",
            r"N_J = \sqrt{60}\, n_q",
            r"K = \frac{2 \pi}{60} \cdot \frac{n_q}{g^{0.75}}",
        ],
    },
    "mechanical/Q-1006": {
        "group": "machine-selection",
        "slug": "q-1006-tip-speed-mach-number",
        "featured_case": "Q-1006-V1",
        "guidance": (
            "Give the gas or its speed of sound; for a pump leave both out and use the tip speed alone. "
            "Heavy cold gases such as refrigerants reach high Mach numbers at modest tip speed. For the "
            "speed of sound of a gas see also mechanical/P-404."
        ),
        "formulas_latex": [
            r"u_2 = \pi D_2 N, \quad M_u = \frac{u_2}{a_1}",
            r"a_1 = \sqrt{\frac{k Z R T_1}{M}}",
            r"M_w = \frac{\sqrt{(\pi D_1 N)^2 + c_1^2}}{a_1}",
            r"N_{max} = \frac{\min(u_z, M_z a_1)}{\pi D_2}",
        ],
    },
    "mechanical/Q-1008": {
        "group": "machine-selection",
        "slug": "q-1008-number-of-stages",
        "featured_case": "Q-1008-V1",
        "guidance": (
            "Start with the speed of a two-pole motor. If the specific speed asks for many stages, the "
            "flow is small for the head: a higher speed cuts the number of stages fast. If the tip speed "
            "decides, a stage with a higher head coefficient helps."
        ),
        "formulas_latex": [
            r"i_1 = \left\lceil H \left(\frac{n_{q,min}}{n \sqrt{Q}}\right)^{4/3} \right\rceil",
            r"i_2 = \left\lceil \frac{g H}{\psi u^2} \right\rceil, \quad u = \min(u_{max}, \pi D_{max} n)",
            r"i = \max(i_1, i_2), \quad H_s = \frac{H}{i}, \quad n_q = \frac{n \sqrt{Q}}{H_s^{0.75}}",
            r"u = \sqrt{\frac{g H_s}{\psi}}, \quad D = \frac{u}{\pi n}",
        ],
    },
    "mechanical/Q-1101": {
        "group": "machine-selection",
        "slug": "q-1101-fluid-to-mains-power",
        "featured_case": "Q-1101-V1",
        "guidance": (
            "Use this to go from the duty of any pump, fan or compressor to the power on the electricity "
            "bill. For pumps with a safety margin on the motor use mechanical/P-338. To work back from "
            "measured power use mechanical/Q-1102."
        ),
        "formulas_latex": [
            r"P_u = Q\, \Delta p \ \text{or} \ \rho g Q H \ \text{or} \ P_h",
            r"P_s = \frac{P_u}{\eta_p}, \quad P_2 = \frac{P_s}{\eta_d}",
            r"P_1 = \frac{P_2}{\eta_m \eta_c}, \quad \eta_o = \frac{P_u}{P_1}",
            r"e_V = \frac{P_1}{Q}, \quad E_a = P_1 t_a, \quad r_m = \frac{P_2}{P_N}",
        ],
    },
    "mechanical/Q-1102": {
        "group": "machine-selection",
        "slug": "q-1102-pump-field-efficiency",
        "featured_case": "Q-1102-V1",
        "guidance": (
            "Use this in an energy audit to compare a running pump with its curve. Get the head from the "
            "gauges with mechanical/Q-2302. For the power of a new pump use mechanical/P-338."
        ),
        "formulas_latex": [
            r"P_h = \rho g Q H",
            r"P_1 = P_e \ \text{or} \ \sqrt{3}\, U I \cos \varphi",
            r"\eta_o = \frac{P_h}{P_1}",
            r"P_s = P_1 \eta_m \eta_d, \quad \eta_p = \frac{P_h}{P_s}",
            r"e_V = \frac{P_1}{Q}",
        ],
    },
    "mechanical/Q-1103": {
        "group": "machine-selection",
        "slug": "q-1103-thermodynamic-pump-efficiency",
        "featured_case": "Q-1103-V1",
        "guidance": (
            "A kelvin in water is worth 427 m of head, so for a head of 200 m and an efficiency of 80 % "
            "the rise is only about 0.13 K. Measure the difference directly with matched thermometers and "
            "enter its uncertainty. Water warms a little even in a perfect pump at high pressure, because "
            "it is compressed. The flow follows when the shaft power is known."
        ),
        "formulas_latex": [
            r"e_h = v_m (p_2 - p_1) + \frac{c_2^2 - c_1^2}{2} + g \Delta z",
            r"e_m = h(p_2, t_1 + \Delta T) - h(p_1, t_1) + \frac{c_2^2 - c_1^2}{2} + g \Delta z + q_v",
            r"\eta = \frac{e_h}{e_m}, \quad H = \frac{e_h}{g}, \quad Q = \frac{P \eta_m v_1}{e_m}",
            r"u_\eta = \frac{\eta c_p u_T}{e_m}",
        ],
    },
    "mechanical/Q-1104": {
        "group": "machine-selection",
        "slug": "q-1104-load-profile-energy-cost",
        "featured_case": "Q-1104-V1",
        "guidance": (
            "Split the year into a few states, for example full, three quarter and half flow, and read "
            "head and efficiency for each from the pump curve at the speed it runs. Run it twice, with "
            "throttling and with speed control, to see what a converter saves. For the cost over the "
            "whole life use mechanical/Q-1107."
        ),
        "formulas_latex": [
            r"P_i = \frac{\rho g Q_i H_i}{\eta_i \eta_m \eta_d}",
            r"E = \sum P_i t_i, \quad C = c E, \quad m_e = e E",
            r"e_V = \frac{E}{\sum Q_i t_i}",
        ],
    },
    "mechanical/Q-1105": {
        "group": "machine-selection",
        "slug": "q-1105-pump-flow-control-comparison",
        "featured_case": "Q-1105-V1",
        "guidance": (
            "Use this for a first look at whether a converter pays. With much static head the gain is "
            "small. The speed itself and the point where the flow stops are in mechanical/Q-2003."
        ),
        "formulas_latex": [
            r"H_{sys} = H_s + (H_1 - H_s) \left( \frac{Q}{Q_1} \right)^2, \quad H_{pump} = H_0 r_N^2 - (H_0 - H_1) \left( \frac{Q}{Q_1} \right)^2",
            r"\eta(x) = \eta_1 x (2 - x), \quad x = \frac{Q}{r_N Q_1}",
            r"P = \frac{\rho g Q H}{\eta(x)}, \quad P_n = \frac{P_D}{\eta_c}",
            r"Q_b = Q_1 \sqrt{\frac{H_0 - H_{sys}}{H_0 - H_1}}",
            r"\Delta P = P_v - P_n, \quad \Delta E = \Delta P\, t_a",
        ],
    },
    "mechanical/Q-1107": {
        "group": "machine-selection",
        "slug": "q-1107-pump-life-cycle-cost",
        "featured_case": "Q-1107-V1",
        "guidance": (
            "Use this to compare two offers by their whole cost, or to see what one kilowatt less is "
            "worth. For the payback of a single investment use mechanical/Q-1108. The power from the "
            "mains comes from mechanical/Q-1101."
        ),
        "formulas_latex": [
            r"C_{e1} = P_1 t_a c_e",
            r"a(e) = \sum_{j=1}^{n} \left( \frac{1 + e}{1 + i} \right)^j",
            r"C_E = C_{e1}\, a(e), \quad C_M = (C_m + C_d)\, a(e_m)",
            r"LCC = C_0 + C_E + C_M + \frac{C_x}{(1 + i)^n}, \quad C_a = \frac{LCC}{a(0)}",
        ],
    },
    "mechanical/Q-1108": {
        "group": "machine-selection",
        "slug": "q-1108-energy-saving-payback",
        "featured_case": "Q-1108-V1",
        "guidance": (
            "Use this to decide on a converter, a better motor or a trimmed impeller. The energy saved by "
            "speed control comes from mechanical/Q-1105. To compare whole offers use mechanical/Q-1107."
        ),
        "formulas_latex": [
            r"S = \Delta E\, c_e + S_x, \quad n_s = \frac{C_0}{S}",
            r"x = \frac{1 + e}{1 + i}, \quad C_{max} = S \sum_{j=1}^{n} x^j, \quad NPV = C_{max} - C_0",
            r"n_d = \frac{\ln \left[ 1 - \frac{C_0 (1 - x)}{S x} \right]}{\ln x}",
            r"NPV(IRR) = 0",
        ],
    },
    "mechanical/Q-1201": {
        "group": "machine-selection",
        "slug": "q-1201-pump-curve-fit",
        "featured_case": "Q-1201-V1",
        "guidance": (
            "Use this to turn points read from a data sheet or a test into an equation for a program or a "
            "spreadsheet. For the operating point straight from the points use mechanical/P-341."
        ),
        "formulas_latex": [
            r"H = a_0 + a_1 Q + a_2 Q^2",
            r"\sum_i \left[ H_i - H(Q_i) \right]^2 = \min",
            r"R_2 = 1 - \frac{\sum_i [H_i - H(Q_i)]^2}{\sum_i (H_i - H_m)^2}",
            r"\eta = b_1 Q + b_2 Q^2, \quad Q_b = -\frac{b_1}{2 b_2}, \quad \eta_b = -\frac{b_1^2}{4 b_2}",
        ],
    },
    "mechanical/Q-1202": {
        "group": "machine-selection",
        "slug": "q-1202-test-curve-conversion",
        "featured_case": "Q-1202-V1",
        "guidance": (
            "Use this to turn site or test bench readings into the curve that the maker promised. To "
            "convert a single point use mechanical/P-339, and to fit a parabola through points use "
            "mechanical/Q-1201."
        ),
        "formulas_latex": [
            r"Q_j = Q_t \frac{N}{N_t}, \quad H_j = H_t \left( \frac{N}{N_t} \right)^2",
            r"P_j = P_t \left( \frac{N}{N_t} \right)^3 \frac{\rho}{\rho_t}",
            r"\eta = \frac{\rho g Q H}{P}, \quad \Delta p = \rho g H",
        ],
    },
    "mechanical/Q-1204": {
        "group": "machine-selection",
        "slug": "q-1204-pump-curve-stability",
        "featured_case": "Q-1204-V1",
        "guidance": (
            "Read the points from the maker's curve, closest where it is flat. Standards and buyers ask "
            "for a least rise to shutoff for pumps in parallel; enter the value of your specification as "
            "required_rise. For a fan give the pressure as head of air."
        ),
        "formulas_latex": [
            r"r = \frac{H_0}{H_r} - 1",
            r"\Delta H = H_{max} - H_0",
            r"Q_{st}: \text{ end of the last part where } H \text{ does not fall}",
            r"e = -\frac{dH}{dQ} \cdot \frac{Q_r}{H_r}",
        ],
    },
    "mechanical/Q-2001": {
        "group": "centrifugal-pumps",
        "slug": "q-2001-pump-rated-point-margins",
        "featured_case": "Q-2001-V1",
        "guidance": (
            "Give one margin only once: a margin on the flow already raises the friction head by its "
            "square. Compare the flow without throttling with the best flow of the pump; a pump that runs "
            "far to the right needs more NPSH and power. Then check the real curve of the maker."
        ),
        "formulas_latex": [
            r"Q_r = k_Q Q, \quad H_r = k_H \left(H_s + H_f k_Q^2\right)",
            r"H(q) = H_0 - (H_0 - H_p) \left(\frac{q}{Q_r}\right)^2",
            r"Q_o = \sqrt{\frac{H_0 - H_s}{H_f / Q^2 + (H_0 - H_p) / Q_r^2}}",
            r"H_v = H(Q) - H_s - H_f, \quad x = \frac{H_v}{H(Q)}",
        ],
    },
    "mechanical/Q-2003": {
        "group": "centrifugal-pumps",
        "slug": "q-2003-variable-speed-pump",
        "featured_case": "Q-2003-V1",
        "guidance": (
            "Use this to see how far the speed really drops when the flow is reduced: with static head it "
            "is less than the flow ratio. With points of the curve instead of a parabola use "
            "mechanical/P-341."
        ),
        "formulas_latex": [
            r"H_{sys} = H_s + (H_1 - H_s) \left( \frac{Q}{Q_1} \right)^2",
            r"H_{pump} = H_0 r_N^2 - (H_0 - H_1) \left( \frac{Q}{Q_1} \right)^2",
            r"r_N = \sqrt{\frac{H_s + (H_0 - H_s) (Q / Q_1)^2}{H_0}}",
            r"N_0 = N_1 \sqrt{\frac{H_s}{H_0}}",
            r"r_P = \frac{Q_2 H_2}{Q_1 H_1}",
            r"H_v = (H_0 - H_s) \left[ 1 - \left( \frac{Q_2}{Q_1} \right)^2 \right]",
        ],
    },
    "mechanical/Q-2004": {
        "group": "centrifugal-pumps",
        "slug": "q-2004-impeller-trim-diameter",
        "featured_case": "Q-2004-V1",
        "guidance": (
            "Use this when a pump gives too much head and runs against a throttled valve. Take the larger "
            "diameter of the two laws for the first cut. For the effect of a known diameter use "
            "mechanical/P-339."
        ),
        "formulas_latex": [
            r"H = H_0 - c Q^2, \quad c = \frac{H_0 - H_1}{Q_1^2}",
            r"\text{linear:} \ r_D^2 = \frac{H + c Q^2}{H_0}",
            r"\text{quadratic:} \ H_0 r_D^4 - H r_D^2 - c Q^2 = 0",
            r"D_2 = r_D D_1, \quad \Delta D = D_1 - D_2",
            r"H_f = \frac{H}{r_D^2}, \quad Q_f = \frac{Q}{r_D} \ \text{or} \ \frac{Q}{r_D^2}, \quad r_P = \frac{Q H}{Q_f H_f}",
        ],
    },
    "mechanical/Q-2006": {
        "group": "centrifugal-pumps",
        "slug": "q-2006-unequal-pumps-in-parallel",
        "featured_case": "Q-2006-V1",
        "guidance": (
            "Use this when an old and a new pump, or a large and a small one, feed the same line. For "
            "equal pumps in parallel or in series use mechanical/P-342. For a pump at reduced speed first "
            "convert its two points with mechanical/P-339."
        ),
        "formulas_latex": [
            r"H_j = H_{0j} - a_j Q_j^2, \quad a_j = \frac{H_{0j} - H_{1j}}{Q_{1j}^2}",
            r"Q_j = \sqrt{\frac{H_{0j} - H}{a_j}} \ \text{for } H < H_{0j}, \ \text{else } 0",
            r"\sum Q_j = Q, \quad H = H_s + H_f \left( \frac{Q}{Q_s} \right)^2",
        ],
    },
    "mechanical/Q-2008": {
        "group": "centrifugal-pumps",
        "slug": "q-2008-control-valve-authority",
        "featured_case": "Q-2008-V1",
        "guidance": (
            "Use this before a control valve is ordered, to see whether enough pressure is left for it "
            "and how far it opens. The size with cavitation and fittings comes from mechanical/P-315. "
            "Whether speed control would be cheaper shows mechanical/Q-1105."
        ),
        "formulas_latex": [
            r"H_p(Q) = H_0 - (H_0 - H_1) \left( \frac{Q}{Q_1} \right)^2",
            r"\Delta p = \rho g \left[ H_p(Q) - H_s - H_f \left( \frac{Q}{Q_1} \right)^2 \right]",
            r"N_v = \frac{\Delta p_1}{\Delta p_2}, \quad s_v = \frac{\Delta p_1}{\Delta p_1 + \rho g H_f}",
            r"K_v = Q \sqrt{\frac{100\ \mathrm{kPa}}{\Delta p} \cdot \frac{\rho}{1000}}",
            r"h = 1 + \frac{\ln (K_v / K_{vs})}{\ln R}",
        ],
    },
    "mechanical/Q-2009": {
        "group": "centrifugal-pumps",
        "slug": "q-2009-minimum-flow-bypass",
        "featured_case": "Q-2009-V1",
        "guidance": (
            "Get the least flow from the maker or from mechanical/P-344. An orifice wastes its flow all "
            "year; a valve that opens only below the least flow wastes it only then. For a control valve "
            "use mechanical/Q-2008."
        ),
        "formulas_latex": [
            r"Q_b = Q_{min} - Q_p",
            r"\Delta p = \rho g (H - H_s - h_f)",
            r"v_j = \sqrt{\frac{2 \Delta p}{\rho}}, \quad d = \sqrt{\frac{4 Q_b}{\pi C_d v_j}}",
            r"K_v = Q_b \sqrt{\frac{100\ \mathrm{kPa}}{\Delta p} \cdot \frac{\rho}{1000}}, \quad P_b = \frac{\rho g Q_b H}{\eta}",
        ],
    },
    "mechanical/Q-2010": {
        "group": "centrifugal-pumps",
        "slug": "q-2010-pump-motor-overload-check",
        "featured_case": "Q-2010-V1",
        "guidance": (
            "Use this when a pump may run far out on its curve, for example into an empty pipe, or when a "
            "heavier liquid than planned goes through it."
        ),
        "formulas_latex": [
            r"P_i = \frac{\rho g Q_i H_i}{\eta_i \eta_d}, \quad P_x = \max P_i",
            r"r_m = \frac{P_x}{P_N}, \quad P_r = \frac{P_x}{1 - r}",
            r"\rho_a = \rho \frac{(1 - r) P_N}{P_x}",
        ],
    },
    "mechanical/Q-2011": {
        "group": "centrifugal-pumps",
        "slug": "q-2011-pump-with-other-density",
        "featured_case": "Q-2011-V1",
        "guidance": (
            "Use this when a pump gets a heavier or lighter liquid, or when it is tested with water. The "
            "check over the whole curve is in mechanical/Q-2010. The effect of viscosity is not part of "
            "it."
        ),
        "formulas_latex": [
            r"\Delta p = \rho g H, \quad P = \frac{\rho g Q H}{\eta}",
            r"p_d = p_s + \Delta p_2, \quad \dot m = \rho_2 Q",
            r"H' = H \frac{\rho_1}{\rho_2}, \quad r_N = \sqrt{\frac{\rho_1}{\rho_2}}",
            r"\rho_{max} = \rho_2 \frac{P_N}{P_2}",
        ],
    },
    "mechanical/Q-2102": {
        "group": "centrifugal-pumps",
        "slug": "q-2102-maximum-suction-lift",
        "featured_case": "Q-2102-V1",
        "guidance": (
            "Use this to place a pump over a well, a river or a sump. Take the flow at the end of the "
            "operating range, where the pump needs most NPSH. For the NPSH at a known height use "
            "mechanical/P-337."
        ),
        "formulas_latex": [
            r"p_s = p_a \ \text{or} \ 101.325\, (1 - 2.25577 \cdot 10^{-5} Z)^{5.2559}",
            r"H_a = \frac{p_s + p_g}{\rho g}, \quad H_v = \frac{p_v(t)}{\rho g}",
            r"z_{max} = H_a - H_v - h_f - NPSH_r - m_N",
        ],
    },
    "mechanical/Q-2104": {
        "group": "centrifugal-pumps",
        "slug": "q-2104-npsh-at-another-speed",
        "featured_case": "Q-2104-V1",
        "guidance": (
            "Take the known point from the NPSH curve of the maker. When a pump is slowed down at a "
            "constant flow, the point moves to the right on its curve, so convert the point that has the "
            "new flow after the change. Give the NPSH of the system to see how fast the pump may turn."
        ),
        "formulas_latex": [
            r"Q_2 = Q \frac{n_2}{n}, \quad NPSH_2 = NPSH \left(\frac{n_2}{n}\right)^x",
            r"S = \frac{n \sqrt{q}}{NPSH^{0.75}}, \quad S_c = \frac{S}{\sqrt{1 - \nu^2}}",
            r"n_m = n \left(\frac{NPSH_a}{NPSH}\right)^{1/x}, \quad n_c = \frac{S\, NPSH_a^{0.75}}{\sqrt{q}}",
        ],
    },
    "mechanical/Q-2105": {
        "group": "centrifugal-pumps",
        "slug": "q-2105-largest-speed-from-suction",
        "featured_case": "Q-2105-V1",
        "guidance": (
            "Values of the suction specific speed in US units (rpm, gpm, ft) are 51.6 times those used "
            "here: 11000 in US units is 213. mechanical/Q-1005 converts them. The suction head on offer "
            "comes from mechanical/P-337. A double suction impeller lets the pump turn faster by the root "
            "of two."
        ),
        "formulas_latex": [
            r"N_{max} = S \frac{(NPSH_a/k_N)^{0.75}}{\sqrt{Q/z}}",
            r"N_m = \frac{120 f}{2p} (1 - s) \le N_{max}",
            r"NPSH_n = k_N \left[ \frac{N \sqrt{Q/z}}{S} \right]^{4/3}",
        ],
    },
    "mechanical/Q-2107": {
        "group": "centrifugal-pumps",
        "slug": "q-2107-thoma-cavitation-number",
        "featured_case": "Q-2107-V1",
        "guidance": (
            "The Thoma number suits machines that are tested as models, such as large pumps and pump "
            "turbines. For catalogue pumps compare the suction heads with mechanical/P-337. A negative "
            "highest setting means that the impeller must sit below the water."
        ),
        "formulas_latex": [
            r"NPSH_a = \frac{p_a - p_v}{\rho g} - H_s - h_f, \quad \sigma_p = \frac{NPSH_a}{H}",
            r"H_z = \frac{p_a - p_v}{\rho g} - h_f - k_\sigma \sigma_c H",
        ],
    },
    "mechanical/Q-2108": {
        "group": "centrifugal-pumps",
        "slug": "q-2108-inducer-inlet-diameter-brumfield",
        "featured_case": "Q-2108-V1",
        "guidance": (
            "The source reports cavitation numbers of 0.01 to 0.006 from tests, only for very thin blades "
            "with small blade and wedge angles. Set the blade angle a little above the flow angle. If the "
            "number found is lower than what your blades reach, the speed is too high for the NPSH."
        ),
        "formulas_latex": [
            r"\frac{2 g\, NPSH}{u^2} = \varphi^2 + K (1 + \varphi^2)",
            r"\varphi = \sqrt{\frac{K}{2 (1 + K)}}, \quad NPSH = \frac{0.75\, K u^2}{g}",
            r"D = \sqrt{\frac{4 Q}{\pi (1 - \nu^2) \varphi u}}, \quad u = \pi D n",
            r"S = \frac{n \sqrt{Q}}{NPSH^{0.75}}, \quad \beta = \arctan \varphi",
        ],
    },
    "mechanical/Q-2109": {
        "group": "centrifugal-pumps",
        "slug": "q-2109-npsh-thermodynamic-effect",
        "featured_case": "Q-2109-V1",
        "guidance": (
            "The head for a volume ratio of one shows how strongly a liquid reacts: it is nearly nothing "
            "for cold water and large for hot water, propane or liquid hydrogen. Use it to compare "
            "liquids and to carry a test over from one to another. For a new pump leave the reduction as "
            "a reserve."
        ),
        "formulas_latex": [
            r"\Delta t = B \frac{\rho_v}{\rho_l} \frac{h_v}{c}",
            r"p' = \frac{h_v}{T (1/\rho_v - 1/\rho_l)}, \quad \Delta p_v = p' \Delta t",
            r"\Delta H = \frac{\Delta p_v}{\rho_l g} = B \alpha",
            r"NPSH_h = NPSH_c - \Delta H",
        ],
    },
    "mechanical/Q-2110": {
        "group": "centrifugal-pumps",
        "slug": "q-2110-npsh-with-dissolved-gas",
        "featured_case": "Q-2110-V1",
        "guidance": (
            "Use this for liquids from absorbers, separators and pressurized vessels, where the plain "
            "suction head looks ample. Take the allowed gas share from the maker of the pump; normal "
            "centrifugal pumps stand only a few percent."
        ),
        "formulas_latex": [
            r"\beta = \alpha \frac{T}{273.15}",
            r"\frac{V_g}{V_l} = \beta \left( \frac{p_0 - p_v}{p - p_v} - 1 \right)",
            r"p_g = p_v + \frac{p_0 - p_v}{1 + \frac{y}{(1 - y)\, \beta}}",
            r"NPSH_g = \frac{p_1 - p_g}{\rho g}",
        ],
    },
    "mechanical/Q-2205": {
        "group": "centrifugal-pumps",
        "slug": "q-2205-slurry-pump-duty",
        "featured_case": "Q-2205-V1",
        "guidance": (
            "Pump curves are drawn for water, so look up the pump at the head on water, not at the head "
            "of slurry. Check the motor also for the densest slurry that can occur and for the flow at "
            "the end of the curve."
        ),
        "formulas_latex": [
            r"\rho_m = \rho_l + C_v (\rho_s - \rho_l), \quad C_w = \frac{C_v \rho_s}{\rho_m}",
            r"H_w = \frac{H_m}{R_H}",
            r"P = \frac{\rho_m g Q H_m}{R_\eta \eta_w}, \quad P_M = k P",
            r"m_s = C_v \rho_s Q",
        ],
    },
    "mechanical/Q-2206": {
        "group": "centrifugal-pumps",
        "slug": "q-2206-slurry-pumps-in-series",
        "featured_case": "Q-2206-V1",
        "guidance": (
            "The last pump of the train carries the full pressure, so it decides about casing, seal and "
            "flanges. Start-up on water and a plugged line both count. When the casing does not allow all "
            "pumps in one place, spread them along the pipeline, where friction takes the pressure down "
            "before the next pump."
        ),
        "formulas_latex": [
            r"H_m = R_H H_w, \quad p_1 = p_s + \rho_m g H_m",
            r"p_n = p_s + \rho_m g \left[ z H_m - (z - 1)(z_p + h_f) \right]",
            r"p_c = p_s + \rho_m g \left[ z H_0 - (z - 1) z_p \right]",
            r"P = \frac{\rho_m g Q H_m}{\eta}",
        ],
    },
    "mechanical/Q-2302": {
        "group": "centrifugal-pumps",
        "slug": "q-2302-pump-head-from-gauges",
        "featured_case": "Q-2302-V1",
        "guidance": (
            "Use this to get the head of a running pump for a comparison with its curve. The efficiency "
            "follows with mechanical/Q-1102."
        ),
        "formulas_latex": [
            r"H_p = \frac{p_2 - p_1}{\rho g}",
            r"H_z = z_2 - z_1",
            r"u_i = \frac{4 Q}{\pi d_i^2}, \quad H_u = \frac{u_2^2 - u_1^2}{2 g}",
            r"H = H_p + H_z + H_u + h_l",
        ],
    },
    "mechanical/Q-2303": {
        "group": "centrifugal-pumps",
        "slug": "q-2303-pump-test-uncertainty",
        "featured_case": "Q-2303-V1",
        "guidance": (
            "Take the uncertainty of each instrument at its reading, not at full scale: a gauge of 1 % of "
            "full scale read at half scale has 2 %. The largest share shows which instrument to improve "
            "first."
        ),
        "formulas_latex": [
            r"\eta = \frac{\rho g Q H}{P}",
            r"u_s = \sqrt{u_Q^2 + u_H^2 + u_P^2 + u_\rho^2}, \quad u_r = \frac{k s}{\sqrt{n}}",
            r"u_\eta = \sqrt{u_s^2 + u_r^2}",
            r"u_{QN} = \sqrt{u_Q^2 + u_N^2}, \quad u_{HN} = \sqrt{u_H^2 + 4 u_N^2}, \quad u_{PN} = \sqrt{u_P^2 + 9 u_N^2}",
        ],
    },
    "mechanical/Q-2304": {
        "group": "centrifugal-pumps",
        "slug": "q-2304-china-pump-efficiency-grades",
        "featured_case": "Q-2304-V1",
        "guidance": (
            "Take flow, head and efficiency at the best point of the curve with the full impeller, not at "
            "the duty point. For a double suction pump give the whole flow and choose double: only the "
            "specific speed uses half of it, as in annex B of the standard. Grade 1 is the best."
        ),
        "formulas_latex": [
            r"n_s = \frac{3.65\, n \sqrt{q}}{(H / N)^{0.75}}",
            r"100 \eta_i = -8.44 a^2 - 0.48 b^2 + 0.09 a b + 84.63 a + 8.5 b - C_i \text{ (one stage)}, \quad a = \ln n_s, \; b = \ln Q",
            r"100 \eta_i = -6.93 a^2 - 0.19 b^2 - 0.4 a b + 72.67 a + 8.73 b - C_i \text{ (several stages)}",
            r"\eta_i = \eta_b(\ln Q) - \Delta \eta(n_s) + c_i \text{ (petrochemical)}",
        ],
    },
    "mechanical/Q-2306": {
        "group": "centrifugal-pumps",
        "slug": "q-2306-water-pump-mei-efficiency",
        "featured_case": "Q-2306-V1",
        "guidance": (
            "Give flow and head at the best efficiency point, not at the duty point. With more than one "
            "stage give the head of the whole pump. The limit for MEI 0.4 applies since 1 January 2015; "
            "the regulation names MEI 0.7 as the benchmark without a formula value for it."
        ),
        "formulas_latex": [
            r"n_s = n \frac{\sqrt{Q}}{(H/i)^{0.75}}",
            r"\eta_B = 88.59 x + 13.46 y - 11.48 x^2 - 0.85 y^2 - 0.38 x y - C, \quad x = \ln n_s, \ y = \ln Q",
            r"\eta_P = 0.947\, \eta_B, \quad \eta_O = 0.985\, \eta_B",
        ],
    },
    "mechanical/Q-3001": {
        "group": "centrifugal-pumps",
        "slug": "q-3001-impeller-eye-diameter",
        "featured_case": "Q-3001-V1",
        "guidance": (
            "Without the coefficients the best eye gives the least relative velocity and thus the best "
            "efficiency; with them it gives the least NPSH and is larger. Take a first stage for low NPSH "
            "from the second and the other stages from the first."
        ),
        "formulas_latex": [
            r"c_m = \frac{4 Q}{\pi (D^2 - d_h^2)}, \quad u_1 = \pi D n, \quad w_1 = \sqrt{c_m^2 + u_1^2}",
            r"NPSH = \frac{\lambda_c c_m^2 + \lambda_w w_1^2}{2 g}",
            r"D_o^2 = d_h^2 + \left[2\, \frac{\lambda_c + \lambda_w}{\lambda_w} \left(\frac{4 Q}{\pi^2 n}\right)^2\right]^{1/3}",
            r"\beta_f = \arctan \frac{c_m}{u_1}, \quad \beta_1 = \beta_f + i",
        ],
    },
    "mechanical/Q-3002": {
        "group": "centrifugal-pumps",
        "slug": "q-3002-impeller-velocity-triangle",
        "featured_case": "Q-3002-V1",
        "guidance": (
            "Use this to check an impeller drawing against its duty, or to teach how angle, width and "
            "speed make head. Give a slip factor for a real pump. For the coefficients of the stage use "
            "mechanical/Q-1001."
        ),
        "formulas_latex": [
            r"u_2 = \pi D_2 N, \quad c_{m2} = \frac{Q}{\pi D_2 b_2 \tau_2}",
            r"c_{u2} = \sigma u_2 - \frac{c_{m2}}{\tan \beta_2}",
            r"H_t = \frac{u_2 c_{u2} - u_1 c_{u1}}{g}",
            r"c_2 = \sqrt{c_{m2}^2 + c_{u2}^2}, \quad w_2 = \sqrt{c_{m2}^2 + (u_2 - c_{u2})^2}",
            r"\tan \alpha_2 = \frac{c_{m2}}{c_{u2}}, \quad \tan \beta_f = \frac{c_{m2}}{u_2 - c_{u2}}",
            r"H = \eta_h H_t",
        ],
    },
    "mechanical/Q-3003": {
        "group": "centrifugal-pumps",
        "slug": "q-3003-impeller-slip-factor",
        "featured_case": "Q-3003-V1",
        "guidance": (
            "Use Wiesner's value for a first design and look at the spread of the others as a measure of "
            "the uncertainty. Some books define the slip factor with the ideal swirl instead of the tip "
            "speed; do not mix the two. Enter the result in the calculation of the velocity triangle."
        ),
        "formulas_latex": [
            r"\sigma_W = k \left(1 - \frac{\sqrt{\sin \beta}}{Z^{0.7}}\right)",
            r"\varepsilon_{lim} = e^{-8.16 \sin \beta / Z}, \quad k = 1 - \left(\frac{\varepsilon - \varepsilon_{lim}}{1 - \varepsilon_{lim}}\right)^3 \text{ for } \varepsilon > \varepsilon_{lim}",
            r"\sigma_S = 1 - \frac{\pi \sin \beta}{Z}, \quad \sigma_T = 1 - \frac{1.98}{Z}",
            r"c_u = \sigma_W u - \frac{c_m}{\tan \beta}, \quad H_{th} = \frac{u c_u}{g}",
        ],
    },
    "mechanical/Q-3004": {
        "group": "centrifugal-pumps",
        "slug": "q-3004-impeller-main-dimensions",
        "featured_case": "Q-3004-V1",
        "guidance": (
            "Blade number, blade angle and flow coefficient are the choices of the designer: a steeper "
            "angle makes the impeller smaller but the head curve flatter. Take the flow through one "
            "impeller side for a double suction pump and add both widths. Then size the eye and check the "
            "slip factor for short blades."
        ),
        "formulas_latex": [
            r"\sigma_s = 1 - \frac{\sqrt{\sin \beta_2}}{Z^{0.7}}",
            r"u_2 = \sqrt{\frac{g H}{\eta_h (\sigma_s - \varphi \cot \beta_2)}}, \quad D_2 = \frac{u_2}{\pi n}",
            r"c_m = \varphi u_2, \quad c_u = \frac{g H}{\eta_h u_2}",
            r"b_2 = \frac{Q}{\eta_v \pi D_2 \tau c_m}, \quad \tau = 1 - \frac{Z s}{\pi D_2 \sin \beta_2}",
        ],
    },
    "mechanical/Q-3005": {
        "group": "centrifugal-pumps",
        "slug": "q-3005-volute-casing-sections",
        "featured_case": "Q-3005-V1",
        "guidance": (
            "The swirl moment follows from the head: g times the head over the hydraulic efficiency and "
            "the angular speed, for flow that enters without swirl; mechanical/Q-3002 gives the swirl "
            "velocity behind the impeller. Take constant width for fans and small pumps."
        ),
        "formulas_latex": [
            r"Q_\varphi = Q \frac{\varphi}{360^\circ}",
            r"\text{circle, constant } K: \ X = \frac{Q_\varphi}{2 \pi K}, \quad \rho = X + \sqrt{2 r_3 X}, \quad A = \pi \rho^2",
            r"\text{width } b, \text{ constant } K: \ R = r_3 \exp\left( \frac{Q_\varphi}{K b} \right), \quad A = b (R - r_3)",
            r"\text{constant velocity: } A = \frac{Q_\varphi}{c_3}",
        ],
    },
    "mechanical/Q-3006": {
        "group": "centrifugal-pumps",
        "slug": "q-3006-vaned-diffuser-throat",
        "featured_case": "Q-3006-V1",
        "guidance": (
            "Read the throat velocity ratio from figure 25 of the source at the flow angle behind the "
            "impeller. Set the inlet angle of the vanes to the flow angle found here. If the channel "
            "comes out too long for the casing, use more vanes or a smaller area ratio."
        ),
        "formulas_latex": [
            r"c_2 = \sqrt{c_u^2 + c_m^2}, \quad c_m = \frac{Q}{\pi D_2 b_2}, \quad \tan \alpha_2 = \frac{c_m}{c_u}",
            r"\tan \alpha_3 = \frac{Q}{\pi b_3 c_u D_2}",
            r"c_t = k_t c_2, \quad A_t = \frac{Q}{c_t}, \quad a_t = \frac{A_t}{Z b_3}",
            r"L_o = \sqrt{\frac{A_t}{\pi Z}} \frac{\sqrt{A_r} - 1}{\tan(\theta / 2)}",
            r"c_4 = \frac{c_t}{A_r}, \quad H_r = \frac{c_2^2 - c_4^2}{2 g}, \quad c_p = 1 - \frac{c_4^2}{c_2^2}",
        ],
    },
    "mechanical/Q-3008": {
        "group": "centrifugal-pumps",
        "slug": "q-3008-impeller-disc-friction",
        "featured_case": "Q-3008-V1",
        "guidance": (
            "The power grows with the third power of the speed and the fifth of the diameter, so for a "
            "given head a small fast impeller loses less than a large slow one. This is why pumps of low "
            "specific speed have a poor efficiency. Do not add this loss again if it is already in a "
            "measured efficiency."
        ),
        "formulas_latex": [
            r"Re = \frac{\rho \omega R^2}{\mu}, \quad G_s = \frac{s}{R}",
            r"C_m = \max\left[\frac{\pi}{G_s Re},\ \frac{1.85\, G_s^{0.1}}{Re^{0.5}},\ \frac{0.040}{G_s^{1/6} Re^{0.25}},\ \frac{0.051\, G_s^{0.1}}{Re^{0.2}}\right]",
            r"T = \frac{z}{2} C_m \rho \omega^2 R^5, \quad P_d = T \omega",
            r"P_N = \frac{0.01356\, \rho u^3 D^2}{(\rho u D / \mu)^{0.2}}",
        ],
    },
    "mechanical/Q-3009": {
        "group": "centrifugal-pumps",
        "slug": "q-3009-wear-ring-leakage",
        "featured_case": "Q-3009-V1",
        "guidance": (
            "Give the gap on the radius: half of the clearance on the diameter that drawings show. Take "
            "the pressure at the ring from the maker or as a share of the pump pressure. For what the "
            "wear costs over the years go on with mechanical/Q-9303."
        ),
        "formulas_latex": [
            r"v = \sqrt{\frac{2 \Delta p}{\rho \left( \zeta + f \frac{L}{2 s} \right)}}",
            r"Re = \frac{2 s v \rho}{\mu}, \quad \text{laminar: } f = \frac{96}{Re}, \quad \text{turbulent: } f \text{ from Colebrook with } \frac{\varepsilon}{2 s}",
            r"Q_L = z \pi D s v",
            r"\eta_v = \frac{Q}{Q + Q_L}, \quad P_L = p_t Q_L",
        ],
    },
    "mechanical/Q-3101": {
        "group": "centrifugal-pumps",
        "slug": "q-3101-impeller-axial-thrust",
        "featured_case": "Q-3101-V1",
        "guidance": (
            "The static pressure at the edge of the impeller is about the head less the velocity head at "
            "the outlet, often two thirds to four fifths of the total pressure rise; mechanical/Q-3002 "
            "gives the velocity. With a back wear ring of the same diameter as the front ring and balance "
            "holes only momentum and shaft remain. Set the inner diameter to the shaft when there is no "
            "back ring."
        ),
        "formulas_latex": [
            r"\Delta p(r) = \Delta p_2 - \frac{\rho}{2} (k \omega)^2 (r_2^2 - r^2)",
            r"F_1 = \pi (r_w^2 - r_b^2) \left[ \Delta p_2 - \frac{\rho}{2} (k \omega)^2 \left( r_2^2 - \frac{r_w^2 + r_b^2}{2} \right) \right]",
            r"F_m = \frac{\rho Q^2}{\frac{\pi}{4} D_0^2}",
            r"F_a = i (F_1 - F_m) - p_s \frac{\pi}{4} D_s^2",
        ],
    },
    "mechanical/Q-3103": {
        "group": "centrifugal-pumps",
        "slug": "q-3103-balance-drum-thrust-leakage",
        "featured_case": "Q-3103-V1",
        "guidance": (
            "Add up the thrust of the impellers with mechanical/Q-3101. Leaving a small part of the "
            "thrust, often a tenth, keeps the shaft from floating between both sides of the bearing. The "
            "leakage is pumped again, so its power counts as a loss; compare a longer drum with a "
            "narrower gap."
        ),
        "formulas_latex": [
            r"F_b = \Delta p_b \frac{\pi}{4} (D_b^2 - D_h^2), \quad F_r = F_a - F_b",
            r"D_b = \sqrt{D_h^2 + \frac{4 s_b F_a}{\pi \Delta p_b}}",
            r"\Delta p_b = \frac{\rho}{2} c^2 \left( 1.5 + \frac{f L}{2 s} \right), \quad Q_L = \pi D_b s c",
            r"P_L = Q_L \Delta p_b",
        ],
    },
    "mechanical/Q-3104": {
        "group": "centrifugal-pumps",
        "slug": "q-3104-multistage-pump-axial-thrust",
        "featured_case": "Q-3104-V1",
        "guidance": (
            "Use mechanical/Q-3101 for the pressure beside the shrouds when you know more than the "
            "pressure rise. Leave a part of the thrust on the bearing, so that the rotor always leans to "
            "one side. Back to back stages cancel most of the thrust, but then a long sleeve must hold "
            "half of the pressure."
        ),
        "formulas_latex": [
            r"F_1 = k_s \Delta p \frac{\pi}{4} (D_s^2 - d_h^2), \quad F_i = (z_1 - z_2) F_1",
            r"F_d = k_d (z_1 + z_2) \Delta p \frac{\pi}{4} (D_b^2 - d_h^2)",
            r"F_a = F_i + F_x - F_d",
        ],
    },
    "mechanical/Q-3105": {
        "group": "centrifugal-pumps",
        "slug": "q-3105-pump-radial-thrust-shaft",
        "featured_case": "Q-3105-V1",
        "guidance": (
            "A volute gives its smallest radial thrust near the best flow and much more at low flow and "
            "at overload, so run the calculation for the least flow that is allowed. Pass the bearing "
            "loads on to a bearing life calculation, and keep the deflection well below the radial "
            "clearance."
        ),
        "formulas_latex": [
            r"F_r = K \rho g H D B",
            r"F_A = F \left(1 + \frac{a}{l}\right), \quad F_B = F \frac{a}{l}",
            r"M = F a, \quad \sigma = \frac{32 M}{\pi d_a^3}",
            r"y = \frac{F a^2}{3 E} \left(\frac{a}{I_a} + \frac{l}{I_l}\right), \quad I = \frac{\pi d^4}{64}",
        ],
    },
    "mechanical/Q-3106": {
        "group": "centrifugal-pumps",
        "slug": "q-3106-vertical-pump-thrust",
        "featured_case": "Q-3106-V1",
        "guidance": (
            "The head nearly vanishes while the column fills, but the flow is large, so light rotors jump "
            "up for a moment. Throttle the start, or fit a bearing that holds upthrust. Check the "
            "downward load at the head of a closed valve, since that is what the motor bearing has to "
            "survive."
        ),
        "formulas_latex": [
            r"F_h = z k_s \rho g H_1 \frac{\pi}{4} (D_s^2 - d_s^2)",
            r"W = m g \left( 1 - s_l \frac{\rho}{\rho_r} \right)",
            r"F_m = \frac{z \rho Q^2}{A_0}, \quad A_0 = \frac{\pi}{4} (D_0^2 - d_s^2)",
            r"F_a = F_h + W - F_m, \quad F_s = s_a F_h + W - \frac{z \rho Q_a^2}{A_0}",
        ],
    },
    "mechanical/Q-3203": {
        "group": "centrifugal-pumps",
        "slug": "q-3203-critical-speed-separation-margin",
        "featured_case": "Q-3203-V1",
        "guidance": (
            "Calculate the critical speeds with mechanical/M-2104 to M-2108 first. For a drive with "
            "variable speed enter the whole range, since a resonance somewhere inside can hardly be "
            "avoided by operators; lock out a band of speeds if nothing else helps."
        ),
        "formulas_latex": [
            r"N_r = \frac{N_c}{k}",
            r"m = \frac{N_a - N_r}{N_a} \;\text{below}, \quad m = \frac{N_r - N_b}{N_b} \;\text{above}",
        ],
    },
    "mechanical/Q-3206": {
        "group": "centrifugal-pumps",
        "slug": "q-3206-blade-pass-frequency",
        "featured_case": "Q-3206-V1",
        "guidance": (
            "Use this to name the peaks of a vibration or noise spectrum, or to keep pipe spans and "
            "supports away from the blade frequency. With a variable speed drive check the lowest and the "
            "highest speed."
        ),
        "formulas_latex": [
            r"f_1 = \frac{N}{60}, \quad f_2 = 2 f_1",
            r"f_B = \frac{z N}{60}, \quad f_{2B} = 2 f_B, \quad f_{3B} = 3 f_B",
            r"s_f = \frac{|f_n - f_x|}{f_x}",
            r"N_r = \frac{60 f_n}{z}",
        ],
    },
    "mechanical/Q-3207": {
        "group": "centrifugal-pumps",
        "slug": "q-3207-pump-casing-wall-thickness",
        "featured_case": "Q-3207-V1",
        "guidance": (
            "Use the highest pressure the casing can see: suction pressure plus the head at zero flow "
            "with the densest liquid. A volute of large section close to the shaft has a much higher "
            "stress on its inner side than a cylinder. Double volutes carry part of the load in the rib "
            "and are stiffer."
        ),
        "formulas_latex": [
            r"t_o = \frac{f p d}{2 \sigma_z E - f p}, \quad t_n = t_o + c",
            r"\text{cylinder: } f = 1; \quad \text{volute: } f = \frac{2 R_c - r}{2 (R_c - r)}, \quad r = \frac{d}{2}",
            r"\sigma = \frac{f p (d + s)}{2 s}, \quad s = t - c",
            r"p_t = k p, \quad u = \frac{\sigma}{\sigma_z E}",
        ],
    },
    "mechanical/Q-3208": {
        "group": "centrifugal-pumps",
        "slug": "q-3208-impeller-centrifugal-stress",
        "featured_case": "Q-3208-V1",
        "guidance": (
            "Use it to see whether a tip speed is reasonable before the design goes further. Split the "
            "blade mass between the two shrouds of a closed impeller and check each. Compare the growth "
            "of the bore with the interference of the shrink fit: when the bore grows more than the fit, "
            "the impeller comes loose."
        ),
        "formulas_latex": [
            r"\sigma_d = \frac{\rho \omega^2}{16} \left[(3 + \nu) D_2^2 + (1 - \nu) d^2\right], \quad \omega = k_o \frac{\pi n}{30}",
            r"p_b = \frac{m_b \omega^2 D_b}{2 \pi D_2 t}",
            r"\sigma_b = \frac{2 p_b D_2^2}{D_2^2 - d^2}",
            r"\sigma_t = \sigma_d + \sigma_b, \quad \Delta_d = \frac{d\, \sigma_t}{E}, \quad n_{zul} = k_o n \sqrt{\frac{\sigma_{zul}}{\sigma_t}}",
        ],
    },
    "mechanical/Q-3302": {
        "group": "centrifugal-pumps",
        "slug": "q-3302-mechanical-seal-flush-flow",
        "featured_case": "Q-3302-V1",
        "guidance": (
            "Take the heat of the faces from mechanical/M-8208. Take the vapour pressure at the outlet "
            "temperature, not at the inlet. For water a rise of a few kelvin is common; hydrocarbons near "
            "their boiling point need less."
        ),
        "formulas_latex": [
            r"q_n = \frac{P_f + P_h}{\rho c \Delta T}",
            r"\Delta T_a = \frac{P_f + P_h}{\rho c q_f}, \quad t_o = t_f + \Delta T_a",
            r"d = \sqrt{\frac{4 q_f}{\pi C_d \sqrt{2 \Delta p/\rho}}}",
        ],
    },
    "mechanical/Q-3304": {
        "group": "centrifugal-pumps",
        "slug": "q-3304-magnetic-drive-pump-cooling",
        "featured_case": "Q-3304-V1",
        "guidance": (
            "Liquids close to their boiling point, such as liquefied gases and solvents, need the most "
            "care. Return the cooling flow to the discharge side or to the suction vessel rather than to "
            "the impeller eye when the reserve is small. A shell of ceramic or plastic has no eddy "
            "losses, so only the friction is left."
        ),
        "formulas_latex": [
            r"P_h = P_e + P_f, \quad \Delta t = \frac{P_h}{\rho Q_c c}",
            r"Q_{min} = \frac{P_h}{\rho c (t_s - \Delta t_r - t_1)}",
            r"t_b = \frac{\rho V c (t_s - t_1)}{P_h}",
        ],
    },
    "mechanical/Q-3306": {
        "group": "centrifugal-pumps",
        "slug": "q-3306-bearing-housing-temperature",
        "featured_case": "Q-3306-V1",
        "guidance": (
            "Take the friction heat from a bearing calculation. Still air gives a small heat transfer "
            "coefficient, a fan on the shaft a much larger one. If the housing runs too hot, look first "
            "at too much oil or grease, then at fins or a fan, and at cooling water last."
        ),
        "formulas_latex": [
            r"t_o = t_a + \frac{P_f + P_c}{\alpha A}",
            r"P_a = \alpha A (t_z - t_a), \quad P_w = P_f + P_c - P_a",
            r"q_w = \frac{P_w}{\rho c \Delta t}, \quad A_o = \frac{P_f + P_c}{\alpha (t_z - t_a)}",
        ],
    },
    "mechanical/Q-4001": {
        "group": "displacement-pumps",
        "slug": "q-4001-reciprocating-pump-flow",
        "featured_case": "Q-4001-V1",
        "guidance": (
            "Use this for boiler feed, high pressure cleaning, slurry and dosing pumps with a crank. The "
            "head lost by acceleration in the suction pipe is in mechanical/P-345. The power follows with "
            "mechanical/P-338."
        ),
        "formulas_latex": [
            r"V_g = z \frac{\pi}{4} D^2 s, \quad \text{double:} \ z \frac{\pi}{4} (2 D^2 - d^2)\, s",
            r"Q_t = V_g N, \quad Q = \eta_v Q_t",
            r"u_m = \frac{2 s N}{60}",
            r"q(\theta) = \sum_i A_i \max \left( 0, \sin \left( \theta + \frac{2 \pi i}{z} \right) \right)",
            r"\delta_Q = \frac{q_{max} - q_{min}}{q_m}, \quad r_Q = \frac{q_{max}}{q_m}",
        ],
    },
    "mechanical/Q-4002": {
        "group": "displacement-pumps",
        "slug": "q-4002-plunger-pump-volumetric-efficiency",
        "featured_case": "Q-4002-V1",
        "guidance": (
            "Two values are in use: at suction pressure the mass flow follows directly, at discharge "
            "pressure the volume in the line. Water at room temperature has a bulk modulus of about 2200 "
            "MPa. The swept volume comes from mechanical/Q-4001."
        ),
        "formulas_latex": [
            r"r = \exp\left( \frac{p_2 - p_1}{K} \right)",
            r"\eta_c = 1 - c (r - 1), \quad \eta_v = \eta_c (1 - s_v)(1 - s_l), \quad \eta_{v2} = \frac{\eta_v}{r}",
            r"Q_1 = \eta_v V_s, \quad Q_2 = \eta_{v2} V_s",
            r"x_d = (1 + c)\left( 1 - \frac{1}{r} \right), \quad x_s = c (r - 1), \quad \cos \varphi = 1 - 2 x",
        ],
    },
    "mechanical/Q-4003": {
        "group": "displacement-pumps",
        "slug": "q-4003-reciprocating-pump-flow-pulsation",
        "featured_case": "Q-4003-V1",
        "guidance": (
            "Use this to see how much a plunger pump pulses, before you choose a damper. The gas volume "
            "of the damper comes from mechanical/F-6108. The acceleration head in the suction pipe is in "
            "mechanical/P-345."
        ),
        "formulas_latex": [
            r"x(\varphi) = 1 - \cos \varphi + \frac{1 - \sqrt{1 - \lambda^2 \sin^2 \varphi}}{\lambda}",
            r"q(\varphi) = \sum_j \max \left( 0, \left. \frac{dx}{d\varphi} \right|_{\varphi + 2 \pi j / n} \right)",
            r"q_m = \frac{n}{\pi}, \quad \delta = \frac{q_{max} - q_{min}}{q_m}",
            r"\Delta V = \max_\varphi \int (q - q_m)\, d\varphi - \min_\varphi \int (q - q_m)\, d\varphi",
        ],
    },
    "mechanical/Q-4004": {
        "group": "displacement-pumps",
        "slug": "q-4004-plunger-pump-crank-torque",
        "featured_case": "Q-4004-V1",
        "guidance": (
            "The torque ratio shows why one or two plungers need a flywheel or a strong gear while three "
            "and more run evenly. For a double acting piston or a compressor use mechanical/Q-8006. The "
            "allowed load is on the name plate of the power end."
        ),
        "formulas_latex": [
            r"F = p_2 \frac{\pi d^2}{4}",
            r"F_c = \frac{F}{\sqrt{1 - \lambda^2}}, \quad F_s = \frac{F \lambda}{\sqrt{1 - \lambda^2}}",
            r"T(\varphi) = \frac{\pi d^2}{4} \cdot \frac{s}{2} \sum_j p_j\, x'(\varphi_j), \quad x' = \sin \varphi + \frac{\lambda \sin \varphi \cos \varphi}{\sqrt{1 - \lambda^2 \sin^2 \varphi}}",
            r"T_m = \frac{(p_2 - p_1) \frac{\pi d^2}{4} s n}{2 \pi}, \quad P = \frac{2 \pi N T_m}{\eta_m}",
        ],
    },
    "mechanical/Q-4005": {
        "group": "displacement-pumps",
        "slug": "q-4005-reciprocating-pump-npsh",
        "featured_case": "Q-4005-V1",
        "guidance": (
            "Use this for plunger, piston and diaphragm pumps. With a damper close to the pump give only "
            "the length between the two. The friction loss comes from mechanical/P-303 and the like; for "
            "centrifugal pumps use mechanical/P-337."
        ),
        "formulas_latex": [
            r"q(\varphi) = \frac{\pi Q}{n} \sum_j \max(0, x'(\varphi_j)), \quad x' = \sin \varphi + \frac{\lambda \sin \varphi \cos \varphi}{\sqrt{1 - \lambda^2 \sin^2 \varphi}}",
            r"h(\varphi) = \frac{L}{g A} \frac{dq}{dt} + h_f \left( \frac{q}{Q} \right)^2, \quad h_w = \max_\varphi h(\varphi)",
            r"NPSH_m = \frac{p_s - p_v}{\rho g} + H_z - h_f",
            r"NPSH_a = \frac{p_s - p_v}{\rho g} + H_z - h_w",
        ],
    },
    "mechanical/Q-4006": {
        "group": "displacement-pumps",
        "slug": "q-4006-pulsation-dampener-pump-constant",
        "featured_case": "Q-4006-V1",
        "guidance": (
            "Take the least operating pressure for the precharge: below it the bladder rests on the "
            "bottom and the dampener does nothing. Compare the result with the accumulator method, which "
            "works with the gas law instead of a constant."
        ),
        "formulas_latex": [
            r"V_s = \frac{\pi}{4} d^2 s",
            r"V_o = \frac{V_s}{r \delta C}, \quad C = 1.5,\ 2,\ 7",
            r"k = \frac{T_{max}}{T_{min}} \frac{p_{max}}{p_{min}}, \quad V = k V_o",
        ],
    },
    "mechanical/Q-4007": {
        "group": "displacement-pumps",
        "slug": "q-4007-pump-valve-lift-velocity",
        "featured_case": "Q-4007-V1",
        "guidance": (
            "Lower lift means softer closing but a faster gap. The product of lift and speed decides how "
            "hard the valve hits, so slow pumps may lift more. For viscous or abrasive liquids choose a "
            "low velocity. The suction head with the valve loss follows from mechanical/Q-4005."
        ),
        "formulas_latex": [
            r"q_p = \frac{\pi}{4} d_p^2 \frac{s_h}{2} \omega \frac{\max x'}{z}, \quad x' = \sin\varphi + \frac{\lambda \sin\varphi \cos\varphi}{\sqrt{1 - \lambda^2 \sin^2\varphi}}",
            r"c_s = \frac{q_p}{\frac{\pi}{4} d_s^2 (1 - s_w)}",
            r"c_g = \frac{q_p}{\pi d_s h \cos\alpha}, \quad h_n = \frac{q_p}{\pi d_s c_z \cos\alpha}",
        ],
    },
    "mechanical/Q-4008": {
        "group": "displacement-pumps",
        "slug": "q-4008-dosing-pump-setting",
        "featured_case": "Q-4008-V1",
        "guidance": (
            "Use this for chlorine, coagulant, acid, inhibitor or antiscalant. Take strength and density "
            "from the data sheet of the solution. Dose means the active substance and not the trade "
            "product."
        ),
        "formulas_latex": [
            r"m_d = \frac{Q_w c_d}{1000}",
            r"q_s = \frac{1000\, m_d}{w \rho_s}",
            r"y_q = \frac{q_s}{q_{max}} = x_s x_f",
            r"V_d = 24 q_s, \quad t_T = \frac{V_T}{V_d}",
        ],
    },
    "mechanical/Q-4009": {
        "group": "displacement-pumps",
        "slug": "q-4009-diaphragm-pump-air-consumption",
        "featured_case": "Q-4009-V1",
        "guidance": (
            "These pumps are handy but use many times the energy of a motor pump. A regulator that sets "
            "the air pressure just above the need saves most. Take the energy per free air from your "
            "compressor, often near 0.1 to 0.12 kWh per cubic metre. mechanical/F-9307 gives the cost of "
            "the air."
        ),
        "formulas_latex": [
            r"n = \frac{Q}{\eta_v V_s}",
            r"q_a = n V_s (1 + s_d) \frac{p_g + p_a}{p_a}",
            r"P_h = Q \Delta p, \quad P_e = q_a e_c, \quad \eta = \frac{P_h}{P_e}, \quad C = P_e t c",
        ],
    },
    "mechanical/Q-4101": {
        "group": "displacement-pumps",
        "slug": "q-4101-rotary-pump-slip",
        "featured_case": "Q-4101-V1",
        "guidance": (
            "Take the slip from one point of the maker's curve or from your own test: displacement times "
            "speed less the flow. For water-like liquids choose turbulent. Pumps of oil hydraulics are in "
            "mechanical/F-2101."
        ),
        "formulas_latex": [
            r"Q_{th} = V_g N, \quad Q = Q_{th} - Q_s, \quad \eta_v = \frac{Q}{Q_{th}}",
            r"\text{laminar: } Q_s = Q_{s0} \frac{\Delta p}{\Delta p_0} \cdot \frac{\mu_0}{\mu}",
            r"\text{turbulent: } Q_s = Q_{s0} \sqrt{\frac{\Delta p}{\Delta p_0}}",
            r"P_h = \Delta p\, Q, \quad P = \frac{\Delta p\, Q_{th}}{\eta_m}, \quad N_0 = \frac{Q_s}{V_g}",
        ],
    },
    "mechanical/Q-4104": {
        "group": "displacement-pumps",
        "slug": "q-4104-displacement-pump-relief-return",
        "featured_case": "Q-4104-V1",
        "guidance": (
            "A displacement pump never may run against a closed line without a relief valve before the "
            "first shut-off valve. An internal valve protects the pump for a short time only, because the "
            "few litres inside heat up quickly: compare the time with that until somebody notices. Lead "
            "the return line to the tank, away from the suction pipe."
        ),
        "formulas_latex": [
            r"Q_r = Q_p - Q_l, \quad p_m = p_o (1 + a)",
            r"P = \frac{Q_p (p_m - p_s)}{\eta}, \quad P_h = P \frac{Q_r}{Q_p}",
            r"\Delta t_1 = \frac{p_m - p_s}{\eta \rho c_l}, \quad d = \sqrt{\frac{4 Q_r}{\pi c}}",
            r"r_t = \frac{P_h}{\rho V c_l}, \quad t_z = \frac{\Delta t_z}{r_t}",
        ],
    },
    "mechanical/Q-4105": {
        "group": "displacement-pumps",
        "slug": "q-4105-peristaltic-pump-flow-hose",
        "featured_case": "Q-4105-V1",
        "guidance": (
            "The hose lives by the number of squeezes, not by the hours, so a larger pump that turns "
            "slowly costs less in hoses. Abrasive or thick liquids want a slow pump. To set a dose use "
            "mechanical/Q-4008."
        ),
        "formulas_latex": [
            r"V_t = \frac{\pi}{4} d_i^2 (\pi D_t - z l_c)",
            r"Q = V_t N (1 - s)",
            r"n_h = z N, \quad L_h = \frac{n_f}{n_h}",
            r"P = \frac{Q \Delta p}{\eta}",
        ],
    },
    "mechanical/Q-4201": {
        "group": "displacement-pumps",
        "slug": "q-4201-liquid-jet-pump-design",
        "featured_case": "Q-4201-V1",
        "guidance": (
            "Choose the head ratio that you need, then vary the area ratio: a small one draws much flow "
            "against little head, a large one draws little flow against much head. Efficiencies around 30 "
            "% are normal, so the jet pump is chosen for having no moving parts. Check the least suction "
            "pressure, because cavitation limits most deep well and high lift pumps."
        ),
        "formulas_latex": [
            r"m = \frac{M R}{1 - R}, \quad B = (1 + K_t + K_d) R^2 (1 + M)^2",
            r"N = \frac{2 R + \frac{2 R^2 M^2}{1 - R} - B - (1 + K_s) m^2}{1 + K_p - 2 R - \frac{2 R^2 M^2}{1 - R} + B}",
            r"\eta = M N, \quad p_D = \frac{N p_1 + p_2}{1 + N}",
            r"c_n = \sqrt{\frac{2 (p_1 - p_2)/\rho}{(1 + K_p) - (1 + K_s) m^2}}",
            r"p_{2r} = p_v + \sigma_L \frac{\rho}{2} (m c_n)^2",
        ],
    },
    "mechanical/Q-4204": {
        "group": "displacement-pumps",
        "slug": "q-4204-air-lift-pump",
        "featured_case": "Q-4204-V1",
        "guidance": (
            "More submergence saves air: compare a few depths. Use the water level while pumping, not at "
            "rest. Size the compressor for the pressure at rest, which is higher when the level falls "
            "during pumping, and add the loss of the air pipe."
        ),
        "formulas_latex": [
            r"\frac{S}{L} - (1 - \alpha) = \frac{v_w^2}{2 g L} \left[(K + 1) + (K + 2) \frac{Q_m}{Q_w}\right], \quad L = S + H, \quad K = \frac{f L}{D}",
            r"\alpha = \frac{j_a}{1.2 (j_a + v_w) + 0.35 \sqrt{g D}}, \quad j_a = \frac{4 Q_m}{\pi D^2}",
            r"Q_a = Q_m \frac{p_a + p_g / 2}{p_a}, \quad p_g = \rho g S",
            r"\eta = \frac{\rho g H Q_w}{p_a Q_a \ln(1 + p_g / p_a)}",
        ],
    },
    "mechanical/Q-4205": {
        "group": "displacement-pumps",
        "slug": "q-4205-hydraulic-ram-pump",
        "featured_case": "Q-4205-V1",
        "guidance": (
            "Measure the steady velocity with the waste valve held open. A valve that closes early gives "
            "a good efficiency but little water; a late closure gives more water and wastes more. Set the "
            "closing velocity by the weight or the stroke of the waste valve, and compare the strokes per "
            "minute with the pump on site."
        ),
        "formulas_latex": [
            r"t_a = \frac{L c_M}{2 g H} \ln \frac{1 + \lambda}{1 - \lambda}, \quad \lambda = \frac{c_p}{c_M}",
            r"V_w = \frac{A L c_M^2}{2 g H} \ln \frac{1}{1 - \lambda^2}",
            r"c_J = \frac{g (h + h_f - H)}{a}, \quad k = \left\lfloor \frac{c_p/c_J + 1}{2} \right\rfloor",
            r"t_d = \frac{2 k L}{a}, \quad V_q = A t_d (c_p - k c_J)",
            r"q = \frac{V_q}{t_a + t_d + t_r}, \quad \eta = \frac{V_q h}{(V_w + V_q) H}",
        ],
    },
    "mechanical/Q-4206": {
        "group": "displacement-pumps",
        "slug": "q-4206-priming-time-suction-line",
        "featured_case": "Q-4206-V1",
        "guidance": (
            "The air flow while priming is in the data of the pump or follows from its priming time on a "
            "test pipe. Keep the suction pipe short and no wider than needed, for its air has to go "
            "first. Whether the primed pump then runs without cavitation is a separate question, "
            "mechanical/P-337."
        ),
        "formulas_latex": [
            r"p(h) = p_a - \rho g h, \quad V(h) = V_0 + A L \left( 1 - \frac{h}{H_s} \right)",
            r"\frac{d(p V)}{dt} = -S p \left( 1 - \frac{p_0}{p} \right)",
            r"t = \frac{1}{S} \int_0^{H_s} \frac{\rho g V + A L\, p/H_s}{p - p_0}\, dh",
        ],
    },
    "mechanical/Q-4207": {
        "group": "pump-stations",
        "slug": "q-4207-solar-water-pump",
        "featured_case": "Q-4207-V1",
        "guidance": (
            "Use this for a first size of array, pump and tank for a village, a herd or a drip "
            "irrigation. Take the energy of the sun from a map or a table of the site. The array factor "
            "and the efficiency of the pump set come from the maker."
        ),
        "formulas_latex": [
            r"E_h = \rho g V_d H, \quad E_e = \frac{E_h}{\eta_p}",
            r"P_p = \frac{E_e\, G_0}{E_s f_a}, \quad G_0 = 1\ \mathrm{kW/m^2}",
            r"Q_p = \frac{P_p f_a \eta_p}{\rho g H}",
            r"A_m = \frac{P_p}{G_0 \eta_m}, \quad V_t = n_d V_d",
        ],
    },
    "mechanical/Q-4208": {
        "group": "displacement-pumps",
        "slug": "q-4208-hand-pump-flow-effort",
        "featured_case": "Q-4208-V1",
        "guidance": (
            "Deep wells need a small bore: the force grows with bore squared and lift. A longer lever "
            "lowers the force but lengthens the way of the hand, and the power stays the same. Balance "
            "heavy steel rods with a weight at the handle."
        ),
        "formulas_latex": [
            r"Q = \frac{\pi}{4} d^2 s n \eta_v",
            r"F_r = \rho g (H + h_f) \frac{\pi}{4} d^2 + m_r g, \quad F_h = \frac{F_r}{i \eta_m}",
            r"P = F_h i s n, \quad P_h = \rho g Q H",
        ],
    },
    "mechanical/Q-4301": {
        "group": "expanders-drives-noise",
        "slug": "q-4301-pump-as-turbine-selection",
        "featured_case": "Q-4301-V1",
        "guidance": (
            "Look for a pump whose best point in pump mode lies near the flow and head found, and inside "
            "the spread. A pump as a turbine has no guide vanes, so its efficiency falls fast away from "
            "its best point: put a bypass beside it when the flow of the site changes."
        ),
        "formulas_latex": [
            r"C_H = -0.000025 n_P^3 + 0.003615 n_P^2 - 0.177396 n_P + 4.369965",
            r"C_Q = 0.000221 n_P^2 - 0.022823 n_P + 1.963005",
            r"n_T = \frac{n \sqrt{Q_T}}{H_T^{3/4}} = n_P \frac{\sqrt{C_Q}}{C_H^{3/4}}",
            r"Q_P = \frac{Q_T}{C_Q}, \quad H_P = \frac{H_T}{C_H}",
            r"P = \rho g Q_T H_T \eta_T \eta_g",
        ],
    },
    "mechanical/Q-4303": {
        "group": "displacement-pumps",
        "slug": "q-4303-hydraulic-power-recovery-turbine",
        "featured_case": "Q-4303-V1",
        "guidance": (
            "Rich solvent of gas scrubbers and the brine of reverse osmosis are the usual cases. An "
            "overrunning clutch lets the pump run without the turbine and frees it when the flow is too "
            "small, for below the idle flow the turbine brakes the pump. A control valve in parallel must "
            "take the flow that the turbine cannot swallow."
        ),
        "formulas_latex": [
            r"P_h = Q_t (p_1 - p_2), \quad P_t = P_h \eta_t \eta_c",
            r"P_m = P_p - P_t, \quad r = \frac{P_t}{P_p}",
            r"E = \frac{P_t t}{\eta_m}, \quad S = E c, \quad t_p = \frac{K}{S}",
        ],
    },
    "mechanical/Q-5001": {
        "group": "pump-stations",
        "slug": "q-5001-wet-well-volume",
        "featured_case": "Q-5001-V1",
        "guidance": (
            "Use this for sewage lift stations, drain sumps and booster tanks without pressure. Ask the "
            "maker of the motor for the allowed starts. The least water level follows from "
            "mechanical/P-346."
        ),
        "formulas_latex": [
            r"T = \frac{V_a}{Q_i} + \frac{V_a}{Q_p - Q_i}, \quad \text{least at} \ Q_i = \frac{Q_p}{2}",
            r"V_a = \frac{Q_p}{4 Z n} \ \text{or} \ V, \quad Z_m = \frac{Q_p}{4 V_a n}",
            r"T_m = \frac{60}{Z_m}, \quad h_a = \frac{V_a}{A}",
            r"t_1 = \frac{60 V_a}{Q_i}, \quad t_2 = \frac{60 V_a}{Q_p - Q_i}, \quad Z_i = \frac{60}{n (t_1 + t_2)}",
        ],
    },
    "mechanical/Q-5003": {
        "group": "pump-stations",
        "slug": "q-5003-wet-well-switching-levels",
        "featured_case": "Q-5003-V1",
        "guidance": (
            "Use this after mechanical/Q-5001 to set the switches. Take the flows from the crossing of "
            "the system curve with one, two and three pumps, see mechanical/P-342; two pumps give less "
            "than twice the flow."
        ),
        "formulas_latex": [
            r"V_k = \frac{Q_k - Q_{k-1}}{4 Z}",
            r"z_1 = z_0 + \max \left( \frac{V_1}{A};\ h_s \right)",
            r"z_{sk} = z_0 + (k - 1) h_s, \quad z_k = \max \left( z_{sk} + \frac{V_k}{A};\ z_{k-1} + h_s \right)",
            r"z_a = z_{last} + h_s, \quad t_f = \frac{60 A (z_f - z_a)}{Q_i}",
        ],
    },
    "mechanical/Q-5005": {
        "group": "pump-stations",
        "slug": "q-5005-pump-station-storage-routing",
        "featured_case": "Q-5005-V1",
        "guidance": (
            "Enter the start and stop levels as volumes, from the table of level against volume of the "
            "station. Run the case once more without the largest pump: the station should still hold the "
            "storm then. Keep adding points of the inflow until the pumps have emptied the storage."
        ),
        "formulas_latex": [
            r"\frac{dV}{dt} = Q_{in}(t) - \sum Q_i",
            r"\text{on at } V = V_{1,i}, \quad \text{off at } V = V_{2,i}",
            r"V_e = V_0 + V_{in} - V_{out} - V_s",
        ],
    },
    "mechanical/Q-5009": {
        "group": "pump-stations",
        "slug": "q-5009-trash-rack-head-loss",
        "featured_case": "Q-5009-V1",
        "guidance": (
            "Design the pump sump for the rack in its dirty state: at half clogging the loss is several "
            "times that of the clean rack. Take the loss off the level at the pump when you check the "
            "NPSH and the submergence, and use the allowed loss as the signal to clean the rack."
        ),
        "formulas_latex": [
            r"O = 1 - (1 - O_s) \frac{e}{b + e}, \quad O_C = O + (1 - O) C",
            r"\xi = a \left(\frac{O_C}{1 - O_C}\right)^{1.6} (1 - \cos \beta)^{0.39}, \quad a = 2.89\ \text{or}\ 1.70",
            r"V_1 = \frac{Q}{B H_1}, \quad \Delta h = \xi \frac{V_1^2}{2 g}",
            r"V_g = \frac{V_1}{1 - O_C}",
        ],
    },
    "mechanical/Q-5101": {
        "group": "pump-stations",
        "slug": "q-5101-pump-trip-run-down",
        "featured_case": "Q-5101-V1",
        "guidance": (
            "Use this to see early whether a pipeline needs a surge analysis and whether a flywheel of "
            "sensible size can help. The wave speed is in mechanical/P-501 and the pressure rise in "
            "mechanical/P-502."
        ),
        "formulas_latex": [
            r"M = \frac{P}{\omega}, \quad J \frac{d \omega}{d t} = -M \left( \frac{\omega}{\omega_0} \right)^2",
            r"\frac{\omega}{\omega_0} = \frac{1}{1 + t / t_c}, \quad t_c = \frac{J \omega}{M}",
            r"T_r = \frac{2 L}{a}, \quad r_N = \frac{1}{1 + T_r / t_c}",
            r"J_n = \frac{T_r M}{\omega (1 / r_w - 1)}, \quad J_f = J_n - J",
            r"E = \frac{J \omega^2}{2}",
        ],
    },
    "mechanical/Q-5106": {
        "group": "pump-stations",
        "slug": "q-5106-pump-starting-time",
        "featured_case": "Q-5106-V1",
        "guidance": (
            "Use this to compare a start against a closed valve with one against an open valve, or to see "
            "how a star-delta start or a soft starter stretches the time. For radial pumps the closed "
            "valve gives the lower load, for axial pumps the open one."
        ),
        "formulas_latex": [
            r"M_N = \frac{P_N}{\omega}, \quad M_L = \frac{P_s}{\omega}",
            r"J \frac{d \omega}{d t} = M_m - M_L \left( \frac{\omega}{\omega_N} \right)^2, \quad M_m = m u^2 M_N",
            r"t_s = \frac{J \omega}{\sqrt{M_m M_L}} \operatorname{artanh} \sqrt{\frac{M_L}{M_m}}",
            r"m_0 = \frac{M_L}{u^2 M_N}",
            r"M_r = M_L + \frac{J \omega}{t_r}, \quad r_r = \frac{M_r}{M_N}",
        ],
    },
    "mechanical/Q-5107": {
        "group": "pump-stations",
        "slug": "q-5107-pump-start-empty-pipeline",
        "featured_case": "Q-5107-V1",
        "guidance": (
            "Start against an almost closed valve and open it slowly while the line fills. The throttle "
            "head says how much pressure the valve has to take at first. When a line is often emptied, a "
            "check valve at its foot that keeps it full saves water, time and shocks."
        ),
        "formulas_latex": [
            r"H = H_0 - (H_0 - H_n) \left( \frac{Q}{Q_n} \right)^2",
            r"H = z \frac{x}{L} + \left( 1 + \zeta + f \frac{x}{D} \right) \frac{c^2}{2 g}",
            r"t_f = \int_0^L \frac{A}{Q(x)} \, dx",
            r"P = P_0 + (P_n - P_0) \frac{Q}{Q_n}",
        ],
    },
    "mechanical/Q-5201": {
        "group": "pump-stations",
        "slug": "q-5201-closed-loop-and-vessel",
        "featured_case": "Q-5201-V1",
        "guidance": (
            "Use this for heating, chilled water and process cooling loops. The height of the building "
            "does not add to the head of the pump, only to the pressure. The friction of the loop comes "
            "from mechanical/P-320. Vessels for water supply are in mechanical/Q-5203."
        ),
        "formulas_latex": [
            r"H = \frac{\Delta p_f}{\rho g}, \quad P = \frac{Q\, \Delta p_f}{\eta}",
            r"p_0 = \rho_1 g h + p_t",
            r"e = \frac{\rho_1}{\rho_2} - 1, \quad V_e = e V_s",
            r"V_n = (V_e + x_r V_s) \frac{p_e + p_{atm}}{p_e - p_0}",
            r"p_a + p_{atm} = (p_0 + p_{atm}) \frac{V_n}{V_n - x_r V_s}",
        ],
    },
    "mechanical/Q-5202": {
        "group": "pump-stations",
        "slug": "q-5202-primary-secondary-flow-balance",
        "featured_case": "Q-5202-V1",
        "guidance": (
            "Aim for a small flow from supply to return in the common pipe. When it turns round, the load "
            "gets warmer water, opens its valves and asks for even more flow. The same balance holds for "
            "boilers, where the supply is the warm side."
        ),
        "formulas_latex": [
            r"Q_b = z Q_1 - Q_2",
            r"Q_b \ge 0: \ t_2 = t_s, \quad t_1 = \frac{Q_2 t_r + Q_b t_s}{z Q_1}",
            r"Q_b < 0: \ t_1 = t_r, \quad t_2 = \frac{z Q_1 t_s - Q_b t_r}{Q_2}",
            r"P = \rho c z Q_1 |t_1 - t_s|",
        ],
    },
    "mechanical/Q-5203": {
        "group": "pump-stations",
        "slug": "q-5203-booster-pressure-tank",
        "featured_case": "Q-5203-V1",
        "guidance": (
            "Use this for wells, booster sets and fire pumps with a jockey pump. The cut-in pressure "
            "follows from the highest tap, its flow pressure and the friction."
        ),
        "formulas_latex": [
            r"y = \frac{p_0 + p_a}{p_1 + p_a} - \frac{p_0 + p_a}{p_2 + p_a}",
            r"V_w = \frac{Q_p}{4 Z}, \quad V_t = \frac{V_w}{y}",
            r"\text{existing tank:} \ V_w = y V_e, \quad Z_m = \frac{Q_p}{4 V_w}",
            r"t_2 = \frac{60 V_w}{Q_p / 2}",
        ],
    },
    "mechanical/Q-5204": {
        "group": "pump-stations",
        "slug": "q-5204-high-rise-pump-zones",
        "featured_case": "Q-5204-V1",
        "guidance": (
            "A pump of fixed speed adds its rise to shutoff to the static pressure, which can cost a "
            "whole zone; speed control removes it. Compare the two powers: feeding all zones at the "
            "highest pressure and reducing it below wastes the difference. Size the pressure tank with "
            "mechanical/Q-5203."
        ),
        "formulas_latex": [
            r"p_{st} = p_{min} + \Delta p_f + \rho g h_z + r \rho g H \le p_{max}",
            r"n = \left\lceil \frac{z_n - z_1}{h_{max}} \right\rceil, \quad h_z = \frac{z_n - z_1}{n}",
            r"H_i = z_1 + i h_z + \frac{p_{min} + \Delta p_f - p_s}{\rho g}",
            r"P = \sum \rho g Q H_i, \quad P_0 = n \rho g Q H_n",
        ],
    },
    "mechanical/Q-5205": {
        "group": "pump-stations",
        "slug": "q-5205-booster-station-location",
        "featured_case": "Q-5205-V1",
        "guidance": (
            "Use this for water, oil or slurry lines. Take the friction slope from mechanical/P-304 at "
            "the design flow. Move the stations to places with road and power afterwards, always upstream "
            "of the point found here."
        ),
        "formulas_latex": [
            r"h(x) = z(0) + H_1 + n H_b - i x - z(x)",
            r"\text{booster at} \ h(x) = h_{min}",
            r"h_x = \max h(x) \leq h_{max}",
        ],
    },
    "mechanical/Q-5206": {
        "group": "pump-stations",
        "slug": "q-5206-irrigation-pump-energy",
        "featured_case": "Q-5206-V1",
        "guidance": (
            "Use this to size a pump for a field and to budget power or diesel. Give the heating value of "
            "the fuel for an engine and leave it out for an electric motor. For a solar drive use "
            "mechanical/Q-4207."
        ),
        "formulas_latex": [
            r"V = \frac{A d}{\eta_a}, \quad Q = \frac{V}{t_d t_h}",
            r"P = \frac{\rho g Q H}{\eta_p}, \quad \rho = 1000\ \mathrm{kg/m^3}",
            r"E = \frac{P t_d t_h}{\eta_d}, \quad e = \frac{E}{V}",
            r"V_f = \frac{E}{q_f}, \quad q_h = \frac{V_f}{t_d t_h}",
        ],
    },
    "mechanical/Q-5207": {
        "group": "pump-stations",
        "slug": "q-5207-boiler-feed-pump",
        "featured_case": "Q-5207-V1",
        "guidance": (
            "Boiler codes ask that the pump can feed against the set pressure of the safety valve with "
            "its overpressure; enter that pressure. Water of 105 °C has about 955 kg/m³. Check the "
            "suction head with mechanical/P-337 and the bypass with mechanical/Q-2009."
        ),
        "formulas_latex": [
            r"G = (1 + s_Q) \left[ D (1 + b) + D_s \right] + D_r",
            r"Q = \frac{G}{z \rho}",
            r"\Delta p = p_b - p_0 + \rho g H_z + \Delta p_d + \Delta p_s, \quad H = \frac{\Delta p}{\rho g}",
            r"P = \frac{\Delta p\, Q}{\eta}",
        ],
    },
    "mechanical/Q-5208": {
        "group": "pump-stations",
        "slug": "q-5208-tank-to-tank-transfer",
        "featured_case": "Q-5208-V1",
        "guidance": (
            "Use this for unloading ships and tank cars, for moving batches and for draining basins. For "
            "a tank that drains by gravity use mechanical/P-331. Take the friction from mechanical/P-320."
        ),
        "formulas_latex": [
            r"Q = \sqrt{\frac{H_0 - H_s}{a + b}}, \quad a = \frac{H_0 - H_1}{Q_1^2}, \quad b = \frac{h_f}{Q_1^2}",
            r"H_s = H_{s0} + V' \left( \frac{1}{A_1} + \frac{1}{A_2} \right)",
            r"t = \int \frac{d V'}{Q} = \frac{2 V}{Q_a + Q_e}",
            r"H_m = H_0 - a \frac{Q_a^2 + Q_e^2}{2}, \quad E = \frac{\rho g V H_m}{\eta}",
        ],
    },
    "mechanical/Q-6001": {
        "group": "fans-ducts",
        "slug": "q-6001-fan-total-static-pressure",
        "featured_case": "Q-6001-V1",
        "guidance": (
            "Use this to turn duct readings into the pressure on a fan curve, and to see whether the "
            "curve shows total or static pressure. Confusing the two is a common reason for a fan that is "
            "too small."
        ),
        "formulas_latex": [
            r"p_d = \frac{\rho}{2} \left( \frac{Q}{A} \right)^2",
            r"p_{tF} = (p_{s2} + p_{d2}) - (p_{s1} + p_{d1})",
            r"p_{sF} = p_{tF} - p_{d2}",
            r"P_u = Q\, p_{tF}",
            r"\eta = \frac{P_u}{P}, \quad \eta_s = \frac{Q\, p_{sF}}{P}",
        ],
    },
    "mechanical/Q-6003": {
        "group": "fans-ducts",
        "slug": "q-6003-fan-laws-speed-density",
        "featured_case": "Q-6003-V1",
        "guidance": (
            "Ten percent more flow through the same ducts needs a third more power, so check the motor "
            "before you change a pulley. Hot thin gas gives less pressure at the same flow and needs less "
            "power; a cold start does the opposite. For a pump use mechanical/P-339."
        ),
        "formulas_latex": [
            r"Q_2 = Q_1 \frac{N_2}{N_1} r_D^3",
            r"p_2 = p_1 \left( \frac{N_2}{N_1} \right)^2 r_D^2 \frac{\rho_2}{\rho_1}",
            r"P_2 = P_1 \left( \frac{N_2}{N_1} \right)^3 r_D^5 \frac{\rho_2}{\rho_1}",
            r"\Delta L = 10 \lg \frac{Q_2}{Q_1} + 20 \lg \frac{p_2}{p_1}",
        ],
    },
    "mechanical/Q-6004": {
        "group": "fans-ducts",
        "slug": "q-6004-fan-altitude-temperature-correction",
        "featured_case": "Q-6004-V1",
        "guidance": (
            "Use this to pick a fan from a catalogue for a site at altitude or for hot gas. Look up the "
            "volume flow at the real temperature and the corrected pressure. Then check the motor for the "
            "cold start."
        ),
        "formulas_latex": [
            r"p_s = p_a \ \text{or} \ 101.325\, (1 - 2.25577 \cdot 10^{-5} Z)^{5.2559}",
            r"\rho = \frac{(p_s + p_g) M}{8.314463\, (t + 273.15)}",
            r"p_0 = p_F \frac{\rho_0}{\rho}, \quad r_\rho = \frac{\rho}{\rho_0}",
            r"P = P_0 \frac{\rho}{\rho_0}",
            r"\rho_c = \rho \frac{t + 273.15}{t_c + 273.15}, \quad P_c = P \frac{\rho_c}{\rho}, \quad p_c = p_F \frac{\rho_c}{\rho}",
        ],
    },
    "mechanical/Q-6005": {
        "group": "fans-ducts",
        "slug": "q-6005-fan-compressibility-correction",
        "featured_case": "Q-6005-V1",
        "guidance": (
            "Use this for fans and blowers above about 2 kPa, where flow times pressure gives too much "
            "power. For ordinary fans use mechanical/Q-6001. From a pressure ratio of 1.3 on use "
            "mechanical/Q-7001."
        ),
        "formulas_latex": [
            r"r = 1 + \frac{\Delta p}{p_1}",
            r"k_p = \frac{k}{k - 1} \cdot \frac{r^{(k-1)/k} - 1}{r - 1}",
            r"P_u = k_p Q_1 \Delta p, \quad P = \frac{P_u}{\eta\, \eta_m}",
            r"T_2 = T_1 \left[ 1 + \frac{r^{(k-1)/k} - 1}{\eta} \right], \quad Q_2 = Q_1 \frac{T_2}{T_1 r}",
        ],
    },
    "mechanical/Q-6006": {
        "group": "fans-ducts",
        "slug": "q-6006-fan-operating-point",
        "featured_case": "Q-6006-V1",
        "guidance": (
            "Use this to find what a fan really delivers in given ducts, or what a new pulley does. For "
            "pumps use mechanical/P-341. For a hot gas give the density ratio and the loss of the system "
            "at the hot gas."
        ),
        "formulas_latex": [
            r"p_{sys} = p_0 + (p_s - p_0) \left( \frac{Q}{Q_s} \right)^2",
            r"\text{curve point:} \ Q' = n\, r_N Q_i, \quad p' = r_\rho r_N^2 p_i",
            r"p_{fan}(Q) = p_{sys}(Q)",
            r"P_u = Q p, \quad Q_1 = \frac{Q}{n}",
        ],
    },
    "mechanical/Q-6011": {
        "group": "fans-ducts",
        "slug": "q-6011-fan-air-temperature-rise",
        "featured_case": "Q-6011-V1",
        "guidance": (
            "Use this for the supply air temperature of an air conditioning plant or the inlet of a "
            "dryer. For pressures of blowers above about 10 kPa use mechanical/Q-7001."
        ),
        "formulas_latex": [
            r"\Delta t = \frac{p_{tF}}{\rho c_p \eta}, \quad \text{in the stream:} \ \Delta t = \frac{p_{tF}}{\rho c_p \eta\, \eta_m}",
            r"q = Q \rho c_p \Delta t",
            r"s_t = \frac{\Delta t}{p_{tF}}",
        ],
    },
    "mechanical/Q-6102": {
        "group": "fans-ducts",
        "slug": "q-6102-equivalent-duct-diameter",
        "featured_case": "Q-6102-V1",
        "guidance": (
            "Take the equivalent diameter with the air flow into a friction chart or a pipe calculation. "
            "The hydraulic diameter is a different thing: it goes with the real velocity. A duct near "
            "square needs the least sheet, so make it flat only where the ceiling asks for it."
        ),
        "formulas_latex": [
            r"D = \frac{1.30 (a b)^{0.625}}{(a + b)^{0.25}} \quad \text{(rectangular)}",
            r"D = \frac{1.55 A^{0.625}}{P^{0.25}}, \quad A = \frac{\pi}{4} b^2 + b (a - b), \quad P = \pi b + 2 (a - b) \quad \text{(flat oval)}",
            r"D_h = \frac{4 A}{P}",
            r"v = \frac{Q}{A}, \quad v_o = \frac{4 Q}{\pi D^2}",
        ],
    },
    "mechanical/Q-6104": {
        "group": "fans-ducts",
        "slug": "q-6104-duct-system-pressure-loss",
        "featured_case": "Q-6104-V1",
        "guidance": (
            "List the sections from the intake to the farthest outlet; that run decides the fan. Then "
            "give the loss of a shorter run to see what its damper must take. Size the ducts with "
            "mechanical/Q-6105 first."
        ),
        "formulas_latex": [
            r"\Delta p_t = \sum \left[ \left( f \frac{L}{D_h} + \sum \zeta \right) \frac{\rho v^2}{2} + \Delta p_e \right]",
            r"D_h = D \ \text{or} \ \frac{2 a b}{a + b}, \quad v = \frac{Q}{A}",
            r"p_{tF} = (1 + s)\, \Delta p_t, \quad \Delta p_d = \Delta p_t - \Delta p_b",
        ],
    },
    "mechanical/Q-6105": {
        "group": "fans-ducts",
        "slug": "q-6105-duct-size-equal-friction",
        "featured_case": "Q-6105-V1",
        "guidance": (
            "Use the same friction rate for all parts of the system and give each part its flow. The "
            "parts on the longest way then add up to the pressure of the fan; the shorter ones need "
            "dampers."
        ),
        "formulas_latex": [
            r"R = \frac{f}{D_h} \cdot \frac{\rho u^2}{2}",
            r"\frac{1}{\sqrt{f}} = -2 \lg \left( \frac{\varepsilon}{3.7 D_h} + \frac{2.51}{Re \sqrt{f}} \right), \quad \text{laminar} \ f = \frac{64}{Re}",
            r"\text{round:} \ D_h = D, \quad \text{rectangular:} \ D_h = \frac{2 a b}{a + b}",
            r"u = \frac{Q}{A} \leq u_x, \quad Re = \frac{\rho u D_h}{\mu}",
            r"p_d = \frac{\rho u^2}{2}, \quad \Delta p = R_1 L",
        ],
    },
    "mechanical/Q-6106": {
        "group": "fans-ducts",
        "slug": "q-6106-duct-static-regain",
        "featured_case": "Q-6106-V1",
        "guidance": (
            "Use this for long supply ducts with many equal outlets, so that each sees the same static "
            "pressure. For ordinary ducts equal friction, mechanical/Q-6105, is simpler and gives smaller "
            "sizes."
        ),
        "formulas_latex": [
            r"R \frac{\rho}{2} (v_1^2 - v_2^2) = \left( f \frac{L}{D_h} + \zeta \right) \frac{\rho}{2} v_2^2",
            r"Q = v_2 \frac{\pi D^2}{4} \ \text{or} \ v_2 a b",
            r"D_h = D \ \text{or} \ \frac{2 a b}{a + b}",
        ],
    },
    "mechanical/Q-6107": {
        "group": "fans-ducts",
        "slug": "q-6107-duct-leakage-class",
        "featured_case": "Q-6107-V1",
        "guidance": (
            "Each European class leaks a third of the one before. Use the mean pressure in the ducts, not "
            "the pressure at the fan, for the leakage in use, and the test pressure for the acceptance "
            "test. The lost air costs more than its share of the flow, because the fan power grows with "
            "about the third power of the flow."
        ),
        "formulas_latex": [
            r"f = c\, p^{0.65}, \quad c = 0.027,\ 0.009,\ 0.003,\ 0.001",
            r"c = \frac{0.0508\, C_L}{249.1^{0.65}}",
            r"Q_L = f A, \quad x = \frac{Q_L}{Q}",
            r"Q_m = Q_t \left(\frac{p}{p_t}\right)^{0.65}, \quad u = \frac{Q_t}{c\, p_t^{0.65} A}",
        ],
    },
    "mechanical/Q-6109": {
        "group": "fans-ducts",
        "slug": "q-6109-exhaust-hood-air-flow",
        "featured_case": "Q-6109-V1",
        "guidance": (
            "The source manual lists as design velocities 0.25 to 0.5 m/s for degreasing tanks, 0.5 to 1 "
            "m/s for spray booths, 1 to 2.5 m/s for canopies and 2.5 to 10 m/s for grinding. The flow "
            "grows with the square of the distance, so move the opening closer before you pick a larger "
            "fan. Then size the duct with mechanical/Q-6110."
        ),
        "formulas_latex": [
            r"\text{opening: } Q = 4 \pi x^2 u_c, \quad \text{with flange: } Q = 2 \pi x^2 u_c",
            r"\text{slot: } Q = 2 \pi x L u_c, \quad \text{with sides and back: } Q = 0.5 \pi x L u_c",
            r"\text{canopy: } Q = 1.4 P x u_c, \quad \text{booth: } Q = A_h u_c",
            r"\Delta p_h = k_h p_v, \quad p_h = (1 + k_h) p_v, \quad C_e = \frac{1}{\sqrt{1 + k_h}}",
        ],
    },
    "mechanical/Q-6110": {
        "group": "fans-ducts",
        "slug": "q-6110-dust-duct-transport-velocity",
        "featured_case": "Q-6110-V1",
        "guidance": (
            "Take the next smaller size on the market below the largest diameter, never the next larger. "
            "Check each branch with only its own flow. When hoods are closed the main duct can fall below "
            "the least velocity: compare with the least flow. The loss of the run follows from "
            "mechanical/Q-6104."
        ),
        "formulas_latex": [
            r"D_{max} = \sqrt{\frac{4 Q}{\pi u_{min}}}",
            r"u_t = \frac{Q}{\frac{\pi}{4} D^2}, \quad p_v = \frac{\rho}{2} u_t^2",
            r"Q_{min} = \frac{\pi}{4} D^2 u_{min}",
        ],
    },
    "mechanical/Q-6111": {
        "group": "fans-ducts",
        "slug": "q-6111-stack-diameter-draft",
        "featured_case": "Q-6111-V1",
        "guidance": (
            "Size for the coldest gas at the exit and check the draft in summer, when it is least. The "
            "manual names exit velocities of 15 to 20 m/s as usual. Take the friction factor from "
            "mechanical/P-303. The building rule counts from the ground, the draft only from the inlet of "
            "the stack."
        ),
        "formulas_latex": [
            r"D_e = \sqrt{\frac{4 Q}{\pi u_e}}, \quad u_e = 1.5\, u_w",
            r"\Delta p_n = \frac{g H p_a}{R} \left( \frac{M_a}{T_a} - \frac{M_g}{T_g} \right)",
            r"\Delta p_r = \Delta p_n - \frac{\rho_g}{2} u_e^2 \left( 1 + \frac{f H}{D_e} \right)",
            r"H_g = H_b + 1.5 \min(H_b, W_b)",
        ],
    },
    "mechanical/Q-6112": {
        "group": "fans-ducts",
        "slug": "q-6112-duct-flexible-connector-thrust",
        "featured_case": "Q-6112-V1",
        "guidance": (
            "A flexible connector lets fan and duct be pushed apart by the full pressure times the area: "
            "at 3000 Pa and one square metre that is 3 kN, which the vibration mounts and the duct "
            "supports must take. The closed damper is often the worst case because the pressure is "
            "highest there."
        ),
        "formulas_latex": [
            r"F_p = k p A",
            r"F_s = k p A + \rho Q c",
            r"F_b = 2 F_s \sin\frac{\theta}{2}, \quad F_x = F_s (1 - \cos\theta), \quad F_y = F_s \sin\theta",
        ],
    },
    "mechanical/Q-6202": {
        "group": "fans-ducts",
        "slug": "q-6202-axial-fan-blade-angles",
        "featured_case": "Q-6202-V1",
        "guidance": (
            "Look at the hub first: it has the lowest blade speed and so the largest turning. If its "
            "diffusion factor is high or the flow turns past the axial direction, use a larger hub or a "
            "higher speed. The swirl behind the rotor is lost unless guide vanes turn it back."
        ),
        "formulas_latex": [
            r"c_m = \frac{4 Q}{\pi (D^2 - d^2)}, \quad c_u = \frac{\Delta p_t}{\rho \eta_h u}",
            r"\tan \beta_1 = \frac{u}{c_m}, \quad \tan \beta_2 = \frac{u - c_u}{c_m}, \quad \tan \alpha = \frac{c_u}{c_m}",
            r"R = 1 - \frac{c_u}{2 u}",
            r"c_L \sigma = \frac{2 c_u}{\sqrt{c_m^2 + (u - c_u / 2)^2}}",
            r"D_F = 1 - \frac{w_2}{w_1} + \frac{c_u}{2 \sigma_h w_1}",
        ],
    },
    "mechanical/Q-6203": {
        "group": "fans-ducts",
        "slug": "q-6203-fan-blade-centrifugal-stress",
        "featured_case": "Q-6203-V1",
        "guidance": (
            "Radial blades carry their load as a pull and hardly bend, which is why they stand high "
            "speeds; flat backward blades bend most. Use the largest speed the drive can reach, not only "
            "the rated one. When the speed of an old fan is to be raised, the stress grows with its "
            "square, so ask the maker for the largest safe speed."
        ),
        "formulas_latex": [
            r"q = \rho_m t \omega^2 r \cos \beta + \Delta p_b",
            r"\sigma_b = \frac{3 q b^2}{4 t^2} \;\text{hinged}, \quad \frac{q b^2}{2 t^2} \;\text{clamped}",
            r"f = \frac{5 q b^4}{32 E t^3} \;\text{hinged}, \quad \frac{q b^4}{32 E t^3} \;\text{clamped}",
        ],
    },
    "mechanical/Q-6205": {
        "group": "fans-ducts",
        "slug": "q-6205-axial-fan-rotor-thrust",
        "featured_case": "Q-6205-V1",
        "guidance": (
            "The thrust pulls the rotor towards the inlet, so the bearing must take it together with the "
            "weight when the shaft stands upright. With guide vanes behind the rotor the static rise of "
            "the rotor is smaller than the total rise; take the share from the velocity triangles or keep "
            "one to stay safe."
        ),
        "formulas_latex": [
            r"\Delta p_r = r \Delta p_t, \quad F_a = \Delta p_r \frac{\pi}{4} (D^2 - d_h^2) + k_h \Delta p_r \frac{\pi}{4} d_h^2",
            r"P = \frac{Q \Delta p_t}{\eta_h}, \quad T = \frac{P}{\omega}",
            r"r_m = \sqrt{\frac{D^2 + d_h^2}{8}}, \quad F_u = \frac{T}{z r_m}, \quad c_u = \frac{T}{\rho Q r_m}",
        ],
    },
    "mechanical/Q-6206": {
        "group": "fans-ducts",
        "slug": "q-6206-tunnel-jet-fans",
        "featured_case": "Q-6206-V1",
        "guidance": (
            "Use this for road and rail tunnels and for car parks with thrust fans. The friction factor "
            "of the walls comes from mechanical/P-303 with the hydraulic diameter. Keep spare fans for "
            "those lost in a fire."
        ),
        "formulas_latex": [
            r"\Delta p = \left( \zeta + \frac{f L U}{4 A_t} \right) \frac{\rho}{2} v_t^2 + \Delta p_a",
            r"T_0 = \rho Q_j v_j, \quad T = \eta_i \rho Q_j (v_j - v_t)",
            r"\Delta p_j = \frac{T}{A_t}, \quad n = \frac{\Delta p}{\Delta p_j}",
        ],
    },
    "mechanical/Q-6302": {
        "group": "fans-ducts",
        "slug": "q-6302-eu-fan-least-efficiency",
        "featured_case": "Q-6302-V1",
        "guidance": (
            "Compare like with like: static efficiency for categories A and C, total efficiency for B and "
            "D. For small centrifugal fans of low specific speed and total efficiency a softer line "
            "holds, so give the specific speed of Annex III when it is below 0.12. Before 24 July 2026 "
            "Regulation (EU) No 327/2011 applied."
        ),
        "formulas_latex": [
            r"P_e < 10\ \text{kW}: \ \eta_{min} = \frac{4.56 \ln P_e - 10.5 + N}{100}",
            r"P_e \ge 10\ \text{kW}: \ \eta_{min} = \frac{1.1 \ln P_e - 2.6 + N}{100}",
            r"\text{jet fans: } \frac{7.32 \ln P_e - 21.25 + N}{100} \ \text{or} \ \frac{1.73 \ln P_e - 8.35 + N}{100}",
            r"\text{mixed flow, static: } N = 57 + \frac{7 (\alpha - 45)}{25}",
            r"\text{centrifugal, } \sigma_{BEP} < 0.12,\ P_e < 10\ \text{kW, total: } \eta_{min} = 2.95 \sigma_{BEP} + 0.2",
        ],
    },
    "mechanical/Q-6303": {
        "group": "fans-ducts",
        "slug": "q-6303-fan-energy-index",
        "featured_case": "Q-6303-V1",
        "guidance": (
            "Give the pressure as it is at the real density, not converted to standard air. The electric "
            "power includes motor, belt and controller. An index of 1.10 means about 9 % less power than "
            "the reference fan. Building codes and rebates ask for a least index: put it in wanted_index "
            "to see the largest power."
        ),
        "formulas_latex": [
            r"P_r = \frac{(Q + 0.118)(p_f + 100 \rho / 1.199)}{1000\, \eta_0}, \quad \eta_0 = 0.66 \text{ (total)}, \; 0.60 \text{ (static)}",
            r"\eta_t = 0.96 \left(\frac{P_r}{P_r + 1.64}\right)^{0.05}",
            r"\eta_m = -0.003812 x^4 + 0.025834 x^3 - 0.072577 x^2 + 0.125559 x + 0.850274, \quad x = \log_{10} \frac{P_r}{\eta_t}",
            r"P_0 = \frac{P_r}{\eta_t \eta_m}, \quad FEI = \frac{P_0}{P_a}, \quad P_x = \frac{P_0}{FEI_w}",
        ],
    },
    "mechanical/Q-7001": {
        "group": "gas-compression",
        "slug": "q-7001-gas-compression-work",
        "featured_case": "Q-7001-V1",
        "guidance": (
            "Use this for a centrifugal or positive displacement compressor or a blower with any gas. "
            "Take the efficiency from the maker. For compressed air only, mechanical/F-9304 is quicker."
        ),
        "formulas_latex": [
            r"r = \frac{p_2}{p_1}, \quad \kappa = \frac{k - 1}{k}, \quad R = \frac{8.314463}{M}",
            r"w_t = Z R T_1 \ln r",
            r"w_s = \frac{Z R T_1 (r^\kappa - 1)}{\kappa}, \quad T_{2s} = T_1 r^\kappa",
            r"m_T = \frac{\kappa}{\eta_p}, \quad T_2 = T_1 r^{m_T} = T_1 + \frac{T_{2s} - T_1}{\eta_s}",
            r"w = \frac{Z R (T_2 - T_1)}{\kappa}, \quad w_p = \frac{Z R T_1 (r^{m_T} - 1)}{m_T}",
            r"e_s = \frac{w_s}{w}, \quad e_p = \frac{w_p}{w}",
            r"P_g = \frac{m\, w}{3600}, \quad P = \frac{P_g}{\eta_m}",
        ],
    },
    "mechanical/Q-7002": {
        "group": "gas-compression",
        "slug": "q-7002-polytropic-isentropic-efficiency",
        "featured_case": "Q-7002-V1",
        "guidance": (
            "Use this to compare offers that state different efficiencies, or to follow the condition of "
            "a centrifugal compressor from its temperatures. The polytropic efficiency does not depend on "
            "the pressure ratio, the isentropic one falls with it."
        ),
        "formulas_latex": [
            r"\kappa = \frac{k - 1}{k}",
            r"r_T = \frac{T_2}{T_1} = r^{\kappa / \eta_p} = 1 + \frac{r^\kappa - 1}{\eta_s}",
            r"e_p = \frac{\kappa \ln r}{\ln r_T}, \quad e_s = \frac{r^\kappa - 1}{r_T - 1}",
            r"n = \frac{1}{1 - \kappa / e_p}",
        ],
    },
    "mechanical/Q-7004": {
        "group": "gas-compression",
        "slug": "q-7004-schultz-polytropic-work",
        "featured_case": "Q-7004-V1",
        "guidance": (
            "Take the three states from a gas property program: suction from pressure and temperature, "
            "discharge from pressure and temperature, and the isentropic end from the discharge pressure "
            "and the suction entropy. Use mechanical/Q-7001 when the gas is nearly ideal. An efficiency "
            "that looks too good most often comes from a wrong discharge temperature."
        ),
        "formulas_latex": [
            r"n = \frac{\ln(p_2/p_1)}{\ln(v_1/v_2)}, \quad n_s = \frac{\ln(p_2/p_1)}{\ln(v_1/v_{2s})}",
            r"f = \frac{h_{2s} - h_1}{\frac{n_s}{n_s - 1} (p_2 v_{2s} - p_1 v_1)}",
            r"w_p = f \frac{n}{n - 1} (p_2 v_2 - p_1 v_1)",
            r"\eta_p = \frac{w_p}{h_2 - h_1}, \quad \eta_s = \frac{h_{2s} - h_1}{h_2 - h_1}",
        ],
    },
    "mechanical/Q-7007": {
        "group": "gas-compression",
        "slug": "q-7007-gas-mixture-properties",
        "featured_case": "Q-7007-V1",
        "guidance": (
            "Take the component data from a data book or a property database at the mean temperature of "
            "the compression. Use the pseudocritical point with mechanical/P-402 for the compressibility "
            "factor, then run the density here and the compression with mechanical/Q-7001."
        ),
        "formulas_latex": [
            r"M = \sum y_i M_i, \quad y_i = \frac{w_i/M_i}{\sum w_j/M_j}",
            r"c_p = \frac{\sum y_i M_i c_{p,i}}{M}, \quad k = \frac{c_p}{c_p - R/M}",
            r"T_{pc} = \sum y_i T_{c,i}, \quad p_{pc} = \sum y_i p_{c,i}",
            r"\rho = \frac{p M}{Z R T}",
        ],
    },
    "mechanical/Q-7008": {
        "group": "gas-compression",
        "slug": "q-7008-actual-normal-gas-flow",
        "featured_case": "Q-7008-V1",
        "guidance": (
            "Use this before any compressor selection: a compressor moves actual cubic metres at its "
            "suction, while a process asks for normal cubic metres. In hot humid air the difference is "
            "large."
        ),
        "formulas_latex": [
            r"p_w = \varphi\, p_s(t_1)",
            r"n = \frac{(p_1 - p_w) Q_1}{Z \cdot 8.314463\, T_1} = \frac{p_0 Q_0}{8.314463\, T_0}",
            r"m_g = n M",
            r"m_w = 18.01528\, n \frac{p_w}{p_1 - p_w}",
        ],
    },
    "mechanical/Q-7009": {
        "group": "gas-compression",
        "slug": "q-7009-multistage-compression-intercooling",
        "featured_case": "Q-7009-V1",
        "guidance": (
            "Use this to choose the number of stages and the pressures between them for a reciprocating, "
            "screw or centrifugal compressor. Continue with mechanical/Q-8002 for the size of each "
            "cylinder."
        ),
        "formulas_latex": [
            r"m = \frac{k - 1}{k \eta_p}, \quad r_1 r_i^{n - 1} = \frac{p_2 / p_1}{(1 - y_c)^{n - 1}}",
            r"\text{least work:} \ T_1 r_1^m = T_c r_i^m = T_2",
            r"w = \frac{k}{k - 1} R \left[ T_2 - T_1 + (n - 1)(T_2 - T_c) \right]",
            r"w_1 = \frac{k}{k - 1} R T_1 \left[ \left( \frac{p_2}{p_1} \right)^m - 1 \right], \quad y_w = 1 - \frac{w}{w_1}",
            r"q_c = (n - 1) \frac{k}{k - 1} R (T_2 - T_c), \quad p_i = p_1 r_1",
        ],
    },
    "mechanical/Q-7010": {
        "group": "gas-compression",
        "slug": "q-7010-intercooler-condensate",
        "featured_case": "Q-7010-V1",
        "guidance": (
            "Use this to size coolers, separators and drains. The temperature before the cooler follows "
            "from mechanical/Q-7001 or mechanical/Q-7009. For shop air with a receiver and dryer see "
            "mechanical/F-9309."
        ),
        "formulas_latex": [
            r"Y_1 = \frac{18.01528}{M} \cdot \frac{\varphi\, p_v(t_1)}{p_1 - \varphi\, p_v(t_1)}",
            r"Y_3 = \min \left( Y_1;\ \frac{18.01528}{M} \cdot \frac{p_v(t_3)}{p_2 - p_v(t_3)} \right)",
            r"m_c = m_g (Y_1 - Y_3)",
            r"q = \frac{m_g}{3600} \left[ c_p (t_2 - t_3) + Y_1 (2501 + 1.86\, t_2) - Y_3 (2501 + 1.86\, t_3) - (Y_1 - Y_3)\, 4.186\, t_3 \right]",
            r"q_s = \frac{m_g (c_p + 1.86\, Y_1) (t_2 - t_3)}{3600}",
            r"m_k = \frac{3600\, q}{4.186\, \Delta t_w}",
        ],
    },
    "mechanical/Q-7101": {
        "group": "gas-compression",
        "slug": "q-7101-centrifugal-compressor-preselection",
        "featured_case": "Q-7101-V1",
        "guidance": (
            "Start with the coefficients of a similar machine. When the last flow coefficient gets very "
            "small, its impeller is narrow and loses efficiency: raise the speed with a smaller diameter, "
            "or put the last stages on a second shaft. The tip speed is limited by strength for light gas "
            "and by the Mach number for heavy gas."
        ),
        "formulas_latex": [
            r"i = \left\lceil \frac{w_p}{\psi u_{max}^2} \right\rceil, \quad u = \sqrt{\frac{w_p}{i \psi}}",
            r"D = \sqrt{\frac{4 Q_1}{\pi \varphi_1 u}}, \quad n = \frac{u}{\pi D}",
            r"Ma_u = \frac{u}{\sqrt{k Z R T_1}}",
            r"m = \frac{k - 1}{k \eta_p}, \quad \theta = 1 + \frac{m w}{Z R T_1}, \quad \Pi = \theta^{1/m}",
            r"\varphi_i = \varphi_1 \theta^{1 - 1/m}, \quad w = w_p \frac{i - 1}{i}",
        ],
    },
    "mechanical/Q-7103": {
        "group": "gas-compression",
        "slug": "q-7103-compressor-curve-gas-speed",
        "featured_case": "Q-7103-V1",
        "guidance": (
            "The head of a centrifugal compressor stays the same with another gas, but a lighter or "
            "warmer gas then gives less pressure. The head in metres times 0.00980665 is the head in "
            "kJ/kg. Check the distance to surge with mechanical/Q-7201 and choke with mechanical/Q-7208."
        ),
        "formulas_latex": [
            r"Q_0 = Q \frac{N_0}{N}, \quad Y_p = Y_0(Q_0) \left( \frac{N}{N_0} \right)^2",
            r"m_x = \frac{k - 1}{k \eta_p}, \quad r = \left[ 1 + m_x \frac{Y_p M}{Z R T_1} \right]^{1/m_x}",
            r"T_2 = T_1 r^{m_x}, \quad m = \frac{p_1 M Q}{Z R T_1}, \quad P_g = \frac{m Y_p}{\eta_p}",
            r"M_u = \frac{\pi D_2 N}{a_1}, \quad a_1 = \sqrt{\frac{k Z R T_1}{M}}",
        ],
    },
    "mechanical/Q-7106": {
        "group": "gas-compression",
        "slug": "q-7106-compressors-in-parallel",
        "featured_case": "Q-7106-V1",
        "guidance": (
            "A second equal machine never doubles the flow, because the line needs more pressure. Unequal "
            "machines are at risk: the one with the lower pressure at its surge limit is pushed towards "
            "surge when the line pressure rises. Steep curves share the load better than flat ones."
        ),
        "formulas_latex": [
            r"p_2^2 = p_e^2 + (p_k^2 - p_e^2) \left( \frac{Q}{Q_k} \right)^2",
            r"Q = n_1 Q_1\!\left( \frac{p_2}{p_1} \right) + Q_2\!\left( \frac{p_2}{p_1} \right)",
            r"m = 1 - \frac{Q_{surge}}{Q}",
        ],
    },
    "mechanical/Q-7107": {
        "group": "gas-compression",
        "slug": "q-7107-compressor-control-power",
        "featured_case": "Q-7107-V1",
        "guidance": (
            "With constant discharge pressure the speed can fall only a little before surge comes, so the "
            "saving is smaller than for a pump with friction only. Throttling the suction moves the "
            "machine away from surge and costs far less than throttling behind it. Recycle costs the full "
            "power and belongs to the protection against surge."
        ),
        "formulas_latex": [
            r"w = \frac{Z R T_1}{M} \frac{\eta}{e} \left[ \left( \frac{p_2}{p_1} \right)^{e/\eta} - 1 \right], \quad e = \frac{k - 1}{k}",
            r"\text{speed: } n^2 w_c(Q/n) = w, \quad P_n = \frac{m w}{\eta}",
            r"\text{throttle: } w_c\!\left( Q \frac{p_1}{p_{1t}} \right) = w\!\left( \frac{p_2}{p_{1t}} \right)",
            r"\text{recycle: } w_c(Q_r) = w, \quad x_r = 1 - \frac{Q}{Q_r}",
        ],
    },
    "mechanical/Q-7108": {
        "group": "gas-compression",
        "slug": "q-7108-compressor-shaft-power",
        "featured_case": "Q-7108-V1",
        "guidance": (
            "On a machine in service the flow and the temperature rise of the oil give the bearing loss "
            "within a few percent. Take the largest gas power of all duty points, mostly the one with "
            "cold suction or heavy gas. Count the oil of the gear separately, since its loss is in the "
            "gear efficiency."
        ),
        "formulas_latex": [
            r"P_i = P_g (1 + x_l), \quad P_b = \rho_o Q_o c_o \Delta t_o",
            r"P_c = P_i + P_b + P_s, \quad P_d = \frac{P_c}{\eta_g}",
            r"\eta_m = \frac{P_i}{P_c}, \quad P_n = (1 + r) P_d",
        ],
    },
    "mechanical/Q-7109": {
        "group": "gas-compression",
        "slug": "q-7109-blower-site-correction",
        "featured_case": "Q-7109-V1",
        "guidance": (
            "Enter the hottest and most humid summer day to size flow and curve point, and the coldest "
            "day to size the motor. The gauge pressure comes from mechanical/Q-7110. Lobe blowers follow "
            "mechanical/Q-8101 instead."
        ),
        "formulas_latex": [
            r"p_1 = p_a - \Delta p_i, \quad p_w = \varphi\, p_s(t_1), \quad r = \frac{p_a + p_e}{p_1}",
            r"Q_1 = Q_n \frac{101.325}{p_1 - p_w} \cdot \frac{T_1}{273.15}",
            r"\rho_1 = \frac{(p_1 - p_w) M_a + p_w M_w}{R T_1}",
            r"h_s = \frac{p_1}{\rho_1} \cdot \frac{r^\kappa - 1}{\kappa}, \quad \kappa = \frac{0.4}{1.4}, \quad P = \frac{\rho_1 Q_1 h_s}{\eta_s}",
            r"\Delta p_r = p_r \left[ \left( 1 + \frac{\kappa h_s M_a}{R T_r} \right)^{1/\kappa} - 1 \right]",
        ],
    },
    "mechanical/Q-7110": {
        "group": "gas-compression",
        "slug": "q-7110-aeration-blower-pressure",
        "featured_case": "Q-7110-V1",
        "guidance": (
            "Use this for activated sludge basins, channels and fish ponds. The power follows from the "
            "pressure ratio with mechanical/Q-7001, or with mechanical/Q-8101 for a lobe blower."
        ),
        "formulas_latex": [
            r"p_h = \frac{\rho g h_w}{1000}",
            r"p_2 = p_h + \Delta p_d + \Delta p_l + \Delta p_m",
            r"\begin{gathered} p_1 = p_a - \Delta p_i, \quad p_{2a} = p_a + p_2 \\ p_a = 101.325\, (1 - 2.25577 \cdot 10^{-5} Z)^{5.2559} \ \text{from the altitude} \end{gathered}",
            r"r = \frac{p_{2a}}{p_1}, \quad y_h = \frac{p_h}{p_2}",
        ],
    },
    "mechanical/Q-7111": {
        "group": "gas-compression",
        "slug": "q-7111-refrigeration-compressor-capacity",
        "featured_case": "Q-7111-V1",
        "guidance": (
            "Take the enthalpies from one property table or program. The volume at the inlet decides the "
            "capacity: colder evaporation gives thinner vapour and less cooling from the same machine. "
            "With a long suction line give the enthalpy at the outlet of the evaporator separately, for "
            "the warming in the line does not cool anything."
        ),
        "formulas_latex": [
            r"m = \frac{\eta_v V_h}{v_1}, \quad Q_0 = m (h_0 - h_3)",
            r"h_2 = h_1 + \frac{h_{2s} - h_1}{\eta_s}, \quad P = \frac{m (h_2 - h_1)}{\eta_m}, \quad P_e = \frac{P}{\eta_e}",
            r"Q_c = m (h_2 - h_3), \quad COP = \frac{Q_0}{P_e}, \quad COP_h = \frac{Q_c}{P_e}",
            r"\eta_C = COP \cdot \frac{T_c - T_0}{T_0}",
        ],
    },
    "mechanical/Q-7201": {
        "group": "gas-compression",
        "slug": "q-7201-compressor-surge-margin",
        "featured_case": "Q-7201-V1",
        "guidance": (
            "Use this to judge how close a centrifugal compressor runs to surge and how much gas to "
            "recycle. The head comes from mechanical/Q-7001. When the gas changes, compare at equal head "
            "and suction volume, not at equal pressure."
        ),
        "formulas_latex": [
            r"H = H_s \left( \frac{Q}{Q_s} \right)^2 \ \text{on the surge line}",
            r"Q_{sg} = Q_s \sqrt{\frac{H}{H_s}}, \quad m_s = \frac{Q}{Q_{sg}} - 1",
            r"Q_r = (1 + b) Q_{sg}, \quad \Delta Q = \max(0, Q_r - Q)",
            r"H_{max} = H_s \left( \frac{Q}{Q_s} \right)^2, \quad t_d = 1 - \frac{Q_c}{Q}",
        ],
    },
    "mechanical/Q-7202": {
        "group": "gas-compression",
        "slug": "q-7202-anti-surge-recycle-flow",
        "featured_case": "Q-7202-V1",
        "guidance": (
            "The opening flow tells the plant how far it can turn down before power is wasted. Every "
            "machine or section with a surge limit of its own needs its own recycle. Ask the maker of the "
            "control system for the factor of the valve; a valve that is far too large is hard to control "
            "at small openings."
        ),
        "formulas_latex": [
            r"Q_c = (1 + b) Q_{su}",
            r"Q = \frac{Z R (m_n T_1 + m_r T_r)}{M p_1}",
            r"m_r = \frac{M p_1 Q_c/(Z R) - m_n T_1}{T_r}",
            r"P_r = m_r w, \quad m_v = \frac{k_v M p_1 Q_{su}}{Z R T_r}",
        ],
    },
    "mechanical/Q-7203": {
        "group": "gas-compression",
        "slug": "q-7203-compressor-surge-at-trip",
        "featured_case": "Q-7203-V1",
        "guidance": (
            "Count only the parts that turn with the compressor: for a gas turbine with two shafts the "
            "power turbine, not the gas generator. The way of the wave counts from the recycle valve to "
            "the flange that it reaches first. Placing the valve close to the machine helps more than a "
            "larger valve."
        ),
        "formulas_latex": [
            r"n_s = \sqrt{\frac{H_o}{H_{so}}}, \quad P = \frac{m H_o}{\eta}",
            r"I \omega \frac{d\omega}{dt} = -P \left( \frac{\omega}{\omega_o} \right)^3, \quad t_s = \frac{I \omega_o^2}{P} \left( \frac{1}{n_s} - 1 \right)",
            r"\tau = t_v + \frac{L}{a}, \quad N_I = \frac{I \omega_o^2}{m_{so} H_{so} \tau}",
        ],
    },
    "mechanical/Q-7205": {
        "group": "gas-compression",
        "slug": "q-7205-greitzer-b-parameter-surge",
        "featured_case": "Q-7205-V1",
        "guidance": (
            "The plenum is the volume up to the first check valve or throttle, so a check valve close to "
            "the compressor makes the system stiffer and calmer. With a high speed or a large volume B "
            "grows and surge starts right at the peak of the curve; with a small B the machine can run "
            "some way left of it. The throttle curve ψ = k·φ² has the slope 2·ψ/φ."
        ),
        "formulas_latex": [
            r"B = \frac{u}{2 a} \sqrt{\frac{V}{A L}}, \quad f_H = \frac{a}{2 \pi} \sqrt{\frac{A}{V L}}",
            r"\frac{d\varphi}{d\tau} = B (\psi_c - \psi), \quad \frac{d\psi}{d\tau} = \frac{\varphi - \varphi_t}{B}, \quad \tau = 2 \pi f_H t",
            r"m_c < m_d = \frac{1}{B^2 m_t} \quad \text{and} \quad m_c < m_t",
            r"\sigma = \frac{1}{2} \left(B m_c - \frac{1}{B m_t}\right), \quad \lambda = \sigma \pm \sqrt{\sigma^2 - 1 + \frac{m_c}{m_t}}",
        ],
    },
    "mechanical/Q-7208": {
        "group": "gas-compression",
        "slug": "q-7208-compressor-choke-flow",
        "featured_case": "Q-7208-V1",
        "guidance": (
            "For a vaned diffuser or a guide vane leave out diameter and speed; for the impeller give "
            "both, because a turning passage passes more at higher speed. The other end of the curve, the "
            "surge flow, is in mechanical/Q-7201."
        ),
        "formulas_latex": [
            r"a_0 = \sqrt{\frac{k Z R T_1}{M}}, \quad \rho_0 = \frac{p_1 M}{Z R T_1}",
            r"\tau = \frac{2 + (k - 1) \frac{u^2}{a_0^2}}{k + 1}, \quad u = \pi D_t N \ (0 \text{ for a stator})",
            r"m_{ch} = C_d A \rho_0 a_0\, \tau^{\frac{k + 1}{2 (k - 1)}}",
            r"w = a_0 \sqrt{\tau}, \quad p_t = p_1 \tau^{\frac{k}{k - 1}}",
        ],
    },
    "mechanical/Q-7209": {
        "group": "gas-compression",
        "slug": "q-7209-compressor-settle-out-pressure",
        "featured_case": "Q-7209-V1",
        "guidance": (
            "Use this to set the design pressure of the suction side and to judge a start under pressure. "
            "Count every part between the shut valves, also the recycle line and the coolers."
        ),
        "formulas_latex": [
            r"n_i = \frac{p_i V_i}{Z_i R T_i}",
            r"T_s = \frac{\sum n_i T_i}{\sum n_i}",
            r"p_s = \frac{Z_s R\, T_s \sum n_i}{\sum V_i}",
            r"p_a = p_s \frac{T_a}{T_s}, \quad m = M \sum n_i, \quad r_d = \frac{\max(p_s;\ p_a)}{p_d}",
        ],
    },
    "mechanical/Q-7301": {
        "group": "gas-compression",
        "slug": "q-7301-centrifugal-compressor-impeller",
        "featured_case": "Q-7301-V1",
        "guidance": (
            "Backswept blades give less work than radial ones at the same tip speed but a steadier curve "
            "and more static pressure in the wheel. Check the outlet width: very narrow wheels lose "
            "efficiency by friction. Go on with mechanical/Q-7303 for the diffuser."
        ),
        "formulas_latex": [
            r"c_{m2} = \varphi_2 u_2, \quad c_{u2} = \sigma u_2 - \frac{c_{m2}}{\tan \beta_2}, \quad w = u_2 c_{u2}",
            r"T_{02} = T_{01} + \frac{w}{c_p}, \quad \Pi = \left( 1 + \frac{\eta w}{c_p T_{01}} \right)^{k/(k-1)}",
            r"T_2 = T_{02} - \frac{c_2^2}{2 c_p}, \quad p_2 = p_{02} \left( \frac{T_2}{T_{02}} \right)^{k/(k-1)}",
            r"b_2 = \frac{m}{\pi D_2 \tau \rho_2 c_{m2}}, \quad r = 1 - \frac{c_2^2 - c_1^2}{2 w}",
        ],
    },
    "mechanical/Q-7303": {
        "group": "gas-compression",
        "slug": "q-7303-vaneless-diffuser",
        "featured_case": "Q-7303-V1",
        "guidance": (
            "Try several radius ratios: each step outward recovers less than the one before, because the "
            "velocity already is low. A narrower outlet makes the flow steeper, which delays stall but "
            "recovers less. Take the inlet state from mechanical/Q-7301."
        ),
        "formulas_latex": [
            r"c_{u3} = \frac{c_{u2}}{R}",
            r"\rho_3 c_{m3} R B = \rho_2 c_{m2}",
            r"p_{03} = p_{02} - \omega (p_{02} - p_2), \quad T_{03} = T_{02}",
            r"C_p = \frac{p_3 - p_2}{p_{02} - p_2}",
        ],
    },
    "mechanical/Q-7304": {
        "group": "gas-compression",
        "slug": "q-7304-axial-compressor-stage",
        "featured_case": "Q-7304-V1",
        "guidance": (
            "Start at the mean diameter with a reaction near one half, where rotor and stator share the "
            "load. Then check the hub, where the blades move slowest, and the tip, where the Mach number "
            "is highest. More blades lower the diffusion factor but add friction."
        ),
        "formulas_latex": [
            r"c_{u1} = c_a \tan \alpha_1, \quad c_{u2} = u - c_a \tan \beta_2, \quad w = u (c_{u2} - c_{u1})",
            r"\Pi = \left( 1 + \frac{\eta w}{c_p T_{01}} \right)^{k/(k-1)}",
            r"r = 1 - \frac{c_{u1} + c_{u2}}{2 u}",
            r"D_r = 1 - \frac{w_2}{w_1} + \frac{c_{u2} - c_{u1}}{2 \sigma_r w_1}",
            r"D_s = 1 - \frac{c_1}{c_2} + \frac{c_{u2} - c_{u1}}{2 \sigma_s c_2}",
        ],
    },
    "mechanical/Q-7307": {
        "group": "gas-compression",
        "slug": "q-7307-rotating-stall-blade-frequency",
        "featured_case": "Q-7307-V1",
        "guidance": (
            "Tests in the source showed one to twelve zones in single stages, which turned at 10 to 85 % "
            "of the rotor speed, and one to seven zones at 43 to 57 % in multistage compressors. Try "
            "these values when nothing is measured. Two probes in the casing at different angles give "
            "both the number and the speed."
        ),
        "formulas_latex": [
            r"n_s = r_s n, \quad f_s = z n_s, \quad f_r = z (n - n_s)",
            r"f_{\mathrm{r2}} = 2 f_r, \quad f_{\mathrm{r3}} = 3 f_r",
            r"n_k = \frac{f_b}{k z (1 - r_s)} \text{ (rotor)}, \quad \frac{f_b}{k z r_s} \text{ (stator)}",
            r"m = \min \left|\frac{n}{n_k} - 1\right|",
        ],
    },
    "mechanical/Q-8002": {
        "group": "displacement-compressors",
        "slug": "q-8002-reciprocating-compressor-capacity",
        "featured_case": "Q-8002-V1",
        "guidance": (
            "Use this to size a cylinder or to check what an existing one delivers at new pressures. "
            "Added clearance lowers the flow without wasting power. The load on the rod is in "
            "mechanical/Q-8006."
        ),
        "formulas_latex": [
            r"V_h = 60 N z \frac{\pi}{4} D^2 s, \quad \text{double:} \ 2 D^2 - d^2 \ \text{for} \ D^2",
            r"\eta_v = 1 + c - c \left( \frac{p_2}{p_1} \right)^{1/n} - y_l",
            r"Q_1 = \eta_v V_h, \quad Q_n = Q_1 \frac{p_1}{101.325} \cdot \frac{273.15}{T_1}",
            r"P_i = \frac{p_1 Q_1}{3600} \cdot \frac{k}{k - 1} \left[ \left( \frac{p_2}{p_1} \right)^{(k-1)/k} - 1 \right], \quad P = \frac{P_i}{\eta}",
            r"r_0 = \left( \frac{1 + c}{c} \right)^n",
            r"T_2 = T_1 \left( \frac{p_2}{p_1} \right)^{(k-1)/k}",
        ],
    },
    "mechanical/Q-8003": {
        "group": "displacement-compressors",
        "slug": "q-8003-compressor-cylinder-diameter",
        "featured_case": "Q-8003-V1",
        "guidance": (
            "Run this once for each stage with the same normal flow and the pressures from "
            "mechanical/Q-7009. For the flow of an existing cylinder use mechanical/Q-8002."
        ),
        "formulas_latex": [
            r"Q_1 = Q_n \frac{101.325}{p_1} \cdot \frac{T_1}{273.15}",
            r"\eta_v = 1 + c - c \left( \frac{p_2}{p_1} \right)^{1/n} - y_l, \quad V_h = \frac{Q_1}{\eta_v}",
            r"\text{single:} \ D^2 = \frac{V_h}{60 N z s\, \pi / 4}, \quad \text{double:} \ D^2 = \frac{1}{2} \left( \frac{V_h}{60 N z s\, \pi / 4} + d^2 \right)",
            r"u_m = \frac{2 s N}{60}, \quad r_s = \frac{s}{D}",
        ],
    },
    "mechanical/Q-8004": {
        "group": "displacement-compressors",
        "slug": "q-8004-indicated-and-shaft-power",
        "featured_case": "Q-8004-V1",
        "guidance": (
            "Use this after a test with an indicator to see if the loss is in the gas or in the friction. "
            "Without a diagram use mechanical/Q-8002 for the ideal power and an overall efficiency."
        ),
        "formulas_latex": [
            r"P_i = N \sum_j p_{mi,j} A_j s_j",
            r"P_f = P - P_i, \quad \eta_m = \frac{P_i}{P}",
            r"\eta_i = \frac{P_t}{P_i}, \quad \eta = \frac{P_t}{P} = \eta_i \eta_m",
            r"p_f = \frac{P_f}{N \sum_j A_j s_j}",
        ],
    },
    "mechanical/Q-8005": {
        "group": "displacement-compressors",
        "slug": "q-8005-indicator-diagram-piston-compressor",
        "featured_case": "Q-8005-V1",
        "guidance": (
            "Compare the calculated corner points with a measured diagram: suction that starts too late "
            "means leaking discharge valves or too much clearance, and a compression line that is too "
            "steep means a leak into the cylinder. The area between measured and ideal lines above and "
            "below is the loss of the valves."
        ),
        "formulas_latex": [
            r"p_a = p_1 - \Delta p_1, \quad p_b = p_2 + \Delta p_2",
            r"v_2 = (1 + \varepsilon) \left( \frac{p_a}{p_b} \right)^{1/n}, \quad v_4 = \varepsilon \left( \frac{p_b}{p_a} \right)^{1/m}",
            r"\lambda_V = 1 + \varepsilon - v_4, \quad W = \oint V \, dp, \quad p_m = \frac{W}{V_h}",
            r"\frac{x}{s} = \frac{1}{2} \left\{ 1 - \cos\theta + \frac{l}{r} \left[ 1 - \sqrt{1 - (r/l)^2 \sin^2\theta} \right] \right\}",
        ],
    },
    "mechanical/Q-8006": {
        "group": "displacement-compressors",
        "slug": "q-8006-compressor-rod-load",
        "featured_case": "Q-8006-V1",
        "guidance": (
            "Use this to check a cylinder at new pressures, for example at relief valve pressure or with "
            "one side unloaded, against the rod load on the name plate. Oil reaches the crosshead pin "
            "only when the load changes sign."
        ),
        "formulas_latex": [
            r"A_h = \frac{\pi}{4} D^2, \quad A_r = \frac{\pi}{4} d^2",
            r"F_{gc} = p_2 A_h - p_1 (A_h - A_r) - p_0 A_r",
            r"F_{gt} = p_2 (A_h - A_r) + p_0 A_r - p_1 A_h",
            r"\begin{gathered} \lambda = \frac{s}{2 l}, \quad F_{i1} = m \frac{s}{2} \omega^2 (1 + \lambda) \\ F_{i2} = m \frac{s}{2} \omega^2 (1 - \lambda) \end{gathered}",
            r"F_1 = F_{gc} - F_{i1}, \quad F_2 = F_{i2} - F_{gt}",
            r"F_m = \max (|F_{gc}|, |F_{gt}|, |F_1|, |F_2|), \quad y_F = \frac{F_m}{F_z}",
        ],
    },
    "mechanical/Q-8007": {
        "group": "displacement-compressors",
        "slug": "q-8007-rod-load-reversal",
        "featured_case": "Q-8007-V1",
        "guidance": (
            "Count the mass up to the crosshead pin only, without the connecting rod. Check each load "
            "step: an unloaded crank end often has no reversal. The loads at the dead centres alone are "
            "in mechanical/Q-8006."
        ),
        "formulas_latex": [
            r"x(\varphi) = r (1 - \cos \varphi) + l - \sqrt{l^2 - r^2 \sin^2 \varphi}, \quad r = \frac{s}{2}",
            r"p = \min\left\{ p_2,\ p_1 \left[ \frac{(1 + c) V_s}{V} \right]^{n_p} \right\} \text{ when } V \text{ falls}, \quad p = \max\left\{ p_1,\ p_2 \left[ \frac{c V_s}{V} \right]^{n_p} \right\} \text{ when } V \text{ grows}",
            r"F(\varphi) = p_h A_h - p_c A_c - p_0 A_r - m\, a(\varphi)",
        ],
    },
    "mechanical/Q-8008": {
        "group": "displacement-compressors",
        "slug": "q-8008-compressor-flywheel-inertia",
        "featured_case": "Q-8008-V1",
        "guidance": (
            "Ask the makers of motor and belt which irregularity they accept. Compare crank arrangements "
            "before you enlarge the wheel, because cranks that share the turn evenly can lower the swing "
            "a lot. Stress in the rim of the wheel follows with mechanical/M-7310."
        ),
        "formulas_latex": [
            r"\Delta E = \max \left[ W_m(\theta) - W_g(\theta) - W_k(\theta) \right] - \min [\ldots]",
            r"W_m = W \frac{\theta}{2 \pi}, \quad W_k = \sum \frac{m v^2}{2}",
            r"J = \frac{\Delta E}{\delta \omega^2}, \quad J_f = J - J_0",
        ],
    },
    "mechanical/Q-8009": {
        "group": "displacement-compressors",
        "slug": "q-8009-compressor-clearance-pocket",
        "featured_case": "Q-8009-V1",
        "guidance": (
            "Use this to size a fixed or variable pocket at one end of a cylinder. For a double acting "
            "cylinder treat each end on its own. The ideal power falls in the same share as the capacity. "
            "Capacity and bore come from mechanical/Q-8002 and mechanical/Q-8003."
        ),
        "formulas_latex": [
            r"w = \left( \frac{p_2}{p_1} \right)^{1/n_e} - 1",
            r"\eta_{v0} = 1 - l - c_0 w, \quad \eta_v = 1 - l - (c_0 + c_a) w",
            r"x = \frac{\eta_v}{\eta_{v0}}, \quad c_a = \frac{(1 - x)\, \eta_{v0}}{w}",
            r"V_a = c_a V_h, \quad c_z = \frac{\eta_{v0}}{w}",
        ],
    },
    "mechanical/Q-8010": {
        "group": "displacement-compressors",
        "slug": "q-8010-compressor-valve-loss",
        "featured_case": "Q-8010-V1",
        "guidance": (
            "The maker of the valve gives the equivalent area, or the flow area with a flow coefficient: "
            "multiply the two. For the discharge valve take the discharge state and the share of the "
            "stroke after the gas has reached its pressure; for the suction valve that share is the "
            "volumetric efficiency."
        ),
        "formulas_latex": [
            r"c_m = 2 s N, \quad w_m = c_m \frac{A_p}{A_e}, \quad M_v = \frac{w_m}{a}",
            r"w(\varphi) = \frac{\pi}{2} w_m \sin \varphi, \quad \cos \varphi_0 = 1 - 2 (1 - y)",
            r"\Delta p = \frac{\rho}{2} \cdot \frac{\int w^2\, dV}{\int dV} = \frac{\rho}{2} \left( \frac{\pi w_m}{2} \right)^2 \frac{\frac{2}{3} + C - \frac{C^3}{3}}{1 + C}, \quad C = \cos \varphi_0",
            r"P_v = \Delta p\, y\, A_p\, s\, N",
        ],
    },
    "mechanical/Q-8012": {
        "group": "displacement-compressors",
        "slug": "q-8012-compressor-piping-acoustic-resonance",
        "featured_case": "Q-8012-V1",
        "guidance": (
            "Take the speed of sound from mechanical/P-404 at the real pressure and temperature. High "
            "harmonics lie close together, so for long pipes the nearest one is always near; then damping "
            "by an orifice plate at a vessel helps more than another length. Give the choke tube its "
            "length plus about 0.6 of its diameter for the ends."
        ),
        "formulas_latex": [
            r"f_1 = N \ \text{or} \ 2 N \text{ when double acting}",
            r"\text{one end closed: } f = \frac{a}{4 L} (1, 3, 5 \ldots); \quad \text{equal ends: } f = \frac{a}{2 L} (1, 2, 3 \ldots)",
            r"f_H = \frac{a}{2 \pi} \sqrt{\frac{A_c}{L_c} \left( \frac{1}{V_1} + \frac{1}{V_2} \right)}",
        ],
    },
    "mechanical/Q-8101": {
        "group": "displacement-compressors",
        "slug": "q-8101-roots-blower",
        "featured_case": "Q-8101-V1",
        "guidance": (
            "Use this for aeration, pneumatic conveying and vacuum boosters at small pressure ratios. The "
            "slip hardly depends on the speed, so a slow blower loses a larger share. For the pressure of "
            "an aeration tank see mechanical/Q-7110."
        ),
        "formulas_latex": [
            r"Q_0 = \frac{60 V_g N}{1000}, \quad Q_1 = Q_0 - Q_s, \quad \eta_v = \frac{Q_1}{Q_0}",
            r"P = \frac{Q_0 (p_2 - p_1)}{3600\, \eta_m}",
            r"T_2 = T_1 \left[ 1 + \frac{k - 1}{k} \cdot \frac{p_2 - p_1}{p_1 \eta_v} \right]",
            r"\eta_s = \frac{p_1 Q_1}{3600\, P} \cdot \frac{k}{k - 1} \left[ \left( \frac{p_2}{p_1} \right)^{(k-1)/k} - 1 \right]",
            r"Q_n = Q_1 \frac{p_1}{101.325} \cdot \frac{273.15}{T_1}",
        ],
    },
    "mechanical/Q-8102": {
        "group": "displacement-compressors",
        "slug": "q-8102-screw-compressor-capacity-power",
        "featured_case": "Q-8102-V1",
        "guidance": (
            "Take the lobe areas from the rotor drawing or from the displacement per turn in the data "
            "sheet. Leakage hardly changes with speed, so the volumetric efficiency falls at low speed. "
            "Compare machines by the specific power at the same pressures."
        ),
        "formulas_latex": [
            r"q = C_\varphi z_1 F L, \quad V_t = q n, \quad V = \eta_v V_t",
            r"P_a = \frac{k}{k - 1} p_1 V \left[\left(\frac{p_2}{p_1}\right)^{(k-1)/k} - 1\right]",
            r"P = \frac{P_a}{\eta_a}, \quad P_s = \frac{P}{V}, \quad T = \frac{P}{2 \pi n}",
        ],
    },
    "mechanical/Q-8103": {
        "group": "displacement-compressors",
        "slug": "q-8103-screw-volume-ratio",
        "featured_case": "Q-8103-V1",
        "guidance": (
            "Use this to choose a volume ratio for the usual pressures and to see what changed pressures "
            "cost. With a volume ratio of 1 the result is that of a lobe blower, see mechanical/Q-8101."
        ),
        "formulas_latex": [
            r"p_i = p_1 V_i^n, \quad V_m = \left( \frac{p_2}{p_1} \right)^{1/n}",
            r"w = \frac{V_i^{n-1} - 1}{n - 1} + \frac{p_2}{p_1 V_i} - 1",
            r"w_m = \frac{n}{n - 1} \left[ \left( \frac{p_2}{p_1} \right)^{(n-1)/n} - 1 \right]",
            r"\eta_i = \frac{w_m}{w}, \quad r_i = \frac{p_i}{p_2}",
            r"P_i = \frac{p_1 Q_1 w}{3600}, \quad P_l = P_i (1 - \eta_i)",
        ],
    },
    "mechanical/Q-8104": {
        "group": "displacement-compressors",
        "slug": "q-8104-screw-compressor-oil-injection",
        "featured_case": "Q-8104-V1",
        "guidance": (
            "Use this to check a hot running screw compressor or to size its oil cooler. Keep the "
            "discharge above the dew point on humid days and at part load, but below the limit of the "
            "oil."
        ),
        "formulas_latex": [
            r"P = m_g c_p (t_2 - t_1) + m_o c_o (t_2 - t_o)",
            r"m_o = \rho_o Q_o",
            r"q_o = m_o c_o (t_2 - t_o), \quad y_o = \frac{q_o}{P}",
            r"p_v(t_{dp}) = \varphi\, p_v(t_1) \frac{p_2}{p_1}",
        ],
    },
    "mechanical/Q-8105": {
        "group": "displacement-compressors",
        "slug": "q-8105-sliding-vane-compressor",
        "featured_case": "Q-8105-V1",
        "guidance": (
            "The edge of the outlet port sets the built-in ratio. Choose it for the pressure at which the "
            "machine runs most of the time: both compressing too far and too little cost work. More vanes "
            "give a higher ratio with the same port and share the pressure difference among more cells, "
            "but they add friction."
        ),
        "formulas_latex": [
            r"e_x = \frac{D - d}{2}, \quad \rho(\theta) = e_x \cos\theta + \sqrt{(D/2)^2 - e_x^2 \sin^2\theta}",
            r"V(\theta) = L \left\{ \int_{\theta - \pi/z}^{\theta + \pi/z} \frac{\rho^2 - (d/2)^2}{2} \, d\varphi - s \, \frac{h_1 + h_2}{2} \right\}",
            r"V_h = z V(0), \quad Q = \lambda N V_h",
            r"v_i = \frac{V(0)}{V(\theta_{open})}, \quad \pi_i = v_i^n",
        ],
    },
    "mechanical/Q-8106": {
        "group": "vacuum-systems",
        "slug": "q-8106-liquid-ring-seal-water",
        "featured_case": "Q-8106-V1",
        "guidance": (
            "Most of the shaft power ends as heat in the liquid. Without recirculation the ring flow of "
            "the maker is the fresh water. With a separator and recirculation only the fresh water for "
            "the heat is needed, at the price of a warmer ring. In a closed loop the same heat goes to "
            "the cooler, mechanical/V-9006."
        ),
        "formulas_latex": [
            r"P_w = (P + m_c r)(1 - s_g)",
            r"\text{without recirculation: } Q_f = \frac{P_w}{\rho c \Delta T}",
            r"\text{with ring flow: } \Delta T_r = \frac{P_w}{\rho c Q_r}, \quad Q_f = \frac{P_w}{\rho c \Delta T}, \quad t_i = t_f + \Delta T - \Delta T_r",
            r"k_t = \frac{p_1 - p_v(t_o)}{p_1 - p_v(t_0)}",
        ],
    },
    "mechanical/Q-8202": {
        "group": "displacement-compressors",
        "slug": "q-8202-us-compressor-efficiency",
        "featured_case": "Q-8202-V1",
        "guidance": (
            "The flow is the one at inlet conditions with the discharge at full load pressure, not the "
            "displacement. For variable speed compare the part load efficiency. The rule applies to "
            "machines made from 10 January 2025."
        ),
        "formulas_latex": [
            r"\text{fixed: } \eta_{reg} = -0.00928 x^2 + 0.13911 x + 0.27110, \quad x = \ln(0.4719\, V_1)",
            r"\text{variable: } \eta_{reg} = -0.01549 x^2 + 0.21573 x + 0.00905",
            r"\eta_{std} = a + \eta_{reg} + (1 - \eta_{reg}) \frac{d}{100}, \quad a = 0.02349 \text{ with liquid cooling}",
        ],
    },
    "mechanical/Q-8204": {
        "group": "displacement-compressors",
        "slug": "q-8204-air-compressor-sequencing",
        "featured_case": "Q-8204-V1",
        "guidance": (
            "For a machine with load and unload control the idle power is that of the unloaded machine, "
            "for one with variable speed the value where its power line meets zero flow. Change the order "
            "of the rows to compare sequences. Zero demand counts as all machines off."
        ),
        "formulas_latex": [
            r"Q_i = \min\left( Q_{N,i},\ Q - \sum_{j < i} Q_j \right)",
            r"P_i = P_{0,i} + (P_{N,i} - P_{0,i}) \frac{Q_i}{Q_{N,i}} \ \text{for } Q_i > 0, \ \text{else } 0",
            r"E = \sum_k t_k \sum_i P_i, \quad V = \sum_k t_k Q_k, \quad e = \frac{E}{V}",
            r"\Delta E = E - \sum_k t_k \sum_i P_{N,i} \frac{Q_i}{Q_{N,i}}",
        ],
    },
    "mechanical/Q-8205": {
        "group": "displacement-compressors",
        "slug": "q-8205-lower-air-pressure-saving",
        "featured_case": "Q-8205-V1",
        "guidance": (
            "Lower the pressure in small steps and look for the worst user: one tool or a clogged filter "
            "often holds up the whole net. The unregulated share follows from a leak test, "
            "mechanical/F-9308, plus open blowing. The first part of the saving is less work, the second "
            "is less artificial demand."
        ),
        "formulas_latex": [
            r"w_r = \frac{\left( \frac{p_{g2} + p_a}{p_a} \right)^e - 1}{\left( \frac{p_{g1} + p_a}{p_a} \right)^e - 1}, \quad e = \frac{n - 1}{n i}",
            r"q_r = 1 - s \frac{p_{g1} - p_{g2}}{p_{g1} + p_a}",
            r"\Delta P = P \left\{ 1 - w_r \left[ 1 - c_r (1 - q_r) \right] \right\}",
        ],
    },
    "mechanical/Q-8207": {
        "group": "displacement-compressors",
        "slug": "q-8207-compressor-room-ventilation",
        "featured_case": "Q-8207-V1",
        "guidance": (
            "Use this for rooms with compressors, blowers or large pumps. For a water cooled machine "
            "enter only the share that motor and casing give to the air. The heat that can be used again "
            "is in mechanical/F-9310."
        ),
        "formulas_latex": [
            r"q = y P_1 + q_x",
            r"Q_s = \max \left( \frac{q}{\rho c_p \Delta t};\ Q_c \right)",
            r"Q_e = Q_s - Q_c",
            r"A = \frac{Q_s}{u}, \quad s_q = \frac{Q_s}{P_1}",
        ],
    },
    "mechanical/Q-8301": {
        "group": "vacuum-systems",
        "slug": "q-8301-vacuum-pump-down-time",
        "featured_case": "Q-8301-V1",
        "guidance": (
            "Use this to choose a pump for a vessel, a packing machine or a furnace. The conductance of "
            "the line comes from mechanical/Q-8303. The leak rate can be measured with a rise test, see "
            "mechanical/Q-8307."
        ),
        "formulas_latex": [
            r"\frac{1}{S_e} = \frac{1}{S} + \frac{1}{C}",
            r"V \frac{dp}{dt} = -S_e (p - p_u) + q_L",
            r"p_b = p_u + \frac{q_L}{S_e}, \quad \tau = \frac{V}{S_e}",
            r"t = \tau \ln \frac{p_0 - p_b}{p_1 - p_b}",
        ],
    },
    "mechanical/Q-8302": {
        "group": "vacuum-systems",
        "slug": "q-8302-vacuum-pipe-conductance",
        "featured_case": "Q-8302-V1",
        "guidance": (
            "In high vacuum the conductance does not depend on the pressure but on the cube of the "
            "diameter, so make the line short and wide. Use the result in mechanical/Q-8303 to see what "
            "is left of the pumping speed at the vessel. 1 mbar is 100 Pa."
        ),
        "formulas_latex": [
            r"v = \sqrt{\frac{8 R T}{\pi M}}, \quad C_a = \frac{\pi}{4} d^2 \cdot \frac{v}{4}, \quad C_m = \frac{\pi d^3 v}{12 L}",
            r"C_v = \frac{\pi d^4 p_m}{128 \mu L}, \quad p_m = \frac{p_1 + p_2}{2}",
            r"\lambda_m = \frac{\mu}{p_m} \sqrt{\frac{\pi R T}{2 M}}, \quad Kn = \frac{\lambda_m}{d}",
            r"C_p = C_v + C_m \frac{1 + 1.28/Kn}{1 + 1.58/Kn}, \quad \frac{1}{C} = \frac{1}{C_p} + \frac{1}{C_a}",
        ],
    },
    "mechanical/Q-8303": {
        "group": "vacuum-systems",
        "slug": "q-8303-effective-pumping-speed",
        "featured_case": "Q-8303-V1",
        "guidance": (
            "Use this to see whether the pipe or the pump limits a vacuum system. Take the conductances "
            "from the maker of the valves and traps or from a pipe formula for the flow regime."
        ),
        "formulas_latex": [
            r"\frac{1}{C_L} = \sum_i \frac{1}{n_i C_i}",
            r"\frac{1}{S_e} = \frac{1}{n S} + \frac{1}{C_L}, \quad y_S = \frac{S_e}{n S}",
            r"p_p = p_0 + \frac{Q_G}{n S}, \quad p_v = p_0 + \frac{Q_G}{S_e}",
            r"C_n = \frac{S_w\, n S}{n S - S_w}",
        ],
    },
    "mechanical/Q-8304": {
        "group": "vacuum-systems",
        "slug": "q-8304-roots-pump-combination",
        "featured_case": "Q-8304-V1",
        "guidance": (
            "Pick several forevacuum pressures, read the speed of the backing pump and the compression "
            "without flow at each, and plot the effective speed over the inlet pressure. The compression "
            "without flow is highest near 1 mbar and falls to both sides. Start the Roots pump only when "
            "the pressure difference is allowed."
        ),
        "formulas_latex": [
            r"k_{th} = \frac{S_{th}}{S_v}, \quad \eta = \frac{k_0}{k_0 + k_{th}}",
            r"S_{eff} = \eta S_{th}, \quad p_a = \frac{p_v S_v}{S_{eff}}",
            r"k = \frac{p_v}{p_a} = \eta k_{th}",
            r"P_c = S_{th} (p_v - p_a), \quad P = P_c + c S_{th}",
        ],
    },
    "mechanical/Q-8305": {
        "group": "vacuum-systems",
        "slug": "q-8305-outgassing-ultimate-pressure",
        "featured_case": "Q-8305-V1",
        "guidance": (
            "Metals fall about with one over the time (exponent 1), plastics and rubber about with its "
            "root (exponent 0.5), because the gas comes from the depth. Seals often decide the end "
            "pressure though their area is small. Use the pumping speed at the chamber from "
            "mechanical/Q-8303. 1 mbar·l/s is 0.1 Pa·m³/s."
        ),
        "formulas_latex": [
            r"q_s = \sum A_i j_i \left( \frac{t}{1\,\mathrm{h}} \right)^{-\alpha_i}",
            r"p = p_u + \frac{q_s + q_L}{S}",
            r"S_z = \frac{q_s + q_L}{p_z - p_u}, \quad t_z: \ p(t_z) = p_z",
        ],
    },
    "mechanical/Q-8306": {
        "group": "vacuum-systems",
        "slug": "q-8306-gas-ballast-water-vapour",
        "featured_case": "Q-8306-V1",
        "guidance": (
            "The exhaust valve opens a little above the atmosphere, and an oil mist filter adds to it. "
            "The temperature counts most: from 70 to 80 °C the tolerance grows by about six tenths. When "
            "the vapour load stays too high use a condenser, mechanical/Q-8310. The vapour pressure in "
            "humid air at 20 °C and half saturation is 1.2 kPa."
        ),
        "formulas_latex": [
            r"p_{max} = \frac{\frac{B}{S} (p_a p_s - p_e p_b) + p_s p_g}{p_e - p_s}",
            r"p_W: \ p_{max} \text{ with } p_g = 0",
            r"m_W = \frac{p_{max} S M_w}{R T_1}",
            r"B_n = S \frac{p_v (p_e - p_s) - p_s p_g}{p_a p_s - p_e p_b}",
        ],
    },
    "mechanical/Q-8307": {
        "group": "vacuum-systems",
        "slug": "q-8307-rise-test-leak-rate",
        "featured_case": "Q-8307-V1",
        "guidance": (
            "Use this after a vessel was pumped down and shut off. Repeat the test: if the rise gets "
            "slower each time, the walls give off gas. The time to pump down with this leak is in "
            "mechanical/Q-8301. Compressed air leaks are in mechanical/F-9308."
        ),
        "formulas_latex": [
            r"q_L = \frac{V (p_2 - p_1)}{\Delta t}",
            r"\dot m = \frac{q_L M}{R T}",
            r"q_{He} = q_L \sqrt{\frac{M}{M_{He}}}",
            r"p_b = \frac{q_L}{S}, \quad t_a = \frac{V (p_2 - p_1)}{q_{max}}",
        ],
    },
    "mechanical/Q-8310": {
        "group": "vacuum-systems",
        "slug": "q-8310-condenser-before-vacuum-pump",
        "featured_case": "Q-8310-V1",
        "guidance": (
            "Take the vapour pressure of water from mechanical/P-123. The gas leaves a few degrees warmer "
            "than the coolant. For evaporators and dryers there are special versions, mechanical/D-2309 "
            "and mechanical/D-4507."
        ),
        "formulas_latex": [
            r"n_g = \frac{m_g}{M_g}, \quad n_v = \frac{m_v}{M_v}, \quad p_{v1} = p_1 \frac{n_v}{n_g + n_v}",
            r"m_{v2} = M_v n_g \frac{p_v}{p_1 - \Delta p - p_v}, \quad m_c = m_v - m_{v2}",
            r"V = \frac{(n_g + n_v) R T}{p}",
            r"Q_c = m_c r + (m_v c_v + m_g c_g)(t_1 - t_2)",
        ],
    },
    "mechanical/Q-8401": {
        "group": "vacuum-systems",
        "slug": "q-8401-gas-ejector-pressure-entrainment",
        "featured_case": "Q-8401-V1",
        "guidance": (
            "Give the discharge pressure to find the suction flow, or the entrainment ratio to find the "
            "pressure. For steam at low pressure a ratio of specific heats near 1.3 fits. A discharge "
            "pressure above the result makes the shock move into the nozzle region and the suction breaks "
            "down, so keep a reserve."
        ),
        "formulas_latex": [
            r"v_1 = \sqrt{2 \eta_n c_{p1} T_1 \left[1 - \left(\frac{p_m}{p_1}\right)^{\frac{k_1 - 1}{k_1}}\right]}, \quad p_m = r_m p_2",
            r"v_3 = \eta_m \frac{v_1 + \omega v_2}{1 + \omega}",
            r"T_o = \frac{c_{p1} T_1 + \omega c_{p2} T_2}{c_{p1} + \omega c_{p2}}, \quad T_3 = T_o - \frac{v_3^2}{2 c_p}",
            r"\frac{p_4}{p_m} = 1 + \frac{2 k}{k + 1} (Ma_3^2 - 1), \quad Ma_4^2 = \frac{2 + (k - 1) Ma_3^2}{2 k Ma_3^2 - (k - 1)}",
            r"p_o = p_4 \left[1 + \eta_d \frac{k - 1}{2} Ma_4^2\right]^{\frac{k}{k - 1}}",
        ],
    },
    "mechanical/Q-8404": {
        "group": "fans-ducts",
        "slug": "q-8404-air-ejector-venturi-exhaust",
        "featured_case": "Q-8404-V1",
        "guidance": (
            "Without back pressure a wide tube draws much gas; with back pressure a narrow one works "
            "better, so try several tube diameters. Give the tube a length of several diameters and add a "
            "slim diffuser, which raises the drawn flow most."
        ),
        "formulas_latex": [
            r"p_1 = -(1 + \zeta_2) \frac{\rho_2 c_2^2}{2}",
            r"(p_3 - p_1) A_3 = \rho_1 Q_1 c_1 + \rho_2 Q_2 c_2 - \rho_3 Q_3 c_3 - \zeta_3 \frac{\rho_3 c_3^2}{2} A_3",
            r"p_b = p_3 + C_p \frac{\rho_3 c_3^2}{2}",
            r"p_o = p_1 + \frac{\rho_1 c_1^2}{2}, \quad \eta = \frac{Q_2 p_b}{Q_1 (p_o - p_b)}",
        ],
    },
    "mechanical/Q-9001": {
        "group": "expanders-drives-noise",
        "slug": "q-9001-gas-expander-power",
        "featured_case": "Q-9001-V1",
        "guidance": (
            "Use this for pressure letdown stations, tail gas and compressed air motors. When the same "
            "drop is taken by a valve, the gas gives no work and cools much less, see mechanical/P-421."
        ),
        "formulas_latex": [
            r"w_s = \frac{Z R}{M} T_1 \frac{k}{k - 1} \left[ 1 - \left( \frac{p_2}{p_1} \right)^{(k-1)/k} \right]",
            r"w = \eta_s w_s, \quad P = \frac{m\, w\, \eta_m}{3600}",
            r"T_2 = T_1 \left\{ 1 - \eta_s \left[ 1 - \left( \frac{p_2}{p_1} \right)^{(k-1)/k} \right] \right\}",
            r"T_n = T_x \frac{T_1}{T_2}, \quad q_v = \frac{m}{3600} \cdot \frac{Z R}{M} \cdot \frac{k}{k - 1} (T_n - T_1)",
        ],
    },
    "mechanical/Q-9002": {
        "group": "expanders-drives-noise",
        "slug": "q-9002-radial-inflow-turbine-sizing",
        "featured_case": "Q-9002-V1",
        "guidance": (
            "With radial blades and no swirl at the outlet the work coefficient is 1 when the tip speed "
            "equals the swirl, which gives a velocity ratio of about 0.7 at a high efficiency. A higher "
            "specific speed makes the rotor smaller and faster. If the tip speed is too high for the "
            "material, split the pressure drop over two stages."
        ),
        "formulas_latex": [
            r"\Delta h = c_p T_0 \left[1 - \left(\frac{p_2}{p_0}\right)^{(k-1)/k}\right], \quad c_0 = \sqrt{2 \Delta h}, \quad u = \nu c_0",
            r"w = \eta \Delta h, \quad \lambda = \frac{w}{u^2} = \frac{\eta}{2 \nu^2}, \quad c_u = \lambda u",
            r"\omega = \frac{\omega_s \Delta h^{0.75}}{\sqrt{Q_2}}, \quad D = \frac{2 u}{\omega}",
            r"b_1 = \frac{m}{\rho_1 \pi D c_u / \tan \alpha}, \quad c_1 = \frac{c_u}{\sin \alpha}",
        ],
    },
    "mechanical/Q-9004": {
        "group": "expanders-drives-noise",
        "slug": "q-9004-pressure-letdown-power",
        "featured_case": "Q-9004-V1",
        "guidance": (
            "The extra heat turns into power almost one for one, far better than in a heat engine, "
            "because the expander gives back what the heater puts in. Take the fall of temperature in the "
            "regulator from mechanical/P-421. For the plain expander use mechanical/Q-9001."
        ),
        "formulas_latex": [
            r"\theta = \left( \frac{p_2}{p_1} \right)^{\frac{Z R}{M c_p}}, \quad \Delta T = T_h \eta_s (1 - \theta)",
            r"T_h = \max\left\{ T_1,\ \frac{T_2}{1 - \eta_s (1 - \theta)} \right\}",
            r"P = \eta_g m c_p \Delta T, \quad Q_h = m c_p (T_h - T_1), \quad Q_f = \frac{Q_h}{\eta_h}",
            r"Q_r = m c_p \max\left[ 0,\ t_2 + \mu_{JT} (p_1 - p_2) - t_1 \right], \quad \eta_x = \frac{P}{Q_h - Q_r}",
        ],
    },
    "mechanical/Q-9005": {
        "group": "expanders-drives-noise",
        "slug": "q-9005-steam-turbine-drive-steam",
        "featured_case": "Q-9005-V1",
        "guidance": (
            "A back pressure turbine makes sense where the exhaust steam is used for heating: then nearly "
            "all of the heat serves twice, and the turbine replaces a reducing valve. With a condenser "
            "the exhaust pressure follows from the cooling water, often 5 to 10 kPa. For another gas than "
            "steam use mechanical/Q-9001."
        ),
        "formulas_latex": [
            r"\Delta h_s = h_1 - h(p_2, s_1), \quad \Delta h = \eta_s \Delta h_s",
            r"m = \frac{P}{\eta_m \Delta h}, \quad d = \frac{m}{P}",
            r"h_2 = h_1 - \Delta h, \quad x_2 = \frac{h_2 - h'}{h'' - h'}",
            r"Q_2 = m (h_2 - h_c)",
        ],
    },
    "mechanical/Q-9006": {
        "group": "expanders-drives-noise",
        "slug": "q-9006-air-cycle-expander-refrigeration",
        "featured_case": "Q-9006-V1",
        "guidance": (
            "Above about -50 °C a vapour compression cycle uses far less energy; air cycles win at low "
            "temperatures, in aircraft and where air is at hand anyway. Let the expander help to drive "
            "the compressor, since this can save a third of the power. A heat exchanger that cools the "
            "gas before the expander with the returning cold gas lowers the temperature further: enter "
            "its outlet temperature."
        ),
        "formulas_latex": [
            r"e = \frac{k - 1}{k}, \quad T_2 = T_1 \left\{ 1 + \frac{(p_2/p_1)^e - 1}{\eta_k} \right\}",
            r"T_4 = T_3 \left\{ 1 - \eta_e \left[ 1 - \left( \frac{p_1}{p_2 - \Delta p} \right)^e \right] \right\}",
            r"Q_0 = m c_p (T_5 - T_4), \quad P_n = m c_p \left[ (T_2 - T_1) - \eta_r (T_3 - T_4) \right]",
        ],
    },
    "mechanical/Q-9101": {
        "group": "expanders-drives-noise",
        "slug": "q-9101-motor-load-from-measurements",
        "featured_case": "Q-9101-V1",
        "guidance": (
            "Measure the input power when you can. The current helps from half load upwards. With the "
            "shaft power known, the efficiency of the pump follows from mechanical/Q-1105. A motor that "
            "runs below 40 % of its rating is a candidate for a smaller one."
        ),
        "formulas_latex": [
            r"P_i = \sqrt{3}\, U I \cos\varphi, \quad y_P = \frac{P_i \eta_N}{P_N}",
            r"y_I = \frac{I}{I_N} \cdot \frac{U}{U_N}",
            r"y_s = \frac{N_s - N}{N_s - N_N} \left( \frac{U_N}{U} \right)^2",
            r"P = y P_N",
        ],
    },
    "mechanical/Q-9102": {
        "group": "expanders-drives-noise",
        "slug": "q-9102-motor-part-load-efficiency",
        "featured_case": "Q-9102-V1",
        "guidance": (
            "Take both efficiencies from the same data sheet. Use the result for the energy cost of a "
            "motor that runs at part load for long, and compare it with a smaller motor by a second run."
        ),
        "formulas_latex": [
            r"P_v = P_0 + P_L x^2, \quad x = \frac{P}{P_N}",
            r"P_0 + P_L = P_N \left(\frac{1}{\eta_N} - 1\right), \quad P_0 + P_L x_T^2 = x_T P_N \left(\frac{1}{\eta_T} - 1\right)",
            r"\eta = \frac{P}{P + P_v}",
            r"x_b = \sqrt{\frac{P_0}{P_L}}",
        ],
    },
    "mechanical/Q-9104": {
        "group": "expanders-drives-noise",
        "slug": "q-9104-motor-voltage-unbalance",
        "featured_case": "Q-9104-V1",
        "guidance": (
            "Measure all three voltages between the lines at the motor. Common causes are single phase "
            "loads on one transformer, a bad contact, or a blown capacitor fuse. The currents differ much "
            "more than the voltages, so uneven currents alone do not prove a bad motor."
        ),
        "formulas_latex": [
            r"U_m = \frac{U_1 + U_2 + U_3}{3}, \quad u = 100\, \frac{\max |U_i - U_m|}{U_m}",
            r"x = 2 u^2, \quad \Delta t_x = \frac{x}{100} \Delta t_b",
            r"L_r = 0.5^{\Delta t_x / s}",
        ],
    },
    "mechanical/Q-9105": {
        "group": "expanders-drives-noise",
        "slug": "q-9105-motor-starts-per-hour",
        "featured_case": "Q-9105-V1",
        "guidance": (
            "The heat in the rotor does not depend on how fast an unloaded start is: it equals the "
            "kinetic energy. A load during the start adds to it, so start pumps and fans with little "
            "load. Compare the result with the starts per hour of the wet well or the pressure tank."
        ),
        "formulas_latex": [
            r"t_s = \frac{J \omega}{T_m - T_l}, \quad E_k = \frac{J \omega^2}{2}",
            r"E_r = E_k \frac{T_m}{T_m - T_l}, \quad E_s = r_s E_r",
            r"\Delta t_r = \frac{E_r}{C_r}, \quad N = \left\lfloor \frac{\Delta t_z}{\Delta t_r} \right\rfloor",
            r"t_o = -\tau \ln\left(1 - \frac{\Delta t_r}{\Delta t_z}\right), \quad z = \frac{1}{t_o}",
        ],
    },
    "mechanical/Q-9106": {
        "group": "expanders-drives-noise",
        "slug": "q-9106-square-torque-converter-motor",
        "featured_case": "Q-9106-V1",
        "guidance": (
            "Use this to choose the motor of a variable speed fan or pump and to see if it may run above "
            "50 or 60 Hz. Take the derating for converter, altitude and heat from the maker of the motor."
        ),
        "formulas_latex": [
            r"P(n) = P_0 \left( \frac{n}{n_0} \right)^3, \quad T = \frac{P}{2 \pi n}, \quad f = f_N \frac{n}{n_N}",
            r"P_{req} = \frac{1 + s}{k_d} P_{max} \max \left( 1, \frac{n_N}{n_{max}} \right)",
            r"y = \frac{P_{max} \max(1, n_N / n_{max})}{k_d P_N}",
            r"m_r = m_k \frac{T_N}{T_{max}} \min \left[ 1, \left( \frac{n_N}{n_{max}} \right)^2 \right]",
        ],
    },
    "mechanical/Q-9108": {
        "group": "expanders-drives-noise",
        "slug": "q-9108-fluid-coupling-speed-control",
        "featured_case": "Q-9108-V1",
        "guidance": (
            "Use this for fluid couplings, magnetic couplings and other drives that control by slip. The "
            "coupling itself is in mechanical/M-7014. To compare speed control with a throttle valve use "
            "mechanical/Q-1105."
        ),
        "formulas_latex": [
            r"s = 1 - \frac{n_2}{n_1}, \quad P_2 = P_N \left( \frac{n_2}{n_N} \right)^3, \quad n_N = n_1 (1 - s_N)",
            r"P_1 = \frac{P_2}{1 - s} + P_x, \quad P_s = \frac{P_2\, s}{1 - s}",
            r"\eta = \frac{P_2}{P_1}",
            r"P_{smax} = \frac{4}{27} \cdot \frac{P_N}{(1 - s_N)^3} \ \text{at} \ n_w = \tfrac{2}{3} n_1",
            r"Q_o = \frac{P_{smax} + P_x}{\rho c\, \Delta t}",
        ],
    },
    "mechanical/Q-9201": {
        "group": "expanders-drives-noise",
        "slug": "q-9201-pump-noise-octave-bands",
        "featured_case": "Q-9201-V1",
        "guidance": (
            "Use the level of the maker when you have it. To add several machines or to go to another "
            "distance outdoors use mechanical/Q-9204; for a plant room use mechanical/Q-9205. Hearing "
            "protection rules usually look at the A-weighted level."
        ),
        "formulas_latex": [
            r"P \le 75\ \text{kW}: \ L_p = a + 10 \lg \frac{P}{0.7457\ \text{kW}}",
            r"P > 75\ \text{kW}: \ L_p = a + 14 + 3 \lg \frac{P}{0.7457\ \text{kW}}",
            r"a = 67, 69, 74, 71\ \text{dB for 450–900, 1000–1500, 1600–1800, 3000–3600 rpm}",
        ],
    },
    "mechanical/Q-9202": {
        "group": "expanders-drives-noise",
        "slug": "q-9202-fan-sound-power-level",
        "featured_case": "Q-9202-V1",
        "guidance": (
            "Pressure counts twice as much as flow: a system with half the pressure drop is 6 dB quieter. "
            "Without speed and blade number the usual band of the tone is taken. To find what the fan "
            "radiates into the plant room, more has to be subtracted for the casing, some 15 dB at 1000 "
            "Hz."
        ),
        "formulas_latex": [
            r"L_i = K_i + 10 \lg \frac{Q}{1\ \text{cfm}} + 20 \lg \frac{p_s}{1\ \text{inH}_2\text{O}} + \Delta L_b + C",
            r"f_b = N z",
            r"L_W = 10 \lg \sum 10^{L_i/10}",
        ],
    },
    "mechanical/Q-9203": {
        "group": "expanders-drives-noise",
        "slug": "q-9203-motor-air-compressor-noise",
        "featured_case": "Q-9203-V1",
        "guidance": (
            "Use these figures only until the maker gives a level. At half the speed a motor is about 4.5 "
            "dB quieter. Add the machines of a room with mechanical/Q-9204 and find the level farther "
            "away in the room with mechanical/Q-9205."
        ),
        "formulas_latex": [
            r"\text{enclosed: } L_p = 15 + 17 \lg P_{hp} + 15 \lg N \text{ up to 50 hp}, \ 27 + 10 \lg P_{hp} + 15 \lg N \text{ above}",
            r"\text{open: } L_p = 10 + 17 \lg P_{hp} + 15 \lg N \text{ up to 50 hp}, \ 22 + 10 \lg P_{hp} + 15 \lg N \text{ above}",
            r"P_{hp} = \frac{P}{0.7457\ \text{kW}} \le 400",
        ],
    },
    "mechanical/Q-9204": {
        "group": "expanders-drives-noise",
        "slug": "q-9204-machine-noise-distance",
        "featured_case": "Q-9204-V1",
        "guidance": (
            "Use A-weighted levels throughout, or one frequency band at a time. Do not mix sound power "
            "with sound pressure: at 1 m over the ground a machine has a pressure level 8 dB below its "
            "power level."
        ),
        "formulas_latex": [
            r"\text{power:} \ L_i = L_W + 10 \lg n_i + 10 \lg \frac{D}{4 \pi r_i^2}, \quad D = 1, 2, 4 \ \text{or} \ 8",
            r"\text{pressure:} \ L_i = L_{ref} + 10 \lg n_i - 20 \lg \frac{r_i}{r_{ref}}",
            r"L_m = 10 \lg \sum 10^{L_i / 10}",
            r"L = 10 \lg \left( 10^{L_m / 10} + 10^{L_b / 10} \right), \quad \Delta L = L - L_a",
        ],
    },
    "mechanical/Q-9205": {
        "group": "expanders-drives-noise",
        "slug": "q-9205-plant-room-sound-level",
        "featured_case": "Q-9205-V1",
        "guidance": (
            "Beyond the critical distance walking away does not help, and only absorption lowers the "
            "level; doubling it gives 3 dB. Close to the machine absorption does nothing. When a data "
            "sheet gives a sound pressure level at 1 m outdoors on the floor, add 8 dB for the power of a "
            "small machine."
        ),
        "formulas_latex": [
            r"L_p = L_W + 10 \lg \left( \frac{D}{4 \pi r^2} + \frac{4}{R} \right)",
            r"\alpha_m = \frac{\sum S \alpha}{\sum S}, \quad R = \frac{\sum S \alpha}{1 - \alpha_m}",
            r"r_c = \sqrt{\frac{D R}{16 \pi}}, \quad T_{60} = \frac{24 \ln(10)\, V}{c \sum S \alpha}",
            r"R_z = \frac{4}{10^{(L_z - L_W)/10} - \frac{D}{4 \pi r^2}}, \quad \alpha_z = \frac{R_z}{R_z + \sum S}",
        ],
    },
    "mechanical/Q-9206": {
        "group": "expanders-drives-noise",
        "slug": "q-9206-duct-sound-attenuation-silencer",
        "featured_case": "Q-9206-V1",
        "guidance": (
            "Take the sound power of the fan from its maker or from the fan calculation. Follow one path "
            "from the fan to the outlet that is nearest to it. Enter lined and round ducts with the "
            "figures of their maker as other losses. The manual forbids lining inside ducts unless it is "
            "approved. Then add the noise of the grille and find the level in the room."
        ),
        "formulas_latex": [
            r"L_o = L - \sum \Delta L \text{ in each octave band}",
            r"\Delta L_B = -10 \log_{10} \frac{B}{B + O} \text{ for each branch}",
            r"\Delta L_{duct} = a\, l, \quad a \text{ from the table for } \frac{2 (w + h)}{w h}",
            r"L_{oA} = 10 \log_{10} \sum 10^{(L_o + A) / 10}",
        ],
    },
    "mechanical/Q-9207": {
        "group": "expanders-drives-noise",
        "slug": "q-9207-fan-characteristic-noise-value",
        "featured_case": "Q-9207-V1",
        "guidance": (
            "The value takes out size, speed and duty, so it compares how quiet fans are for what they "
            "do. A low value does not mean a quiet installation. The regulation asks less efficiency of a "
            "low noise fan, so check the efficiency with the grade for such fans."
        ),
        "formulas_latex": [
            r"L = L_W - 30 \log_{10} u - 10 \log_{10}(0.001\, q_v p_{fs}) + 5 \log_{10} D",
            r"u = \pi D n",
            r"J = 1 \text{ when axial, } P_e \ge 10 \text{ kW and } L \le 32 \text{ dB}",
        ],
    },
    "mechanical/Q-9303": {
        "group": "expanders-drives-noise",
        "slug": "q-9303-pump-overhaul-interval",
        "featured_case": "Q-9303-V1",
        "guidance": (
            "Use this with regular site tests of a pump. The efficiency from the readings comes from "
            "mechanical/Q-1102. At the best time the money lost to wear is just equal to the cost of the "
            "overhaul."
        ),
        "formulas_latex": [
            r"\Delta P = P - P_0, \quad a = \frac{c_e \Delta P}{t}",
            r"c(T) = \frac{C_o}{T} + \frac{a T}{2}, \quad t_{opt} = \sqrt{\frac{2 C_o}{a}}",
            r"c_{min} = \sqrt{2 C_o a}, \quad C_l = \frac{a t^2}{2}",
            r"P_{opt} = P_0 + \Delta P \frac{t_{opt}}{t}",
        ],
    },
    "mechanical/Q-9304": {
        "group": "expanders-drives-noise",
        "slug": "q-9304-machine-set-base-loads",
        "featured_case": "Q-9304-V1",
        "guidance": (
            "With equal speeds the torques of motor and machine cancel in a common base but still pull at "
            "the bolts of each machine; the shift at the motor shows this. Take the peak of the starting "
            "or short circuit torque from the motor data. A damaged rotor shakes far more than the "
            "balance grade says, so designers often use a multiple of it. Continue with "
            "mechanical/C-8110."
        ),
        "formulas_latex": [
            r"W = (m_1 + m_2 + m_b) g",
            r"T = \frac{P}{\omega}, \quad T_n = k_T |T - T_m|, \quad T_m = \frac{P}{\omega_m}",
            r"F_u = m_r G \omega",
            r"R = \frac{W}{2} \pm \frac{T_n + F_u h}{b} \pm \frac{F_u}{2}, \quad \Delta R_m = \frac{k_T T_m}{b}",
        ],
    },
}

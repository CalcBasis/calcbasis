"""Catalog presentation of machining and manufacturing processes (IDs Y-1xxx to Y-9xxx).

Kept apart from presentation.py, which merges it in, so that the batches of this domain do not collide with
edits to the other domains.
"""

MANUFACTURING_GROUPS = {
    "cutting-basics": {
        "name": "Cutting speed, force and power",
        "name_zh": "切削参数、切削力与功率",
        "description": (
            "Spindle speed, feed and removal rate, the forces between chip and tool, the specific cutting "
            "force of a material, and the power and torque that a cut needs from the machine."
        ),
    },
    "tool-life": {
        "name": "Tool life and cutting economics",
        "name_zh": "刀具寿命与切削经济性",
        "description": (
            "Cutting temperature, tool life after Taylor from tests, the change of tool life with speed, "
            "feed and depth, the cheapest and the fastest cutting speed, and the tool cost per piece."
        ),
    },
    "turning-boring": {
        "name": "Turning and boring",
        "name_zh": "车削与镗削",
        "description": (
            "Forces, power and time in turning, facing and parting, tapers with compound slide or "
            "tailstock offset, and the deflection of workpiece, tool holder and boring bar."
        ),
    },
    "milling": {
        "name": "Milling",
        "name_zh": "铣削",
        "description": (
            "Chip thickness, power, torque and time of milling, slab milling from force constants, the "
            "effective diameter of ball nose cutters, the step over for a scallop height, and the "
            "deflection of end mills."
        ),
    },
    "drilling-threading": {
        "name": "Drilling, tapping and threading",
        "name_zh": "钻孔、攻丝与螺纹加工",
        "description": (
            "Torque, thrust, power and time of drilling, countersinks and spot drills, tap drills for "
            "cutting and forming taps, infeed of turned threads, and the measurement of threads over "
            "three wires."
        ),
    },
    "gear-cutting-sawing": {
        "name": "Gear cutting, broaching and sawing",
        "name_zh": "齿轮加工、拉削与锯切",
        "description": (
            "Hobbing time with approach and overrun, dividing heads with simple and differential "
            "indexing, pulling force and strength of broaches, and the time to saw off stock."
        ),
    },
    "grinding": {
        "name": "Grinding",
        "name_zh": "磨削",
        "description": (
            "Wheel and work speed, time for surface, traverse and plunge grinding, chip thickness of a "
            "grain, equivalent wheel diameter, power, forces and specific energy, and the stress in a "
            "rotating wheel."
        ),
    },
    "nontraditional-machining": {
        "name": "Spark, electrochemical, jet and laser cutting",
        "name_zh": "特种加工与热切割",
        "description": (
            "Pulse energy and removal rate of spark erosion, current, feed and gap of electrochemical "
            "machining, speed and power of water jets, cutting depth with abrasive, laser cutting speed "
            "from a heat balance, and the time to cut out plate parts."
        ),
    },
    "machine-tools-fixtures": {
        "name": "Machine tools, locating and clamping",
        "name_zh": "机床刚度、定位与夹紧",
        "description": (
            "Stiffness at the tool tip, chatter limits, feed axis torque, locating errors in V-blocks, on "
            "pins and mandrels, process dimensions, and the clamping force of chucks, fixtures and strap "
            "clamps."
        ),
    },
    "blanking-punching": {
        "name": "Blanking, punching and shearing",
        "name_zh": "冲裁、冲孔与剪切",
        "description": (
            "Blanking, stripping and shearing forces, work and flywheel, punch and die sizes with "
            "clearance, centre of pressure, strip layout and yield, and the strength of punches."
        ),
    },
    "sheet-bending": {
        "name": "Sheet metal bending",
        "name_zh": "钣金折弯",
        "description": (
            "Press brake force, K-factor, flat length with bend allowance and deduction, minimum radius, "
            "springback, and the die opening with the shortest flange."
        ),
    },
    "deep-drawing": {
        "name": "Deep drawing and hole flanging",
        "name_zh": "拉深与翻边",
        "description": (
            "Blank size of drawn cups, drawing and holding force, number of draws, punch and die sizes, "
            "ears from the r-value, and the pilot hole of a flanged collar."
        ),
    },
    "sheet-strain-limits": {
        "name": "Sheet metal strain and forming limits",
        "name_zh": "板材应变与成形极限",
        "description": (
            "Lowest point of the forming limit curve, necking strain of thin sheet, conversion between "
            "engineering and true strain, and the hardening curve fitted to tensile test points."
        ),
    },
    "plate-rolling-tube-bending": {
        "name": "Plate rolling and tube bending",
        "name_zh": "卷板与弯管",
        "description": (
            "Setting, springback, force and power of three-roll plate bending, wall thinning, torque and "
            "cut length of bent tubes."
        ),
    },
    "forging": {
        "name": "Forging and upsetting",
        "name_zh": "锻造与镦粗",
        "description": (
            "Upsetting force and work, pressure distribution with friction, heading stock, die forging "
            "force, billet length and hammer blows."
        ),
    },
    "rolling-extrusion-drawing": {
        "name": "Rolling, extrusion and wire drawing",
        "name_zh": "轧制、挤压与拉拔",
        "description": (
            "Bite, force, torque and power of flat rolling, pressure and force of extrusion, force, power "
            "and number of dies of wire drawing."
        ),
    },
    "powder-metallurgy": {
        "name": "Powder metallurgy",
        "name_zh": "粉末冶金",
        "description": (
            "Compaction force and fill depth, pressure loss at the die wall, sintering shrinkage with die "
            "size, density and porosity."
        ),
    },
    "sand-casting": {
        "name": "Sand and centrifugal casting",
        "name_zh": "砂型与离心铸造",
        "description": (
            "Solidification time and modulus, feeding distance and riser size, sprue and gating areas, "
            "lifting force on the cope, buoyancy of cores, pattern size, casting yield with charge mix, "
            "and centrifugal casting speed."
        ),
    },
    "die-casting-injection-molding": {
        "name": "Die casting and injection moulding",
        "name_zh": "压铸与注塑",
        "description": (
            "Gate area and fill time, clamping force, shot sleeve and pressure-flow diagram, cooling time "
            "and cooling water, shot size, melt pressure drop and runner balance, cavity size, ejection "
            "force and support plates."
        ),
    },
    "polymer-composite-forming": {
        "name": "Plastics forming and composites",
        "name_zh": "塑料成型与复合材料",
        "description": (
            "Sheet heating and draw ratio in thermoforming, extruder output, blow moulding, compression "
            "moulding, equivalent cure time, fibre volume of laminates and resin infusion."
        ),
    },
    "additive-manufacturing": {
        "name": "Additive manufacturing",
        "name_zh": "增材制造",
        "description": (
            "Energy density, build time, powder use and part cost of powder bed fusion, and flow and "
            "print time of filament printing."
        ),
    },
    "heat-treatment-hardening": {
        "name": "Hardenability, hardening and tempering",
        "name_zh": "淬透性、淬火与回火",
        "description": (
            "Martensite start temperature and ideal critical diameter from the composition, Jominy curve, "
            "critical diameter for a real quench, tempering parameter, isothermal transformation and "
            "quench tank size."
        ),
    },
    "carburizing": {
        "name": "Carburising",
        "name_zh": "渗碳",
        "description": (
            "Carbon profile and depth of a carburised case, effective case depth and time, boost and "
            "diffuse steps, and the equivalent time of a varying temperature."
        ),
    },
    "surface-treatment-coating": {
        "name": "Surface hardening and coating",
        "name_zh": "表面淬火与涂镀",
        "description": (
            "Power and speed of induction and laser hardening, electroplating and anodising by Faraday's "
            "law, coating mass and thickness, paint use, surface area of a batch and thermal spray "
            "passes."
        ),
    },
    "production-time-capacity": {
        "name": "Production time and capacity",
        "name_zh": "工时与产能",
        "description": (
            "Time per piece with setup and tool changes, production programme, takt time and line "
            "balance, overall equipment effectiveness, number of machines and the learning curve."
        ),
    },
    "manufacturing-cost": {
        "name": "Manufacturing cost and lot size",
        "name_zh": "制造成本与批量",
        "description": (
            "Cost per part, break-even quantity of two processes, machine hour rate, cost of simple "
            "stamping dies, and economic order quantity with safety stock."
        ),
    },
    "production-line-flow": {
        "name": "Production line flow",
        "name_zh": "产线物流与排队",
        "description": (
            "Bottleneck, throughput and lead time of a line, waiting in front of a machine, and the "
            "output of a line whose machines fail."
        ),
    },
    "process-control-sampling": {
        "name": "Process control and sampling",
        "name_zh": "过程控制与抽样",
        "description": (
            "Control limits of X-bar, R, s, p, np, c and u charts, EWMA and CUSUM charts, and the "
            "operating characteristic of an acceptance sampling plan."
        ),
    },
    "measurement-inspection": {
        "name": "Measurement and inspection",
        "name_zh": "测量与检验",
        "description": (
            "Gauge repeatability and reproducibility, combined and expanded uncertainty, temperature "
            "correction of a length, sine bar, tapers and dovetails over pins, and radius from chord and "
            "height."
        ),
    },
}

MANUFACTURING_SYMBOLS = {
    "k_c1": r"k_{c1}",
    "k_f1": r"k_{f1}",
    "k_p1": r"k_{p1}",
    "v_ch": r"v_{ch}",
    "t_ch": r"t_{ch}",
    "v_co": r"v_{co}",
    "K_ch": r"K_{ch}",
    "ΔU": r"\Delta U",
    "ΔC": r"\Delta C",
    "Δr_v": r"\Delta r_v",
    "Δr_1": r"\Delta r_1",
    "Δr_a": r"\Delta r_a",
    "Δh_r": r"\Delta h_{r}",
}

MANUFACTURING = {
    "mechanical/Y-2504": {
        "group": "gear-cutting-sawing",
        "slug": "y-2504-hobbing-force-power",
        "guidance": (
            "The mean torque follows the specific force and the feed; the peak depends on how many hob teeth "
            "cut at the same time. More gashes give thinner chips and a smoother torque, but a higher "
            "specific force. It is part of the hosted service."
        ),
    },
    "mechanical/Y-3404": {
        "group": "nontraditional-machining",
        "slug": "y-3404-plasma-cutting-chart",
        "guidance": (
            "The slower speed leaves the least dross; the faster one makes more parts but the edge may be "
            "worse. Set half of the kerf width as tool offset. The charts come from a Hypertherm guide of "
            "2024. It is part of the hosted service."
        ),
    },
    "mechanical/Y-9306": {
        "group": "process-control-sampling",
        "slug": "y-9306-aql-sampling-plan",
        "guidance": (
            "An AQL does not mean that lots at this level are always taken: look at the chance of acceptance "
            "and at the limiting quality before you agree on a plan. The method follows a cancelled military "
            "standard; use the edition that your contract names. It is part of the hosted service."
        ),
    },
    "mechanical/Y-1203": {
        "group": "cutting-basics",
        "slug": "y-1203-specific-cutting-force-table",
        "guidance": (
            "Choose the group by material and hardness. For a known steel, fitted values from your own tests "
            "with Y-1204 are better than any table. It is part of the hosted service."
        ),
    },
    "mechanical/Y-1406": {
        "group": "tool-life",
        "slug": "y-1406-turning-parameter-optimum",
        "guidance": (
            "Look at the limits that decide: when power sets the speed, a better grade brings nothing, and "
            "when roughness sets the feed, a larger nose radius helps. The optimum is flat, so a rounded "
            "value costs little. It is part of the hosted service."
        ),
    },
    "mechanical/Y-1407": {
        "group": "tool-life",
        "slug": "y-1407-turning-stock-pass-split",
        "guidance": (
            "Few deep passes nearly always win until power or force stops them; then an extra pass costs "
            "mostly its return time. Check the deepest pass for chatter. It is part of the hosted service."
        ),
    },
    "mechanical/Y-2105": {
        "group": "milling",
        "slug": "y-2105-milling-force-variation",
        "guidance": (
            "Take the coefficients from a cutting test or from the specific cutting force at the mean chip "
            "thickness (Y-1201). A helix that makes the axial depth a multiple of the axial pitch keeps the "
            "torque even. It is part of the hosted service."
        ),
    },
    "mechanical/Y-2203": {
        "group": "drilling-threading",
        "slug": "y-2203-drill-geometry-forces",
        "featured_case": "Y-2203-V1",
        "guidance": (
            "Use the calculation to see what a thinner web, another point angle or a coating changes. A "
            "thin web lowers the thrust most; a steeper helix lowers both thrust and torque."
        ),
        "formulas_latex": [
            r"F_t = 101.892 f^{0.67} D^{0.967} r_w^{0.379} (2P)^{0.397} \psi^{0.265} \delta_o^{-0.233}",
            r"F_{tc} = 56.625 f^{0.519} D^{0.971} r_w^{0.461} (2P)^{0.308} \psi^{0.405} \delta_o^{-0.216}",
            r"M_c = 22.22313 f^{0.692} D^{2.0037} r_w^{0.159} (2P)^{-0.383} \psi^{-0.297} \delta_o^{-0.366}",
            r"M = \frac{M_c}{1 - 0.1732}",
            r"P = \frac{2 M v_c}{D}",
        ],
    },
    "mechanical/Y-4003": {
        "group": "machine-tools-fixtures",
        "slug": "y-4003-milling-stability-lobes",
        "guidance": (
            "Measure frequency, stiffness and damping at the tip of the tool with a hammer test. Without a "
            "second direction the part or the tool is taken as stiff across the feed, so give both for an "
            "end mill. It is part of the hosted service."
        ),
    },
    "mechanical/Y-4006": {
        "group": "machine-tools-fixtures",
        "slug": "y-4006-milled-surface-error",
        "guidance": (
            "The error changes sign close to the speeds at which a multiple of the tooth frequency meets the "
            "natural frequency, so the most productive stable speeds are often inaccurate ones. Use the "
            "search for the finishing cut. It is part of the hosted service."
        ),
    },
    "mechanical/Y-5010": {
        "group": "blanking-punching",
        "slug": "y-5010-strip-nesting-any-outline",
        "guidance": (
            "Opposed layouts need a turning strip or a double punch. When two layouts are close, take the "
            "narrower strip only if the coil is slit to order. It is part of the hosted service."
        ),
    },
    "mechanical/Y-5109": {
        "group": "sheet-bending",
        "slug": "y-5109-springback-hardening-tension",
        "guidance": (
            "Take K and n from a tension test along the bend line. A pull close to the yield strength "
            "removes most of the springback, which is why stretch forming holds its shape. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/Y-5211": {
        "group": "deep-drawing",
        "slug": "y-5211-deep-drawing-process-plan",
        "guidance": (
            "Look at the critical draw first: without annealing it is often a later one, because the sheet "
            "has hardened. An efficiency of about 0.6 to 0.8 is a usual first guess; fit it to a measured "
            "force. It is part of the hosted service."
        ),
    },
    "mechanical/Y-6006": {
        "group": "forging",
        "slug": "y-6006-die-forging-flash-load",
        "guidance": (
            "The ratio of land width to flash thickness decides the load: compare two or three lands before "
            "you choose the press. The constant pressure rule is on the safe side for the flash and often "
            "low for a flat, wide cavity. It is part of the hosted service."
        ),
    },
    "mechanical/Y-6007": {
        "group": "forging",
        "slug": "y-6007-flash-land-size",
        "featured_case": "Y-6007-V1",
        "guidance": (
            "A lower and wider land raises the pressure in the die and fills it better, but it wears "
            "faster and needs more force: check the force with Y-6005 before you settle the size."
        ),
        "formulas_latex": [
            r"h_f = 2.1681 \left(\frac{D_f}{H_f}\right)^{0.1178} m_f^{0.3444} (S D_0)^{-0.0618}",
            r"r_b = 2.4246 \left(\frac{D_f}{H_f}\right)^{0.0175} m_f^{-0.2612} (S D_0)^{0.1689}, \quad b_f = r_b h_f",
            r"h_T = -0.09 + 2 \sqrt[3]{m_f} - 0.01 m_f",
            r"b_T = h_T \left(-0.02 + 0.0038 \frac{S D_0}{h_T} + \frac{4.93}{m_f^{0.2}}\right)",
            r"m_g = \rho \pi \left((D_f + b_f) b_f h_f + (D_f + 2 b_f) A_g\right)",
        ],
    },
    "mechanical/Y-6104": {
        "group": "rolling-extrusion-drawing",
        "slug": "y-6104-cold-rolling-force-tension",
        "guidance": (
            "The friction coefficient decides: about 0.03 to 0.1 with rolling oil. Fit it to one measured "
            "pass of your mill. Tension on either side lowers the force; back tension lowers it more. It is "
            "part of the hosted service."
        ),
    },
    "mechanical/Y-6107": {
        "group": "rolling-extrusion-drawing",
        "slug": "y-6107-hot-rolling-pass-schedule",
        "guidance": (
            "Equal force uses the stand evenly but gives small last passes when the plate cools. If flatness "
            "decides, plan the last two passes by hand with less force. It is part of the hosted service."
        ),
    },
    "mechanical/Y-7008": {
        "group": "sand-casting",
        "slug": "y-7008-pouring-time",
        "featured_case": "Y-7008-V1",
        "guidance": (
            "The source also names usual times for cast iron: 6 to 10 s for 20 kg and 15 to 30 s for 100 "
            "kg. Check your result against them, then size sprue, runner and gates with Y-7007."
        ),
        "formulas_latex": [
            r"t = \frac{L_f}{40} \left(1.41 + \frac{T}{14.59}\right) \sqrt{W}",
            r"t = \frac{L_f}{40} \left(1.236 + \frac{T}{16.65}\right) \sqrt[3]{W}",
            r"t = (2.4335 - 0.3953 \log_{10} W) \sqrt{W}",
            r"t = k \sqrt{W} \quad \text{or} \quad t = k \sqrt[3]{W}",
            r"t = k \sqrt[3]{W T} \quad \text{(intricate, above 450 kg)}",
            r"A_c = \frac{W}{\rho t C \sqrt{2 g H}}",
        ],
    },
    "mechanical/Y-8009": {
        "group": "heat-treatment-hardening",
        "slug": "y-8009-steel-soaking-time",
        "featured_case": "Y-8009-V1",
        "guidance": (
            "An annealed alloy steel is cooled at no more than 28 K (50 °F) per hour down to the "
            "temperature shown. Steels 4037, 4130, 8630 and 8735 need no such limit. For the temperature "
            "inside a thick part use the heat transfer calculation H-8201."
        ),
        "formulas_latex": [
            r"t_f = t_h + t_s",
            r"t_m = 2 t_s",
            r"t_a = 1\,\mathrm{h} \cdot \max\left(1, \frac{t}{25.4\,\mathrm{mm}}\right)",
            r"t_a = 2\,\mathrm{h} + 1\,\mathrm{h} \cdot \left\lceil \frac{t}{25.4\,\mathrm{mm}} - 1 \right\rceil, \text{ twice (1095, 6150, 52100 once)}",
        ],
    },
    "mechanical/Y-8011": {
        "group": "heat-treatment-hardening",
        "slug": "y-8011-aluminium-solution-ageing",
        "featured_case": "Y-8011-V1",
        "guidance": (
            "Castings 355 and 356 stand for C355 and A356 too, and 357 for A357. Where only one time is "
            "shown, the specification gives a nominal time. Confirm hardness and conductivity on the "
            "load."
        ),
        "formulas_latex": [
            r"T_{°C} = \frac{T_{°F} - 32}{1.8}",
        ],
    },
    "mechanical/Y-9204": {
        "group": "production-line-flow",
        "slug": "y-9204-two-machine-line-buffer",
        "guidance": (
            "A buffer worth one to two mean repair times brings most of the gain; more stock helps little. "
            "When one machine is much weaker, improve that machine first. It is part of the hosted service."
        ),
    },
    "mechanical/Y-1001": {
        "group": "cutting-basics",
        "slug": "y-1001-cutting-speed-rpm",
        "featured_case": "Y-1001-V1",
        "guidance": (
            "Use this to set the spindle for a cutting speed from a tool catalogue. For a ball nose "
            "cutter find the diameter that really cuts with mechanical/Y-2106 first. For a cut that ends "
            "near the centre see mechanical/Y-2003."
        ),
        "formulas_latex": [
            r"n = \frac{1000\, v_c}{\pi D}",
            r"v_c = \frac{\pi D n}{1000}",
            r"t_1 = \frac{60}{n}",
            r"D_{min} = \frac{1000\, v_c}{\pi n_{max}}",
        ],
    },
    "mechanical/Y-1002": {
        "group": "cutting-basics",
        "slug": "y-1002-feed-per-tooth-rate",
        "featured_case": "Y-1002-V1",
        "guidance": (
            "Use this to turn a feed per tooth from a tool catalogue into the feed rate of the program. "
            "With a small radial depth the chip gets thinner than the feed; mechanical/Y-2101 gives the "
            "feed that makes up for it."
        ),
        "formulas_latex": [
            r"f = f_z z",
            r"v_f = f_z z n",
            r"t = \frac{L}{v_f}",
        ],
    },
    "mechanical/Y-1003": {
        "group": "cutting-basics",
        "slug": "y-1003-material-removal-rate",
        "featured_case": "Y-1003-V1",
        "guidance": (
            "Use this to compare cutting conditions or to size chip handling. The power for the rate "
            "comes from mechanical/Y-1205. Turning time over a length comes from mechanical/Y-2002."
        ),
        "formulas_latex": [
            r"Q = v_c a_p f \left( 1 - \frac{a_p}{D} \right) \quad \text{(turning, boring)}",
            r"Q = \frac{a_p a_e v_f}{1000} \quad \text{(milling)}",
            r"Q = \frac{v_c f \left( D^2 - d_0^2 \right)}{4 D} \quad \text{(drilling)}",
            r"t = \frac{V}{Q}, \quad m_c = \rho Q",
        ],
    },
    "mechanical/Y-1004": {
        "group": "cutting-basics",
        "slug": "y-1004-constant-surface-speed-limit",
        "featured_case": "Y-1004-V1",
        "guidance": (
            "Use this to choose the speed limit that goes with constant surface speed and to see how much "
            "of a facing cut runs too slowly. Near the centre the cutting speed always falls to zero."
        ),
        "formulas_latex": [
            r"D_g = \frac{1000 v_c}{\pi n_{max}}",
            r"n = \min\left(\frac{1000 v_c}{\pi D}, n_{max}\right)",
            r"t = \frac{\pi (D_1^2 - D_g^2)}{4000 v_c f} + \frac{D_g - D_2}{2 f n_{max}}",
        ],
    },
    "mechanical/Y-1005": {
        "group": "cutting-basics",
        "slug": "y-1005-spindle-power-torque",
        "featured_case": "Y-1005-V1",
        "guidance": (
            "Use this when a cut stalls the spindle or before a heavy cut with a large tool. The force "
            "comes from mechanical/Y-2001 for turning and mechanical/Y-2103 for milling."
        ),
        "formulas_latex": [
            r"n = \frac{1000\, v_c}{\pi D}",
            r"n_b = \frac{30000\, \eta P_r}{\pi M_r}",
            r"M_c = \frac{F_c D}{2000}, \quad P_c = \frac{F_c v_c}{60000}",
            r"M_a = M_r \min \left( 1;\ \frac{n_b}{n} \right)",
            r"u = \frac{M_c}{M_a}, \quad F_{max} = \frac{2000\, M_a}{D}",
        ],
    },
    "mechanical/Y-1006": {
        "group": "cutting-basics",
        "slug": "y-1006-arc-helix-feed-correction",
        "featured_case": "Y-1006-V1",
        "guidance": (
            "Use this when the program gives the feed of the tool centre. Inside an arc the edge moves "
            "faster than the centre, so the programmed feed has to go down; outside it may go up."
        ),
        "formulas_latex": [
            r"R_c = R \mp \frac{D}{2}",
            r"v_c = v_f \frac{R_c}{R}",
            r"L_c = \frac{\varphi}{360} \sqrt{(2 \pi R_c)^2 + p^2}",
            r"\tan \beta = \frac{p}{2 \pi R_c}",
        ],
    },
    "mechanical/Y-1007": {
        "group": "cutting-basics",
        "slug": "y-1007-short-path-mean-feed",
        "featured_case": "Y-1007-V1",
        "guidance": (
            "Use this when a program with many short moves takes much longer than path length over feed. "
            "Give the feeds at the corners when the control looks ahead and does not stop."
        ),
        "formulas_latex": [
            r"L_0 = \frac{2 v_f^2 - v_1^2 - v_2^2}{2 a}",
            r"v_p = \sqrt{a L + \frac{v_1^2 + v_2^2}{2}}",
            r"t = \frac{2 v_p - v_1 - v_2}{a} + \frac{L - L_0}{v_f}",
        ],
    },
    "mechanical/Y-1101": {
        "group": "cutting-basics",
        "slug": "y-1101-chip-ratio-shear-angle",
        "featured_case": "Y-1101-V1",
        "guidance": (
            "Use this to judge a cut from its chips: a thick chip means a small shear angle, a large "
            "strain and a high force. With measured forces continue with mechanical/Y-1102."
        ),
        "formulas_latex": [
            r"r = \frac{h}{h_c}, \quad \zeta = \frac{1}{r}",
            r"\tan \varphi = \frac{\cos \gamma}{\zeta - \sin \gamma}",
            r"\varepsilon = \cot \varphi + \tan(\varphi - \gamma)",
            r"v_{ch} = v_c r, \quad v_s = \frac{v_c \cos \gamma}{\cos(\varphi - \gamma)}",
        ],
    },
    "mechanical/Y-1102": {
        "group": "cutting-basics",
        "slug": "y-1102-merchant-circle-forces",
        "featured_case": "Y-1102-V1",
        "guidance": (
            "Use this to evaluate a test with a dynamometer. To estimate the forces without a test use "
            "mechanical/Y-1103, or mechanical/Y-1201 with tabled values."
        ),
        "formulas_latex": [
            r"F_t = \sqrt{F_f^2 + F_p^2}",
            r"F = F_c \sin \gamma + F_t \cos \gamma, \quad N = F_c \cos \gamma - F_t \sin \gamma",
            r"\mu = \tan \beta = \frac{F}{N}",
            r"\tan \varphi = \frac{\cos \gamma}{\zeta - \sin \gamma}",
            r"F_s = F_c \cos \varphi - F_t \sin \varphi, \quad F_n = F_c \sin \varphi + F_t \cos \varphi",
            r"\tau_s = \frac{F_s \sin \varphi}{b h}, \quad \sigma_s = \frac{F_n \sin \varphi}{b h}",
            r"s_f = \frac{F}{\zeta F_c}, \quad k_c = \frac{F_c}{b h}",
        ],
    },
    "mechanical/Y-1103": {
        "group": "cutting-basics",
        "slug": "y-1103-cutting-force-shear-strength",
        "featured_case": "Y-1103-V1",
        "guidance": (
            "Use this for a material without tabled cutting forces, or to see how rake angle and friction "
            "act on the force. With tabled values use mechanical/Y-1201, which is more reliable."
        ),
        "formulas_latex": [
            r"\varphi = 45^\circ + \frac{\gamma - \beta}{2} \quad \text{(Merchant)}",
            r"\varphi = 45^\circ + \gamma - \beta \quad \text{(Lee and Shaffer)}",
            r"\tan \varphi = \frac{\cos \gamma}{\zeta - \sin \gamma}",
            r"F_c = \frac{\tau_s a_p f \cos(\beta - \gamma)}{\sin \varphi \cos(\varphi + \beta - \gamma)}",
            r"F_t = F_c \tan(\beta - \gamma)",
            r"F_f = F_t \sin \kappa, \quad F_p = F_t \cos \kappa",
            r"\tau_s = 0.186 \cdot 9.80665\, HB",
        ],
    },
    "mechanical/Y-1105": {
        "group": "cutting-basics",
        "slug": "y-1105-tool-angle-conversion",
        "featured_case": "Y-1105-V1",
        "guidance": (
            "Use this when a drawing gives side and back rake and the cutting data ask for the orthogonal "
            "or the normal rake. The steepest rake and its direction are what the grinding vice has to be "
            "set to."
        ),
        "formulas_latex": [
            r"\tan \gamma_o = \tan \gamma_x \sin \kappa + \tan \gamma_y \cos \kappa",
            r"\tan \lambda = -\tan \gamma_x \cos \kappa + \tan \gamma_y \sin \kappa",
            r"\tan \gamma_n = \tan \gamma_o \cos \lambda",
            r"\tan^2 \gamma_m = \tan^2 \gamma_x + \tan^2 \gamma_y",
            r"\cot \alpha_n = \cot \alpha_o \cos \lambda",
            r"\cot \alpha_x = \cot \alpha_o \sin \kappa - \tan \lambda \cos \kappa",
            r"\cot \alpha_y = \cot \alpha_o \cos \kappa + \tan \lambda \sin \kappa",
        ],
    },
    "mechanical/Y-1107": {
        "group": "cutting-basics",
        "slug": "y-1107-entering-angle-chip-thickness",
        "featured_case": "Y-1107-V1",
        "guidance": (
            "Use this to see what a 45° or 75° tool changes: the chip gets thinner and longer, and more "
            "of the thrust bends the work. The thickness goes into mechanical/Y-1201 for the force."
        ),
        "formulas_latex": [
            r"h = f \sin \kappa, \quad b = \frac{a_p}{\sin \kappa}",
            r"A = a_p f = b h",
            r"F_f = F_t \sin \kappa, \quad F_p = F_t \cos \kappa",
            r"f_w = \frac{h_w}{\sin \kappa}",
        ],
    },
    "mechanical/Y-1108": {
        "group": "cutting-basics",
        "slug": "y-1108-oblique-cutting-forces",
        "featured_case": "Y-1108-V1",
        "guidance": (
            "Use this for helical mills, drills and inclined turning tools, one piece of edge at a time. "
            "With an inclination of zero it is the common orthogonal model."
        ),
        "formulas_latex": [
            r"\beta_n = \arctan(\mu \cos\eta)",
            r"A_s = \frac{b h}{\cos i \, \sin\varphi_n}",
            r"C = \sqrt{\cos^2(\varphi_n + \beta_n - \alpha_n) + \tan^2\eta \, \sin^2\beta_n}",
            r"F_c = \frac{\tau A_s}{C} \left(\cos(\beta_n - \alpha_n) \cos i + \tan\eta \, \sin\beta_n \, \sin i\right)",
            r"F_t = \frac{\tau A_s}{C} \sin(\beta_n - \alpha_n)",
            r"F_r = \frac{\tau A_s}{C} \left(\cos(\beta_n - \alpha_n) \sin i - \tan\eta \, \sin\beta_n \, \cos i\right)",
        ],
    },
    "mechanical/Y-1109": {
        "group": "cutting-basics",
        "slug": "y-1109-nose-radius-chip-thickness",
        "featured_case": "Y-1109-V1",
        "guidance": (
            "Use this in finishing, where the depth is close to the nose radius and the chip is much "
            "thinner than the feed. Put the mean thickness into mechanical/Y-1201 for the cutting force."
        ),
        "formulas_latex": [
            r"a_r = r (1 - \cos \kappa)",
            r"l_e = r \kappa + \frac{a_p - a_r}{\sin \kappa}",
            r"h_m = \frac{a_p f}{l_e}",
            r"\sin \kappa_e = \frac{h_m}{f}",
        ],
    },
    "mechanical/Y-1201": {
        "group": "cutting-basics",
        "slug": "y-1201-specific-cutting-force-kienzle",
        "featured_case": "Y-1201-V1",
        "guidance": (
            "Use this when you know k_c1 and m_c of the material. For all three forces in turning use "
            "mechanical/Y-2001, for a milling cutter with several teeth mechanical/Y-2103."
        ),
        "formulas_latex": [
            r"k_c = k_{c1}\, h^{-m_c} \left( 1 - \frac{\gamma}{100} \right) K",
            r"F_c = k_c b h",
            r"P_c = \frac{F_c v_c}{60000}, \quad M_c = \frac{F_c D}{2000}",
        ],
    },
    "mechanical/Y-1204": {
        "group": "cutting-basics",
        "slug": "y-1204-fit-specific-cutting-force",
        "featured_case": "Y-1204-V1",
        "guidance": (
            "Use this when a material is not in the tables: measure the cutting force at three or more "
            "feeds and fit the two constants for mechanical/Y-1201. With two tests the fit is exact and "
            "says nothing about scatter."
        ),
        "formulas_latex": [
            r"k_c = \frac{F_c}{b h}",
            r"\ln k_c = \ln k_{c1} - m_c \ln h + z \ln \frac{v_c}{v_0}",
        ],
    },
    "mechanical/Y-1205": {
        "group": "cutting-basics",
        "slug": "y-1205-cutting-motor-power",
        "featured_case": "Y-1205-V1",
        "guidance": (
            "Use this for a quick check of a machine with a specific cutting force or energy from a "
            "table. The removal rate comes from mechanical/Y-1003. The specific cutting force at the real "
            "chip thickness comes from mechanical/Y-1201."
        ),
        "formulas_latex": [
            r"P_c = \frac{Q k_c}{60000}",
            r"P_m = \frac{P_c}{\eta} + P_0",
            r"e = \frac{60\, P_m}{Q}",
            r"u = \frac{P_m}{P_r}, \quad Q_{max} = \frac{60000\, \eta (P_r - P_0)}{k_c}",
        ],
    },
    "mechanical/Y-1207": {
        "group": "cutting-basics",
        "slug": "y-1207-machining-energy-per-part",
        "featured_case": "Y-1207-V1",
        "guidance": (
            "Use this to see where the electricity goes. On many machines the base load needs more than "
            "the cut, so a shorter cycle saves more than a lower cutting force."
        ),
        "formulas_latex": [
            r"E_1 = P_0 (t_c + t_i) + \frac{P_c t_c}{\eta}",
            r"q = \frac{P_c t_c}{E_1}",
            r"e_V = \frac{E_1}{V}",
            r"K = k_e N E_1",
        ],
    },
    "mechanical/Y-1301": {
        "group": "tool-life",
        "slug": "y-1301-adiabatic-chip-temperature",
        "featured_case": "Y-1301-V1",
        "guidance": (
            "Use this for a first idea of how hot the chips get and how much heat they take out of the "
            "machine. Give a specific heat for the mean temperature, not for the cold metal."
        ),
        "formulas_latex": [
            r"\Delta T = \frac{\beta u}{\rho c}",
            r"T_c = T_0 + \Delta T",
            r"P_c = \beta u Q",
        ],
    },
    "mechanical/Y-1302": {
        "group": "tool-life",
        "slug": "y-1302-cutting-temperature-cook",
        "featured_case": "Y-1302-V1",
        "guidance": (
            "Use this to see how speed and feed act on the temperature and whether a tool material can "
            "stand it. The specific energy comes from mechanical/Y-1201: divide the specific cutting "
            "force in MPa by 1000."
        ),
        "formulas_latex": [
            r"\Delta t_a = \frac{u}{\rho c}",
            r"a = \frac{\lambda}{\rho c}, \quad Pe = \frac{v_c h}{a}",
            r"\Delta t_i = 0.4\, \Delta t_a\, Pe^{0.333}",
            r"t_i = t_0 + \Delta t_i",
        ],
    },
    "mechanical/Y-1303": {
        "group": "tool-life",
        "slug": "y-1303-shear-zone-temperature",
        "featured_case": "Y-1303-V1",
        "guidance": (
            "Use this when forces were measured, for example with mechanical/Y-1102, and you want to know "
            "how much of the work heats the shear zone and how much is friction."
        ),
        "formulas_latex": [
            r"T_s = T_0 + \frac{A q (F_c - F_f / \zeta)}{\rho c f a_p}",
            r"T_c = T_s + \frac{q_f F_f}{\zeta \rho c f a_p}",
            r"u = \frac{F_c}{f a_p}",
        ],
    },
    "mechanical/Y-1304": {
        "group": "tool-life",
        "slug": "y-1304-taylor-tool-life",
        "featured_case": "Y-1304-V1",
        "guidance": (
            "Use this to get n and C from your own shop records. For another feed or depth use "
            "mechanical/Y-1305. The cheapest speed follows from mechanical/Y-1401."
        ),
        "formulas_latex": [
            r"v_c T^n = C",
            r"n = - \frac{\sum (x - x_m)(y - y_m)}{\sum (x - x_m)^2}, \quad x = \ln T, \quad y = \ln v_c",
            r"T = \left( \frac{C}{v_c} \right)^{1/n}, \quad v_w = \frac{C}{T_w^n}",
        ],
    },
    "mechanical/Y-1305": {
        "group": "tool-life",
        "slug": "y-1305-tool-life-feed-depth",
        "featured_case": "Y-1305-V1",
        "guidance": (
            "Use this to see whether more feed or more depth removes more metal per edge than more speed. "
            "The exponent of the speed follows from two tests with mechanical/Y-1304 as 1/n."
        ),
        "formulas_latex": [
            r"T = \frac{C_T}{v_c^x f^y a_p^z}",
            r"r_T = \frac{T_2}{T_1} = \left( \frac{v_1}{v_2} \right)^x \left( \frac{f_1}{f_2} \right)^y \left( \frac{a_1}{a_2} \right)^z",
            r"r_Q = \frac{v_2 f_2 a_2}{v_1 f_1 a_1}, \quad r_V = r_Q r_T",
            r"v_s = v_1 \left[ \left( \frac{f_1}{f_2} \right)^y \left( \frac{a_1}{a_2} \right)^z \right]^{1/x}",
        ],
    },
    "mechanical/Y-1307": {
        "group": "tool-life",
        "slug": "y-1307-tool-life-from-wear",
        "featured_case": "Y-1307-V1",
        "guidance": (
            "Use this to turn wear measured under the microscope into a tool life. Lives at two or more "
            "speeds then give Taylor's constants in mechanical/Y-1304."
        ),
        "formulas_latex": [
            r"T = t_i + (V_x - V_i) \frac{t_j - t_i}{V_j - V_i}",
            r"N = \left\lfloor \frac{T}{t_c} \right\rfloor",
        ],
    },
    "mechanical/Y-1308": {
        "group": "tool-life",
        "slug": "y-1308-cumulative-tool-wear",
        "featured_case": "Y-1308-V1",
        "guidance": (
            "Use this for profiles, facing at constant spindle speed, or one tool that roughs and "
            "finishes. A few seconds at a high speed can use more of the edge than minutes at a low one."
        ),
        "formulas_latex": [
            r"T_i = \left(\frac{C}{v_i}\right)^{1/n}",
            r"D = \sum \frac{t_i}{T_i}",
            r"N_e = \frac{u}{D}",
            r"v_e = C \left(\frac{D}{\sum t_i}\right)^n",
        ],
    },
    "mechanical/Y-1309": {
        "group": "tool-life",
        "slug": "y-1309-coolant-flow-temperature",
        "featured_case": "Y-1309-V1",
        "guidance": (
            "Use this to size a coolant pump or chiller. With all the heat in the coolant the result is "
            "on the safe side."
        ),
        "formulas_latex": [
            r"\rho c Q \Delta T = q P_c",
            r"P_e = q P_c + P_p - P_l",
            r"w = \frac{P_e}{\rho c V}",
            r"t_u = \frac{V}{Q}",
        ],
    },
    "mechanical/Y-1401": {
        "group": "tool-life",
        "slug": "y-1401-economic-cutting-speed",
        "featured_case": "Y-1401-V1",
        "guidance": (
            "Use this to choose a speed between the cheapest and the fastest; every speed between them is "
            "reasonable, any other wastes both money and time. The exponent and constant come from "
            "mechanical/Y-1304, the cost of an edge from mechanical/Y-1404."
        ),
        "formulas_latex": [
            r"T_c = \left( \frac{1}{n} - 1 \right) \left( t_{ch} + \frac{60\, C_e}{R} \right)",
            r"T_t = \left( \frac{1}{n} - 1 \right) t_{ch}",
            r"v = \frac{C}{T^n}",
            r"t_{cut} = \frac{\pi D L}{1000\, f v}, \quad t = t_0 + t_{cut} \left( 1 + \frac{t_{ch}}{T} \right)",
            r"K = \frac{R t}{60} + \frac{C_e t_{cut}}{T}",
        ],
    },
    "mechanical/Y-1403": {
        "group": "tool-life",
        "slug": "y-1403-high-efficiency-speed-range",
        "featured_case": "Y-1403-V1",
        "guidance": (
            "Use this to choose a speed between the two best points of mechanical/Y-1401. The curve is "
            "flat near its lowest point, so a speed somewhat above it costs little and saves time."
        ),
        "formulas_latex": [
            r"T = \left(\frac{C}{v}\right)^{1/n}",
            r"k(v) = \frac{1 + W/T}{v}, \quad W = t_c + \frac{K_e}{K_m}",
            r"v_K = C \left(\frac{n}{(1-n) W}\right)^n",
            r"k(v_1) = k(v_2) = (1 + x) k(v_K)",
        ],
    },
    "mechanical/Y-1404": {
        "group": "tool-life",
        "slug": "y-1404-tool-cost-per-piece",
        "featured_case": "Y-1404-V1",
        "guidance": (
            "Use this to compare two tools by their cost per piece instead of their price. The cost of an "
            "edge goes into mechanical/Y-1401 to find the best speed."
        ),
        "formulas_latex": [
            r"C_e = \frac{P_t + (n_e - 1) C_g}{n_e} + \frac{P_h}{n_h}",
            r"N = \frac{T}{t_c}, \quad N_f = \lfloor N \rfloor",
            r"K_t = \frac{C_e}{N_u}, \quad K_{ch} = \frac{R\, t_{ch}}{60\, N_u}, \quad N_u = N_f \text{ or } N \text{ if } N < 1",
        ],
    },
    "mechanical/Y-1405": {
        "group": "tool-life",
        "slug": "y-1405-multi-tool-optimum-speed",
        "featured_case": "Y-1405-V1",
        "guidance": (
            "Use this for gang tooling, multi-spindle machines and drill heads. The best speed is lower "
            "than that of the most critical tool alone."
        ),
        "formulas_latex": [
            r"v_i = \pi d_i N, \quad T_i = \left(\frac{C_i}{v_i}\right)^{1/n_i}",
            r"k(N) = \frac{1 + \sum \lambda_i W_i/T_i}{N}",
            r"\sum \frac{\lambda_i W_i}{T_i} \left(\frac{1}{n_i} - 1\right) = 1",
        ],
    },
    "mechanical/Y-2001": {
        "group": "turning-boring",
        "slug": "y-2001-turning-forces-power",
        "featured_case": "Y-2001-V1",
        "guidance": (
            "Use this for the load on spindle, tool holder and workpiece in turning. The passive force "
            "goes into mechanical/Y-2004 to see how far the work bends, the main force into "
            "mechanical/Y-2006 for the holder."
        ),
        "formulas_latex": [
            r"h = f \sin \kappa, \quad b = \frac{a_p}{\sin \kappa}",
            r"k_c = k_{c1}\, h^{-m_c} \left( 1 - \frac{\gamma}{100} \right) K",
            r"F_c = k_c a_p f",
            r"F_f = r_t F_c \sin \kappa, \quad F_p = r_t F_c \cos \kappa",
            r"F_f = k_{f1} b\, h^{1 - m_f} K, \quad F_p = k_{p1} b\, h^{1 - m_p} K \quad \text{(with table values)}",
            r"P_c = \frac{F_c v_c}{60000}, \quad M_c = \frac{F_c D}{2000}, \quad P_m = \frac{P_c}{\eta}",
        ],
    },
    "mechanical/Y-2002": {
        "group": "turning-boring",
        "slug": "y-2002-turning-time-passes",
        "featured_case": "Y-2002-V1",
        "guidance": (
            "Use this for the time of a turning operation. For facing and parting, where the diameter "
            "changes during the cut, use mechanical/Y-2003."
        ),
        "formulas_latex": [
            r"i = \left\lceil \frac{|D_1 - D_2|}{2 a_p} \right\rceil",
            r"n = \min \left( \frac{1000\, v_c}{\pi D};\ n_{max} \right)",
            r"t_c = \sum \frac{L + L_a + L_o}{f n}",
            r"t = t_c + i t_r",
        ],
    },
    "mechanical/Y-2003": {
        "group": "turning-boring",
        "slug": "y-2003-facing-parting-time",
        "featured_case": "Y-2003-V1",
        "guidance": (
            "Use this to see what constant surface speed saves in facing, and for the time of a parting "
            "cut. For turning along the axis use mechanical/Y-2002."
        ),
        "formulas_latex": [
            r"n_1 = \min \left( \frac{1000\, v_c}{\pi D_1};\ n_{max} \right)",
            r"D_g = \frac{1000\, v_c}{\pi n_{max}}",
            r"t_n = \frac{(D_1 - D_2)/2 + L_a}{f n_1}",
            r"t_v = \frac{L_a}{f n_1} + \frac{\pi \left( D_1^2 - D_m^2 \right)}{4000\, f v_c} + \frac{D_m - D_2}{2 f n_{max}}",
            r"D_m = \min \left( D_1;\ \max(D_2;\ D_g) \right)",
            r"s = 1 - \frac{t_v}{t_n}",
        ],
    },
    "mechanical/Y-2004": {
        "group": "turning-boring",
        "slug": "y-2004-turned-workpiece-deflection",
        "featured_case": "Y-2004-V1",
        "guidance": (
            "Use this to decide whether a shaft needs a centre or a steady rest. The passive force comes "
            "from mechanical/Y-2001; an entering angle near 90° lowers it, see mechanical/Y-1107."
        ),
        "formulas_latex": [
            r"I = \frac{\pi \left( D^4 - d^4 \right)}{64}",
            r"\delta = \frac{F_p x^3}{3 E I} \quad \text{(chuck)}",
            r"\delta = \frac{F_p x^3 (L - x)^2 (4 L - x)}{12 E I L^3} \quad \text{(chuck and centre)}",
            r"\delta = \frac{F_p x^2 (L - x)^2}{3 E I L} \quad \text{(between centres)}",
            r"e = 2 \delta, \quad k = \frac{F_p}{\delta}, \quad F_a = \frac{k e_a}{2}",
        ],
    },
    "mechanical/Y-2006": {
        "group": "turning-boring",
        "slug": "y-2006-toolholder-bending-overhang",
        "featured_case": "Y-2006-V1",
        "guidance": (
            "Use this to choose holder size and overhang. The forces come from mechanical/Y-2001. For a "
            "round bar inside a bore use mechanical/Y-2007."
        ),
        "formulas_latex": [
            r"\sigma = \frac{6 F_c l}{b h^2} + \frac{6 F_f l}{h b^2}",
            r"\delta = \frac{4 F_c l^3}{E b h^3}, \quad \delta_f = \frac{4 F_f l^3}{E h b^3}",
            r"k = \frac{F_c}{\delta}, \quad u = \frac{\sigma}{\sigma_a}",
            r"l_\sigma = l\, \frac{\sigma_a}{\sigma}, \quad l_\delta = l \left( \frac{\delta_a}{\delta} \right)^{1/3}",
        ],
    },
    "mechanical/Y-2007": {
        "group": "turning-boring",
        "slug": "y-2007-boring-bar-deflection",
        "featured_case": "Y-2007-V1",
        "guidance": (
            "Use this to compare bar diameter, overhang and material: stiffness falls with the third "
            "power of the overhang and grows with the fourth power of the diameter. The forces come from "
            "mechanical/Y-2001."
        ),
        "formulas_latex": [
            r"I = \frac{\pi \left( D^4 - d^4 \right)}{64}, \quad k = \frac{3 E I}{L^3}",
            r"\delta_p = \frac{F_p}{k}, \quad e = 2 \delta_p, \quad \delta_c = \frac{F_c}{k}",
            r"\sigma = \frac{\sqrt{F_c^2 + F_p^2}\, L D}{2 I}",
            r"f_1 = \frac{1}{2 \pi} \sqrt{\frac{k}{m_h + 0.2427\, m}}",
        ],
    },
    "mechanical/Y-2008": {
        "group": "turning-boring",
        "slug": "y-2008-taper-turning-offset",
        "featured_case": "Y-2008-V1",
        "guidance": (
            "Use this to set up a lathe without a taper attachment. The compound slide suits short steep "
            "tapers, the tailstock offset long slender ones. Diameters and angles of a cone alone come "
            "from mechanical/M-1018, standard tapers from mechanical/M-1021."
        ),
        "formulas_latex": [
            r"C = \frac{D - d}{l}",
            r"\alpha = \arctan \frac{D - d}{2 l}",
            r"S = L \sin \alpha",
            r"S_0 = \frac{L (D - d)}{2 l}",
            r"s = \frac{l}{\cos \alpha}",
        ],
    },
    "mechanical/Y-2009": {
        "group": "turning-boring",
        "slug": "y-2009-parting-grooving-power",
        "featured_case": "Y-2009-V1",
        "guidance": (
            "Use this to see whether the machine can part off a bar with a given blade. The torque is "
            "highest at the start; with constant surface speed the power stays the same until the spindle "
            "reaches its limit."
        ),
        "formulas_latex": [
            r"k_c = k_{c1} f^{-m_c} \left(1 - \frac{\gamma}{100}\right) K",
            r"F_c = k_c w f",
            r"M = \frac{F_c D}{2000}",
            r"P = \frac{F_c v_c}{60000}",
            r"P_m = \frac{P}{\eta}",
        ],
    },
    "mechanical/Y-2010": {
        "group": "turning-boring",
        "slug": "y-2010-eccentric-workpiece-force",
        "featured_case": "Y-2010-V1",
        "guidance": (
            "Use this before turning an eccentric, a crank or a part on a faceplate or angle plate. The "
            "same force acts on the clamps, on top of the cutting force."
        ),
        "formulas_latex": [
            r"F = m e \omega^2, \quad \omega = \frac{2 \pi n}{60}",
            r"m_w = \frac{m e}{r_w}",
            r"n_a = n \sqrt{\frac{F_a}{F}}",
            r"G = e \omega",
        ],
    },
    "mechanical/Y-2101": {
        "group": "milling",
        "slug": "y-2101-milling-chip-thickness",
        "featured_case": "Y-2101-V1",
        "guidance": (
            "Use this to raise the feed when the radial width is small, so that the chip does not get too "
            "thin. The feed rate then follows from mechanical/Y-1002, the power from mechanical/Y-2103."
        ),
        "formulas_latex": [
            r"\varphi_s = \arccos \left( 1 - \frac{2 a_e}{D} \right) \quad \text{(side)}",
            r"\varphi_s = 2 \arcsin \frac{a_e}{D} \quad \text{(centred)}",
            r"z_e = \frac{z \varphi_s}{360^\circ}",
            r"h_{max} = f_z \sin \kappa \sin \varphi_s, \quad \text{or } f_z \sin \kappa \text{ if centred or } \varphi_s \ge 90^\circ",
            r"h_m = \frac{2 f_z a_e \sin \kappa}{D \varphi_s}, \quad \varphi_s \text{ in radians}",
        ],
    },
    "mechanical/Y-2103": {
        "group": "milling",
        "slug": "y-2103-milling-power-torque",
        "featured_case": "Y-2103-V1",
        "guidance": (
            "Use this before a heavy milling cut to see whether spindle and motor can hold it. Compare "
            "torque and speed with the machine in mechanical/Y-1005."
        ),
        "formulas_latex": [
            r"n = \frac{1000\, v_c}{\pi D}, \quad v_f = f_z z n, \quad Q = \frac{a_p a_e v_f}{1000}",
            r"h_m = \frac{2 f_z a_e \sin \kappa}{D \varphi_s}, \quad \varphi_s \text{ in radians}",
            r"k_c = k_{c1}\, h_m^{-m_c} \left( 1 - \frac{\gamma}{100} \right) K",
            r"P_c = \frac{Q k_c}{60000}, \quad M_c = \frac{30000\, P_c}{\pi n}, \quad F_m = \frac{2000\, M_c}{D}",
            r"F_z = k_{c1}\, h_{max}^{1 - m_c} \left( 1 - \frac{\gamma}{100} \right) K \frac{a_p}{\sin \kappa}",
            r"P_m = \frac{P_c}{\eta}",
        ],
    },
    "mechanical/Y-2104": {
        "group": "milling",
        "slug": "y-2104-slab-milling-force",
        "featured_case": "Y-2104-V1",
        "guidance": (
            "Use this when a handbook gives milling forces as a power law with a constant and exponents. "
            "With a specific cutting force from a tool maker use mechanical/Y-2103 instead."
        ),
        "formulas_latex": [
            r"F_t = \frac{C_p}{\pi} \cdot \frac{B f_z^x a_e^y z}{D^q}",
            r"M = \frac{F_t D}{2000}, \quad P = \frac{F_t v_c}{60000}",
            r"P_m = \frac{P}{\eta}",
            r"k_c = \frac{\pi D F_t}{B a_e f_z z}",
        ],
    },
    "mechanical/Y-2106": {
        "group": "milling",
        "slug": "y-2106-ball-nose-effective-diameter",
        "featured_case": "Y-2106-V1",
        "guidance": (
            "Use this in finishing with a ball nose cutter, where the nominal diameter gives far too low "
            "a cutting speed. The step over for a wanted surface comes from mechanical/Y-2107."
        ),
        "formulas_latex": [
            r"\theta = \arccos \left( 1 - \frac{2 a_p}{D} \right)",
            r"D_e = D \sin(\beta + \theta), \quad \text{or } D \text{ if } \beta + \theta \ge 90^\circ",
            r"D_e = 2 \sqrt{a_p (D - a_p)} \quad \text{for } \beta = 0",
            r"n = \min \left( \frac{1000\, v_c}{\pi D_e};\ n_{max} \right)",
        ],
    },
    "mechanical/Y-2107": {
        "group": "milling",
        "slug": "y-2107-scallop-height-stepover",
        "featured_case": "Y-2107-V1",
        "guidance": (
            "Use this to set the step over of a finishing program. The ridge height is not the roughness "
            "Ra, which is about a quarter of it for such a profile. The spindle speed comes from "
            "mechanical/Y-2106."
        ),
        "formulas_latex": [
            r"s = D_f + 2 \sqrt{h (2 r - h)} \quad \text{(flat)}",
            r"s = 4 \rho \arcsin \sqrt{\frac{h (2 r - h)}{4 (\rho + r)(\rho + h)}} \quad \text{(convex)}",
            r"s = 4 \rho \arcsin \sqrt{\frac{h (2 r - h)}{4 (\rho - r)(\rho - h)}} \quad \text{(concave)}",
            r"N = \left\lceil \frac{B}{s} \right\rceil",
        ],
    },
    "mechanical/Y-2108": {
        "group": "milling",
        "slug": "y-2108-milling-time",
        "featured_case": "Y-2108-V1",
        "guidance": (
            "Use this to estimate the time of a milling cut. The feed rate from teeth, feed per tooth and "
            "spindle speed comes from mechanical/Y-1002. Teaching texts often take half the cutter "
            "diameter as run-in for every case, which is too long for shallow side cuts."
        ),
        "formulas_latex": [
            r"e_1 = \sqrt{a_e (D - a_e)} \quad \text{(side)}",
            r"e_1 = \frac{D - \sqrt{D^2 - a_e^2}}{2} \quad \text{(centred)}",
            r"L_t = L + e_1 + e_2 + c",
            r"e_2 = 0 \ \text{(end of cut)}, \quad e_1 \ \text{(clear, side)}, \quad D - e_1 \ \text{(clear, centred)}",
            r"t_1 = \frac{L_t}{v_f}, \quad t = N (t_1 + t_r)",
        ],
    },
    "mechanical/Y-2109": {
        "group": "milling",
        "slug": "y-2109-ramp-helical-entry",
        "featured_case": "Y-2109-V1",
        "guidance": (
            "Use this to open a pocket without a drilled hole. The feed is that of the tool centre; "
            "mechanical/Y-1006 converts it from the feed at the edge."
        ),
        "formulas_latex": [
            r"l = L - D \;\text{or}\; \pi (L - D)",
            r"i = \left\lceil \frac{a}{\min(l \tan \beta_m, a_m)} \right\rceil",
            r"\tan \beta = \frac{a}{i l}",
            r"l_t = i \sqrt{l^2 + a_1^2} + l",
        ],
    },
    "mechanical/Y-2110": {
        "group": "milling",
        "slug": "y-2110-end-mill-deflection",
        "featured_case": "Y-2110-V1",
        "guidance": (
            "Use this to see how far an end mill is pushed off and to choose the overhang. The error left "
            "on a wall is close to the deflection at the point where the tooth leaves the surface. The "
            "deflection grows with the third power of the overhang."
        ),
        "formulas_latex": [
            r"\delta = C \frac{F}{E} \left( \frac{L_1^3}{D_1^4} + \frac{L_2^3 - L_1^3}{D_2^4} \right)^N",
            r"C = 7.93,\ 8.30,\ 9.05; \quad N = 0.974,\ 0.965,\ 0.950 \quad (z = 2, 3, 4)",
            r"k = \frac{F}{\delta}, \quad F_{lim} = k\, \delta_{lim}",
            r"r = \frac{3 \pi E \delta}{64 F \left( \frac{L_1^3}{D_1^4} + \frac{L_2^3 - L_1^3}{D_2^4} \right)}",
        ],
    },
    "mechanical/Y-2111": {
        "group": "milling",
        "slug": "y-2111-plunge-milling-power-time",
        "featured_case": "Y-2111-V1",
        "guidance": (
            "Use this for deep walls and corners with a long tool, where the force along the axis bends "
            "the tool less than side milling. The ridges must fit into the stock for finishing."
        ),
        "formulas_latex": [
            r"h_r = R - \sqrt{R^2 - \frac{s^2}{4}}",
            r"A = a_e s - \left(R s - \frac{s}{2} \sqrt{R^2 - \frac{s^2}{4}} - R^2 \arcsin \frac{s}{2 R}\right)",
            r"Q = A v_f, \quad P_c = k_c Q",
            r"i = \left\lceil \frac{L}{s} \right\rceil",
        ],
    },
    "mechanical/Y-2201": {
        "group": "drilling-threading",
        "slug": "y-2201-drill-thrust-hardness",
        "featured_case": "Y-2201-V1",
        "guidance": (
            "Use this to choose a machine or a clamp for drilling steel when only the hardness is known. "
            "The torque turns the work, the thrust pushes it down. For cast iron use mechanical/Y-2202, "
            "with a specific cutting force mechanical/Y-2204."
        ),
        "formulas_latex": [
            r"M = \frac{K g \cdot 0.087\, HB\, f^{0.8} d^{1.8}}{1000}",
            r"F_f = K g\, HB \left( 0.195 f^{0.8} d^{0.8} + 0.0022 d^2 \right)",
            r"P = \frac{2 \pi n M}{60000}",
        ],
    },
    "mechanical/Y-2202": {
        "group": "drilling-threading",
        "slug": "y-2202-drill-torque-range",
        "featured_case": "Y-2202-V1",
        "guidance": (
            "Use this for a first check whether a machine can drill a hole. For steel of known hardness "
            "mechanical/Y-2201 gives one value instead of a range."
        ),
        "formulas_latex": [
            r"M = \frac{g\, C_1 d^x f^y}{1000}",
            r"F = g\, C_2\, d f^w",
            r"\text{steel: } C_1 = 35 \ldots 55,\ x = 2,\ y = 0.8 \ldots 0.6;\ C_2 = 85 \ldots 160,\ w = 0.7",
            r"\text{cast iron: } C_1 = 20 \ldots 23,\ x = 1.9,\ y = 0.8;\ C_2 = 50,\ w = 0.8",
        ],
    },
    "mechanical/Y-2204": {
        "group": "drilling-threading",
        "slug": "y-2204-drilling-power-torque",
        "featured_case": "Y-2204-V1",
        "guidance": (
            "Use this when the tool maker gives a specific cutting force for the material. For steel of "
            "known hardness mechanical/Y-2201 also gives the thrust."
        ),
        "formulas_latex": [
            r"h = \frac{f}{z} \sin \frac{\sigma}{2}",
            r"k_c = K k_{c1} h^{-m_c}",
            r"M = \frac{k_c f \left( D^2 - d_0^2 \right)}{8000}",
            r"P = \frac{2 \pi n M}{60000}, \quad P_m = \frac{P}{\eta}",
            r"Q = \frac{\pi \left( D^2 - d_0^2 \right) f n}{4000}",
        ],
    },
    "mechanical/Y-2205": {
        "group": "drilling-threading",
        "slug": "y-2205-drilling-time",
        "featured_case": "Y-2205-V1",
        "guidance": (
            "Use this to estimate the time for holes or to find how deep the tip goes below a blind hole. "
            "The spindle speed for a cutting speed alone comes from mechanical/Y-1001."
        ),
        "formulas_latex": [
            r"p = \frac{D - d_0}{2 \tan (\sigma/2)}",
            r"L_t = L + A + p + U \ \text{(through)}, \quad L + A + p \ \text{(blind)}",
            r"t_1 = \frac{L_t}{n f}",
            r"t = N (t_1 + t_r)",
        ],
    },
    "mechanical/Y-2206": {
        "group": "drilling-threading",
        "slug": "y-2206-peck-drilling-time",
        "featured_case": "Y-2206-V1",
        "guidance": (
            "Use this to compare a cycle with full retract, one with chip breaking, and a drill with "
            "inside coolant that goes through in one go."
        ),
        "formulas_latex": [
            r"i = \left\lceil \frac{l}{q} \right\rceil",
            r"s_f = R + l + (i - 1) d, \quad s_r = R + l + \sum_{k=1}^{i-1} (2 (R + k q) - d)",
            r"s_f = s_r = R + l + (i - 1) d",
            r"t = \frac{s_f}{v_f} + \frac{s_r}{v_r} + i t_d",
        ],
    },
    "mechanical/Y-2207": {
        "group": "drilling-threading",
        "slug": "y-2207-drill-buckling-torsion",
        "featured_case": "Y-2207-V1",
        "guidance": (
            "Use this for long thin drills. Take thrust and torque from mechanical/Y-2202. If the safety "
            "is low, start with a short pilot drill or use a guide bush."
        ),
        "formulas_latex": [
            r"d_e = k_s D, \quad I = \frac{\pi d_e^4}{64}",
            r"F_k = \frac{\pi^2 E I}{(\beta L)^2}",
            r"L_x = L \sqrt{\frac{F_k}{S_w F}}",
            r"\tau = \frac{16 M}{\pi d_e^3}, \quad \sigma_v = \sqrt{\sigma^2 + 3 \tau^2}",
        ],
    },
    "mechanical/Y-2208": {
        "group": "drilling-threading",
        "slug": "y-2208-deep-hole-coolant",
        "featured_case": "Y-2208-V1",
        "guidance": (
            "Small drills need a high pressure for a small flow, large drills the other way round. Check "
            "the result against the maker's chart before you buy a pump."
        ),
        "formulas_latex": [
            r"Q = A_f v_f",
            r"v = \frac{4 Q}{n \pi d^2}, \quad Re = \frac{v d}{\nu}",
            r"\lambda = \max\left(\frac{64}{Re}, \frac{0.3164}{Re^{0.25}}\right)",
            r"p = \left(\lambda \frac{L}{d} + \zeta\right) \frac{\rho v^2}{2}",
            r"\Delta T = \frac{P_c}{\rho c Q}",
        ],
    },
    "mechanical/Y-2210": {
        "group": "drilling-threading",
        "slug": "y-2210-countersink-depth-diameter",
        "featured_case": "Y-2210-V1",
        "guidance": (
            "Use this to program the depth of a chamfer or of a spot drill that also breaks the edge. Set "
            "the tip depth in the program when the tool is measured at its tip, or the travel from the "
            "edge when it is set by touching the hole."
        ),
        "formulas_latex": [
            r"h = \frac{D - d}{2 \tan(\theta/2)}",
            r"z_t = \frac{D - d_t}{2 \tan(\theta/2)}",
            r"b = \frac{D - d}{2}, \quad a = \frac{b}{\sin(\theta/2)}",
        ],
    },
    "mechanical/Y-2211": {
        "group": "drilling-threading",
        "slug": "y-2211-centre-hole-depth-pressure",
        "featured_case": "Y-2211-V1",
        "guidance": (
            "Use this to program the depth of a centre drill and to check whether the centre hole is "
            "large enough for a heavy shaft."
        ),
        "formulas_latex": [
            r"t_k = \frac{D - d}{2 \tan(\theta/2)}, \quad t_r = l + t_k",
            r"A_k = \frac{\pi (D^2 - d^2)}{4 \sin(\theta/2)}",
            r"p_a = \frac{4 F_a}{\pi (D^2 - d^2)}",
            r"p_r = \frac{2 F_r}{(D + d) t_k}",
            r"F_b = F_r \tan(\theta/2)",
        ],
    },
    "mechanical/Y-2301": {
        "group": "drilling-threading",
        "slug": "y-2301-tap-drill-size",
        "featured_case": "Y-2301-V1",
        "guidance": (
            "Use this to choose a tap drill or to judge a hole that came out too large. The two "
            "percentages differ because American tables refer to a taller thread; diameter less pitch "
            "gives 92 % on the ISO basis and 77 % on the American one. For taps that form the thread "
            "without chips use mechanical/Y-2302."
        ),
        "formulas_latex": [
            r"H = \frac{\sqrt{3}}{2} P",
            r"d_h = D - 2 e h_f, \quad h_f = \frac{5}{8} H \ \text{(iso)}, \ \frac{3}{4} H \ \text{(american)}",
            r"e_{iso} = \frac{D - d_h}{1.25 H}, \quad e_{am} = \frac{D - d_h}{1.5 H}",
            r"d_s = D - P, \quad D_1 = D - 1.25 H",
        ],
    },
    "mechanical/Y-2302": {
        "group": "drilling-threading",
        "slug": "y-2302-form-tap-hole",
        "featured_case": "Y-2302-V1",
        "guidance": (
            "Use this to check a hole for a forming tap. The hole is larger than for a cutting tap, "
            "because the metal flows inwards and builds up the crests.."
        ),
        "formulas_latex": [
            r"D_f = D - 1.25\, e H, \quad H = \frac{\sqrt{3}}{2} P",
            r"w(r) = \frac{P}{8} + \frac{D - 2 r}{\sqrt{3}}",
            r"d_h^2 = D_f^2 + \frac{8}{P} \int_{D_f/2}^{D/2} r\, w(r)\, dr",
        ],
    },
    "mechanical/Y-2303": {
        "group": "drilling-threading",
        "slug": "y-2303-tapping-torque-power",
        "featured_case": "Y-2303-V1",
        "guidance": (
            "Use this to choose a machine or the setting of a torque limiter, and to see how much a "
            "slightly larger tap drill helps."
        ),
        "formulas_latex": [
            r"t = \frac{D - D_h}{2}",
            r"A = t \left(\frac{P}{8} + t \tan 30^\circ\right)",
            r"h = \frac{P}{z} \sin \kappa",
            r"k_c = K k_{c1} h^{-m_c}",
            r"M = k_c A \frac{D + D_h}{4}",
        ],
    },
    "mechanical/Y-2305": {
        "group": "drilling-threading",
        "slug": "y-2305-threading-infeed-passes",
        "featured_case": "Y-2305-V1",
        "guidance": (
            "Use this to program a threading cycle with falling infeed. Controls that work with a first "
            "depth and an equal area follow the same rule. Ask for one pass after the other to get the "
            "whole table."
        ),
        "formulas_latex": [
            r"N = \left\lceil \left( \frac{h}{a_1} \right)^2 \right\rceil, \quad a_1 = \frac{h}{\sqrt{N}}",
            r"h_i = h \sqrt{\frac{i}{N}}, \quad a_i = h_i - h_{i-1}",
            r"A_p = \frac{h^2 \tan(\alpha/2)}{N}",
            r"t = (N + N_s) \left( \frac{L}{P_h n} + t_r \right)",
        ],
    },
    "mechanical/Y-2306": {
        "group": "drilling-threading",
        "slug": "y-2306-thread-turning-helix-speed",
        "featured_case": "Y-2306-V1",
        "guidance": (
            "Use this for coarse and multi-start threads, where the tool must be tilted by the helix "
            "angle, and to see whether the axis is fast enough for the spindle speed."
        ),
        "formulas_latex": [
            r"P_h = z P",
            r"\tan \psi = \frac{P_h}{\pi d_2}",
            r"d_2 = d - \frac{3 \sqrt{3}}{8} P",
            r"n = \frac{1000 v_c}{\pi d}",
            r"\alpha_1 = \alpha + \lambda - \psi, \quad \alpha_2 = \alpha - \lambda + \psi",
            r"l_a = \frac{v_f^2}{2 a}",
        ],
    },
    "mechanical/Y-2307": {
        "group": "drilling-threading",
        "slug": "y-2307-thread-milling-path-time",
        "featured_case": "Y-2307-V1",
        "guidance": (
            "Use this for large threads, hard materials and blind holes where a tap is a risk. For an "
            "inside thread the centre moves much slower than the edge."
        ),
        "formulas_latex": [
            r"D_p = D \mp D_c",
            r"v_m = f_z z n \frac{D_p}{D}",
            r"N = \left\lceil \frac{l}{k P} \right\rceil",
            r"t = i (N + x) \frac{\sqrt{(\pi D_p)^2 + P^2}}{v_m}",
        ],
    },
    "mechanical/Y-2308": {
        "group": "drilling-threading",
        "slug": "y-2308-thread-rolling-blank-diameter",
        "featured_case": "Y-2308-V1",
        "guidance": (
            "Use this for the first blank of a rolled thread. The gain shows why the blank needs a tight "
            "tolerance: the crest is narrow, so the major diameter moves several times as much as the "
            "blank."
        ),
        "formulas_latex": [
            r"r_f = P - c - (d - d_1) \tan 30^\circ",
            r"d_0^2 = \frac{c d^2 + r_f d_1^2 + (P - c - r_f)(d^2 + d d_1 + d_1^2)/3}{P}",
            r"g = \frac{P d_0}{c d}",
        ],
    },
    "mechanical/Y-2309": {
        "group": "drilling-threading",
        "slug": "y-2309-thread-rolling-force",
        "featured_case": "Y-2309-V1",
        "guidance": (
            "Take the resistance from a test on the same metal; the source uses 2940 MPa for a soft steel "
            "of 110 HV. For the diameter of the blank use mechanical/Y-2308."
        ),
        "formulas_latex": [
            r"\xi(\nu) = f(\nu) - \frac{s P}{h}",
            r"\lambda = 1 - \sqrt{1 - \xi}",
            r"P(\nu) = \tfrac{1}{2} H L \sqrt{\frac{d_k h}{2}} \left(\lambda(\nu) + \lambda(\nu - \tfrac{1}{2})\right) \sqrt{\xi(\nu) - \xi(\nu - \tfrac{1}{2})}",
            r"T = \frac{P b}{d_k}, \quad b = \sqrt{\frac{d_k h}{2} \left(\xi(\nu) - \xi(\nu - \tfrac{1}{2})\right)}",
        ],
    },
    "mechanical/Y-2310": {
        "group": "drilling-threading",
        "slug": "y-2310-three-wire-measurement",
        "featured_case": "Y-2310-V1",
        "guidance": (
            "Use this to check an external thread with three wires and a micrometer. The best wire makes "
            "the result independent of errors of the flank angle. The limits of the pitch diameter of ISO "
            "metric threads come from mechanical/B-57."
        ),
        "formulas_latex": [
            r"w_b = \frac{P}{2 \cos(\alpha/2)}",
            r"M = d_2 + w \left( 1 + \frac{1}{\sin(\alpha/2)} \right) - \frac{P}{2 \tan(\alpha/2)}",
            r"e = \frac{w \cos^2(\alpha/2)}{2 \sin(\alpha/2)} - \frac{P}{4 \tan(\alpha/2)}",
            r"\tan \psi = \frac{z_s P}{\pi d_2}",
        ],
    },
    "mechanical/Y-2311": {
        "group": "drilling-threading",
        "slug": "y-2311-lathe-change-gears",
        "featured_case": "Y-2311-V1",
        "guidance": (
            "Use this for a lathe without the wanted pitch in its gear box, for example a metric thread "
            "on an inch lead screw. A gear with 127 teeth makes that exact."
        ),
        "formulas_latex": [
            r"i = \frac{P_w}{P_s i_0}",
            r"i \approx \frac{z_1 z_3}{z_2 z_4}",
            r"P_r = P_s i_0 \frac{z_1 z_3}{z_2 z_4}",
        ],
    },
    "mechanical/Y-2401": {
        "group": "gear-cutting-sawing",
        "slug": "y-2401-broaching-force-power",
        "featured_case": "Y-2401-V1",
        "guidance": (
            "Use this to check whether a broaching machine can pull a broach and whether the broach "
            "holds. The number of teeth in the cut is rounded up, because that is the largest number that "
            "occurs during the stroke."
        ),
        "formulas_latex": [
            r"z_e = \left\lceil \frac{l}{p} \right\rceil",
            r"k_c = K k_{c1} h^{-m_c}",
            r"F = z_e b h k_c, \quad P = \frac{F v_c}{60000}",
            r"z_c = \left\lceil \frac{s}{h} \right\rceil, \quad L_z = (z_c + z_f) p, \quad t = \frac{L_z + l}{1000 v_c}",
            r"\sigma = \frac{F}{A}",
        ],
    },
    "mechanical/Y-2402": {
        "group": "gear-cutting-sawing",
        "slug": "y-2402-broach-pitch-chip-space",
        "featured_case": "Y-2402-V1",
        "guidance": (
            "Use this to lay out a broach or to see whether an existing one can take longer parts: the "
            "chip of each tooth has to stay in the gullet until the tooth leaves the work."
        ),
        "formulas_latex": [
            r"z_c = \left\lceil \frac{A}{f_z} \right\rceil",
            r"z_i = \left\lceil \frac{L}{p} \right\rceil",
            r"c = \frac{L f_z}{A_g} \le c_x",
            r"l_t = (z_c + z_f) p",
        ],
    },
    "mechanical/Y-2403": {
        "group": "gear-cutting-sawing",
        "slug": "y-2403-broach-tooth-strength",
        "featured_case": "Y-2403-V1",
        "guidance": (
            "Use this when a broach gets a larger rise per tooth or a slimmer tooth. The cutting force "
            "acts per length of edge, so the width of the broach drops out."
        ),
        "formulas_latex": [
            r"q = k_c f_z",
            r"\sigma = K_t \frac{6 q h}{t^2}",
            r"f_x = \frac{\sigma_a t^2}{6 K_t k_c h}",
        ],
    },
    "mechanical/Y-2404": {
        "group": "gear-cutting-sawing",
        "slug": "y-2404-shaping-planing-time",
        "featured_case": "Y-2404-V1",
        "guidance": (
            "Use this for the time on a shaper, slotter or planer. With the stroke rate of the machine it "
            "gives the cutting speed to compare with the tool data."
        ),
        "formulas_latex": [
            r"L_s = L_w + l_e",
            r"n_s = \frac{1000 v_c}{L_s (1 + q)}",
            r"t = \frac{N (W + l_s)}{n_s f}",
        ],
    },
    "mechanical/Y-2405": {
        "group": "gear-cutting-sawing",
        "slug": "y-2405-saw-cutting-time",
        "featured_case": "Y-2405-V1",
        "guidance": (
            "Use this to plan sawing work. With the cutting rate from the blade maker the time follows "
            "from the area. With chip load and pitch it follows from the feed; both ways give the same "
            "result for a rectangle."
        ),
        "formulas_latex": [
            r"A = \frac{\pi b^2}{4} \ \text{(round)}, \quad \pi s (b - s) \ \text{(tube)}, \quad b h \ \text{(rectangle)}",
            r"A_c = k A, \quad t_1 = \frac{A_c}{q}",
            r"v_f = \frac{v_c f_z}{p}, \quad t_1 = \frac{H}{v_f}",
            r"z_m = \frac{A_c}{H p}",
            r"t = N (t_1 + t_r), \quad t_p = \frac{t}{N k}",
        ],
    },
    "mechanical/Y-2406": {
        "group": "gear-cutting-sawing",
        "slug": "y-2406-band-saw-power",
        "featured_case": "Y-2406-V1",
        "guidance": (
            "Use this to check blade pitch, motor and gullet for a cutting rate from the blade maker. "
            "Sawing time is in mechanical/Y-2405."
        ),
        "formulas_latex": [
            r"v_f = \frac{A_r}{b}",
            r"h = \frac{v_f p}{v_c}",
            r"z_e = \frac{b}{p}",
            r"F_c = K k_{c1} h^{-m_c} s h z_e, \quad P_c = F_c v_c",
            r"q_g = \frac{A_g}{h b}",
        ],
    },
    "mechanical/Y-2501": {
        "group": "gear-cutting-sawing",
        "slug": "y-2501-gear-hobbing-time",
        "featured_case": "Y-2501-V1",
        "guidance": (
            "Use this to estimate the time for hobbing a gear or a stack of gears. Give the three values "
            "of the second cut for a roughing and a finishing pass."
        ),
        "formulas_latex": [
            r"A = c + \sqrt{w \left( \frac{D + d_a - w}{\cos^2 \beta} - d_a \right)}",
            r"w = h \ \text{(one cut)}; \quad h - h_2,\ \text{then } h_2 \ \text{(two cuts)}",
            r"U = c + \frac{h_a \cos \beta \tan \eta}{\tan \alpha}, \quad \eta = |\beta \mp \gamma|",
            r"L = N b + b_s + A + U",
            r"n = \frac{1000 v_c}{\pi D}, \quad n_g = \frac{n k}{z}",
            r"t = \sum \frac{z L}{n k f_a}, \quad t_g = \frac{t}{N}",
        ],
    },
    "mechanical/Y-2503": {
        "group": "gear-cutting-sawing",
        "slug": "y-2503-hobbing-chip-thickness",
        "featured_case": "Y-2503-V1",
        "guidance": (
            "The thickness limits the feed: high speed steel hobs are often run near 0.2 mm, as in the "
            "source. Ask the maker of the hob for the limit of the tool."
        ),
        "formulas_latex": [
            r"i = \frac{n_i}{z_0}",
            r"\begin{aligned} h_x = {} & 4.9 \, m_n \, z_2^{0.00925 \beta - 0.542} \, e^{-0.015 \beta} \, e^{-0.015 x} \\ & \cdot \left(\frac{d_{a0}}{2 m_n}\right)^{-0.00825 \beta - 0.225} i^{-0.877} \left(\frac{f_a}{m_n}\right)^{0.511} \left(\frac{T}{m_n}\right)^{0.319} \end{aligned}",
            r"f_x = f_a \left(\frac{h_t}{h_x}\right)^{1/0.511}",
        ],
    },
    "mechanical/Y-2505": {
        "group": "gear-cutting-sawing",
        "slug": "y-2505-hobbing-feed-marks",
        "featured_case": "Y-2505-V1",
        "guidance": (
            "Use this to set the feed of the finishing cut or of the cut before shaving or grinding, "
            "where the marks must stay within the allowance."
        ),
        "formulas_latex": [
            r"s_x = \frac{f_a}{\cos \beta}",
            r"\delta_r = R - \sqrt{R^2 - \frac{s_x^2}{4}}",
            r"\delta_x = \delta_r \sin \alpha",
            r"\delta_y = \frac{\pi^2 z_0^2 m \sin \alpha}{4 z i^2}",
        ],
    },
    "mechanical/Y-2506": {
        "group": "gear-cutting-sawing",
        "slug": "y-2506-gear-shaping-time",
        "featured_case": "Y-2506-V1",
        "guidance": (
            "Use this for inside gears and gears against a shoulder, where a hob cannot run out. Compare "
            "with mechanical/Y-2501 for a gear that can be hobbed."
        ),
        "formulas_latex": [
            r"n = \frac{1000 v_c}{2 (b + l_u)}",
            r"t_r = \frac{h}{f_r n}",
            r"t_u = \frac{\pi m z}{f_c n}",
            r"t = t_r + i t_u",
        ],
    },
    "mechanical/Y-2507": {
        "group": "gear-cutting-sawing",
        "slug": "y-2507-dividing-head-indexing",
        "featured_case": "Y-2507-V1",
        "guidance": (
            "Use this to set a dividing head. List the hole circles of the plates at hand. When no circle "
            "works, try a trial number of divisions close by that they can do, and gear the plate for the "
            "difference."
        ),
        "formulas_latex": [
            r"T = \frac{R}{N} = \frac{R \varphi}{360^\circ}",
            r"T \approx T_w + \frac{h}{n_h}",
            r"\Delta \varphi = \frac{360^\circ}{R} \left( T_w + \frac{h}{n_h} - T \right)",
            r"i = \frac{R (N_t - N)}{N_t} \quad \text{(differential, crank set for } N_t \text{)}",
        ],
    },
    "mechanical/Y-2508": {
        "group": "gear-cutting-sawing",
        "slug": "y-2508-helix-milling-lead-gears",
        "featured_case": "Y-2508-V1",
        "guidance": (
            "Use this for spiral flutes and helical gears on a knee mill with a dividing head. For a gear "
            "take the pitch diameter with its helix angle."
        ),
        "formulas_latex": [
            r"P_r = \frac{\pi d}{\tan \beta}",
            r"P_m = i_0 P_s",
            r"i = \frac{P_m}{P_r}",
            r"\tan \beta_x = \frac{\pi d_x}{P_r}",
        ],
    },
    "mechanical/Y-3001": {
        "group": "grinding",
        "slug": "y-3001-grinding-wheel-speed-ratio",
        "featured_case": "Y-3001-V1",
        "guidance": (
            "Use this to set the spindle of a grinder and to see how the speed falls as the wheel wears. "
            "The stress in the wheel from the rotation comes from mechanical/Y-3010."
        ),
        "formulas_latex": [
            r"v_s = \frac{\pi d_s n_s}{60000}",
            r"v_w = \frac{\pi d_w n_w}{1000}",
            r"q = \frac{60\, v_s}{v_w}",
            r"n_{max} = \frac{60000\, v_{max}}{\pi d_s}",
            r"v_{min} = v_s \frac{d_{min}}{d_s}",
        ],
    },
    "mechanical/Y-3002": {
        "group": "grinding",
        "slug": "y-3002-grinding-time",
        "featured_case": "Y-3002-V1",
        "guidance": (
            "Use this to estimate the time for a grinding job. For bores use traverse with the length of "
            "the bore. The power for the removal rate comes from mechanical/Y-3007."
        ),
        "formulas_latex": [
            r"N = \left\lceil \frac{s}{a_e} \right\rceil + N_s",
            r"t_1 = \frac{(L + U)(b + b_s)}{1000\, v_w f_c} \quad \text{(surface)}",
            r"t_1 = \frac{L + U}{n_w f_a} \quad \text{(traverse)}",
            r"t_g = N t_1; \quad t_g = \frac{s}{v_r} + t_d \ \text{(plunge)}",
            r"t = t_g + t_h",
        ],
    },
    "mechanical/Y-3003": {
        "group": "grinding",
        "slug": "y-3003-grinding-chip-thickness",
        "featured_case": "Y-3003-V1",
        "guidance": (
            "Use this to compare grinding settings: a thicker chip wears the wheel faster and leaves a "
            "rougher surface, a thin one needs more energy per volume. For round work take the equivalent "
            "diameter from mechanical/Y-3005."
        ),
        "formulas_latex": [
            r"l_c = \sqrt{a_e d_e}",
            r"h_m = \sqrt{\frac{4 v_w a_e}{C r v_s l_c}}",
            r"h_{eq} = \frac{a_e v_w}{v_s}",
            r"\lambda = \frac{l_c}{h_m}, \quad n_c = C v_s",
        ],
    },
    "mechanical/Y-3005": {
        "group": "grinding",
        "slug": "y-3005-equivalent-wheel-diameter",
        "featured_case": "Y-3005-V1",
        "guidance": (
            "Use this before calculations written for surface grinding, so that they also hold for shafts "
            "and bores. A long contact, as in bores, makes heat and coolant supply harder."
        ),
        "formulas_latex": [
            r"\frac{1}{d_e} = \frac{1}{d_s} + \frac{1}{d_w} \ \text{(external)}, \quad \frac{1}{d_s} - \frac{1}{d_w} \ \text{(internal)}, \quad \frac{1}{d_s} \ \text{(flat)}",
            r"l_c = \sqrt{a_e d_e}",
            r"l_x = \frac{d_s \beta}{2}, \quad \text{from the triangle of the two centres}",
        ],
    },
    "mechanical/Y-3006": {
        "group": "grinding",
        "slug": "y-3006-grit-spacing-chip-space",
        "featured_case": "Y-3006-V1",
        "guidance": (
            "Use this for electroplated or brazed wheels with one layer of grit, to see whether deep or "
            "fast grinding will clog them. Creep-feed cuts with a long contact need widely spaced grits."
        ),
        "formulas_latex": [
            r"l_c = \sqrt{a_e d_s}",
            r"h_v = a_e \frac{v_w}{v_s}",
            r"h_m = 2 a_e \frac{v_w}{v_s} \frac{s_g}{l_c}",
            r"s_n = \lambda_c l_c,\; h_n = \max(h_v, h_m)",
        ],
    },
    "mechanical/Y-3007": {
        "group": "grinding",
        "slug": "y-3007-grinding-power-energy",
        "featured_case": "Y-3007-V1",
        "guidance": (
            "Use this to size a grinding spindle, or to find the specific energy from a power reading and "
            "apply it to other settings. The normal force shows how much a slender shaft is pushed off."
        ),
        "formulas_latex": [
            r"Q_w = a_e v_w",
            r"h_{eq} = \frac{Q_w}{v_s}",
            r"P = e_c Q_w b, \quad P_m = \frac{P}{\eta}",
            r"F_t = \frac{P}{v_s}, \quad F_n = \frac{F_t}{\mu}",
        ],
    },
    "mechanical/Y-3008": {
        "group": "grinding",
        "slug": "y-3008-grinding-zone-temperature",
        "featured_case": "Y-3008-V1",
        "guidance": (
            "Use this to compare grinding settings for the risk of burn. Take the specific energy from "
            "the measured power with mechanical/Y-3007 and the equivalent diameter from "
            "mechanical/Y-3005."
        ),
        "formulas_latex": [
            r"l_c = \sqrt{a_e d_e},\; Q_w = a_e v_w",
            r"q = \frac{e Q_w}{l_c}",
            r"\Delta T = \frac{1.064 \varepsilon e Q_w}{\sqrt{k \rho c\, l_c v_w}}",
        ],
    },
    "mechanical/Y-3009": {
        "group": "grinding",
        "slug": "y-3009-grinding-ratio-wheel-use",
        "featured_case": "Y-3009-V1",
        "guidance": (
            "Use this to plan dressing and wheel cost. With conventional wheels most of the wheel is lost "
            "by dressing, not by grinding; the share shows how much."
        ),
        "formulas_latex": [
            r"G = \frac{N_v V_w}{\pi d_s b_s \Delta r_v}",
            r"\Delta r_1 = \frac{V_w}{G \pi d_m b_s}",
            r"N_d = \left\lfloor \frac{\Delta r_a}{\Delta r_1} \right\rfloor",
            r"i_d = \left\lfloor \frac{(d_s - d_e)/2}{N_d \Delta r_1 + a_d} \right\rfloor",
            r"N_s = i_d N_d",
        ],
    },
    "mechanical/Y-3010": {
        "group": "grinding",
        "slug": "y-3010-grinding-wheel-stress",
        "featured_case": "Y-3010-V1",
        "guidance": (
            "Use this to understand how the stress in a wheel grows with the square of the speed and why "
            "the bore is the critical place. For the spindle speed that belongs to a marked speed use "
            "mechanical/Y-3001; for discs of other shape mechanical/M-7311."
        ),
        "formulas_latex": [
            r"\sigma_t = \frac{\rho v_s^2}{4} \left( (3 + \nu) + (1 - \nu) \left( \frac{d_b}{d_s} \right)^2 \right)",
            r"\sigma_r = \frac{3 + \nu}{8} \rho v_s^2 \left( 1 - \frac{d_b}{d_s} \right)^2",
            r"\sigma_o = \frac{\rho v_s^2}{4} \left( (1 - \nu) + (3 + \nu) \left( \frac{d_b}{d_s} \right)^2 \right)",
            r"v_b = v_s \sqrt{\frac{R_m}{\sigma_t}}",
            r"S_v = \frac{v_b}{v_s}, \quad S_\sigma = \frac{R_m}{\sigma_t}",
        ],
    },
    "mechanical/Y-3011": {
        "group": "grinding",
        "slug": "y-3011-centreless-through-feed",
        "featured_case": "Y-3011-V1",
        "guidance": (
            "Use this to set the regulating wheel for a wanted output. A few turns inside the finishing "
            "zone are needed for a good surface."
        ),
        "formulas_latex": [
            r"v_f = \eta \pi D_r n_r \sin \theta",
            r"v_u = \pi D_r n_r \cos \theta, \quad n_w = \frac{v_u}{\pi d_w}",
            r"t_1 = \frac{l_w}{v_f}, \quad t_s = \frac{l_w + b_s}{v_f}",
            r"z_u = \frac{n_w b_s}{v_f}",
        ],
    },
    "mechanical/Y-3012": {
        "group": "grinding",
        "slug": "y-3012-centreless-rounding-stability",
        "featured_case": "Y-3012-V1",
        "guidance": (
            "Use this when parts from a centreless grinder come out with 3, 5 or many lobes that a "
            "two-point gauge does not see. Compare several heights and pick one where the smallest margin "
            "is large."
        ),
        "formulas_latex": [
            r"\beta_s = \arcsin\frac{2 h}{d_s + d_w},\; \beta_r = \arcsin\frac{2 h}{d_r + d_w}",
            r"\beta = \beta_s + \beta_r,\; \alpha = 90^\circ - \gamma - \beta_s",
            r"K_1 = \frac{\sin\beta}{\sin(\alpha + \beta)},\; K_2 = \frac{\sin\alpha}{\sin(\alpha + \beta)}",
            r"A(n) = 1 - K_1 \cos(n \alpha) + K_2 \cos\left(n (180^\circ - \beta)\right)",
        ],
    },
    "mechanical/Y-3013": {
        "group": "grinding",
        "slug": "y-3013-dressing-overlap-roughness",
        "featured_case": "Y-3013-V1",
        "guidance": (
            "Use this to change between an open wheel for roughing, with a low overlap, and a closed one "
            "for finishing, with a high overlap."
        ),
        "formulas_latex": [
            r"f_d = \frac{v_d}{n_s}",
            r"b_d = 2 \sqrt{2 r_d a_d - a_d^2}",
            r"U_d = \frac{b_d}{f_d}",
            r"R_d = r_d - \sqrt{r_d^2 - \frac{f_d^2}{4}}",
            r"t_d = \frac{i b_s}{v_d}",
        ],
    },
    "mechanical/Y-3101": {
        "group": "grinding",
        "slug": "y-3101-honing-cross-hatch-time",
        "featured_case": "Y-3101-V1",
        "guidance": (
            "Use this to set spindle speed and stroke rate for a cross-hatch on the drawing, for example "
            "of an engine cylinder or a hydraulic tube."
        ),
        "formulas_latex": [
            r"l_h = L + 2 l_u - l_s",
            r"v_a = 2 l_h n_h, \quad v_u = \pi D n",
            r"\tan \frac{\alpha}{2} = \frac{v_a}{v_u}",
            r"v_r = \sqrt{v_a^2 + v_u^2}",
            r"t = \frac{z}{w}",
        ],
    },
    "mechanical/Y-3102": {
        "group": "grinding",
        "slug": "y-3102-lapping-polishing-preston",
        "featured_case": "Y-3102-V1",
        "guidance": (
            "Use this to plan a lapping or polishing job after one trial: weigh or measure the part, then "
            "scale to another pressure or speed."
        ),
        "formulas_latex": [
            r"w = k_p p v, \quad p = \frac{F}{A}",
            r"k_p = \frac{h_v}{p_v v_v t_v}",
            r"t = \frac{h}{w}, \quad s = v t",
            r"m = \rho A h",
        ],
    },
    "mechanical/Y-3103": {
        "group": "grinding",
        "slug": "y-3103-shot-peening-coverage",
        "featured_case": "Y-3103-V1",
        "guidance": (
            "Use this after a trial pass: measure the coverage and read off the passes for the "
            "specification. Going from 98 to 99.9 per cent takes as much again as a good part of the "
            "first passes, so do not ask for more than is needed."
        ),
        "formulas_latex": [
            r"C = 100 \left(1 - e^{-p A_r}\right)",
            r"A_r = -\frac{\ln(1 - C_1/100)}{p_1} \;\text{or}\; n \frac{\pi d^2}{4}",
            r"p_w = -\frac{\ln(1 - C_w/100)}{A_r}",
        ],
    },
    "mechanical/Y-3104": {
        "group": "grinding",
        "slug": "y-3104-almen-saturation-intensity",
        "featured_case": "Y-3104-V1",
        "guidance": (
            "Use this to set up a peening process: expose at least four strips for different times and "
            "give the arc heights. The longest exposure should be at least twice the saturation time."
        ),
        "formulas_latex": [
            r"h = h_e \left(1 - e^{-b t}\right)",
            r"h(2 t_s) = 1.1\, h(t_s) \Rightarrow t_s = \frac{\ln 10}{b}",
            r"I_s = 0.9\, h_e",
        ],
    },
    "mechanical/Y-3201": {
        "group": "nontraditional-machining",
        "slug": "y-3201-edm-spark-energy",
        "featured_case": "Y-3201-V1",
        "guidance": (
            "Use this to compare settings of a spark erosion machine. Halving the energy of the spark "
            "lowers the crater depth by only a fifth, so a fine surface costs much time."
        ),
        "formulas_latex": [
            r"W = U I t_{on} \ \text{(pulse)}, \quad \frac{C U_c^2}{2} \ \text{(relaxation)}",
            r"t_c = t_{on} + t_{off} \ \text{(pulse)}, \quad -R_c C \ln \left( 1 - \frac{U_c}{U_0} \right) \ \text{(relaxation)}",
            r"f = \frac{1}{t_c}, \quad P = \lambda W f",
            r"V_c = g W, \quad h_c = \left( \frac{3 V_c}{2 \pi} \right)^{1/3}",
            r"Q = g P",
        ],
    },
    "mechanical/Y-3202": {
        "group": "nontraditional-machining",
        "slug": "y-3202-rc-circuit-spark-timing",
        "featured_case": "Y-3202-V1",
        "guidance": (
            "Use this for a simple generator with a resistor and a capacitor, as in fine drilling and "
            "micro machining. Put the spark energy and frequency into mechanical/Y-3201 for the removal "
            "rate."
        ),
        "formulas_latex": [
            r"t_1 = R_c C \ln \frac{U_0}{U_0 - U_c}",
            r"t_c = R_c C \ln \frac{U_0 - U_d}{U_0 - U_c}",
            r"t_d = R_m C \ln \frac{U_c}{U_d}",
            r"E_s = \frac{C (U_c^2 - U_d^2)}{2}",
            r"P = \frac{E_s}{t_c + t_d},\; U_b = 0.7153\, U_0",
        ],
    },
    "mechanical/Y-3203": {
        "group": "nontraditional-machining",
        "slug": "y-3203-wire-edm-time",
        "featured_case": "Y-3203-V1",
        "guidance": (
            "Use this for quoting wire cuts and for the first offset in the program. The slope of the "
            "time with height is why stacked parts save little."
        ),
        "formulas_latex": [
            r"v_f = \frac{S}{H}",
            r"t = L H \left(\frac{1}{S} + \frac{i}{S_t}\right) + N t_e",
            r"l_o = \frac{d}{2} + g + z, \quad b = d + 2 g",
            r"L_w = v_w L H \left(\frac{1}{S} + \frac{i}{S_t}\right)",
        ],
    },
    "mechanical/Y-3204": {
        "group": "nontraditional-machining",
        "slug": "y-3204-edm-electrode-wear-number",
        "featured_case": "Y-3204-V1",
        "guidance": (
            "Use this to plan roughing and finishing electrodes for a cavity with detail on its floor, "
            "where feeding deeper does not make up for the wear."
        ),
        "formulas_latex": [
            r"\delta_k = w^k h",
            r"i = \left\lceil \frac{\ln(\delta/h)}{\ln w} \right\rceil",
            r"l_v = w h \frac{1 - w^i}{1 - w}",
            r"t = \frac{A h (1 - w^i)}{Q}",
        ],
    },
    "mechanical/Y-3205": {
        "group": "nontraditional-machining",
        "slug": "y-3205-electrochemical-removal-rate",
        "featured_case": "Y-3205-V1",
        "guidance": (
            "Use this to find the current for a removal rate, or the feed rate that a power supply "
            "allows. The gap does not depend on where the tool starts: it settles where the metal "
            "dissolves as fast as the tool moves."
        ),
        "formulas_latex": [
            r"\frac{1}{E} = \sum \frac{w\, n_e}{M}",
            r"Q = \frac{\eta I E}{F \rho}, \quad F = 96485\ \text{C/mol}",
            r"v_f = \frac{Q}{A}, \quad J = \frac{I}{A}",
            r"s = \frac{U - \Delta U}{\rho_e J}",
        ],
    },
    "mechanical/Y-3206": {
        "group": "nontraditional-machining",
        "slug": "y-3206-ecm-gap-over-time",
        "featured_case": "Y-3206-V1",
        "guidance": (
            "Use this to see how fast the gap settles when the feed starts, or how far a cavity widens "
            "with a standing tool, as in deburring. The steady gap for a current is given by "
            "mechanical/Y-3205."
        ),
        "formulas_latex": [
            r"C = \frac{\eta (U - \Delta U) M_e}{F \rho r_e}",
            r"h_1 = \sqrt{h_0^2 + 2 C t}",
            r"h_s = \frac{C}{f}",
            r"\frac{f t}{h_s} = \frac{h_0 - h_1}{h_s} + \ln \frac{h_0 - h_s}{h_1 - h_s}",
        ],
    },
    "mechanical/Y-3207": {
        "group": "nontraditional-machining",
        "slug": "y-3207-electrolyte-flow-temperature",
        "featured_case": "Y-3207-V1",
        "guidance": (
            "Use this to size the pump for electrochemical machining. Take the current from mechanical/Y-3205."
        ),
        "formulas_latex": [
            r"P = (U - U_v) I",
            r"\rho c Q \Delta T = P",
            r"Q_b = \frac{P}{\rho c (T_b - T_1)}",
            r"w = \frac{Q}{s b}",
        ],
    },
    "mechanical/Y-3301": {
        "group": "nontraditional-machining",
        "slug": "y-3301-abrasive-jet-removal-rate",
        "featured_case": "Y-3301-V1",
        "guidance": (
            "Use this to compare settings of a fine abrasive jet on glass, ceramics or silicon. For "
            "cutting plates with water and garnet use mechanical/Y-3306."
        ),
        "formulas_latex": [
            r"\delta = d_g v \sqrt{\frac{\rho_g}{6 H}}",
            r"V_g = \frac{2 \pi}{3} (d_g \delta)^{3/2} \;\text{or}\; \frac{\pi}{2} d_g \delta^2",
            r"Q = N V_g,\; N = \frac{6 m_a}{\pi d_g^3 \rho_g}",
        ],
    },
    "mechanical/Y-3302": {
        "group": "nontraditional-machining",
        "slug": "y-3302-ultrasonic-machining-rate",
        "featured_case": "Y-3302-V1",
        "guidance": (
            "Use this to see how the rate changes with force, amplitude, frequency and grit when drilling "
            "or sinking glass and ceramics. Fit the active share to one measured rate first."
        ),
        "formulas_latex": [
            r"N = \frac{6 k_a A c_v}{\pi d_g^2}",
            r"\delta_w = \sqrt{\frac{8 F a_0}{\pi N \sigma_w d_b (1 + \sigma_w/\sigma_t)}}",
            r"Q = \frac{2 \pi}{3} (d_b \delta_w)^{3/2} N f_u",
        ],
    },
    "mechanical/Y-3303": {
        "group": "nontraditional-machining",
        "slug": "y-3303-water-jet-speed-power",
        "featured_case": "Y-3303-V1",
        "guidance": (
            "Use this to size the pump for a water jet or to see which orifice a pump can feed. How deep "
            "a jet with abrasive cuts comes from mechanical/Y-3306."
        ),
        "formulas_latex": [
            r"p = i\, p_h",
            r"v_j = \varphi \sqrt{\frac{2 p}{\rho}}",
            r"q = N c_d \frac{\pi d_o^2}{4} \sqrt{\frac{2 p}{\rho}}",
            r"P = p q, \quad P_m = \frac{P}{\eta}",
            r"F = \rho q v_j",
        ],
    },
    "mechanical/Y-3304": {
        "group": "nontraditional-machining",
        "slug": "y-3304-waterjet-intensifier",
        "featured_case": "Y-3304-V1",
        "guidance": (
            "Use this to match an intensifier to a cutting head. Strokes per minute that rise with the "
            "same orifice are a sign of leaking seals or a worn orifice."
        ),
        "formulas_latex": [
            r"i = \frac{D^2 - d^2}{d^2}",
            r"p_w = \eta\, i\, p_o",
            r"n_s = \frac{Q_w}{(1 - \kappa) s \pi d^2 / 4}",
            r"Q_o = \frac{i\, Q_w}{1 - \kappa},\; P_o = p_o Q_o",
        ],
    },
    "mechanical/Y-3306": {
        "group": "nontraditional-machining",
        "slug": "y-3306-abrasive-waterjet-depth",
        "featured_case": "Y-3306-V1",
        "guidance": (
            "Use this to carry a test cut over to another thickness, pressure or orifice: enter the test, "
            "adjust the specific energy until the depth fits, then change the settings."
        ),
        "formulas_latex": [
            r"v_j = \sqrt{\frac{2 p}{\rho}}, \quad m_w = \rho c_d \frac{\pi d_o^2}{4} v_j",
            r"R = \frac{m_a}{m_w}, \quad v_a = \frac{\eta v_j}{1 + R}",
            r"P_a = \frac{m_a v_a^2}{2}",
            r"Q = \frac{\xi P_a}{u}",
            r"h_t = \frac{Q}{w v_f}",
        ],
    },
    "mechanical/Y-3401": {
        "group": "nontraditional-machining",
        "slug": "y-3401-laser-cutting-speed",
        "featured_case": "Y-3401-V1",
        "guidance": (
            "Use this to see how speed changes with power and thickness, or fit the absorbed share to a "
            "known cut and carry it over. The time for a whole plate comes from mechanical/Y-3406."
        ),
        "formulas_latex": [
            r"e = \rho \left( c (T_m - T_0) + L_m + x_v L_v \right)",
            r"P_u = (A P + P_r)(1 - q_l)",
            r"v = \frac{P_u}{e t w}",
            r"E_l = \frac{P}{v}",
        ],
    },
    "mechanical/Y-3402": {
        "group": "nontraditional-machining",
        "slug": "y-3402-beam-spot-power-density",
        "featured_case": "Y-3402-V1",
        "guidance": (
            "Use the power density to compare set-ups and the depth of focus to judge how well the height "
            "must be kept. For the cutting speed use mechanical/Y-3401."
        ),
        "formulas_latex": [
            r"d_f = \frac{4 M^2 \lambda f}{\pi D}",
            r"z_R = \frac{\pi d_f^2}{4 M^2 \lambda}",
            r"d = d_f \sqrt{1 + \left(\frac{z}{z_R}\right)^2}",
            r"I = \frac{4 P}{\pi d^2}, \quad I_0 = 2 I",
            r"E_l = \frac{P}{v}, \quad t = \frac{d}{v}",
        ],
    },
    "mechanical/Y-3403": {
        "group": "nontraditional-machining",
        "slug": "y-3403-plasma-cutting-speed-rule",
        "featured_case": "Y-3403-V1",
        "guidance": (
            "Use this only to estimate time and cost before a machine is chosen. A bevel cut goes as "
            "slowly as a square cut through a plate as thick as the bevel face is wide."
        ),
        "formulas_latex": [
            r"b = \frac{s}{\cos \beta}",
            r"v = \frac{40 k}{b}",
            r"k = 1 \;\text{or}\; 1.25",
        ],
    },
    "mechanical/Y-3405": {
        "group": "nontraditional-machining",
        "slug": "y-3405-flame-cutting-oxygen",
        "featured_case": "Y-3405-V1",
        "guidance": (
            "Use this to plan bottles for a cutting job or to see whether a nozzle gives enough oxygen "
            "for a thick plate. Piercing and moving between cuts come on top."
        ),
        "formulas_latex": [
            r"\dot m = \rho\, t\, w\, v",
            r"Q_n = \frac{\dot m\, s}{M_{Fe}} \left(\frac{1}{2} + \frac{m}{6}\right) V_m",
            r"V_o = (Q_o + Q_h) \frac{L}{v}",
        ],
    },
    "mechanical/Y-3406": {
        "group": "nontraditional-machining",
        "slug": "y-3406-profile-cutting-time",
        "featured_case": "Y-3406-V1",
        "guidance": (
            "Use this to estimate the time and machine cost of a nested plate. List each kind of contour "
            "with its length and number: outlines and holes separately, because every hole needs its own "
            "pierce."
        ),
        "formulas_latex": [
            r"L = \sum n_i L_i, \quad n = \sum n_i",
            r"t_c = \frac{L}{k v}",
            r"t_1 = t_c + \frac{n t_p}{k} + \frac{L_r}{v_r}",
            r"t = N (t_1 + t_w), \quad K = \frac{K_h t}{60}",
        ],
    },
    "mechanical/Y-3407": {
        "group": "nontraditional-machining",
        "slug": "y-3407-kerf-common-cut-saving",
        "featured_case": "Y-3407-V1",
        "guidance": (
            "Use this to see whether common cuts are worth the effort for a batch of rectangular parts on "
            "a laser, plasma or waterjet machine."
        ),
        "formulas_latex": [
            r"l_o = \frac{k}{2}",
            r"L_s = 2 m n (a + b + 2 k)",
            r"L_c = (n + 1) m (a + k) + (m + 1) n (b + k)",
            r"i_c = \max(1, m + n - 2)",
            r"A = (m a + (m - 1) e)(n b + (n - 1) e)",
        ],
    },
    "mechanical/Y-4001": {
        "group": "machine-tools-fixtures",
        "slug": "y-4001-tool-point-stiffness",
        "featured_case": "Y-4001-V1",
        "guidance": (
            "Use this to see where the give at the tool tip comes from before buying a stiffer tool or a "
            "better holder. Stiffnesses of holder and spindle come from the maker or from pushing against "
            "the tip with a force gauge and a dial indicator."
        ),
        "formulas_latex": [
            r"\delta_t = \frac{64 F L^3}{3 \pi E D^4}",
            r"\delta_\varphi = \frac{F L^2}{k_\varphi}",
            r"\delta_b = \frac{F}{k_h} + \frac{F}{k_s}",
            r"\delta = \delta_t + \delta_\varphi + \delta_b, \quad k = \frac{F}{\delta}",
        ],
    },
    "mechanical/Y-4002": {
        "group": "machine-tools-fixtures",
        "slug": "y-4002-runout-chip-thickness",
        "featured_case": "Y-4002-V1",
        "guidance": (
            "Use this for small end mills, where the feed per tooth is close to the runout of the holder. "
            "Halving the runout can do more for tool life than a better coating."
        ),
        "formulas_latex": [
            r"r_i = \frac{e_r}{2} \cos\left(\varphi + \frac{2 \pi i}{z}\right)",
            r"h_i = \max\left(0, \min_{j=1 \ldots z}(j f_z + r_i - r_{i-j})\right)",
        ],
    },
    "mechanical/Y-4004": {
        "group": "machine-tools-fixtures",
        "slug": "y-4004-chatter-limit-turning",
        "featured_case": "Y-4004-V1",
        "guidance": (
            "Use this to judge how wide a cut a boring bar or a slender workpiece stands without chatter. "
            "The chip width is the depth of cut over the sine of the edge angle. If the planned cut is "
            "too wide, a speed near 60 times the natural frequency over a whole number gives the widest "
            "stable cut."
        ),
        "formulas_latex": [
            r"b_0 = \frac{2 k \zeta (1 + \zeta)}{\mu K_s}, \quad f_0 = f_n \sqrt{1 + 2 \zeta}",
            r"G = \frac{1}{k (1 - r^2 + 2 i \zeta r)}, \quad r = \frac{f_c}{f_n}",
            r"b_n = \frac{-1}{2 \mu K_s \operatorname{Re} G}",
            r"\frac{60 f_c}{n} = j + \frac{\varepsilon}{2 \pi}, \quad \varepsilon = 3 \pi + 2 \arg G",
        ],
    },
    "mechanical/Y-4005": {
        "group": "machine-tools-fixtures",
        "slug": "y-4005-chatter-free-spindle-speeds",
        "featured_case": "Y-4005-V1",
        "guidance": (
            "Use this when a cut chatters: record the sound, read its frequency and move to the next "
            "stable speed. The first few speeds from the top allow the deepest cuts."
        ),
        "formulas_latex": [
            r"n_k = \frac{60 f_n}{k z}, \quad k = 1, 2, 3 \ldots",
            r"k_b = \left\lceil \frac{60 f_n}{z n_x} \right\rceil",
            r"f_t = \frac{z n}{60}, \quad k = \frac{f_n}{f_t}",
            r"\varepsilon = 360^\circ (k - \lfloor k \rfloor)",
        ],
    },
    "mechanical/Y-4007": {
        "group": "machine-tools-fixtures",
        "slug": "y-4007-lathe-centre-reactions",
        "featured_case": "Y-4007-V1",
        "guidance": (
            "Use this to load a live centre, a tailstock or the guides of a lathe. Move the tool from one "
            "end to the other: each centre sees the most when the tool is next to it."
        ),
        "formulas_latex": [
            r"V_h = F_c \frac{x}{L} - \frac{m g}{2},\; V_t = F_c \frac{L - x}{L} - \frac{m g}{2}",
            r"H_h = F_p \frac{x}{L} + F_a \frac{D}{2 L},\; H_t = F_p \frac{L - x}{L} - F_a \frac{D}{2 L}",
            r"A_h = F_a + K,\; A_t = K",
            r"N_{f,r} = F_c \frac{B \pm D}{2 B} \pm F_p \frac{H}{B}",
            r"N_p = \frac{F_a H}{L_s},\; N_y = \frac{F_a D}{2 L_s}",
        ],
    },
    "mechanical/Y-4008": {
        "group": "machine-tools-fixtures",
        "slug": "y-4008-tool-holder-speed-limit",
        "featured_case": "Y-4008-V1",
        "guidance": (
            "The result shows whether the seat still centres the tool at the chosen speed. The speed "
            "limit of the holder's maker and its balance grade come first."
        ),
        "formulas_latex": [
            r"\Delta d = \frac{\rho \omega^2 d (3 + \nu_p) (D^2 - d_i^2)}{16 E}",
            r"n_0 = n \sqrt{\frac{\delta}{\Delta d}}",
            r"p_0 = \frac{E \delta / d}{\frac{D^2 + d^2}{D^2 - d^2} + \frac{d^2 + d_i^2}{d^2 - d_i^2}}",
            r"p = p_0 \left(1 - \left(\frac{n}{n_0}\right)^2\right), \quad T = \frac{\pi}{2} \mu p d^2 L",
            r"M_f = F_d \frac{d_1^2 + d_2^2}{8 d_1}",
        ],
    },
    "mechanical/Y-4009": {
        "group": "machine-tools-fixtures",
        "slug": "y-4009-feed-axis-screw-torque",
        "featured_case": "Y-4009-V1",
        "guidance": (
            "Use this to size the motor of a feed axis with a screw. Feed and cutting force belong to the "
            "steady case, rapid traverse to the acceleration. Choose the ratio of the inertias by the "
            "advice of the drive maker."
        ),
        "formulas_latex": [
            r"F_1 = F_f + m g (\sin \beta + \mu \cos \beta) - F_g, \quad F_2 = F_1 + m a",
            r"M_1 = \frac{1}{i} \left( \frac{F_1 l}{2 \pi \eta} + M_0 \right)",
            r"M_2 = \frac{1}{i} \left( \frac{F_2 l}{2 \pi \eta} + M_0 \right) + \left( \frac{J_s}{i^2} + J_m \right) \frac{2 \pi a i}{l}",
            r"J_L = \frac{1}{i^2} \left( m \left( \frac{l}{2 \pi} \right)^2 + J_s \right), \quad \lambda = \frac{J_L}{J_m}",
            r"n_m = \frac{v i}{l}",
        ],
    },
    "mechanical/Y-4010": {
        "group": "machine-tools-fixtures",
        "slug": "y-4010-machine-thermal-growth",
        "featured_case": "Y-4010-V1",
        "guidance": (
            "Use this to find which part of a machine causes the drift in the first hours. A glass scale "
            "takes the ball screw out of the chain; use the expansion of the scale instead."
        ),
        "formulas_latex": [
            r"\delta = q \sum s_i \alpha_i L_i \Delta T_i",
            r"u = \frac{\delta_a}{|\delta|}",
        ],
    },
    "mechanical/Y-4101": {
        "group": "machine-tools-fixtures",
        "slug": "y-4101-v-block-locating-error",
        "featured_case": "Y-4101-V1",
        "guidance": (
            "Use this to check whether a slot, flat or hole in a shaft can hold its depth when the shaft "
            "lies in a V-block. Measuring from the bottom line gives the smallest error, from the top "
            "line the largest."
        ),
        "formulas_latex": [
            r"H = \frac{d}{2 \sin(\alpha/2)}",
            r"e_1 = \frac{T_d}{2 \sin(\alpha/2)}",
            r"e_2 = \frac{T_d}{2} \left( \frac{1}{\sin(\alpha/2)} + 1 \right)",
            r"e_3 = \frac{T_d}{2} \left( \frac{1}{\sin(\alpha/2)} - 1 \right)",
        ],
    },
    "mechanical/Y-4102": {
        "group": "machine-tools-fixtures",
        "slug": "y-4102-plane-two-pins-locating",
        "featured_case": "Y-4102-V1",
        "guidance": (
            "Use this for housings and plates that sit on a plane with two dowel holes. The shift matters "
            "for dimensions from the first hole, the rotation for features far from it. The land follows "
            "from the condition that the worst part still goes on both pins."
        ),
        "formulas_latex": [
            r"e_1 = D_1 + T_{D1} - (d_1 - T_{d1}), \quad e_2 = D_2 + T_{D2} - (d_2 - T_{d2})",
            r"\varphi = \arctan \frac{e_1 + e_2}{2 L}",
            r"a = \delta_h + \delta_p - \frac{D_1 - d_1}{2}",
            r"b = \frac{D_2^2 - d_2^2}{4 a} - a",
        ],
    },
    "mechanical/Y-4103": {
        "group": "machine-tools-fixtures",
        "slug": "y-4103-mandrel-pin-clearance-error",
        "featured_case": "Y-4103-V1",
        "guidance": (
            "Use one_side for a horizontal mandrel or pin on which gravity or the clamp always pushes the "
            "work to the same side, any_side for a vertical one. For the outside of a work turned on a "
            "mandrel read the runout."
        ),
        "formulas_latex": [
            r"X_1 = D - d, \quad X_2 = X_1 + T_D + T_d",
            r"e_1 = \frac{T_D + T_d}{2} \text{ (one side)}, \quad e_1 = X_2 \text{ (any side)}",
            r"e = e_1 + \frac{T_o}{2}, \quad t_r = X_2",
        ],
    },
    "mechanical/Y-4104": {
        "group": "machine-tools-fixtures",
        "slug": "y-4104-three-point-support",
        "featured_case": "Y-4104-V1",
        "guidance": (
            "Use this to place clamps and pads. Every force should press inside the triangle of the pads. "
            "Check the start and the end of the cut, because the cutting force moves."
        ),
        "formulas_latex": [
            r"\sum N_i = \sum F_j = F",
            r"\sum N_i x_i = \sum F_j x_j,\; \sum N_i y_i = \sum F_j y_j",
        ],
    },
    "mechanical/Y-4105": {
        "group": "machine-tools-fixtures",
        "slug": "y-4105-drill-bushing-position-error",
        "featured_case": "Y-4105-V1",
        "guidance": (
            "Use this to choose the length of a drill bushing and its distance to the part. A larger "
            "distance lets the chips out but adds to the error."
        ),
        "formulas_latex": [
            r"\tan \theta = \frac{X_1}{H}",
            r"\delta_B = \frac{X_1}{2} + \frac{X_1 (h + B)}{H}",
            r"\delta_2 = \delta_L + \frac{X_2}{2} + e + \delta_B",
            r"H_a = \frac{X_1 (h + B)}{\delta_a - \delta_L - X_2/2 - e - X_1/2}",
        ],
    },
    "mechanical/Y-4106": {
        "group": "machine-tools-fixtures",
        "slug": "y-4106-process-dimension-chain",
        "featured_case": "Y-4106-V1",
        "guidance": (
            "Use this when a dimension of the drawing cannot be measured or set directly and another one "
            "is held in its place. The closing dimension is the one that results by itself: the design "
            "dimension, or the allowance left for grinding. For the closing dimension of a known chain "
            "use mechanical/M-1010."
        ),
        "formulas_latex": [
            r"A_0 = \sum s_i A_i + s_x A_x",
            r"\mathrm{ES}_0 = \sum\nolimits_{+} \mathrm{ES} - \sum\nolimits_{-} \mathrm{EI}, \quad \mathrm{EI}_0 = \sum\nolimits_{+} \mathrm{EI} - \sum\nolimits_{-} \mathrm{ES}",
            r"T_x = T_0 - \sum T_i",
        ],
    },
    "mechanical/Y-4107": {
        "group": "machine-tools-fixtures",
        "slug": "y-4107-total-allowance-blank-size",
        "featured_case": "Y-4107-V1",
        "guidance": (
            "Use this to fix the drawing of a blank and the sizes between operations, and to see whether "
            "the finishing cut always finds enough stock."
        ),
        "formulas_latex": [
            r"L_b = L_0 \pm \sum Z_i",
            r"Z_{i,\min} = Z_i - T_{i-1}, \quad Z_{1,\min} = Z_1 - e_1",
            r"Z_{i,\max} = Z_i + T_i, \quad Z_{1,\max} = Z_1 + e_2 + T_1",
        ],
    },
    "mechanical/Y-4201": {
        "group": "machine-tools-fixtures",
        "slug": "y-4201-chuck-clamping-force",
        "featured_case": "Y-4201-V1",
        "guidance": (
            "Use this before turning at high speed or with heavy cuts. The jaw moment is in the data of "
            "the chuck for the base jaws; for top jaws multiply their mass by the radius of their centre "
            "of mass and add both. Then compare the standstill force with what the chuck gives at its "
            "actuating pressure."
        ),
        "formulas_latex": [
            r"F_z = \frac{1}{\mu} \sqrt{\left( \frac{F_c d_z}{d_s} \right)^2 + F_a^2}",
            r"F_s = S_z F_z",
            r"F_f = j M_j \left( \frac{\pi n}{30} \right)^2",
            r"F_0 = S_s (F_s + F_f) \text{ (outside)}, \quad F_0 = S_s (F_s - F_f) \text{ (inside)}",
        ],
    },
    "mechanical/Y-4202": {
        "group": "machine-tools-fixtures",
        "slug": "y-4202-chuck-permissible-speed",
        "featured_case": "Y-4202-V1",
        "guidance": (
            "Use this when heavy top jaws are fitted or when the actuating pressure was lowered for thin "
            "work: both cut the permissible speed. The force needed while turning comes from "
            "mechanical/Y-4201."
        ),
        "formulas_latex": [
            r"n_1 = \frac{30}{\pi} \sqrt{\frac{F_0/S_s - F_s}{j M_j}}",
            r"n_2 = \frac{30}{\pi} \sqrt{\frac{0.67 F_0}{j M_j}}",
            r"F_f = j M_j \left( \frac{\pi n}{30} \right)^2, \quad F_r = F_0 - F_f",
        ],
    },
    "mechanical/Y-4203": {
        "group": "machine-tools-fixtures",
        "slug": "y-4203-fixture-clamping-force",
        "featured_case": "Y-4203-V1",
        "guidance": (
            "Use this to choose number and size of clamps for milling and drilling fixtures. Let the "
            "cutting force push against solid stops whenever possible; then clamps only have to stop "
            "lifting and tipping."
        ),
        "formulas_latex": [
            r"F_1 = \frac{S P - \mu_1 (G - S P_z)}{\mu_1 + \mu_2} \text{ (no stop)}",
            r"F_2 = S P_z - G",
            r"F_3 = \frac{S P h - G l_g}{l_c}",
            r"R = P - \mu_1 (F + G - P_z) - \mu_2 F \ge 0",
        ],
    },
    "mechanical/Y-4204": {
        "group": "machine-tools-fixtures",
        "slug": "y-4204-strap-clamp-stud-torque",
        "featured_case": "Y-4204-V1",
        "guidance": (
            "Use this to set the torque of clamps on a machine table or to see how far the stud should "
            "stand from the work. Place the stud close to the work and the heel level with it."
        ),
        "formulas_latex": [
            r"F = F_s \frac{a}{a + b}, \quad F_h = F_s - F",
            r"T = K F_s d",
            r"\sigma = \frac{F_s}{A_s}",
        ],
    },
    "mechanical/Y-4205": {
        "group": "machine-tools-fixtures",
        "slug": "y-4205-vise-clamping-force",
        "featured_case": "Y-4205-V1",
        "guidance": (
            "Use this before a heavy cut in a vise. Oil on the part can halve the friction; serrated jaws "
            "raise it. Check the pressure for soft or thin parts."
        ),
        "formulas_latex": [
            r"F_r = \sqrt{F_x^2 + F_z^2}",
            r"F_n = \frac{S_w F_r}{2 \mu}",
            r"F_h = \frac{2 \pi \eta M}{p}",
            r"S = \frac{2 \mu F_h}{F_r}",
        ],
    },
    "mechanical/Y-4206": {
        "group": "machine-tools-fixtures",
        "slug": "y-4206-vacuum-table-holding",
        "featured_case": "Y-4206-V1",
        "guidance": (
            "Use this for thin plates and panels. The force is at most about 10 N per square centimetre, "
            "so small parts can only be cut lightly."
        ),
        "formulas_latex": [
            r"F_v = \Delta p A",
            r"S_1 = \frac{\mu (F_v + m g - F_z)}{F_x}",
            r"S_2 = \frac{F_v + m g}{F_z}",
            r"S_3 = \frac{(F_v + m g - F_z) a}{F_x h}",
            r"A_n = \frac{\max(S_w F_x/\mu + F_z,\; S_w F_z) - m g}{\Delta p}",
        ],
    },
    "mechanical/Y-4207": {
        "group": "machine-tools-fixtures",
        "slug": "y-4207-magnetic-chuck-force",
        "featured_case": "Y-4207-V1",
        "guidance": (
            "Use this for surface grinding and light milling on a magnetic chuck. The pull rises with the "
            "square of the flux density, so half the flux holds only a quarter."
        ),
        "formulas_latex": [
            r"p_m = \frac{B_u^2}{2 \mu_0}",
            r"B_u = \min\left(B, \frac{2 B_s t}{w_p}\right)",
            r"F_m = p_m A s,\; F_h = \mu F_m",
            r"t_f = \frac{B w_p}{2 B_s}",
        ],
    },
    "mechanical/Y-4208": {
        "group": "machine-tools-fixtures",
        "slug": "y-4208-thin-ring-chuck-distortion",
        "featured_case": "Y-4208-V1",
        "guidance": (
            "Use this to decide whether a thin sleeve can be bored in hard jaws. Twice as many points cut "
            "the error far more than half the force does, which is why segmented soft jaws or collets "
            "help."
        ),
        "formulas_latex": [
            r"\theta = \frac{\pi}{j}, \quad W = \frac{F}{j}, \quad R = \frac{D_m}{2}, \quad I = \frac{b s^3}{12}",
            r"\delta_1 = \frac{W R^3}{4 E I} \left( \frac{\theta + \sin \theta \cos \theta}{\sin^2 \theta} - \frac{2}{\theta} \right)",
            r"\delta_2 = \frac{W R^3}{4 E I} \left( \frac{2}{\theta} - \frac{1}{\sin \theta} - \frac{\theta \cos \theta}{\sin^2 \theta} \right)",
            r"e = \delta_1 + \delta_2",
            r"\sigma_1 = \frac{3 W R}{b s^2} \left( \frac{1}{\theta} - \cot \theta \right), \quad \sigma_2 = \frac{3 W R}{b s^2} \left( \frac{1}{\sin \theta} - \frac{1}{\theta} \right)",
        ],
    },
    "mechanical/Y-4209": {
        "group": "machine-tools-fixtures",
        "slug": "y-4209-hydraulic-expansion-clamping",
        "featured_case": "Y-4209-V1",
        "guidance": (
            "Use this for hydraulic arbors and chucks. The fit decides: a part with twice the clearance "
            "needs twice the pressure before it is held at all."
        ),
        "formulas_latex": [
            r"p_0 = \frac{2 E s X}{d^2}",
            r"p_k = p - p_0",
            r"M = \frac{\mu p_k \pi d^2 l}{2}, \quad F_a = \mu p_k \pi d l",
            r"\sigma_t = \frac{E X}{d}",
        ],
    },
    "mechanical/Y-4210": {
        "group": "machine-tools-fixtures",
        "slug": "y-4210-clamp-cylinder-sizing",
        "featured_case": "Y-4210-V1",
        "guidance": (
            "Use this to choose the cylinder of a fixture. Round the bore up to a standard size and enter "
            "it to see the reserve and the use of fluid."
        ),
        "formulas_latex": [
            r"F_c = \frac{F_s l_2}{l_1 \eta}",
            r"D_n = \sqrt{\frac{4 F_c}{\pi p} + d_r^2 \;(\text{pull})}",
            r"s_1 = s_2 \frac{l_1}{l_2}",
            r"V = N s_1 \frac{\pi (2 D^2 - d_r^2)}{4}",
        ],
    },
    "mechanical/Y-4301": {
        "group": "machine-tools-fixtures",
        "slug": "y-4301-chip-volume-conveyor",
        "featured_case": "Y-4301-V1",
        "guidance": (
            "Use this to plan bins and conveyors for heavy roughing. Weigh a bucket of known volume: the "
            "density of the metal over the bulk density is the bulk ratio."
        ),
        "formulas_latex": [
            r"m = Q u \rho",
            r"V_h = R Q u, \quad \rho_b = \frac{\rho}{R}",
            r"t_b = \frac{V_b}{V_h}",
            r"v_n = \frac{R Q}{b h}, \quad V_c = b h v",
        ],
    },
    "mechanical/Y-4302": {
        "group": "machine-tools-fixtures",
        "slug": "y-4302-coolant-nozzle-jet",
        "featured_case": "Y-4302-V1",
        "guidance": (
            "Use this to match the jet to the speed of a grinding wheel, so that it gets through the air "
            "carried around by the wheel, or to size the holes of a high-pressure tool."
        ),
        "formulas_latex": [
            r"v = \varphi \sqrt{\frac{2 p}{\rho}}",
            r"Q = N \varepsilon \frac{\pi d^2}{4} v",
            r"F_j = \rho Q v",
            r"P = \frac{p Q}{\eta}",
        ],
    },
    "mechanical/Y-5001": {
        "group": "blanking-punching",
        "slug": "y-5001-blanking-punching-force",
        "featured_case": "Y-5001-V1",
        "guidance": (
            "Use this first when choosing a press for blanking or punching. Enter an outline and its "
            "holes as separate rows if one stroke cuts them all. For edges ground at an angle use "
            "mechanical/Y-5006."
        ),
        "formulas_latex": [
            r"L = \sum n_i L_i",
            r"\tau = r \sigma_b",
            r"F_0 = L t \tau, \quad F = K F_0",
        ],
    },
    "mechanical/Y-5002": {
        "group": "blanking-punching",
        "slug": "y-5002-stripping-pushing-forces",
        "featured_case": "Y-5002-V1",
        "guidance": (
            "Use this after mechanical/Y-5001 to choose the press and the springs of the stripper. The "
            "stripping force is also what the screws of a fixed stripper must hold."
        ),
        "formulas_latex": [
            r"F_s = k_s F, \quad F_e = k_e F",
            r"F_p = n k_p F, \quad n = \frac{h}{t}",
            r"F_t = F + F_p \text{ (fixed stripper)}",
            r"F_t = F + F_s + F_p, \quad F_t = F + F_s + F_e \text{ (spring stripper)}",
        ],
    },
    "mechanical/Y-5005": {
        "group": "blanking-punching",
        "slug": "y-5005-punch-die-clearance-size",
        "featured_case": "Y-5005-V1",
        "guidance": (
            "Use this to dimension the cutting edges of a blanking or piercing die. The lecture notes "
            "give 6 to 10 % of the thickness as clearance for low-carbon steel, copper alloys and "
            "aluminium up to 3 mm and 8 to 12 % for high-carbon steel. A wear share of 0.5 to 0.75 leaves "
            "room for scatter of a new tool."
        ),
        "formulas_latex": [
            r"c = c_1 t, \quad Z = 2 c",
            r"d_d = A + \mathrm{ES} - x (\mathrm{ES} - \mathrm{EI}), \quad d_p = d_d - Z \text{ (blank)}",
            r"d_p = A + \mathrm{EI} + x (\mathrm{ES} - \mathrm{EI}), \quad d_d = d_p + Z \text{ (hole)}",
            r"T_p + T_d \le 2 (c_2 - c_1) t",
        ],
    },
    "mechanical/Y-5006": {
        "group": "blanking-punching",
        "slug": "y-5006-blanking-work-sheared-punch",
        "featured_case": "Y-5006-V1",
        "guidance": (
            "Use this when the force is too high for the press or when a slow press cuts thick plate. The "
            "penetration is about 0.3 to 0.6 of the thickness, small for hard sheet and large for soft "
            "sheet. An inclined edge lowers the force but not the work."
        ),
        "formulas_latex": [
            r"W = F p t",
            r"F_h = F \min \left( 1, \frac{p t}{H} \right)",
            r"s = p t + H",
            r"P = \frac{W n}{60 \eta}",
            r"\Delta = 1 - \sqrt{1 - \frac{2 W}{\eta J \omega^2}}, \quad \omega = \frac{\pi n_f}{30}",
        ],
    },
    "mechanical/Y-5007": {
        "group": "blanking-punching",
        "slug": "y-5007-die-centre-of-pressure",
        "featured_case": "Y-5007-V1",
        "guidance": (
            "Use this to place the shank or the middle of the die set. An outline is entered line by "
            "line, holes as circles. Arcs go under shapes, with the centre of the arc line, not of the "
            "circle."
        ),
        "formulas_latex": [
            r"x_0 = \frac{\sum L_i x_i}{\sum L_i}, \quad y_0 = \frac{\sum L_i y_i}{\sum L_i}",
            r"L_i = \sqrt{(x_2 - x_1)^2 + (y_2 - y_1)^2}, \quad L_i = \pi d_c",
            r"F = q \sum L_i",
        ],
    },
    "mechanical/Y-5008": {
        "group": "blanking-punching",
        "slug": "y-5008-strip-bridge-width-pitch",
        "featured_case": "Y-5008-V1",
        "guidance": (
            "Use this to order strip and to work out the material for each part. Try the part both ways "
            "round: the better use often comes with the long side across the strip."
        ),
        "formulas_latex": [
            r"B = 1.25 t \; (C < 64\,\mathrm{mm}), \quad B = 1.5 t \; (C \ge 64\,\mathrm{mm})",
            r"C = l + B, \quad W = w + 2 B_e",
            r"\eta = \frac{A}{C W}",
            r"N = \left\lfloor \frac{L - 2 B_e + B}{C} \right\rfloor, \quad \eta_L = \frac{N A}{L W}",
        ],
    },
    "mechanical/Y-5009": {
        "group": "blanking-punching",
        "slug": "y-5009-round-blank-nesting",
        "featured_case": "Y-5009-V1",
        "guidance": (
            "Use this to see whether a second or third row of round blanks pays. The gain shrinks with "
            "each further row and never passes the limit for endless rows."
        ),
        "formulas_latex": [
            r"C = D + a, \quad r = \frac{\sqrt{3}}{2} C",
            r"W = D + (k - 1) r + 2 e",
            r"\eta = \frac{k \pi D^2}{4 C W}",
            r"s = 1 - \frac{\eta_1}{\eta}, \quad \eta_i = \frac{\pi D^2}{2 \sqrt{3} C^2}",
        ],
    },
    "mechanical/Y-5012": {
        "group": "blanking-punching",
        "slug": "y-5012-punch-strength-buckling",
        "featured_case": "Y-5012-V1",
        "guidance": (
            "Use this for holes that are small against the thickness of the sheet. If the punch is "
            "crushed, only a stronger tool material or a softer sheet helps; if it buckles, guide it in "
            "the stripper plate."
        ),
        "formulas_latex": [
            r"F = K \pi d t \tau, \quad \sigma = \frac{4 K t \tau}{d}",
            r"d_1 = \frac{4 K t \tau}{\sigma_c}",
            r"F_k = \frac{\pi^3 E d^4}{64 (\mu l)^2}",
            r"l_1 = \frac{\pi}{\mu} \sqrt{\frac{\pi E d^4}{64 S_k F}}",
        ],
    },
    "mechanical/Y-5013": {
        "group": "blanking-punching",
        "slug": "y-5013-fine-blanking-forces",
        "featured_case": "Y-5013-V1",
        "guidance": (
            "Use this to choose the press and to set ring and counter pressure for the first trial. For "
            "common blanking use mechanical/Y-5001."
        ),
        "formulas_latex": [
            r"F_s = L t \tau",
            r"F_r = k_r F_s, \quad F_c = k_c F_s",
            r"F = F_s + F_r + F_c",
        ],
    },
    "mechanical/Y-5014": {
        "group": "blanking-punching",
        "slug": "y-5014-sheared-edge-quality",
        "featured_case": "Y-5014-V1",
        "guidance": (
            "Measure a trial cut and compare the clearance with the one at which the cracks meet. Tool "
            "sizes for a chosen clearance are in mechanical/Y-5005."
        ),
        "formulas_latex": [
            r"h_f = t - h_r - h_b",
            r"\theta_f = \arctan\frac{c}{h_f}",
            r"c_0 = h_f \tan\theta",
        ],
    },
    "mechanical/Y-5015": {
        "group": "blanking-punching",
        "slug": "y-5015-progressive-die-load-centre",
        "featured_case": "Y-5015-V1",
        "guidance": (
            "Use this when the stations of a die differ in force. Shift the die by the load centre with "
            "the sign turned round, or balance it with springs, so that the slide does not tilt and the "
            "punches wear evenly."
        ),
        "formulas_latex": [
            r"F = \sum F_i,\; x_c = \frac{\sum F_i x_i}{F},\; y_c = \frac{\sum F_i y_i}{F}",
            r"M = F \sqrt{x_c^2 + y_c^2}",
            r"F_{1,2} = F \left(\frac{1}{4} \pm \frac{|x_c|}{2 a} \pm \frac{|y_c|}{2 b}\right)",
        ],
    },
    "mechanical/Y-5016": {
        "group": "blanking-punching",
        "slug": "y-5016-guillotine-shearing-force",
        "featured_case": "Y-5016-V1",
        "guidance": (
            "Use this to see whether a plate shear can cut a stronger or thicker plate. Only a short part "
            "of the plate is cut at one time, so the length of the cut does not change the force."
        ),
        "formulas_latex": [
            r"F_0 = K b t \tau",
            r"b_a = \min \left( b, \frac{p t}{\tan \varphi} \right)",
            r"F = K b_a t \tau",
            r"s = p t + b \tan \varphi, \quad W = F_0 p t",
        ],
    },
    "mechanical/Y-5101": {
        "group": "sheet-bending",
        "slug": "y-5101-press-brake-bending-force",
        "featured_case": "Y-5101-V1",
        "guidance": (
            "Use this to check a press brake before bending thick or strong sheet. Keep the method chart "
            "for the choice of the machine. A wider die lowers the force in proportion but makes the "
            "inside radius larger."
        ),
        "formulas_latex": [
            r"F = 1.597 \frac{\sigma_b b t^2}{V} \text{ (chart)}",
            r"F = \frac{\sigma_b b t^2}{V - R_d - R_p} \text{ (radii)}",
            r"F = \frac{4 M}{V}, \quad M = \frac{\sigma_b b t^2}{4} \text{ (beam)}",
            r"F_r = 1.2 F",
        ],
    },
    "mechanical/Y-5103": {
        "group": "sheet-bending",
        "slug": "y-5103-bottoming-coining-force",
        "featured_case": "Y-5103-V1",
        "guidance": (
            "Use this when a bend is set at the bottom of the stroke to kill the springback. For bending "
            "in air with a gap below the sheet use mechanical/Y-5101."
        ),
        "formulas_latex": [
            r"F_c = \frac{p\, w\, b}{1000}",
            r"F_t = F_c + F_s",
            r"p_x = \frac{1000 (F_p - F_s)}{w b}",
        ],
    },
    "mechanical/Y-5104": {
        "group": "sheet-bending",
        "slug": "y-5104-bend-k-factor",
        "featured_case": "Y-5104-V1",
        "guidance": (
            "Use the rule for a first flat pattern and a test bend for production. Cut a strip of known "
            "length, bend it once, measure both outer flanges and the real inside radius, and enter them "
            "here. Use the K-factor found in mechanical/Y-5105."
        ),
        "formulas_latex": [
            r"K_r = \min \left( 0.5, \; \frac{4 - \pi}{\pi} + \frac{0.5 - (4 - \pi)/\pi}{3} \cdot \frac{R}{t} \right)",
            r"\mathrm{BA} = \theta (R + K t)",
            r"\mathrm{BD} = 2 (R + t) \tan \frac{\theta}{2} - \mathrm{BA}",
            r"K = \frac{1}{t} \left( \frac{L_0 - A - B + 2 (R + t) \tan(\theta/2)}{\theta} - R \right) \text{ (test)}",
        ],
    },
    "mechanical/Y-5105": {
        "group": "sheet-bending",
        "slug": "y-5105-sheet-metal-flat-length",
        "featured_case": "Y-5105-V1",
        "guidance": (
            "Use this for the blank size of brackets, channels and boxes. Take the K-factor from a test "
            "bend with mechanical/Y-5104 when the size must be right to a tenth of a millimetre."
        ),
        "formulas_latex": [
            r"L = \sum A_i - \sum \mathrm{BD}_i",
            r"\mathrm{BD}_i = 2 (R_i + t) \tan \frac{\theta_i}{2} - \mathrm{BA}_i",
            r"\mathrm{BA}_i = \theta_i (R_i + K t)",
        ],
    },
    "mechanical/Y-5107": {
        "group": "sheet-bending",
        "slug": "y-5107-minimum-bend-radius",
        "featured_case": "Y-5107-V1",
        "guidance": (
            "Use this to judge a tight radius when no table of the sheet maker is at hand. With 50 % "
            "reduction of area or more a sheet can be folded flat."
        ),
        "formulas_latex": [
            r"e = \frac{1}{2 R/t + 1}",
            r"R_{min} = \frac{t}{2} \left( \frac{1}{e_f} - 1 \right)",
            r"e_f = \frac{q}{1 - q}",
        ],
    },
    "mechanical/Y-5108": {
        "group": "sheet-bending",
        "slug": "y-5108-sheet-bending-springback",
        "featured_case": "Y-5108-V1",
        "guidance": (
            "Use this to choose the punch radius and the overbend of a die. Springback grows with yield "
            "strength over modulus and with radius over thickness, so strong aluminium and large radii "
            "are the worst cases."
        ),
        "formulas_latex": [
            r"x = \frac{R_1 Y}{E t}",
            r"K_s = \frac{R_1}{R_2} = 4 x^3 - 3 x + 1",
            r"\theta_2 = K_s \theta_1",
        ],
    },
    "mechanical/Y-5110": {
        "group": "sheet-bending",
        "slug": "y-5110-v-die-minimum-flange",
        "featured_case": "Y-5110-V1",
        "guidance": (
            "Use this to pick the die before computing force and flat length. In air bending the die "
            "opening sets the inside radius, not the punch, so the same part made on another die has "
            "another flat length."
        ),
        "formulas_latex": [
            r"V = 8 t \text{ (nothing given)}, \quad V = \frac{R_w}{s}",
            r"R = s V",
            r"A_{min} = 0.7 V \text{ (standard)}, \quad A_{min} = 1.1 V \text{ (acute)}",
        ],
    },
    "mechanical/Y-5111": {
        "group": "sheet-bending",
        "slug": "y-5111-press-brake-crowning",
        "featured_case": "Y-5111-V1",
        "guidance": (
            "Use this when the middle of a long bend stays open. The crowning is the height to add in the "
            "middle; it grows with the force, so set it anew for each thickness and die."
        ),
        "formulas_latex": [
            r"\delta = \frac{q b^3 (12 L - 7 b)}{384 E I} + \frac{1.2\, q b^2}{8 G A}",
            r"\tan \frac{180^\circ - \theta}{2} = \frac{2 y}{V}",
        ],
    },
    "mechanical/Y-5201": {
        "group": "deep-drawing",
        "slug": "y-5201-drawn-cup-blank-diameter",
        "featured_case": "Y-5201-V1",
        "guidance": (
            "Use this for the first blank of a round drawn part. Make a trial with a laser-cut blank "
            "before the blanking die is built, because the metal does not keep its thickness everywhere."
        ),
        "formulas_latex": [
            r"D = \sqrt{\frac{4 A}{\pi}}",
            r"A = \frac{\pi c^2}{4} + 2 \pi \rho \left(\frac{\pi c}{4} + \rho\right) + \pi d_m s",
            r"d_m = d_i + t, \quad \rho = r_p + \frac{t}{2}, \quad c = d_m - 2 \rho",
        ],
    },
    "mechanical/Y-5202": {
        "group": "deep-drawing",
        "slug": "y-5202-rectangular-box-blank",
        "featured_case": "Y-5202-V1",
        "guidance": (
            "Use this for a first blank of a box with rounded corners. Draw the straight blank edges, put "
            "an arc of the corner radius about each corner centre and blend both so that the area stays "
            "as given."
        ),
        "formulas_latex": [
            r"l = h + c - r_b + \frac{\pi r_b}{2}",
            r"A = a - 2 r_b + 2 l,\; B = b - 2 r_b + 2 l",
            r"R^2 = (r_c - r_b)^2 + 2 r_b \left((r_c - r_b) \frac{\pi}{2} + r_b\right) + 2 r_c (h + c - r_b)",
        ],
    },
    "mechanical/Y-5203": {
        "group": "deep-drawing",
        "slug": "y-5203-deep-drawing-force",
        "featured_case": "Y-5203-V1",
        "guidance": (
            "Use this to choose a press for the first draw and to see whether the cup can be drawn in one "
            "step at all. Add the holding force if the press has only one slide."
        ),
        "formulas_latex": [
            r"F = \pi D_p t \sigma_b \left(\frac{D_b}{D_p} - C\right)",
            r"F_{max} = \pi (D_p + t) t \sigma_b, \quad u = \frac{F}{F_{max}}",
            r"\beta = \frac{D_b}{D_p}, \quad r = 1 - \frac{D_p}{D_b}, \quad t_r = \frac{t}{D_b}",
            r"W = (F + F_h) h",
        ],
    },
    "mechanical/Y-5204": {
        "group": "deep-drawing",
        "slug": "y-5204-blank-holder-force",
        "featured_case": "Y-5204-V1",
        "guidance": (
            "Use this as the first setting of the die cushion. Start there, go up when the rim wrinkles "
            "and down when the bottom tears off."
        ),
        "formulas_latex": [
            r"F_h = c Y \pi (D_b^2 - d_h^2), \quad d_h = D_p + 2.2 t + 2 R_d",
            r"p_h = \frac{F_h}{A_h}, \quad A_h = \frac{\pi}{4} (D_b^2 - d_h^2)",
            r"g = \frac{D_b - D_p}{t} \ge 5",
            r"F_3 = \frac{F}{3}",
        ],
    },
    "mechanical/Y-5206": {
        "group": "deep-drawing",
        "slug": "y-5206-number-of-draws",
        "featured_case": "Y-5206-V1",
        "guidance": (
            "Use this to plan the steps of a deep cup. If the reserve is close to 1, add a draw or "
            "anneal; a tool that works at its limit tears with every change of sheet."
        ),
        "formulas_latex": [
            r"m = \frac{d}{D}",
            r"m_1 m_2 \cdots m_n \le m",
            r"k = \left(\frac{m}{m_1 \cdots m_n}\right)^{1/n}",
            r"d_i = k m_i d_{i-1}, \quad d_0 = D",
        ],
    },
    "mechanical/Y-5207": {
        "group": "deep-drawing",
        "slug": "y-5207-draw-die-clearance-radii",
        "featured_case": "Y-5207-V1",
        "guidance": (
            "Use this for the first layout of punch and die. If the wall must be smooth and exact, plan "
            "an extra sizing step with a clearance of one thickness."
        ),
        "formulas_latex": [
            r"z = c_z t, \quad c_z = 1.0 \ldots 1.2",
            r"D_d = D_p + 2 z",
            r"R_d = c_d t, \quad c_d = 5 \ldots 10",
            r"R_p = 0.7 R_d \ldots R_d",
        ],
    },
    "mechanical/Y-5208": {
        "group": "deep-drawing",
        "slug": "y-5208-ironing-wall-reduction",
        "featured_case": "Y-5208-V1",
        "guidance": (
            "Use this for cans, shells and cylinders with a wall thinner than the bottom. A rough punch "
            "and a smooth die lower the stress in the wall, which allows more reduction in one pass."
        ),
        "formulas_latex": [
            r"B = \frac{\mu_d - \mu_p}{\tan \alpha}",
            r"\sigma_w = \frac{2}{\sqrt{3}} \sigma_m \frac{1 + B}{B} \left(1 - \left(\frac{t_1}{t_0}\right)^B\right)",
            r"F_w = \sigma_w \pi (d_p + t_1) t_1",
            r"F_p = F_w + \mu_p \int p\, dA",
        ],
    },
    "mechanical/Y-5209": {
        "group": "deep-drawing",
        "slug": "y-5209-r-value-earing",
        "featured_case": "Y-5209-V1",
        "guidance": (
            "Use this to compare coils for deep drawing. A high mean value allows a larger draw ratio, "
            "and a planar value near zero saves trim allowance."
        ),
        "formulas_latex": [
            r"r_m = \frac{r_0 + 2 r_{45} + r_{90}}{4}",
            r"\Delta r = \frac{r_0 + r_{90} - 2 r_{45}}{2}",
            r"r = \frac{\varepsilon_w}{\varepsilon_t}",
        ],
    },
    "mechanical/Y-5210": {
        "group": "deep-drawing",
        "slug": "y-5210-drawing-work-press-power",
        "featured_case": "Y-5210-V1",
        "guidance": (
            "Use this to choose a press for deep parts: they need little force but much work. Take the "
            "curve from a simulation, a load cell or from the largest force of mechanical/Y-5203 with an "
            "assumed shape."
        ),
        "formulas_latex": [
            r"W_f = \sum \frac{F_i + F_{i+1}}{2} (h_{i+1} - h_i)",
            r"W = W_f + F_h h",
            r"C = \frac{W_f}{F_{max} h}",
            r"P = \frac{W n_s}{60000 \eta}",
        ],
    },
    "mechanical/Y-5301": {
        "group": "deep-drawing",
        "slug": "y-5301-hole-flanging-pilot-hole",
        "featured_case": "Y-5301-V1",
        "guidance": (
            "Use this for collars that take a thread, a tube or a bearing. Flange against the punching "
            "direction, so that the burr lies on the inside where the stretch is smaller."
        ),
        "formulas_latex": [
            r"d_0 = D - 2 (H - r - t) - (\pi - 2) \left(r + \frac{t}{2}\right)",
            r"k = \frac{d_0}{D}, \quad e = \frac{1}{k} - 1, \quad \varepsilon = \ln \frac{1}{k}",
            r"t_1 = t \sqrt{k}",
        ],
    },
    "mechanical/Y-5302": {
        "group": "deep-drawing",
        "slug": "y-5302-hole-flanging-force",
        "featured_case": "Y-5302-V1",
        "guidance": (
            "Use this to choose a press for collars and extruded holes. A pointed or ball punch spreads "
            "the work over a longer stroke and lowers the force."
        ),
        "formulas_latex": [
            r"\varepsilon(r) = \ln\frac{d_1}{2 r},\; \varepsilon_0 = \ln\frac{d_1}{d_0}",
            r"W = (1 + f)\, 2 \pi t \int_{d_0/2}^{d_1/2} \frac{K \varepsilon^{n+1}}{n+1}\, r \, dr",
            r"F_m = \frac{W}{s},\; F_x = k F_m",
            r"t_e = t \sqrt{\frac{d_0}{d_1}}",
        ],
    },
    "mechanical/Y-5303": {
        "group": "deep-drawing",
        "slug": "y-5303-sheet-bulging-pressure",
        "featured_case": "Y-5303-V1",
        "guidance": (
            "Use this for beads, dimples and domes formed without drawing sheet in, and to read a stress "
            "and strain pair from a bulge test."
        ),
        "formulas_latex": [
            r"R = \frac{a^2 + h^2}{2 h}",
            r"\varepsilon = 2 \ln\left(1 + \frac{h^2}{a^2}\right),\; t = t_0 e^{-\varepsilon}",
            r"p = \frac{2 K \varepsilon^n t}{R},\; F = \pi a^2 p",
            r"h_x = a \sqrt{e^{\varepsilon_x / 2} - 1}",
        ],
    },
    "mechanical/Y-5304": {
        "group": "deep-drawing",
        "slug": "y-5304-shear-spinning-sine-law",
        "featured_case": "Y-5304-V1",
        "guidance": (
            "Use this for cones spun in one go against a mandrel. A thinner cone than one pass allows "
            "needs a cone as preform; the first angle tells its shape."
        ),
        "formulas_latex": [
            r"t_1 = t_0 \frac{\sin \alpha}{\sin \alpha_0}",
            r"r = 1 - \frac{t_1}{t_0}",
            r"N = \left\lceil \frac{\ln(t_1/t_0)}{\ln(1 - r_x)} \right\rceil",
            r"\sin \alpha_1 = \sin \alpha_0 \left(\frac{t_1}{t_0}\right)^{1/N}",
        ],
    },
    "mechanical/Y-5305": {
        "group": "deep-drawing",
        "slug": "y-5305-shear-spinning-force",
        "featured_case": "Y-5305-V1",
        "guidance": (
            "Use this to check the spindle power for shear spinning a cone. For the wall thickness and "
            "the number of passes use mechanical/Y-5304."
        ),
        "formulas_latex": [
            r"t = t_0 \sin\alpha,\; \varepsilon = \frac{\cot\alpha}{\sqrt{3}}",
            r"F_t = (1 + k_f) \sigma_f \varepsilon t f = (1 + k_f) \frac{\sigma_f t_0 f \cos\alpha}{\sqrt{3}}",
            r"P = F_t \pi d n",
        ],
    },
    "mechanical/Y-5306": {
        "group": "plate-rolling-tube-bending",
        "slug": "y-5306-tube-hydroforming-pressure",
        "featured_case": "Y-5306-V1",
        "guidance": (
            "Use this to size the pressure of a hydroforming press: the yield pressure starts the "
            "process, the corner pressure ends it. The corner sets the top pressure, so ask the designer "
            "for the largest radius that the part allows."
        ),
        "formulas_latex": [
            r"p_y = \frac{2 t \sigma_y}{D - t},\; p_b = \frac{2 t \sigma_u}{D - t}",
            r"p_c = \frac{2}{\sqrt{3}} \sigma_c \ln \frac{r_c}{r_c - t_c}",
            r"\varepsilon_h = \frac{U}{\pi D} - 1",
        ],
    },
    "mechanical/Y-5308": {
        "group": "plate-rolling-tube-bending",
        "slug": "y-5308-hydroforming-axial-closing-force",
        "featured_case": "Y-5308-V1",
        "guidance": (
            "Use this with the highest pressure of mechanical/Y-5306 to choose press and axial cylinders. "
            "The closing force is mostly far larger than any other force in the process."
        ),
        "formulas_latex": [
            r"F_s = p \frac{\pi (D - 2 t)^2}{4}",
            r"F_r = \mu p \pi (D - 2 t) l_g",
            r"F_w = \sigma_a \pi (D - t) t",
            r"F_a = F_s + F_r + F_w,\; F_c = S p L w",
        ],
    },
    "mechanical/Y-5309": {
        "group": "sheet-bending",
        "slug": "y-5309-stretch-forming-springback",
        "featured_case": "Y-5309-V1",
        "guidance": (
            "Use this for skins, frames and profiles pulled over a block. A few per cent of stretch make "
            "the stress nearly even through the thickness, so that very little springback is left."
        ),
        "formulas_latex": [
            r"\varepsilon(y) = \varepsilon_m + \frac{y}{R + t/2},\; \sigma = K \varepsilon^n",
            r"F_0 = w \int \sigma\, dy,\; M = w \int \sigma y\, dy",
            r"F_g = F_0 e^{\mu \varphi}",
            r"\frac{1}{R_f'} = \frac{1}{R'} - \frac{12 M}{E w t^3}",
        ],
    },
    "mechanical/Y-5401": {
        "group": "sheet-strain-limits",
        "slug": "y-5401-forming-limit-flc0",
        "featured_case": "Y-5401-V1",
        "guidance": (
            "Use this to judge circle grid measurements in a tryout when the mill gives no curve. Keep "
            "about 10 points of strain in reserve for changes between coils."
        ),
        "formulas_latex": [
            r"\mathrm{FLC}_0 = \ln \left(1 + \frac{23.3 + 14.13 t}{21} n\right)",
            r"e_0 = e^{\mathrm{FLC}_0} - 1",
            r"m = e_0 - e_1",
        ],
    },
    "mechanical/Y-5402": {
        "group": "sheet-strain-limits",
        "slug": "y-5402-sheet-necking-strain",
        "featured_case": "Y-5402-V1",
        "guidance": (
            "Use this to see how the strain path changes the limit of a sheet. In plane strain the limit "
            "is smallest and equal to the hardening exponent, which is why parts split along flat, wide "
            "walls."
        ),
        "formulas_latex": [
            r"\alpha = \frac{2 \beta + 1}{2 + \beta}",
            r"\varepsilon_{1d} = \frac{2 n (2 - \alpha)(1 - \alpha + \alpha^2)}{(1 + \alpha)(4 - 7 \alpha + 4 \alpha^2)}",
            r"\varepsilon_d = 2 \varepsilon_{1d} \sqrt{\frac{1 + \beta + \beta^2}{3}}",
            r"\varepsilon_{1l} = \frac{n}{1 + \beta}, \quad \beta \le 0",
        ],
    },
    "mechanical/Y-5403": {
        "group": "sheet-strain-limits",
        "slug": "y-5403-true-engineering-strain-thickness",
        "featured_case": "Y-5403-V1",
        "guidance": (
            "Use this to turn circle grid readings or tensile test data into true strains and to find the "
            "thickness left in a formed part."
        ),
        "formulas_latex": [
            r"\varepsilon = \ln (1 + e)",
            r"\varepsilon_1 + \varepsilon_2 + \varepsilon_3 = 0",
            r"t_1 = t e^{\varepsilon_3}, \quad r_t = 1 - e^{\varepsilon_3}",
            r"\varepsilon_v = \frac{2}{\sqrt{3}} \sqrt{\varepsilon_1^2 + \varepsilon_1 \varepsilon_2 + \varepsilon_2^2}",
            r"\sigma = s (1 + e_1)",
        ],
    },
    "mechanical/Y-5404": {
        "group": "sheet-strain-limits",
        "slug": "y-5404-flow-curve-n-k",
        "featured_case": "Y-5404-V1",
        "guidance": (
            "Use this to get n and K for the forming calculations when only a stress-strain curve is at "
            "hand. Read six or more points spread evenly between a few percent and the greatest load."
        ),
        "formulas_latex": [
            r"\sigma = K \varepsilon^n, \quad \ln \sigma = \ln K + n \ln \varepsilon",
            r"\varepsilon = \ln (1 + e), \quad \sigma = s (1 + e)",
            r"A_g = e^n - 1, \quad \sigma_b = K \left(\frac{n}{e}\right)^n",
        ],
    },
    "mechanical/Y-5405": {
        "group": "sheet-strain-limits",
        "slug": "y-5405-hill-48-yield",
        "featured_case": "Y-5405-V1",
        "guidance": (
            "Use this for steel sheet when a tensile test in three directions is at hand. Compare the "
            "predicted yield stress at 90° with the test: a large difference means that the function does "
            "not fit the sheet."
        ),
        "formulas_latex": [
            r"H = \frac{r_0}{1 + r_0},\; G = \frac{1}{1 + r_0},\; F = \frac{H}{r_{90}}",
            r"N = \frac{(F + G)(1 + 2 r_{45})}{2}",
            r"\sigma_e^2 = (G + H) \sigma_x^2 - 2 H \sigma_x \sigma_y + (F + H) \sigma_y^2 + 2 N \tau_{xy}^2",
            r"r_\theta = \frac{H + (2 N - F - G - 4 H) \sin^2\theta \cos^2\theta}{F \sin^2\theta + G \cos^2\theta}",
            r"\sigma_b = \frac{\sigma_0}{\sqrt{F + G}}",
        ],
    },
    "mechanical/Y-5501": {
        "group": "plate-rolling-tube-bending",
        "slug": "y-5501-three-roll-setting-radius",
        "featured_case": "Y-5501-V1",
        "guidance": (
            "Use this for the first setting of a plate roll and to see how far a plate opens after "
            "rolling. Approach the radius in several passes and check it with a template."
        ),
        "formulas_latex": [
            r"w = \frac{D_s}{2} + R_1 + t - \sqrt{\left(R_1 + t + \frac{D_s}{2}\right)^2 - \left(\frac{L}{2}\right)^2}",
            r"\sin \theta = \frac{L}{2 (R_1 + t + D_s/2)}",
            r"\frac{1}{\rho_f} = \frac{1}{\rho_1} - \frac{1}{R_e} \left(1.5 - 0.5 \left(\frac{\rho_1}{R_e}\right)^2\right), \quad \rho = R + \frac{t}{2}",
            r"R_e = \frac{E t}{2 Y}",
        ],
    },
    "mechanical/Y-5502": {
        "group": "plate-rolling-tube-bending",
        "slug": "y-5502-three-roll-force-power",
        "featured_case": "Y-5502-V1",
        "guidance": (
            "Use this to see whether a plate roll can take a plate of given width and thickness. Compare "
            "the top roll load with the rating of the machine at its smallest radius, because the load "
            "grows as the radius shrinks."
        ),
        "formulas_latex": [
            r"M = k_w \sigma_f \frac{b t^2}{4}",
            r"\sin \theta = \frac{L}{2 (R_1 + t + D_s/2)}",
            r"N = \frac{M}{(R_1 + t/2) \sin \theta}, \quad F = 2 N \cos \theta",
            r"T = \frac{M}{R_1 + t/2} + \mu_b (F + 2 N), \quad P = \frac{T v}{\eta}",
        ],
    },
    "mechanical/Y-5504": {
        "group": "plate-rolling-tube-bending",
        "slug": "y-5504-rolled-plate-flat-ends",
        "featured_case": "Y-5504-V1",
        "guidance": (
            "Use this to order plate for shells and to decide between pre-bending and cutting off the "
            "ends. The seam peak is what a template laid over the weld would show."
        ),
        "formulas_latex": [
            r"L_0 = \pi (D_i + t) - g",
            r"l_f = \frac{a}{2}",
            r"L_c = L_0 + 2 l_f",
            r"e_p = \sqrt{R^2 + l_f^2} - R,\; R = \frac{D_i}{2} + t",
            r"\psi = 2 \arctan \frac{l_f}{R}",
        ],
    },
    "mechanical/Y-5505": {
        "group": "plate-rolling-tube-bending",
        "slug": "y-5505-tube-bend-wall-thinning",
        "featured_case": "Y-5505-V1",
        "guidance": (
            "Use this to choose the wall of a tube that is bent and then carries pressure. For bends "
            "below two diameters ask the bender for measured values and order the next standard wall."
        ),
        "formulas_latex": [
            r"t_o = t \frac{R - c}{R + D/2}",
            r"t_i = t \frac{R - c}{R - D/2}",
            r"e_o = \frac{D/2 + c}{R - c}",
            r"t_{ord} = t_{req} \frac{R + D/2}{R - c}",
        ],
    },
    "mechanical/Y-5506": {
        "group": "plate-rolling-tube-bending",
        "slug": "y-5506-tube-bending-torque",
        "featured_case": "Y-5506-V1",
        "guidance": (
            "Use this to check whether a tube bender has enough torque for a tube. Without n and K the "
            "yield strength alone is used, which is too low for soft steel and stainless tubes: add a "
            "quarter or enter the flow curve."
        ),
        "formulas_latex": [
            r"Z = \frac{D^3 - (D - 2 t)^3}{6}",
            r"M = Z \sigma_m",
            r"\sigma_m Z = \int K \left(\frac{y}{R}\right)^n y \, dA \ge Y Z",
            r"T = M + \mu P \left(R + \frac{D}{2}\right)",
        ],
    },
    "mechanical/Y-5507": {
        "group": "plate-rolling-tube-bending",
        "slug": "y-5507-tube-bend-springback",
        "featured_case": "Y-5507-V1",
        "guidance": (
            "Use this for a first setting of the overbend. The springback grows with the radius and the "
            "strength and falls with the elastic modulus, so stainless steel and titanium need far more "
            "than mild steel."
        ),
        "formulas_latex": [
            r"\sigma(y) = \frac{E y}{R} \text{ up to } \sigma_y,\; \text{then } \sigma_y + E_t \left(\frac{y}{R} - \frac{\sigma_y}{E}\right)",
            r"M = \int \sigma(y)\, y \, dA",
            r"\frac{1}{R_1} = \frac{1}{R} - \frac{M}{E I}",
            r"\theta_t = \theta \frac{R_1}{R},\; \Delta\theta = \theta_t - \theta",
        ],
    },
    "mechanical/Y-5508": {
        "group": "plate-rolling-tube-bending",
        "slug": "y-5508-tube-cut-length",
        "featured_case": "Y-5508-V1",
        "guidance": (
            "Use this for cut lists of handrails, hydraulic lines and frames. Mark the starts of the "
            "bends from the same end that rests against the stop of the bender."
        ),
        "formulas_latex": [
            r"L = \sum s_i + (1 - s) \sum R_i \theta_i",
            r"s_i = A_i - T_{i-1} - T_i, \quad T_i = R_i \tan \frac{\theta_i}{2}",
        ],
    },
    "mechanical/Y-5509": {
        "group": "plate-rolling-tube-bending",
        "slug": "y-5509-section-rolling-force",
        "featured_case": "Y-5509-V1",
        "guidance": (
            "Use this to see whether a ring roller can bend a section. Take plastic modulus and inertia "
            "about the axis of the bend: for a beam rolled the easy way that is the weak axis."
        ),
        "formulas_latex": [
            r"M = k_h \sigma_y Z",
            r"\frac{1}{R_l} = \frac{1}{R} + \frac{M}{E I}",
            r"s = R_l - \sqrt{R_l^2 - \frac{L^2}{4}}",
            r"F = \frac{4 M}{L} \sqrt{1 - \left(\frac{L}{2 R_l}\right)^2},\; F_o = \frac{2 M}{L}",
            r"P = \frac{M v}{R_l \eta}",
        ],
    },
    "mechanical/Y-5510": {
        "group": "sheet-bending",
        "slug": "y-5510-roll-forming-passes",
        "featured_case": "Y-5510-V1",
        "guidance": (
            "Use this for a first count of stands for a simple angle, channel or hat section. Fold a wide "
            "section from the middle outwards and take the leg that climbs highest."
        ),
        "formulas_latex": [
            r"H = a \sin\theta \;(\theta \le 90^\circ),\; a (2 - \sin\theta) \;(\theta > 90^\circ)",
            r"L = \frac{H}{\tan\varphi},\; N_x = \left\lceil \frac{L}{d} \right\rceil",
            r"\Delta\theta = \frac{\theta}{N}",
            r"\varepsilon_e = \sqrt{1 + \left(\frac{a \Delta\theta}{d}\right)^2} - 1",
        ],
    },
    "mechanical/Y-5511": {
        "group": "sheet-bending",
        "slug": "y-5511-roller-levelling-depth",
        "featured_case": "Y-5511-V1",
        "guidance": (
            "Use this for the entry rolls of a leveller. About 70 to 80 % of the thickness should yield "
            "in the first bends to wipe out coil set and waves; then fade the depth to nothing."
        ),
        "formulas_latex": [
            r"\rho_y = \frac{E t}{2 (1 - \nu^2) \sigma_y}",
            r"s = 1 - \frac{\rho}{\rho_y},\; \frac{1}{\rho} = \frac{6 \delta}{T^2}",
            r"M = \frac{\sigma_y b t^2}{4} \left(1 - \frac{(1 - s)^2}{3}\right)",
            r"F = \frac{4 M}{T}",
        ],
    },
    "mechanical/Y-6001": {
        "group": "forging",
        "slug": "y-6001-upsetting-force-work",
        "featured_case": "Y-6001-V1",
        "guidance": (
            "Use this to choose a press for upsetting or the first stage of a forging. The force rises "
            "steeply near the end of the stroke, so check the lowest height the press has to reach."
        ),
        "formulas_latex": [
            r"F = k_f \sigma_f A_1, \quad \sigma_f = K \varepsilon^n",
            r"k_f = 1 + \frac{0.4 \mu D_1}{h_1}",
            r"A_1 h_1 = A_0 h_0, \quad \varepsilon = \ln \frac{h_0}{h_1}",
            r"W = \int_{h_1}^{h_0} F \, dh",
        ],
    },
    "mechanical/Y-6002": {
        "group": "forging",
        "slug": "y-6002-plane-strain-forging-pressure",
        "featured_case": "Y-6002-V1",
        "guidance": (
            "Use this to see how friction and a thin section drive the pressure up, for example in the "
            "flash of a die or in flattening a bar. Halve the friction to see what better lubrication "
            "brings."
        ),
        "formulas_latex": [
            r"Y' = \frac{2 \sigma_f}{\sqrt{3}}",
            r"p = Y' \exp \frac{2 \mu (b/2 - x)}{h}, \quad \mu p < \frac{Y'}{2}",
            r"b_s = b - \frac{h}{\mu} \ln \frac{1}{2 \mu}",
            r"p = \frac{Y'}{2 \mu} + Y' \frac{b_s/2 - x}{h}, \quad x < \frac{b_s}{2}",
            r"F = p_m b l",
        ],
    },
    "mechanical/Y-6003": {
        "group": "forging",
        "slug": "y-6003-disc-forging-pressure",
        "featured_case": "Y-6003-V1",
        "guidance": (
            "Use this for thin discs, where the simple rule for upsetting no longer holds. If the peak "
            "pressure comes near the strength of the die steel, forge in two heats or make the disc "
            "thicker."
        ),
        "formulas_latex": [
            r"p = \sigma_f \exp \frac{2 \mu (D/2 - r)}{h}, \quad \mu p < \frac{\sigma_f}{\sqrt{3}}",
            r"D_s = D - \frac{h}{\mu} \ln \frac{1}{\sqrt{3} \mu}",
            r"p = \frac{\sigma_f}{\sqrt{3} \mu} + \frac{2 \sigma_f (D_s/2 - r)}{\sqrt{3} h}, \quad r < \frac{D_s}{2}",
            r"F = \int_0^{D/2} 2 \pi p r \, dr = p_m \frac{\pi D^2}{4}",
            r"p_a = \sigma_f \left(1 + \frac{\mu D}{3 h}\right)",
        ],
    },
    "mechanical/Y-6004": {
        "group": "forging",
        "slug": "y-6004-heading-stock-length",
        "featured_case": "Y-6004-V1",
        "guidance": (
            "Use this for bolts, rivets and pins with an upset head. If the ratio is too high, plan a "
            "cone as a first step, then the final head."
        ),
        "formulas_latex": [
            r"l_0 = \frac{V (1 + f)}{\pi d^2/4}",
            r"V = \frac{\pi D^2 H}{4}, \quad V = \frac{\pi H (D^2 + D d + d^2)}{12}, \quad V = \frac{\pi H (3 D^2/4 + H^2)}{6}",
            r"s = \frac{l_0}{d} \le s_{lim}",
            r"\varepsilon = \ln \frac{l_0}{H}",
        ],
    },
    "mechanical/Y-6005": {
        "group": "forging",
        "slug": "y-6005-die-forging-force",
        "featured_case": "Y-6005-V1",
        "guidance": (
            "Use this for a first choice of the press when a new forging is quoted. Take the flow stress "
            "for the real temperature and speed, because steel at 1000 °C is easily twice as strong as at "
            "1200 °C."
        ),
        "formulas_latex": [
            r"F = C \sigma_f (A + A_f)",
            r"C = 1.25 \ldots 2.5, \quad 5 \ldots 8, \quad 8 \ldots 12",
        ],
    },
    "mechanical/Y-6008": {
        "group": "forging",
        "slug": "y-6008-forging-stock-length",
        "featured_case": "Y-6008-V1",
        "guidance": (
            "Use this to order bar stock and to set the stop of the shear or saw for a forging. Add the "
            "plus tolerance of the forging to its mass, because a worn die makes heavier parts."
        ),
        "formulas_latex": [
            r"m_b = \frac{m_f + m_{fl} + m_s}{1 - s}",
            r"l_b = \frac{m_b}{\rho A}, \quad A = \frac{\pi d^2}{4} \text{ or } d^2",
            r"n = \left\lfloor \frac{L - e + k}{l_b + k} \right\rfloor",
        ],
    },
    "mechanical/Y-6009": {
        "group": "forging",
        "slug": "y-6009-forging-hammer-blows",
        "featured_case": "Y-6009-V1",
        "guidance": (
            "Use this to compare hammers or to see how many blows a preform needs. Take the work from "
            "mechanical/Y-6001 for each stage and give the stages with thin metal a higher rebound."
        ),
        "formulas_latex": [
            r"E = (m_r g + F_z) H = \frac{m_r v^2}{2}",
            r"\eta = \frac{m_a}{m_a + m_r} (1 - e^2)",
            r"v_a = \frac{m_r v (1 + e)}{m_a + m_r}",
            r"n = \left\lceil \frac{W}{\eta E} \right\rceil",
        ],
    },
    "mechanical/Y-6010": {
        "group": "forging",
        "slug": "y-6010-crank-press-load-check",
        "featured_case": "Y-6010-V1",
        "guidance": (
            "Use this before putting a drawing, extrusion or thick blanking die into a crank press: a "
            "1000 kN press may allow only a few hundred kilonewtons high above the bottom. Work comes "
            "from mechanical/Y-5210 or mechanical/Y-6001."
        ),
        "formulas_latex": [
            r"s = r (1 - \cos \varphi) + l - \sqrt{l^2 - r^2 \sin^2 \varphi},\; r = \frac{H}{2}",
            r"a(\varphi) = r \sin \varphi \left(1 + \frac{r \cos \varphi}{\sqrt{l^2 - r^2 \sin^2 \varphi}}\right)",
            r"M_n = F_n a(\varphi_n),\; F_a = \min\left(F_n, \frac{M_n}{a(\varphi)}\right)",
            r"W_a = \frac{J \omega^2}{2} \left(1 - (1 - d)^2\right)",
        ],
    },
    "mechanical/Y-6011": {
        "group": "forging",
        "slug": "y-6011-hot-flow-stress",
        "featured_case": "Y-6011-V1",
        "guidance": (
            "The source gives for steel 43CrNi at a strain of 0.6: Q = 368.1 kJ/mol, A = 2.619e15 1/s, α "
            "= 0.006598 1/MPa, n = 5.4, for 800 to 1050 °C and 0.01 to 10 1/s. Take the constants of your "
            "own steel from a test."
        ),
        "formulas_latex": [
            r"Z = \dot\varepsilon \, e^{Q/(R T)}",
            r"\sigma = \frac{1}{\alpha} \operatorname{arsinh}\left(\left(\frac{Z}{A}\right)^{1/n}\right)",
            r"m = \frac{\tanh(\alpha \sigma)}{n \alpha \sigma}",
            r"s_T = -\frac{m \sigma Q}{R T^2}",
        ],
    },
    "mechanical/Y-6101": {
        "group": "rolling-extrusion-drawing",
        "slug": "y-6101-rolling-bite-contact-length",
        "featured_case": "Y-6101-V1",
        "guidance": (
            "Use this first when a pass schedule is planned. If the piece is not drawn in, taper its "
            "front end or lower the draft of the first pass."
        ),
        "formulas_latex": [
            r"\Delta h = t_0 - t_1, \quad r = \frac{\Delta h}{t_0}, \quad \varepsilon = \ln \frac{t_0}{t_1}",
            r"\cos \alpha = 1 - \frac{\Delta h}{2 R}, \quad \mu_{min} = \tan \alpha",
            r"\Delta h_{max} = 2 R \left(1 - \frac{1}{\sqrt{1 + \mu^2}}\right) \approx \mu^2 R",
            r"L = \sqrt{R \Delta h}",
            r"s_f = \frac{v_1 - v_r}{v_r}",
        ],
    },
    "mechanical/Y-6102": {
        "group": "rolling-extrusion-drawing",
        "slug": "y-6102-rolling-force-torque-power",
        "featured_case": "Y-6102-V1",
        "guidance": (
            "Use this for the load on a mill stand and for the motor of a small rolling mill. Check the "
            "bite in mechanical/Y-6101 first, then spread the passes so that every stand carries a "
            "similar force."
        ),
        "formulas_latex": [
            r"F = k_p \sigma_m w L \left(1 + \frac{\mu L}{t_0 + t_1}\right)",
            r"\sigma_m = \frac{K \varepsilon^n}{1 + n}, \quad \varepsilon = \ln \frac{t_0}{t_1}",
            r"L = \sqrt{R (t_0 - t_1)}",
            r"T = \lambda F L, \quad P = 4 \pi N T",
        ],
    },
    "mechanical/Y-6103": {
        "group": "rolling-extrusion-drawing",
        "slug": "y-6103-hot-rolling-force-sims",
        "featured_case": "Y-6103-V1",
        "guidance": (
            "Take the flow stress at the temperature and strain rate of the pass, for example from "
            "mechanical/Y-6011. The torque is for both rolls and leaves out friction in the bearings."
        ),
        "formulas_latex": [
            r"R' = R \left(1 + \frac{16 (1 - \nu^2) F}{\pi E w (h_1 - h_2)}\right)",
            r"2 k \arctan(k \varphi_n) = k \arctan(k \alpha) - \frac{\pi}{4} \ln\frac{h_1}{h_2}, \quad k = \sqrt{\frac{R'}{h_2}}",
            r"Q_p = \frac{\pi}{2} \sqrt{\frac{1 - r}{r}} \arctan\sqrt{\frac{r}{1 - r}} - \frac{\pi}{4} - k \sqrt{\frac{1 - r}{r}} \ln\frac{h_n}{\sqrt{h_1 h_2}}",
            r"F = \frac{2}{\sqrt{3}} \sigma_f w \sqrt{R' (h_1 - h_2)} \, Q_p",
            r"M = \frac{2}{\sqrt{3}} \sigma_f w R R' (\alpha - 2 \varphi_n)",
        ],
    },
    "mechanical/Y-6108": {
        "group": "rolling-extrusion-drawing",
        "slug": "y-6108-roll-bending-crown",
        "featured_case": "Y-6108-V1",
        "guidance": (
            "Use this to choose the crown of the rolls of a two-high mill or a calender. Grind the crown "
            "needed on the diameter; with hot rolls take off the heat bulge."
        ),
        "formulas_latex": [
            r"\delta_b = \frac{F b^2 (12 L - 7 b)}{384 E I}",
            r"\delta_s = \frac{F b}{8 k G A},\; k = \frac{6 (1 + \nu)}{7 + 6 \nu}",
            r"c_n = 2 \delta - \alpha_T \Delta T D",
            r"c_s = c_n - c_g",
        ],
    },
    "mechanical/Y-6201": {
        "group": "rolling-extrusion-drawing",
        "slug": "y-6201-extrusion-pressure-friction",
        "featured_case": "Y-6201-V1",
        "guidance": (
            "Use this to see how much of the ram force goes into friction and what a shorter billet or "
            "indirect extrusion would save. For the choice of a press use the higher value of "
            "mechanical/Y-6202."
        ),
        "formulas_latex": [
            r"R_e = \frac{A_0}{A_1}, \quad \varepsilon = \ln R_e, \quad p_i = \sigma_f \varepsilon",
            r"p_d = \sigma_f \frac{1 + B}{B} \left(R_e^B - 1\right), \quad B = \frac{\mu}{\tan \alpha}",
            r"\frac{d p}{d x} = \frac{4 \tau}{D_0}, \quad \tau = \min \left(\mu_c p;\ \frac{\sigma_f}{\sqrt{3}}\right)",
            r"F = p A_0, \quad v_1 = R_e v",
        ],
    },
    "mechanical/Y-6202": {
        "group": "rolling-extrusion-drawing",
        "slug": "y-6202-extrusion-force-johnson",
        "featured_case": "Y-6202-V1",
        "guidance": (
            "Use this to choose the press for a profile. The force is highest when the billet starts to "
            "move, so enter its full length after upsetting in the container."
        ),
        "formulas_latex": [
            r"p = k_x \sigma_m \left(\varepsilon_x + \frac{2 L}{D_0}\right)",
            r"\varepsilon_x = a + b \ln R_e, \quad \sigma_m = \frac{K (\ln R_e)^n}{1 + n}",
            r"k_x = 0.98 + 0.02 \left(\frac{C_x}{C_c}\right)^{2.25}, \quad C_c = 2 \sqrt{\pi A_1}",
            r"F = p \frac{\pi D_0^2}{4}, \quad P = F v",
        ],
    },
    "mechanical/Y-6203": {
        "group": "rolling-extrusion-drawing",
        "slug": "y-6203-cold-forward-extrusion",
        "featured_case": "Y-6203-V1",
        "guidance": (
            "Most tool steels stand 2000 to 2500 MPa on a punch, so a pressure near this calls for a "
            "softer billet or a second step. The best angle is often smaller than what a shop uses."
        ),
        "formulas_latex": [
            r"\varphi = 2 \ln\frac{D}{d}",
            r"F_i = A k_m \varphi, \quad F_d = F_i \frac{2 \mu_d}{\sin 2\alpha}",
            r"F_s = \tfrac{2}{3} \alpha A k_m",
            r"F_c = \pi D L \mu_c k_0",
            r"\sin^2(2 \alpha_b) = 6 \mu_d \varphi \cos(2 \alpha_b)",
        ],
    },
    "mechanical/Y-6204": {
        "group": "rolling-extrusion-drawing",
        "slug": "y-6204-backward-can-extrusion",
        "featured_case": "Y-6204-V1",
        "guidance": (
            "Use this to see whether the punch and the press can make a can in one stroke. The pressure "
            "is lowest at a middle reduction, so neither a very thick nor a very thin wall is easy."
        ),
        "formulas_latex": [
            r"r = \frac{d^2}{D^2},\; \varepsilon = \ln\frac{1}{1 - r}",
            r"p = \frac{\sigma_f \varepsilon}{\eta r}",
            r"F = p \frac{\pi d^2}{4}",
            r"H = s + \frac{h_0 - s}{1 - r}",
        ],
    },
    "mechanical/Y-6205": {
        "group": "rolling-extrusion-drawing",
        "slug": "y-6205-extrusion-press-yield",
        "featured_case": "Y-6205-V1",
        "guidance": (
            "Use this to choose the billet length for a wanted number of pieces and to see how much metal "
            "goes back to the furnace. A longer billet dilutes butt and end scrap but needs more "
            "pressure."
        ),
        "formulas_latex": [
            r"\lambda = \frac{\pi D_c^2}{4 n A}",
            r"L_u = L_b \left(\frac{D_b}{D_c}\right)^2",
            r"l_x = (L_u - l_b) \lambda",
            r"N = n \left\lfloor \frac{l_x - l_e + l_s}{l_p + l_s} \right\rfloor",
            r"F = p \frac{\pi D_c^2}{4}",
        ],
    },
    "mechanical/Y-6206": {
        "group": "rolling-extrusion-drawing",
        "slug": "y-6206-wire-drawing-force",
        "featured_case": "Y-6206-V1",
        "guidance": (
            "Use this for one die of a drawing bench or machine. Try several die angles: a small angle "
            "gives long contact and friction, a large angle gives redundant work, and between them lies "
            "the smallest force."
        ),
        "formulas_latex": [
            r"\sigma_d = \sigma_m \left(1 + \frac{\mu}{\tan \alpha}\right) \varphi \ln \frac{A_0}{A_1} + \sigma_b",
            r"\varphi = 0.88 + 0.12 \frac{D_m}{L_c}, \quad D_m = \frac{D_0 + D_1}{2}, \quad L_c = \frac{D_0 - D_1}{2 \sin \alpha}",
            r"\sigma_m = \frac{K \varepsilon^n}{1 + n}, \quad \sigma_1 = K \varepsilon^n",
            r"F = \sigma_d A_1, \quad P = F v, \quad \Delta T = \frac{\sigma_d - \sigma_b}{\rho c}",
        ],
    },
    "mechanical/Y-6207": {
        "group": "rolling-extrusion-drawing",
        "slug": "y-6207-wire-drawing-passes",
        "featured_case": "Y-6207-V1",
        "guidance": (
            "Use this for a first die schedule. Drawing machines have a fixed speed ratio between the "
            "capstans, so match the step to it, and take a little less in the last die for a good size."
        ),
        "formulas_latex": [
            r"\varepsilon_{max} = \frac{s (1 + n)}{1 + \mu / \tan \alpha}, \quad r_{max} = 1 - e^{-\varepsilon_{max}}",
            r"\varepsilon_t = 2 \ln \frac{D_0}{D_n}, \quad n_d = \left\lceil \frac{\varepsilon_t}{\varepsilon_p} \right\rceil",
            r"r_s = 1 - e^{-\varepsilon_t/n_d}, \quad D_i = D_0 \left(\frac{D_n}{D_0}\right)^{i/n_d}",
            r"q = e^{\varepsilon_t/n_d}",
        ],
    },
    "mechanical/Y-6209": {
        "group": "rolling-extrusion-drawing",
        "slug": "y-6209-tube-drawing-stress",
        "featured_case": "Y-6209-V1",
        "guidance": (
            "Use this to lay out drawing passes for tube. A moving mandrel lets the tube share the pull "
            "and allows the largest reductions; a floating plug allows long coils."
        ),
        "formulas_latex": [
            r"\sigma_d = \sigma' \frac{1 + B}{B} \left(1 - \left(\frac{A_1}{A_0}\right)^B\right)",
            r"B = \frac{\mu_d}{\tan \alpha},\; \sigma' = \sigma_m",
            r"B = \frac{\mu_d + \mu_p}{\tan \alpha - \tan \beta},\; \sigma' = \frac{2}{\sqrt{3}} \sigma_m",
            r"B = \frac{\mu_d - \mu_p}{\tan \alpha - \tan \beta}",
        ],
    },
    "mechanical/Y-6301": {
        "group": "powder-metallurgy",
        "slug": "y-6301-powder-compaction-press",
        "featured_case": "Y-6301-V1",
        "guidance": (
            "Use this to choose the press and the filling position for a sintered part. Read the pressure "
            "from the compressibility curve of the powder maker at the density you need."
        ),
        "formulas_latex": [
            r"F = p A, \quad A = \frac{\pi (D^2 - d^2)}{4}",
            r"F_p = F (1 + s)",
            r"h_f = h \frac{\rho_g}{\rho_a}",
            r"m = \rho_g A h",
        ],
    },
    "mechanical/Y-6302": {
        "group": "powder-metallurgy",
        "slug": "y-6302-heckel-compaction-curve",
        "featured_case": "Y-6302-V1",
        "guidance": (
            "Use this to turn two or three test compacts into a curve. Then size the press for a wanted "
            "green density with mechanical/Y-6301."
        ),
        "formulas_latex": [
            r"\ln\frac{1}{1 - \rho / \rho_s} = k_H p + A_H",
            r"p_y = \frac{1}{k_H}",
            r"\rho_p = \rho_s \left(1 - e^{-k_H p - A_H}\right)",
        ],
    },
    "mechanical/Y-6303": {
        "group": "powder-metallurgy",
        "slug": "y-6303-powder-wall-friction-pressure",
        "featured_case": "Y-6303-V1",
        "guidance": (
            "Use this to decide between pressing from one or both ends and to see how tall a bush can be. "
            "Lubricant in the powder or on the die wall lowers the friction and evens out the density."
        ),
        "formulas_latex": [
            r"p(x) = p_0 \exp \left(-\frac{4 \mu k x}{D - d}\right)",
            r"p_{min} = p(H) \text{ or } p(H/2)",
            r"F_w = (p_0 - p_{min}) A",
            r"H_{max} = \frac{(D - d) \ln (1/s_{min})}{4 \mu k}",
        ],
    },
    "mechanical/Y-6304": {
        "group": "powder-metallurgy",
        "slug": "y-6304-sintering-shrinkage-tool-size",
        "featured_case": "Y-6304-V1",
        "guidance": (
            "Use this for the first size of a die or mould for sintered metal, ceramics or injection "
            "moulded powder. For moulded powder enter the density of the part with its binder and the "
            "binder as loss of mass."
        ),
        "formulas_latex": [
            r"\frac{V_s}{V_g} = \frac{(1 - w) \rho_g}{\rho_s}",
            r"(1 - S)^2 (1 - a S) = \frac{V_s}{V_g}",
            r"z = \frac{1}{(1 - S)(1 + e)}, \quad l_d = z l_s",
            r"h_g = \frac{h_s}{1 - a S}",
        ],
    },
    "mechanical/Y-6305": {
        "group": "powder-metallurgy",
        "slug": "y-6305-powder-mixture-density-porosity",
        "featured_case": "Y-6305-V1",
        "guidance": (
            "Use this to judge a compact or a sintered part by its relative density instead of its "
            "density alone. Soak the part under vacuum if the open pores are fine."
        ),
        "formulas_latex": [
            r"\rho_t = \frac{\sum w_i}{\sum w_i/\rho_i}",
            r"D_r = \frac{\rho}{\rho_t}, \quad P = 1 - D_r",
            r"P_o = \frac{(m_w - m_d) \rho}{\rho_l m_d}, \quad P_c = P - P_o",
            r"\varphi_1 = \frac{w_1/\rho_1}{\sum w_i/\rho_i}",
        ],
    },
    "mechanical/Y-6306": {
        "group": "powder-metallurgy",
        "slug": "y-6306-oil-content-porosity",
        "featured_case": "Y-6306-V1",
        "guidance": (
            "Use this to check self-lubricating bearings. Weigh the part dry, soaked and, if the volume "
            "is hard to measure, hanging in water with the oil in it."
        ),
        "formulas_latex": [
            r"V = \frac{m_s - m_w}{\rho_w}",
            r"P_o = 100 \frac{m_s - m_d}{\rho_o V}",
            r"P_t = 100 \left(1 - \frac{m_d}{V \rho_s}\right)",
            r"P_c = P_t - P_o,\; S_o = 100 \frac{P_o}{P_t}",
        ],
    },
    "mechanical/Y-7001": {
        "group": "sand-casting",
        "slug": "y-7001-solidification-time-modulus",
        "featured_case": "Y-7001-V1",
        "guidance": (
            "Use this to compare sections of a casting: the one with the largest modulus freezes last and "
            "needs the riser. Take the mould constant from a trial in the own foundry."
        ),
        "formulas_latex": [
            r"M = \frac{V}{A}",
            r"t_s = B_u M^2",
            r"B_u = \frac{t_1}{M_1^2}",
        ],
    },
    "mechanical/Y-7002": {
        "group": "sand-casting",
        "slug": "y-7002-steel-casting-feeding-distance",
        "featured_case": "Y-7002-V1",
        "guidance": (
            "Use this to place risers and chills on steel plates, rings and bars. If the length to feed "
            "is longer than the result, add a riser or a chill or pad the section toward the riser."
        ),
        "formulas_latex": [
            r"f_0 = -4.29 \cdot 10^{-4} x^4 + 0.01741 x^3 - 0.2661 x^2 + 1.991 x + 1.97, \quad x = \frac{W}{T}",
            r"FD = f_0 C_t T",
            r"L_s = \sqrt{\left(\frac{D_R}{2} + FD\right)^2 - \frac{W^2}{4}} - \frac{D_R}{2}",
        ],
    },
    "mechanical/Y-7003": {
        "group": "sand-casting",
        "slug": "y-7003-steel-riser-size",
        "featured_case": "Y-7003-V1",
        "guidance": (
            "Use this after the casting has been divided into the parts that each riser feeds. The riser "
            "must also freeze later than the section, which Y-7005 checks with the modulus."
        ),
        "formulas_latex": [
            r"SF = \frac{L + W}{T}",
            r"q_V = \frac{V_R}{V_C} = 2.51 SF^{-0.74}",
            r"D_R = \left(\frac{4 V_R}{\pi h_r}\right)^{1/3}, \quad H_R = h_r D_R",
        ],
    },
    "mechanical/Y-7005": {
        "group": "sand-casting",
        "slug": "y-7005-riser-modulus-shrinkage-volume",
        "featured_case": "Y-7005-V1",
        "guidance": (
            "Use this for any metal when shrinkage and feed share are known. Chunky castings are governed "
            "by the metal needed, plates by the modulus."
        ),
        "formulas_latex": [
            r"M_R = \frac{D_R h_r}{4 h_r + j}",
            r"D_1 = k_M M_C \frac{4 h_r + j}{h_r}",
            r"V_R \ge \frac{\beta V_C}{\varepsilon_f - \beta}, \quad D_2 = \left(\frac{4 V_R}{\pi h_r}\right)^{1/3}",
        ],
    },
    "mechanical/Y-7006": {
        "group": "sand-casting",
        "slug": "y-7006-sprue-taper-pouring-speed",
        "featured_case": "Y-7006-V1",
        "guidance": (
            "Use this to shape a sprue that stays full and draws in no air. The foot is the choke of an "
            "unpressurised system."
        ),
        "formulas_latex": [
            r"Q = \frac{m}{\rho t}",
            r"v_t = c \sqrt{2 g h_b}, \quad v_f = c \sqrt{2 g (h_b + h_s)}",
            r"A = \frac{Q}{v}, \quad R_A = \sqrt{\frac{h_b + h_s}{h_b}}",
            r"Re = \frac{v_f D_f}{\nu}",
        ],
    },
    "mechanical/Y-7007": {
        "group": "sand-casting",
        "slug": "y-7007-choke-area-gating-ratio",
        "featured_case": "Y-7007-V1",
        "guidance": (
            "Use this to size sprue, runners and gates together. A ratio whose last number is the "
            "smallest gives a pressurised system, a ratio that grows toward the gates a calm one."
        ),
        "formulas_latex": [
            r"\frac{1}{\sqrt{H_e}} = \frac{1 - p/c_h}{\sqrt{H}} + \frac{2 (\sqrt{H} - \sqrt{H - p})}{c_h}",
            r"A_c = \frac{m}{\rho t c \sqrt{2 g H_e}}",
            r"A_i = A_c \frac{r_i}{\min(r_s, r_r, r_g)}",
        ],
    },
    "mechanical/Y-7009": {
        "group": "sand-casting",
        "slug": "y-7009-cope-lifting-force-weights",
        "featured_case": "Y-7009-V1",
        "guidance": (
            "Use this before pouring any mould with a large flat top. Set the weights before the first "
            "metal is poured and leave them until the casting has a solid shell."
        ),
        "formulas_latex": [
            r"p = \rho g h, \quad F = k_d p A + F_k",
            r"m_w = \max\left(0, \frac{S F}{g} - m_k\right)",
        ],
    },
    "mechanical/Y-7010": {
        "group": "sand-casting",
        "slug": "y-7010-core-buoyancy-chaplets",
        "featured_case": "Y-7010-V1",
        "guidance": (
            "Use this for long or heavy cores in iron and steel castings. The net lift also acts on the "
            "cope, so carry it on to Y-7009."
        ),
        "formulas_latex": [
            r"F_b = \rho g V_i, \quad F_k = F_b - \rho_k g V_k",
            r"F_r = \max(0, F_k - p_a A_p), \quad n = \left\lceil \frac{F_r}{F_1} \right\rceil",
        ],
    },
    "mechanical/Y-7011": {
        "group": "sand-casting",
        "slug": "y-7011-pattern-size-shrinkage-allowance",
        "featured_case": "Y-7011-V1",
        "guidance": (
            "Use this when a pattern or core box is drawn from the finished part. Measure the first "
            "casting and correct the contraction for the next pattern of the same kind."
        ),
        "formulas_latex": [
            r"L_c = L \pm n z",
            r"L_p = f L_c, \quad f = (1 + s)(1 + s_2) \text{ or } \frac{1}{(1 - s)(1 - s_2)}",
            r"L_w = L_p \pm 2 h \tan \varphi",
        ],
    },
    "mechanical/Y-7012": {
        "group": "sand-casting",
        "slug": "y-7012-casting-yield-charge",
        "featured_case": "Y-7012-V1",
        "guidance": (
            "Use this to plan a heat and to compare gating variants. A few percent more yield often save "
            "more than a cheaper charge."
        ),
        "formulas_latex": [
            r"m_m = n m_c + m_r + m_g, \quad Y_c = \frac{n m_c}{m_m}",
            r"n_m = \left\lceil \frac{N}{n (1 - a)} \right\rceil",
            r"m_s = \frac{n_m m_m}{1 - q}, \quad m_e = \frac{m_s}{1 - l}",
            r"c = \frac{\sum x_i c_i y_i}{1 - l}, \quad p = \sum x_i p_i",
        ],
    },
    "mechanical/Y-7013": {
        "group": "sand-casting",
        "slug": "y-7013-centrifugal-casting-speed",
        "featured_case": "Y-7013-V1",
        "guidance": (
            "Use this to set the speed of a pipe, bush or ring casting machine. Too little speed lets the "
            "metal slip, too much tears the first thin shell."
        ),
        "formulas_latex": [
            r"\omega = \sqrt{\frac{G g}{r}}, \quad N = \frac{60 \omega}{2 \pi}",
            r"p = \frac{\rho \omega^2 (D_o^2 - D_i^2)}{8}",
            r"D_t^2 = D_i^2 + \frac{8 g L}{\omega^2}",
        ],
    },
    "mechanical/Y-7014": {
        "group": "sand-casting",
        "slug": "y-7014-cast-iron-carbon-equivalent",
        "featured_case": "Y-7014-V1",
        "guidance": (
            "Use this to set a charge or to compare an analysis with the thermal cup on the shop floor. "
            "The cup reads the freezing point, so compare it with the second value, not with C + Si/3."
        ),
        "formulas_latex": [
            r"CE = C + \frac{Si}{3}",
            r"CE_L = C + 0.23\, Si - 0.03\, Mn + 0.32\, P + 0.64\, S + 0.02\, Ni + 0.06\, Cr",
            r"C_e = 4.23 - \frac{Si + P}{3.2},\; S_c = \frac{C}{C_e}",
        ],
    },
    "mechanical/Y-7101": {
        "group": "die-casting-injection-molding",
        "slug": "y-7101-die-casting-gate-area",
        "featured_case": "Y-7101-V1",
        "guidance": (
            "Use this at the start of the die design. Then check with the pressure-flow diagram whether "
            "the machine reaches the gate speed with this area."
        ),
        "formulas_latex": [
            r"A = \frac{V}{v_g t}",
            r"x = v_g t, \quad Q = \frac{V}{t}, \quad b_g = \frac{A}{s_g}",
        ],
    },
    "mechanical/Y-7102": {
        "group": "die-casting-injection-molding",
        "slug": "y-7102-thin-wall-fill-time",
        "featured_case": "Y-7102-V1",
        "guidance": (
            "Use this to judge misruns and cold shuts. The time grows with the wall thickness, so a wall "
            "of half the thickness must fill in half the time."
        ),
        "formulas_latex": [
            r"t_1 = \frac{\rho s c}{2 \alpha} \ln\frac{T_m - T_d}{T_f - T_d}",
            r"t_x = t_1 + \frac{\rho s f_s L_h}{2 \alpha (T_f - T_d)}",
            r"v_x = \frac{l}{t_x},\; l_x = v t_x",
        ],
    },
    "mechanical/Y-7103": {
        "group": "die-casting-injection-molding",
        "slug": "y-7103-mold-clamping-force",
        "featured_case": "Y-7103-V1",
        "guidance": (
            "Use this to choose the machine. The cavity pressure comes from a trial, a simulation or the "
            "maker of the material."
        ),
        "formulas_latex": [
            r"F_o = p (n A_c + A_r) + p A_s \tan \alpha",
            r"F_c = k F_o",
        ],
    },
    "mechanical/Y-7104": {
        "group": "die-casting-injection-molding",
        "slug": "y-7104-shot-sleeve-fill-speed",
        "featured_case": "Y-7104-V1",
        "guidance": (
            "Use this for the first setting of the slow phase on a cold chamber machine. Then change the "
            "speed in small steps and look at the porosity."
        ),
        "formulas_latex": [
            r"\varphi_f = \frac{4 V}{\pi D^2 L}",
            r"v_c = \int_{h_0}^{D} \sqrt{\frac{g b}{A}} \, dh",
            r"s = L (1 - \varphi_f)",
        ],
    },
    "mechanical/Y-7105": {
        "group": "die-casting-injection-molding",
        "slug": "y-7105-pq2-diagram-operating-point",
        "featured_case": "Y-7105-V1",
        "guidance": (
            "Use this to match gate, plunger and machine. If the gate speed is too low, a smaller plunger "
            "raises the pressure and a larger one the flow."
        ),
        "formulas_latex": [
            r"p_s = p_a \left(\frac{D_h}{D_p}\right)^2, \quad Q_m = k_v v_d \frac{\pi D_p^2}{4}",
            r"p = p_s \left(1 - \frac{Q^2}{Q_m^2}\right)",
            r"p = \frac{\rho}{2} \left(\frac{Q}{c_d A_g}\right)^2",
            r"A_o = \frac{Q_m}{c_d} \sqrt{\frac{\rho}{4 p_s}}",
        ],
    },
    "mechanical/Y-7106": {
        "group": "die-casting-injection-molding",
        "slug": "y-7106-die-heat-balance-cycle",
        "featured_case": "Y-7106-V1",
        "guidance": (
            "Use this to see whether the cooling allows the wanted cycle, and how much a longer channel "
            "or more spray would bring."
        ),
        "formulas_latex": [
            r"E = m (c (T_m - T_e) + h_l)",
            r"P_c = \alpha_w \pi d l (T_w - T_c)",
            r"t_m = \frac{E - E_s}{P_c + P_a}",
        ],
    },
    "mechanical/Y-7202": {
        "group": "die-casting-injection-molding",
        "slug": "y-7202-injection-mold-cooling-time",
        "featured_case": "Y-7202-V1",
        "guidance": (
            "Use this for the longest part of the moulding cycle. Half the wall thickness needs only a "
            "quarter of the time."
        ),
        "formulas_latex": [
            r"\Theta = \frac{T_e - T_w}{T_m - T_w}",
            r"t = \frac{s^2}{\pi^2 a} \ln \frac{C}{\Theta}, \quad C = \frac{4}{\pi} \text{ or } \frac{8}{\pi^2}",
            r"t = \frac{s^2}{4 \cdot 2.4048^2 a} \ln \frac{C}{\Theta}, \quad C = 1.602 \text{ or } 0.6917",
        ],
    },
    "mechanical/Y-7203": {
        "group": "die-casting-injection-molding",
        "slug": "y-7203-shot-size-residence-time",
        "featured_case": "Y-7203-V1",
        "guidance": (
            "Use this to see whether a mould suits the injection unit. A small shot in a large barrel "
            "overheats the plastic."
        ),
        "formulas_latex": [
            r"m_s = n m_p + m_r, \quad V_s = \frac{m_s}{\rho_m}",
            r"s = \frac{4 V_s}{\pi D^2 (1 - l_b)}, \quad s_d = s + s_c",
            r"t_r = \frac{m_b}{m_s} t_c",
        ],
    },
    "mechanical/Y-7204": {
        "group": "die-casting-injection-molding",
        "slug": "y-7204-melt-pressure-drop-runner",
        "featured_case": "Y-7204-V1",
        "guidance": (
            "Use this for each part of the way from the nozzle to the end of the cavity and add the "
            "pressures. Take the viscosity near the shear rate that comes out."
        ),
        "formulas_latex": [
            r"\gamma_w = \frac{3 n + 1}{4 n} \frac{32 Q}{\pi s^3}, \quad \Delta p = \frac{4 L \tau_w}{s}",
            r"\gamma_w = \frac{2 n + 1}{3 n} \frac{6 Q}{W s^2}, \quad \Delta p = \frac{2 L \tau_w}{s}",
            r"\tau_w = \eta_w \gamma_w, \quad \eta_w = \eta_r \left(\frac{\gamma_w}{\gamma_r}\right)^{n - 1}",
        ],
    },
    "mechanical/Y-7205": {
        "group": "die-casting-injection-molding",
        "slug": "y-7205-runner-balance-two-branches",
        "featured_case": "Y-7205-V1",
        "guidance": (
            "Use this when cavities lie at different distances from the sprue or have different volumes. "
            "Drill the shorter branches smaller at first and open them after the first shots."
        ),
        "formulas_latex": [
            r"\Delta p \sim \frac{L Q^n}{d^{m_d}}, \quad m_d = 3 n + 1",
            r"d_2 = d_1 \left(\frac{L_2}{L_1} q^n\right)^{1/m_d}",
            r"q_u = \left(\frac{L_1}{L_2}\right)^{1/n}",
        ],
    },
    "mechanical/Y-7207": {
        "group": "die-casting-injection-molding",
        "slug": "y-7207-mold-cooling-water-flow",
        "featured_case": "Y-7207-V1",
        "guidance": (
            "Use this to choose the temperature control unit and to see whether circuits may be put in "
            "series. A small rise keeps the mould even."
        ),
        "formulas_latex": [
            r"P = \frac{m_s \Delta h (1 - x_o)}{t_c}",
            r"Q = \frac{P}{\rho c_w \Delta T}",
            r"Re = \frac{4 Q}{\pi d \nu n}, \quad Q_t = \frac{4000 \pi d \nu n}{4}",
        ],
    },
    "mechanical/Y-7208": {
        "group": "die-casting-injection-molding",
        "slug": "y-7208-cavity-size-plastic-shrinkage",
        "featured_case": "Y-7208-V1",
        "guidance": (
            "Use this before steel is cut. If the tolerance is used up, agree a wider one or choose a "
            "plastic with less spread."
        ),
        "formulas_latex": [
            r"s_m = \frac{s_1 + s_2}{2}, \quad L_m = \frac{L}{1 - s_m}",
            r"L_1 = \left(L_m - \frac{T_m}{2}\right) (1 - s_2), \quad L_2 = \left(L_m + \frac{T_m}{2}\right) (1 - s_1)",
            r"\Delta L = L_m (s_2 - s_1) + T_m (1 - s_m)",
        ],
    },
    "mechanical/Y-7209": {
        "group": "die-casting-injection-molding",
        "slug": "y-7209-ejection-force-ejector-pins",
        "featured_case": "Y-7209-V1",
        "guidance": (
            "Use this to see how many pins a deep cup or sleeve needs and whether they would mark it. "
            "More draft helps more than more pins."
        ),
        "formulas_latex": [
            r"\sigma_t = \frac{E s}{1 - \nu}",
            r"F_g = 2 \pi \sigma_t t L \frac{\mu - \tan \varphi}{1 + \mu \tan \varphi}",
            r"p_c = \frac{2 \sigma_t t}{d (1 + \mu \tan \varphi)}, \quad \varphi_0 = \arctan \mu",
            r"F = F_g + p_v \frac{\pi d^2}{4}",
        ],
    },
    "mechanical/Y-7210": {
        "group": "die-casting-injection-molding",
        "slug": "y-7210-mold-support-plate-deflection",
        "featured_case": "Y-7210-V1",
        "guidance": (
            "Use this to keep the parting plane closed so no flash forms. The deflection allowed is less "
            "than the gap that the plastic or the metal can enter."
        ),
        "formulas_latex": [
            r"F = p A",
            r"f = \frac{F (8 L^3 - 4 L l_c^2 + l_c^3)}{384 E I}, \quad I = \frac{B h^3}{12}",
            r"\sigma_b = \frac{6}{B h^2} \frac{F}{4} \left(L - \frac{l_c}{2}\right), \quad h_n = h \left(\frac{f}{f_a}\right)^{1/3}",
        ],
    },
    "mechanical/Y-7301": {
        "group": "polymer-composite-forming",
        "slug": "y-7301-thermoforming-heating-time",
        "featured_case": "Y-7301-V1",
        "guidance": (
            "Use this for the first setting of the oven. Compare the lag with the forming window of the "
            "plastic; if it is too large, give the sheet time to even out."
        ),
        "formulas_latex": [
            r"\tau = \frac{\rho c t (T_f - T_0)}{n q}",
            r"\tau = \frac{\rho c t}{n \varepsilon_e \sigma} \left[\Phi(T_f) - \Phi(T_0)\right], \quad \Phi(T) = \frac{\ln \frac{T_h + T}{T_h - T} + 2 \arctan \frac{T}{T_h}}{4 T_h^3}",
            r"\Delta T_m = \frac{q_1 t}{2 \lambda} \text{ or } \frac{q_1 t}{4 \lambda}",
        ],
    },
    "mechanical/Y-7302": {
        "group": "polymer-composite-forming",
        "slug": "y-7302-thermoforming-draw-ratio-thickness",
        "featured_case": "Y-7302-V1",
        "guidance": (
            "Use this to choose the sheet for a new part and then check the thinnest corner on the first samples."
        ),
        "formulas_latex": [
            r"R_A = \frac{A}{A_0}, \quad t_m = \frac{t_0}{R_A}",
            r"A = L W + 2 H (L + W)",
            r"A = \frac{\pi D_b^2}{4} + \frac{\pi}{2} (D + D_b) \sqrt{H^2 + \frac{(D - D_b)^2}{4}}",
            r"A = \pi \left(\frac{D^2}{4} + H^2\right)",
        ],
    },
    "mechanical/Y-7303": {
        "group": "polymer-composite-forming",
        "slug": "y-7303-screw-extruder-output",
        "featured_case": "Y-7303-V1",
        "guidance": (
            "Use this to see how output reacts to speed, channel depth and die. A shallow screw is less "
            "sensitive to the pressure of the die."
        ),
        "formulas_latex": [
            r"Q = Q_d - Q_p, \quad Q_d = \frac{\pi^2 D^2 N h \sin \varphi \cos \varphi}{2}",
            r"Q_p = \frac{\pi D h^3 \sin^2 \varphi \, p}{12 \eta L}",
            r"Q = \frac{\pi d^4 p}{128 \eta l}",
            r"\gamma = \frac{\pi D N}{h}",
        ],
    },
    "mechanical/Y-7304": {
        "group": "polymer-composite-forming",
        "slug": "y-7304-blow-molding-parison-wall",
        "featured_case": "Y-7304-V1",
        "guidance": (
            "Use this to choose die and mandrel for a bottle or a canister. Program the gap along the "
            "length for bodies that are not cylindrical."
        ),
        "formulas_latex": [
            r"D_p = B_d D_d, \quad t_p = B_t t_d, \quad B = \frac{D_m}{D_p}",
            r"t (D_m - t) = t_p (D_p - t_p)",
            r"p = \frac{2 \sigma_m t}{D_m}",
        ],
    },
    "mechanical/Y-7305": {
        "group": "polymer-composite-forming",
        "slug": "y-7305-compression-molding-force-time",
        "featured_case": "Y-7305-V1",
        "guidance": (
            "Use this to see how strongly the last tenths of a millimetre control the force. Halving the "
            "thickness needs 32 times the force at the same speed."
        ),
        "formulas_latex": [
            r"F = \frac{3 \eta V^2 v}{2 \pi h^5}",
            r"t = \frac{3 \eta V^2}{8 \pi F} \left(\frac{1}{h_1^4} - \frac{1}{h_0^4}\right)",
            r"D = \sqrt{\frac{4 V}{\pi h_1}}, \quad p_m = \frac{4 F}{\pi D^2}, \quad p_{max} = 2 p_m",
        ],
    },
    "mechanical/Y-7306": {
        "group": "polymer-composite-forming",
        "slug": "y-7306-rubber-cure-time-equivalent",
        "featured_case": "Y-7306-V1",
        "guidance": (
            "Use this to carry a rheometer result to the press temperature or to judge the cure in the "
            "middle of a thick part."
        ),
        "formulas_latex": [
            r"k_r = \exp\left(\frac{E_a}{R} \left(\frac{1}{T_1} - \frac{1}{T_2}\right)\right), \quad t_2 = \frac{t_1}{k_r}",
            r"t_e = \sum t_i \exp\left(\frac{E_a}{R} \left(\frac{1}{T_1} - \frac{1}{T_i}\right)\right), \quad S = \frac{t_e}{t_1}",
        ],
    },
    "mechanical/Y-7307": {
        "group": "polymer-composite-forming",
        "slug": "y-7307-fibre-volume-laminate-thickness",
        "featured_case": "Y-7307-V1",
        "guidance": (
            "Use this to plan layers for a thickness and to order resin. Weighing the finished part gives "
            "the density and with it a quick check of the fibre share."
        ),
        "formulas_latex": [
            r"\varphi_f = \frac{n W_f}{\rho_f t_l}",
            r"\psi_f = \frac{\varphi_f \rho_f}{\rho_l}, \quad \rho_l = \varphi_f \rho_f + (1 - \varphi_f - v_v) \rho_r",
            r"m_r = (1 + w) A t_l (1 - \varphi_f - v_v) \rho_r",
        ],
    },
    "mechanical/Y-7308": {
        "group": "polymer-composite-forming",
        "slug": "y-7308-resin-transfer-fill-time",
        "featured_case": "Y-7308-V1",
        "guidance": (
            "Use this to choose the distance of the inlet lines. The time grows with the square of the "
            "distance, so a second line in the middle cuts it to a quarter."
        ),
        "formulas_latex": [
            r"t = \frac{\varepsilon_p \eta L^2}{2 K \Delta p}",
            r"t = \frac{\varepsilon_p \eta}{K \Delta p} \left(\frac{L^2}{2} \ln \frac{L}{r_0} - \frac{L^2 - r_0^2}{4}\right)",
            r"\varepsilon_p = 1 - V_f",
        ],
    },
    "mechanical/Y-7401": {
        "group": "additive-manufacturing",
        "slug": "y-7401-laser-powder-energy-density",
        "featured_case": "Y-7401-V1",
        "guidance": (
            "Use this to move a known set of parameters to another layer thickness or hatch. Keep power "
            "and speed near tested values."
        ),
        "formulas_latex": [
            r"E_v = \frac{P}{v h t}",
            r"E_a = \frac{P}{v h}, \quad E_l = \frac{P}{v}",
            r"B = n v h t, \quad x_m = \frac{\rho \Delta h}{E_v}",
        ],
    },
    "mechanical/Y-7402": {
        "group": "additive-manufacturing",
        "slug": "y-7402-powder-bed-build-time",
        "featured_case": "Y-7402-V1",
        "guidance": (
            "Use this for a quotation before the build is prepared. Turning a part flat lowers the number "
            "of layers but often needs more supports."
        ),
        "formulas_latex": [
            r"N = \left\lceil \frac{H}{t} \right\rceil, \quad T_r = N t_r",
            r"T_h = \frac{n_p (V_p + V_s) (1 + j)}{n_l v_h h t}",
            r"T_c = \frac{n_p n_c A_c}{n_l v_c t}",
            r"T = T_h + T_c + T_r + t_0",
        ],
    },
    "mechanical/Y-7403": {
        "group": "additive-manufacturing",
        "slug": "y-7403-additive-part-cost",
        "featured_case": "Y-7403-V1",
        "guidance": (
            "Use this to compare printing with machining or casting and to see what drives the cost. For "
            "metal it is nearly always the machine time."
        ),
        "formulas_latex": [
            r"k_h = \frac{K_m / a + K_a}{h_a}",
            r"K_1 = \frac{k_h T}{n (1 - f)}, \quad K_2 = \frac{m (1 + l) p_m}{1 - f}, \quad K_3 = \frac{P p_e T}{n (1 - f)}",
            r"K_4 = w \left(\frac{t_b}{n (1 - f)} + t_p\right), \quad K = K_1 + K_2 + K_3 + K_4 + K_x",
        ],
    },
    "mechanical/Y-7404": {
        "group": "additive-manufacturing",
        "slug": "y-7404-filament-printing-flow-time",
        "featured_case": "Y-7404-V1",
        "guidance": (
            "Use this to see whether a wide nozzle or a fast one is worth it: when the hot end limits the "
            "flow, only a stronger hot end makes the print faster."
        ),
        "formulas_latex": [
            r"A_b = (w - h) h + \frac{\pi h^2}{4}, \quad Q = A_b v",
            r"v_f = \frac{4 Q}{\pi d_f^2}",
            r"V = V_w + x V_i, \quad T = \frac{V}{Q} (1 + j)",
        ],
    },
    "mechanical/Y-7405": {
        "group": "additive-manufacturing",
        "slug": "y-7405-powder-use-support-waste",
        "featured_case": "Y-7405-V1",
        "guidance": (
            "Use this to order powder and to plan the mixing of new and used powder. The mean number of "
            "builds shows how old the stock becomes."
        ),
        "formulas_latex": [
            r"m_s = m_p + V_s x_s \rho_s",
            r"m_l = A H x_b \rho_s (1 + o)",
            r"m_v = l (m_l - m_s), \quad \eta_p = \frac{m_p}{m_s + m_v}",
            r"x_n = \frac{m_s + m_v}{m_l}, \quad n_m = \frac{1}{x_n}",
        ],
    },
    "mechanical/Y-8001": {
        "group": "heat-treatment-hardening",
        "slug": "y-8001-martensite-start-temperature",
        "featured_case": "Y-8001-V1",
        "guidance": (
            "Use this to choose the bath for martempering, to judge the risk of quench cracks and "
            "retained austenite, and to compare steels. In a carburised case use the carbon of the case."
        ),
        "formulas_latex": [
            r"M_{SH} = 561 - 474 C - 33 Mn - 17 Cr - 17 Ni - 21 Mo",
            r"M_{AL} = 539 - 423 C - 30.4 Mn - 12.1 Cr - 17.7 Ni - 7.5 Mo",
            r"M_{AP} = 512 - 453 C - 16.9 Ni + 15 Cr - 9.5 Mo + 217 C^2 - 71.5 C Mn - 67.6 C Cr",
            r"M_{GS} = \frac{1000 - 650 C - 70 Mn - 70 Cr - 35 Ni - 50 Mo - 32}{1.8}",
            r"M_s = \frac{1}{8} \sum M_i",
        ],
    },
    "mechanical/Y-8002": {
        "group": "heat-treatment-hardening",
        "slug": "y-8002-ac1-ac3-temperature",
        "featured_case": "Y-8002-V1",
        "guidance": (
            "Use this for a first furnace setting when no data sheet is at hand. The data sheet of the "
            "steel always goes first. A large difference between both Ac3 values shows how uncertain they "
            "are."
        ),
        "formulas_latex": [
            r"\begin{aligned} T_1 = {} & 741.9 - 29.1\, C - 14.0\, \mathrm{Mn} + 12.6\, \mathrm{Si} + 15.9\, \mathrm{Cr} \\ & - 16.8\, \mathrm{Ni} - 16.2\, \mathrm{Mo} + 45.2\, V + 36.3\, \mathrm{Cu} \end{aligned}",
            r"\begin{aligned} T_{\mathrm{3A}} = {} & 910 - 203 \sqrt{C} + 44.7\, \mathrm{Si} - 15.2\, \mathrm{Ni} \\ & + 31.5\, \mathrm{Mo} + 104.4\, V + 13.1\, W \end{aligned}",
            r"\begin{aligned} T_{\mathrm{3H}} = {} & 902 - 255\, C + 19\, \mathrm{Si} - 11\, \mathrm{Mn} - 5\, \mathrm{Cr} \\ & + 13\, \mathrm{Mo} - 20\, \mathrm{Ni} + 55\, V \end{aligned}",
        ],
    },
    "mechanical/Y-8003": {
        "group": "heat-treatment-hardening",
        "slug": "y-8003-ideal-critical-diameter",
        "featured_case": "Y-8003-V1",
        "guidance": (
            "Use this to compare the hardenability of steels or heats. Go on with the Jominy curve or "
            "with the diameter that hardens through in a real bath."
        ),
        "formulas_latex": [
            r"D_I = f_C f_{Mn} f_{Si} f_{Ni} f_{Cr} f_{Mo} f_o",
            r"f_C = 0.54 C",
            r"f_{Mn} = 1 + 3.3333 Mn",
            r"f_{Si} = 1 + 0.7 Si, \quad f_{Cr} = 1 + 2.16 Cr, \quad f_{Mo} = 1 + 3 Mo",
            r"f_{Ni} = 1 + 0.363 Ni",
            r"f_o = (1 + 0.365 Cu)(1 + 1.73 V)(1 + 2.5 Zr)",
        ],
    },
    "mechanical/Y-8004": {
        "group": "heat-treatment-hardening",
        "slug": "y-8004-jominy-hardness-curve",
        "featured_case": "Y-8004-V1",
        "guidance": (
            "Use this to estimate the hardness of a section when its equivalent distance on the "
            "end-quench bar is known, and to compare steels before a test."
        ),
        "formulas_latex": [
            r"J_0 = 33.087 + 50.723 C + 33.662 C^2 - 2.7048 C^3 - 107.02 C^4 + 43.523 C^5",
            r"J_x = \frac{J_0}{f_x}, \quad f_x = \sum_{k=0}^{5} c_k D_I^k \geq 1",
        ],
    },
    "mechanical/Y-8005": {
        "group": "heat-treatment-hardening",
        "slug": "y-8005-critical-diameter-quench-severity",
        "featured_case": "Y-8005-V1",
        "guidance": (
            "Use this to see whether a shaft hardens through in oil or water, or how much hardenability "
            "to order. Published values of H: still oil 0.25 to 0.3, agitated oil 0.4 to 0.8, still water "
            "1, agitated water 1.5 to 2, still brine 2, all in 1/inch."
        ),
        "formulas_latex": [
            r"H = \frac{h}{2 k}, \quad Bi = H D_c",
            r"Fo(Bi) D_c^2 = Fo(\infty) D_n^2",
            r"\frac{1}{2} = \sum_n \frac{2 J_1(\lambda_n)}{\lambda_n (J_0^2 + J_1^2)} e^{-\lambda_n^2 Fo}, \quad \lambda_n J_1(\lambda_n) = Bi J_0(\lambda_n)",
        ],
    },
    "mechanical/Y-8006": {
        "group": "heat-treatment-hardening",
        "slug": "y-8006-tempering-parameter-equivalent",
        "featured_case": "Y-8006-V1",
        "guidance": (
            "Use this to shorten a tempering at a higher temperature or to check what a later stress "
            "relief does to a tempered part. Keep the constant with which the master curve was drawn."
        ),
        "formulas_latex": [
            r"P_t = T (C_t + \log_{10} t)",
            r"t_q = 10^{P_t / T_n - C_t}",
            r"T_q = \frac{P_t}{C_t + \log_{10} t_n}",
            r"t_e = t_1 + 10^{T_2 (C_t + \log_{10} t_2) / T_1 - C_t}",
        ],
    },
    "mechanical/Y-8007": {
        "group": "heat-treatment-hardening",
        "slug": "y-8007-tempered-hardness-estimate",
        "featured_case": "Y-8007-V1",
        "guidance": (
            "Use this for low tempering of carbon, chromium-molybdenum and nickel-chromium-molybdenum "
            "steels. Test one part and shift the temperature by the difference. For higher temperatures "
            "use mechanical/Y-8006 with a measured curve."
        ),
        "formulas_latex": [
            r"HV_q = 1.75 + 8.2 \sqrt{C} \;\text{(GPa)}",
            r"S_d = D_0 e^{-Q / (R T)} t",
            r"H_s = 1 - 0.0052 \left(18 + \log_{10} S_d\right)^2",
            r"HV = H_s\, HV_q",
        ],
    },
    "mechanical/Y-8008": {
        "group": "heat-treatment-hardening",
        "slug": "y-8008-avrami-isothermal-transformation",
        "featured_case": "Y-8008-V1",
        "guidance": (
            "Use this to read start and finish times from two metallographic measurements, for pearlite, "
            "bainite or recrystallisation."
        ),
        "formulas_latex": [
            r"f = 1 - \exp\left(-\left(\frac{t}{\tau}\right)^n\right)",
            r"n = \frac{\ln\left(\ln(1 - f_2) / \ln(1 - f_1)\right)}{\ln(t_2 / t_1)}",
            r"t_w = \tau \left(-\ln(1 - f_w)\right)^{1/n}",
        ],
    },
    "mechanical/Y-8010": {
        "group": "heat-treatment-hardening",
        "slug": "y-8010-quench-tank-size",
        "featured_case": "Y-8010-V1",
        "guidance": (
            "Use this to size an oil or water tank and its cooler. The cooler is sized for the mean heat, "
            "so the volume must take the peak of one load."
        ),
        "formulas_latex": [
            r"Q_l = (m c + m_f c_f)(T_1 - T_2)",
            r"V_b = \frac{Q_l}{\rho c_b \Delta T_b}, \quad T_e = T_b + \Delta T_b",
            r"P_c = \frac{Q_l}{t_l} - P_o",
        ],
    },
    "mechanical/Y-8101": {
        "group": "carburizing",
        "slug": "y-8101-carburizing-carbon-profile",
        "featured_case": "Y-8101-V1",
        "guidance": (
            "Use this to draw the carbon profile and to see how much carbon is left after grinding. For "
            "the time that a given effective depth needs, use the calculation of the case depth."
        ),
        "formulas_latex": [
            r"D = D_0 \exp\left(-\frac{Q}{R T}\right)",
            r"C_x = C_s - (C_s - C_0) \operatorname{erf}\left(\frac{x}{2 \sqrt{D t}}\right)",
        ],
    },
    "mechanical/Y-8102": {
        "group": "carburizing",
        "slug": "y-8102-effective-case-depth-time",
        "featured_case": "Y-8102-V1",
        "guidance": (
            "Use this to set the cycle for a case depth from a drawing or a gear rating. Doubling the "
            "depth takes four times the time."
        ),
        "formulas_latex": [
            r"x = k_c \sqrt{t + a t_h}",
            r"k_c = 2 \sqrt{D} z, \quad \operatorname{erfc}(z) = \frac{C_l - C_0}{C_s - C_0}",
            r"a = \exp\left(-\frac{Q}{R} \left(\frac{1}{T_h} - \frac{1}{T}\right)\right)",
        ],
    },
    "mechanical/Y-8103": {
        "group": "carburizing",
        "slug": "y-8103-boost-diffuse-carburizing",
        "featured_case": "Y-8103-V1",
        "guidance": (
            "Use this to split a cycle so that the carbon at the surface and below the grinding stock "
            "stays in the wanted range."
        ),
        "formulas_latex": [
            r"C = C_0 + (C_1 - C_0) \operatorname{erfc}\left(\frac{x}{2 \sqrt{w_1 + w_2}}\right) + (C_2 - C_1) \operatorname{erfc}\left(\frac{x}{2 \sqrt{w_2}}\right)",
            r"w_i = D(T_i) t_i, \quad D = D_0 \exp\left(-\frac{Q}{R T}\right)",
        ],
    },
    "mechanical/Y-8104": {
        "group": "carburizing",
        "slug": "y-8104-carbon-potential-probe",
        "featured_case": "Y-8104-V1",
        "guidance": (
            "Use this to compare the instruments of a furnace or to find a set point. A probe that reads "
            "10 mV wrong shifts the carbon potential by more than a tenth of its value."
        ),
        "formulas_latex": [
            r"p_{O_2} = 0.209 \, e^{-4 F E/(R T_K)}",
            r"\sqrt{p_{O_2}} = \frac{CO_2}{CO} \, e^{(86.81 - 282400/T_K)/R} = \frac{p_{H_2O}}{H_2} \, e^{(55.85 - 247500/T_K)/R}",
            r"a_C = \frac{CO^2}{CO_2} \, e^{20530.65/T_K - 20.98}",
            r"\begin{aligned} E = {} & 876.5 + 0.1601\, T_F - (55.75 - 0.1249\, T_F) \lg C_p \\ & - (25.337 + 0.05512\, T_F) \lg\frac{CO}{20} \end{aligned}",
        ],
    },
    "mechanical/Y-8105": {
        "group": "surface-treatment-coating",
        "slug": "y-8105-nitriding-depth-time",
        "featured_case": "Y-8105-V1",
        "guidance": (
            "Use this to plan long nitriding runs from a test piece. Twice the depth takes four times as "
            "long, so ask for no more depth than the part needs."
        ),
        "formulas_latex": [
            r"x^2 = K_p t",
            r"K_p(T) = K_p(T_1)\, e^{-\frac{Q}{R} \left(\frac{1}{T} - \frac{1}{T_1}\right)}",
            r"Q = \frac{R \ln(K_2 / K_1)}{1/T_1 - 1/T_2}",
        ],
    },
    "mechanical/Y-8106": {
        "group": "carburizing",
        "slug": "y-8106-equivalent-carburizing-time",
        "featured_case": "Y-8106-V1",
        "guidance": (
            "Use this to count heating up, cooling to the quench temperature or a disturbance of the "
            "furnace as minutes at the carburising temperature."
        ),
        "formulas_latex": [
            r"t_q = \sum_i \int \exp\left(-\frac{Q}{R} \left(\frac{1}{T} - \frac{1}{T_r}\right)\right) dt",
            r"l_D = \sqrt{D_0 \exp\left(-\frac{Q}{R T_r}\right) t_q}",
        ],
    },
    "mechanical/Y-8201": {
        "group": "surface-treatment-coating",
        "slug": "y-8201-surface-hardening-power-speed",
        "featured_case": "Y-8201-V1",
        "guidance": (
            "Use this to scale a proven setting to another width, diameter or speed, or for a first "
            "estimate of the generator."
        ),
        "formulas_latex": [
            r"P \eta = \rho A v c (T_m - T_0)",
            r"A = b s, \quad A = \pi (D - s) s",
            r"E_l = \frac{P}{v}, \quad t_h = \frac{l_h}{v}, \quad q = \frac{P}{l_h b}",
        ],
    },
    "mechanical/Y-8202": {
        "group": "surface-treatment-coating",
        "slug": "y-8202-electroplating-thickness-time",
        "featured_case": "Y-8202-V1",
        "guidance": (
            "Use this to set the time for a line or a barrel. Set the time for the thinnest spot and not for the mean."
        ),
        "formulas_latex": [
            r"s = \frac{M j \eta t}{z F \rho}",
            r"I = j A, \quad Q_e = I t",
            r"m = \frac{M I \eta t}{z F}",
        ],
    },
    "mechanical/Y-8203": {
        "group": "surface-treatment-coating",
        "slug": "y-8203-anodizing-thickness-time",
        "featured_case": "Y-8203-V1",
        "guidance": (
            "Use this to plan the time and to allow for the change of size: a diameter grows by twice the "
            "outward growth."
        ),
        "formulas_latex": [
            r"s_o = \frac{M_o j \eta t}{6 F \rho_o}",
            r"s_l = \frac{M_m j t}{3 F \rho_m}",
            r"s_g = s_o - s_l",
        ],
    },
    "mechanical/Y-8204": {
        "group": "surface-treatment-coating",
        "slug": "y-8204-zinc-coating-mass-thickness",
        "featured_case": "Y-8204-V1",
        "guidance": (
            "Use this to turn g/m² into µm. For sheet the mass is usually counted over both sides, for "
            "hot dipped parts on one surface."
        ),
        "formulas_latex": [
            r"s_1 = \frac{p_1 m_A}{\rho}, \quad s_2 = \frac{(1 - p_1) m_A}{\rho}",
            r"m_t = \rho (s_1 + s_2)",
            r"m_s = \frac{m_t}{\rho_s h}",
        ],
    },
    "mechanical/Y-8205": {
        "group": "surface-treatment-coating",
        "slug": "y-8205-paint-coverage-consumption",
        "featured_case": "Y-8205-V1",
        "guidance": (
            "Use this to order paint and to set the wet film gauge. Volume solids stand in the data "
            "sheet; do not use solids by weight."
        ),
        "formulas_latex": [
            r"c_t = \frac{\varphi}{s_d}, \quad c_p = c_t (1 - l)",
            r"s_w = \frac{s_d (1 + a_t)}{\varphi}",
            r"V_p = \frac{n A}{c_p}, \quad V_t = a_t V_p",
        ],
    },
    "mechanical/Y-8206": {
        "group": "surface-treatment-coating",
        "slug": "y-8206-batch-surface-area",
        "featured_case": "Y-8206-V1",
        "guidance": ("Use this for barrel loads of pins, sleeves and washers, and for the area to paint or blast."),
        "formulas_latex": [
            r"A_1 = k_A \left(\pi D L + \frac{\pi D^2}{2}\right)",
            r"A_1 = k_A \left(\pi (D + d) L + \frac{\pi (D^2 - d^2)}{2}\right)",
            r"a_m = \frac{A_1}{m_1}, \quad A_l = n_l A_1, \quad I = j A_l",
        ],
    },
    "mechanical/Y-8207": {
        "group": "surface-treatment-coating",
        "slug": "y-8207-thermal-spray-passes",
        "featured_case": "Y-8207-V1",
        "guidance": ("Use this to plan a spray job and to order powder. Add the finishing allowance to the thickness."),
        "formulas_latex": [
            r"s_1 = \frac{m_f \eta}{\rho v a}",
            r"n = \left\lceil \frac{s}{s_1} \right\rceil",
            r"t = \frac{n A}{v a (1 - u)}, \quad m_p = m_f t",
        ],
    },
    "mechanical/Y-9001": {
        "group": "production-time-capacity",
        "slug": "y-9001-machining-unit-time",
        "featured_case": "Y-9001-V1",
        "guidance": (
            "Use this to quote or plan a machined part once the cutting time is known from the turning, "
            "milling or drilling calculations."
        ),
        "formulas_latex": [
            r"T_p = \left(T_i + T_C + T_{CT} \frac{T_C}{T_L}\right)(1 + a_z)",
            r"T_u = T_p + \frac{T_s}{N_b}, \quad T_b = N_b T_p + T_s",
        ],
    },
    "mechanical/Y-9002": {
        "group": "production-time-capacity",
        "slug": "y-9002-production-programme-type",
        "featured_case": "Y-9002-V1",
        "guidance": (
            "Use this at the start of process planning. The type of production decides between universal "
            "machines, cells and dedicated lines."
        ),
        "formulas_latex": [
            r"N = Q_y n (1 + \alpha + \beta)",
            r"k_P = f(N, m)",
        ],
    },
    "mechanical/Y-9003": {
        "group": "production-time-capacity",
        "slug": "y-9003-takt-time-line-balance",
        "featured_case": "Y-9003-V1",
        "guidance": (
            "Use this to judge a line plan and to find the station to relieve. Move work away from the "
            "bottleneck until its time is below the takt."
        ),
        "formulas_latex": [
            r"T_t = \frac{T_a}{N}, \quad T_c = \max \frac{t_i}{m_i}",
            r"n_m = \left\lceil \frac{\sum t_i}{T_t} \right\rceil",
            r"E = \frac{\sum t_i}{T_c \sum m_i}",
            r"S_x = \sqrt{\sum m_i \left(T_c - \frac{t_i}{m_i}\right)^2}",
        ],
    },
    "mechanical/Y-9004": {
        "group": "production-time-capacity",
        "slug": "y-9004-overall-equipment-effectiveness",
        "featured_case": "Y-9004-V1",
        "guidance": (
            "Use this for a shift or a week of one machine, best the bottleneck. The largest of the three "
            "losses shows where to start."
        ),
        "formulas_latex": [
            r"A = \frac{T_p - T_s}{T_p}, \quad P = \frac{t_i N}{T_p - T_s}, \quad Q = \frac{N - N_b}{N}",
            r"OEE = A P Q = \frac{t_i (N - N_b)}{T_p}",
        ],
    },
    "mechanical/Y-9005": {
        "group": "production-time-capacity",
        "slug": "y-9005-number-of-machines",
        "featured_case": "Y-9005-V1",
        "guidance": (
            "Use this for each operation of a route. Where the rounded number gives a low load, combine "
            "operations or lengthen shifts."
        ),
        "formulas_latex": [
            r"N_s = \frac{N}{1 - p_r}",
            r"H_n = N_s \left(T_p + \frac{T_s}{N_b}\right)",
            r"n_e = \frac{H_n}{H u}, \quad n = \lceil n_e \rceil, \quad L = \frac{n_e}{n}",
        ],
    },
    "mechanical/Y-9006": {
        "group": "production-time-capacity",
        "slug": "y-9006-learning-curve-unit-time",
        "featured_case": "Y-9006-V1",
        "guidance": ("Use this to quote small series of hand work and to plan the ramp-up of a line."),
        "formulas_latex": [
            r"Y = A X^b, \quad b = \frac{\ln S}{\ln 2}",
            r"b = \frac{\ln(Y_2 / Y_1)}{\ln(X_2 / X_1)}",
            r"Y_t = A \sum_{X = X_a}^{X_b} X^b",
        ],
    },
    "mechanical/Y-9007": {
        "group": "production-time-capacity",
        "slug": "y-9007-press-brake-time",
        "featured_case": "Y-9007-V1",
        "guidance": (
            "Use this for a first quotation. The handling often takes longer than the bending, so fewer "
            "pieces with more bends each are cheaper."
        ),
        "formulas_latex": [
            r"t_h = 3.8 + 0.11 (L + W), \quad L, W \text{ in cm}",
            r"t_c = t_h + n t_s + (n - 1) t_w",
            r"t_p = t_c + \frac{t_r}{N}",
        ],
    },
    "mechanical/Y-9008": {
        "group": "production-time-capacity",
        "slug": "y-9008-loading-clamping-time",
        "featured_case": "Y-9008-V1",
        "guidance": (
            "Use this for a first estimate when no times of your own shop exist. Measured times from your "
            "own shop are better."
        ),
        "formulas_latex": [
            r"t_l = t_i + (t_j - t_i) \frac{m - m_i}{m_j - m_i}",
            r"t_a = n t_l",
            r"t_p = t_a + t_m + \frac{t_r}{N}",
        ],
    },
    "mechanical/Y-9101": {
        "group": "manufacturing-cost",
        "slug": "y-9101-unit-cost-fixed-variable",
        "featured_case": "Y-9101-V1",
        "guidance": ("Use this to see how the cost of a part falls with the number and what is left at the bottom."),
        "formulas_latex": [
            r"k = \frac{F}{N} + \frac{K_s}{N_b} + k_V",
            r"k_V = k_m + k_h T_p + k_o",
            r"N_z = \frac{F}{k_z - k_V - K_s / N_b}",
        ],
    },
    "mechanical/Y-9102": {
        "group": "manufacturing-cost",
        "slug": "y-9102-break-even-quantity-processes",
        "featured_case": "Y-9102-V1",
        "guidance": (
            "Use this to choose between a process with tooling, such as casting or stamping, and one "
            "without, such as cutting or printing."
        ),
        "formulas_latex": [
            r"N_e = \frac{F_1 - F_2}{V_2 - V_1}",
            r"k_i = \frac{F_i}{N} + V_i",
            r"\Delta K = |K_1 - K_2|",
        ],
    },
    "mechanical/Y-9103": {
        "group": "manufacturing-cost",
        "slug": "y-9103-machine-hour-rate",
        "featured_case": "Y-9103-V1",
        "guidance": ("Use this to set the rate for quotes and to compare a second shift with a second machine."),
        "formulas_latex": [
            r"k_1 = \frac{K_m - K_r}{n_y H}, \quad k_2 = \frac{i (K_m + K_r)}{2 H}",
            r"k_3 = \frac{A_f k_f}{H}, \quad k_4 = \frac{K_w}{H}, \quad k_5 = \varphi P k_e, \quad k_6 = n_w k_w",
            r"k_M = \sum_{j=1}^{5} k_j + k_c, \quad k_h = (k_M + k_6)(1 + o)",
        ],
    },
    "mechanical/Y-9104": {
        "group": "manufacturing-cost",
        "slug": "y-9104-stamping-die-cost",
        "featured_case": "Y-9104-V1",
        "guidance": (
            "Use this to see whether tooling pays before asking for quotes. Most of the cost is hours, so "
            "the hour rate decides."
        ),
        "formulas_latex": [
            r"K_s = x_p (120 + 0.36 A_u)",
            r"M_1 = 23 + 0.03 A_u, \quad M_2 = K_p N_p + 0.4 N_d",
            r"M_1 = (18 + 0.023 A_u)(0.9 + 0.02 D), \quad M_2 = 0.68 L_b + 5.8 N_b",
            r"K_D = K_s + k_t (M_1 + M_2)",
        ],
    },
    "mechanical/Y-9105": {
        "group": "manufacturing-cost",
        "slug": "y-9105-economic-order-safety-stock",
        "featured_case": "Y-9105-V1",
        "guidance": (
            "Use this for bought parts, blanks and setup-heavy operations. Lower the setup cost first: "
            "the lot falls with its root."
        ),
        "formulas_latex": [
            r"Q_o = \sqrt{\frac{2 \cdot 52 d K_o}{k_l (1 - d / p)}}",
            r"S_s = z \sqrt{t_L \sigma_D^2 + (\sigma_L d)^2}",
            r"S_s = z \left(\sqrt{t_L} \sigma_D + \sigma_L d\right)",
            r"B_r = d t_L + S_s",
        ],
    },
    "mechanical/Y-9201": {
        "group": "production-line-flow",
        "slug": "y-9201-bottleneck-throughput-lead-time",
        "featured_case": "Y-9201-V1",
        "guidance": (
            "Use this to find the bottleneck and to see how far the lead time could fall. More work in "
            "progress than the critical value only adds waiting."
        ),
        "formulas_latex": [
            r"r_b = \min \frac{m_i a_i}{t_i}",
            r"T_0 = \sum \frac{t_i}{a_i}, \quad W_0 = r_b T_0",
            r"L = \lambda W, \quad \lambda = \min\left(r_b, \frac{L}{T_0}\right)",
        ],
    },
    "mechanical/Y-9202": {
        "group": "production-line-flow",
        "slug": "y-9202-machine-queue-waiting-time",
        "featured_case": "Y-9202-V1",
        "guidance": (
            "Use this to show why a machine at 90 % use has long queues, and to size the space in front of it."
        ),
        "formulas_latex": [
            r"\rho = \frac{\lambda}{\mu} = \lambda t_m",
            r"L = \frac{\rho}{1 - \rho}, \quad W = \frac{1}{\mu - \lambda}",
            r"W_q = W - t_m, \quad L_q = \lambda W_q",
            r"P_n = \rho^{n + 1}",
        ],
    },
    "mechanical/Y-9203": {
        "group": "production-line-flow",
        "slug": "y-9203-unreliable-line-production-rate",
        "featured_case": "Y-9203-V1",
        "guidance": ("Use this to see what buffers can win at most and which machine to improve first."),
        "formulas_latex": [
            r"P_0 = \frac{1}{\tau} \frac{1}{1 + \sum \frac{MTTR_i}{MTTF_i}}",
            r"P_\infty = \frac{1}{\tau} \min \frac{MTTF_i}{MTTF_i + MTTR_i}",
            r"\Delta P = P_\infty - P_0",
        ],
    },
    "mechanical/Y-9301": {
        "group": "process-control-sampling",
        "slug": "y-9301-xbar-range-control-limits",
        "featured_case": "Y-9301-V1",
        "guidance": (
            "Use this to set up charts for a measured size. Use ranges for up to 10 pieces and standard "
            "deviations for more."
        ),
        "formulas_latex": [
            r"U_x, L_x = x_m \pm A_n w_m",
            r"U_w = D_4 w_m, \quad L_w = D_3 w_m, \quad \sigma_p = \frac{w_m A_2 \sqrt{n}}{3}",
            r"A_n = \frac{3}{c_4 \sqrt{n}}, \quad U_w, L_w = w_m \left(1 \pm \frac{3 \sqrt{1 - c_4^2}}{c_4}\right)",
            r"c_4 = \sqrt{\frac{2}{n - 1}} \frac{\Gamma(n / 2)}{\Gamma((n - 1) / 2)}",
        ],
    },
    "mechanical/Y-9302": {
        "group": "process-control-sampling",
        "slug": "y-9302-p-np-control-limits",
        "featured_case": "Y-9302-V1",
        "guidance": (
            "Use this when pieces are only judged good or bad. When several defects per piece are "
            "counted, use the chart of counts."
        ),
        "formulas_latex": [
            r"p_m = \frac{\sum D}{m n}",
            r"U_p, L_p = p_m \pm k \sqrt{\frac{p_m (1 - p_m)}{n}}",
            r"U_n, L_n = n U_p, n L_p",
            r"n_L = \frac{k^2 (1 - p_m)}{p_m}",
        ],
    },
    "mechanical/Y-9303": {
        "group": "process-control-sampling",
        "slug": "y-9303-c-u-control-limits",
        "featured_case": "Y-9303-V1",
        "guidance": ("Use this for pores per casting, scratches per panel or faults per metre of weld."),
        "formulas_latex": [
            r"c_m = \frac{\sum C}{m}, \quad U_c, L_c = c_m \pm k \sqrt{c_m}",
            r"u_m = \frac{c_m}{n}, \quad U_u = \frac{U_c}{n}",
            r"U_A, L_A = \left(\sqrt{c_m + \frac{3}{8}} \pm \frac{k}{2}\right)^2 - \frac{3}{8}",
        ],
    },
    "mechanical/Y-9304": {
        "group": "process-control-sampling",
        "slug": "y-9304-ewma-cusum-control-charts",
        "featured_case": "Y-9304-V1",
        "guidance": (
            "Use this to find small lasting shifts of about one standard deviation, such as tool wear or "
            "a slow drift of a bath."
        ),
        "formulas_latex": [
            r"z_i = \lambda x_i + (1 - \lambda) z_{i-1}, \quad z_0 = \mu_0",
            r"U_z, L_z = \mu_0 \pm k_E \sigma \sqrt{\frac{\lambda}{2 - \lambda}}",
            r"S_H \leftarrow \max(0, S_H + x_i - \mu_0 - k_C \sigma), \quad S_L \leftarrow \max(0, S_L + \mu_0 - k_C \sigma - x_i)",
            r"S_H > H \text{ or } S_L > H, \quad H = h_C \sigma",
        ],
    },
    "mechanical/Y-9305": {
        "group": "process-control-sampling",
        "slug": "y-9305-acceptance-sampling-oc-curve",
        "featured_case": "Y-9305-V1",
        "guidance": (
            "Use this to see what a plan really protects against, and to compare plans before agreeing on "
            "one with a supplier."
        ),
        "formulas_latex": [
            r"P_a = \sum_{d=0}^{c} \frac{n!}{d! (n - d)!} p^d (1 - p)^{n - d}",
            r"AOQ = \frac{P_a p (N - n)}{N}",
            r"ATI = n + (1 - P_a)(N - n)",
        ],
    },
    "mechanical/Y-9401": {
        "group": "measurement-inspection",
        "slug": "y-9401-gauge-repeatability-reproducibility",
        "featured_case": "Y-9401-V1",
        "guidance": (
            "Use this before trusting a gauge for process control or acceptance. A common layout is 10 "
            "parts, 3 operators and 2 or 3 readings. Many plants ask for a gauge share below 10 % and "
            "refuse above 30 %."
        ),
        "formulas_latex": [
            r"\sigma_r^2 = MS_e, \quad \sigma_{oP}^2 = \frac{MS_{oP} - MS_e}{r}",
            r"\sigma_o^2 = \sigma_{oP}^2 + \frac{MS_o - MS_{oP}}{n r}",
            r"\sigma_P^2 = \frac{MS_P - MS_{oP}}{m r}, \quad \sigma_g^2 = \sigma_r^2 + \sigma_o^2",
            r"p_g = \frac{\sigma_g}{\sigma_t}, \quad p_T = \frac{k_T \sigma_g}{T}, \quad n_c = \left\lfloor \frac{\sqrt{2} \sigma_P}{\sigma_g} \right\rfloor",
        ],
    },
    "mechanical/Y-9402": {
        "group": "measurement-inspection",
        "slug": "y-9402-expanded-measurement-uncertainty",
        "featured_case": "Y-9402-V1",
        "guidance": (
            "Use this for an uncertainty budget: the resolution of a scale is half a digit with 1.7321, a "
            "calibration certificate gives its expanded value with its factor as the divisor, a "
            "temperature that swings takes 1.4142."
        ),
        "formulas_latex": [
            r"u_i = \frac{|c_i| a_i}{d_i}, \quad d_i = 1, \sqrt{3}, \sqrt{6}, \sqrt{2}",
            r"u_c = \sqrt{\sum u_i^2}, \quad U = k u_c",
            r"\nu_e = \frac{u_c^4}{\sum u_i^4 / \nu_i}",
            r"r_T = \frac{T}{2 U}",
        ],
    },
    "mechanical/Y-9403": {
        "group": "measurement-inspection",
        "slug": "y-9403-length-temperature-correction",
        "featured_case": "Y-9403-V1",
        "guidance": (
            "Use this when aluminium or large steel parts are measured in the shop. With part and scale "
            "of the same material and temperature the correction is zero."
        ),
        "formulas_latex": [
            r"L_{20} = L_m \frac{1 + \alpha_s (t_s - 20)}{1 + \alpha_p (t_p - 20)}",
            r"K = L_{20} - L_m",
            r"f_t = L_m \left(\delta_t (\alpha_p + \alpha_s) + \delta_\alpha (\alpha_p |t_p - 20| + \alpha_s |t_s - 20|)\right)",
        ],
    },
    "mechanical/Y-9404": {
        "group": "measurement-inspection",
        "slug": "y-9404-sine-bar-gauge-blocks",
        "featured_case": "Y-9404-V1",
        "guidance": ("Use this to set a sine bar or table for grinding or checking an angle."),
        "formulas_latex": [
            r"h_b = L \sin \alpha",
            r"\delta_\alpha = \frac{\delta_h + \delta_L \sin \alpha}{L \cos \alpha}",
            r"\alpha_p = \alpha_b - \arctan \frac{\Delta_m}{l_m}",
        ],
    },
    "mechanical/Y-9405": {
        "group": "measurement-inspection",
        "slug": "y-9405-taper-dovetail-over-pins",
        "featured_case": "Y-9405-V1",
        "guidance": ("Use this to check tapers, slides and guides without a special gauge."),
        "formulas_latex": [
            r"\tan \alpha_h = \frac{M_2 - M_1}{2 H}, \quad D = M_1 - d \left(1 + \frac{1}{\cos \alpha_h} + \tan \alpha_h\right)",
            r"\sin \alpha_h = \frac{d_2 - d_1}{2 (h_1 + d_1 / 2 - h_2 - d_2 / 2)}",
            r"D = \frac{d_2}{\cos \alpha_h} + 2 \left(h_2 + \frac{d_2}{2}\right) \tan \alpha_h",
            r"M_p = W \pm d \left(1 + \cot \frac{\theta}{2}\right)",
        ],
    },
    "mechanical/Y-9406": {
        "group": "measurement-inspection",
        "slug": "y-9406-radius-from-chord-height",
        "featured_case": "Y-9406-V1",
        "guidance": (
            "Use this for rolled shells, large bends, lens moulds and worn rolls where the centre cannot be reached."
        ),
        "formulas_latex": [
            r"R_c = \frac{c^2}{8 h} + \frac{h}{2}",
            r"R_a = R_c \mp r_f",
            r"\delta_R = \delta_h \left|\frac{c^2}{8 h^2} - \frac{1}{2}\right|",
            r"\varphi = 2 \arcsin \frac{c}{2 R_c}, \quad l_a = R_a \varphi",
        ],
    },
    "mechanical/Y-9407": {
        "group": "measurement-inspection",
        "slug": "y-9407-roughness-ra-rq-rt",
        "featured_case": "Y-9407-V1",
        "guidance": (
            "Use this to translate a drawing that asks for Ra into the height of the feed marks, or the "
            "other way round. Marks of a round nose count as arcs, marks of a pointed tool as triangles."
        ),
        "formulas_latex": [
            r"\text{triangle: } R_a = \frac{R_t}{4},\; R_q = \frac{R_t}{\sqrt{12}}",
            r"\text{sine: } R_a = \frac{R_t}{\pi},\; R_q = \frac{R_t}{\sqrt{8}}",
            r"\text{arc: } R_a = \frac{4 R_t}{9 \sqrt{3}},\; R_q = \frac{2 R_t}{\sqrt{45}}",
            r"\text{square: } R_a = R_q = \frac{R_t}{2}",
        ],
    },
}

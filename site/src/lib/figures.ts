/**
 * Which base drawing each calculation shows, and which symbol goes in each of its label slots.
 * Every label must be a symbol of that calculation's inputs or outputs: the build fails
 * otherwise (see symbolsOf in CalcPage.astro). Calculations without an entry have no figure;
 * lookups, interaction checks and chemistry formulas do not get one for the sake of it.
 */
export type FigureName = 'bolted-joint' | 'thread-profile' | 'fillet-section' | 'weld-group' | 'lap-shear' | 'hole-pattern';
export interface FigureSpec { figure: FigureName; title: string; labels: Record<string, string>; caption: string; cone?: boolean }

const joint = 'Section through the joint. Symbols match the input and output tables.';
export const FIGURES: Record<string, FigureSpec> = {
  'mechanical/B-01': {
    figure: 'thread-profile', title: 'Basic thread profile, half section',
    labels: { major: 'd', pitch_dia: 'd_2', minor: 'd_1', P: 'P' },
    caption: 'Half section of the external thread with the basic profile. Diameters are measured across the thread axis. The stress area uses the mean of the pitch diameter and the root diameter, which lies slightly inside the basic minor diameter shown.',
  },
  'mechanical/B-15': {
    figure: 'thread-profile', title: 'Basic thread profile, half section',
    labels: { major: 'D', pitch_dia: 'D_2', minor: 'D_1', P: 'P' },
    caption: 'Half section of the thread with the basic profile. Diameters are measured across the thread axis. The pitch is one inch divided by the number of threads per inch.',
  },
  'mechanical/B-02-long': {
    figure: 'bolted-joint', title: 'Geometry, friction surfaces and loads',
    labels: { d: 'd', P: 'P', d_w: 'd_w', d_h: 'd_h', mu_th: 'μ_th', mu_b: 'μ_b', T: 'T', F: 'F' },
    caption: 'Geometry, the two friction surfaces, tightening torque and preload. Symbols match the input table.',
  },
  'mechanical/B-02-short': {
    figure: 'bolted-joint', title: 'Tightening torque and preload',
    labels: { d: 'd', T: 'T', F: 'F' },
    caption: 'The short form lumps thread geometry and both friction surfaces into the nut factor K, so only the nominal diameter, the torque and the preload appear.',
  },
  'mechanical/B-03': {
    figure: 'bolted-joint', title: 'Geometry and tightening torque',
    labels: { d: 'd', P: 'P', d_w: 'd_w', d_h: 'd_h', T: 'T' },
    caption: 'Same geometry as the long-form torque calculation. Friction in the thread and under the head each vary between a minimum and a maximum, which is what spreads the preload.',
  },
  'mechanical/B-16': {
    figure: 'bolted-joint', title: 'Bolt during tightening',
    labels: { d: 'd', P: 'P', mu_th: 'μ_G', F: 'F_M' },
    caption: 'While the nut is turned the bolt carries the preload and, through thread friction, part of the tightening torque. ' + joint,
  },
  'mechanical/B-17': {
    figure: 'bolted-joint', title: 'Bearing surface under the head',
    labels: { d_w: 'd_w', d_h: 'd_h', F: 'F' },
    caption: 'The bolt force is carried by the ring between the hole and the outside of the head or nut bearing face.',
  },
  'mechanical/B-04': {
    figure: 'bolted-joint', title: 'Pressure cones in the clamped parts', cone: true,
    labels: { d: 'd', d_w: 'd_w', d_h: 'd_h' },
    caption: 'The clamped parts are compressed inside two cones that start at the bearing faces and meet at mid-grip (shaded). The bolt and these cones act as two springs side by side, which is what splits an external load between them.',
  },
  'mechanical/B-12': {
    figure: 'lap-shear', title: 'Bolt in a lap joint',
    labels: { F: 'F', d: 'd', t: 't' },
    caption: 'One shear plane is shown. The bolt is sheared at the plane between the plates and bears on the hole wall over the plate thickness.',
  },
  'mechanical/B-21': {
    figure: 'hole-pattern', title: 'Plate end, seen from above',
    labels: { e1: 'e_1', e2: 'e_2', p1: 'p_1', p2: 'p_2', d0: 'd_0', F: 'F_v,Ed' },
    caption: 'Distances with index 1 run along the load, those with index 2 across it. The plate continues to the left.',
  },
  'mechanical/W-01': {
    figure: 'fillet-section', title: 'Fillet weld cross-section',
    labels: { leg: 'z', leg2: 'z_2', throat: 'a' },
    caption: 'The throat is the height of the largest triangle that fits inside the weld, measured from the root to the weld face. Equal legs are drawn; with unequal legs the throat is still the perpendicular from the root to the face.',
  },
  'mechanical/W-10': {
    figure: 'fillet-section', title: 'Fillet weld cross-section',
    labels: { throat: 'a' },
    caption: 'The resistance is based on the throat thickness, measured from the root to the weld face.',
  },
  'mechanical/W-12': {
    figure: 'fillet-section', title: 'Fillet weld cross-section',
    labels: { throat: 'a' },
    caption: 'The length rules are multiples of the throat thickness, measured from the root to the weld face. Weld length runs into the page.',
  },
  'mechanical/W-11': {
    figure: 'fillet-section', title: 'Fillet weld cross-section',
    labels: { leg: 'w' },
    caption: 'AISC and AWS size a fillet weld by its leg. The effective throat of an equal-leg fillet is 0.707 times the leg.',
  },
  'mechanical/W-02': {
    figure: 'weld-group', title: 'Weld group as lines',
    labels: { xbar: 'x̄', ybar: 'ȳ', rmax: 'r_max' },
    caption: 'Example of a C-shaped group. Each weld is a line between two points in the x–y plane; the properties are taken about the centroid of all lines.',
  },
  'mechanical/W-03': {
    figure: 'weld-group', title: 'Weld group and loads',
    labels: { Fx: 'F_x', Fy: 'F_y', Mz: 'M_z' },
    caption: 'Example of a C-shaped group. Forces act at the load point and are moved to the centroid of the group, which adds moments. Forces along z and moments about x and y act out of the page and are not drawn.',
  },
  'mechanical/W-06': {
    figure: 'weld-group', title: 'Weld group and loads',
    labels: { Fx: 'F_x', Fy: 'F_y', Mz: 'M_z' },
    caption: 'Example of a C-shaped group. Forces act at the load point and are moved to the centroid of the group, which adds moments. Forces along z and moments about x and y act out of the page and are not drawn.',
  },
};

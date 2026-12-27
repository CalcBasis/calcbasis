// Section properties of an I or H section made of three plates: a copy of mechanical/G-1201
// (packages/calcbasis-mechanical/src/calcbasis_mechanical/steel/g1201_i_section_properties.py).
import { InputError, type Calculator, type Outcome } from './types.ts';

const STEEL_DENSITY = 7850; // kg/m³
const mm = { quantity: 'length', units: ['mm', 'inch'] } as { quantity: 'length'; units: string[] };
const length = { quantity: 'length', metric: 'mm', us: 'inch' } as const;
const fourth = { quantity: 'second_moment', metric: 'cm**4', us: 'inch**4' } as const;
const third = { quantity: 'section_modulus', metric: 'cm**3', us: 'inch**3' } as const;

export const iSection: Calculator = {
  id: 'mechanical/G-1201',
  version: '1.0.0',
  title: 'Moment of inertia calculator for I and H sections',
  digits: 5,
  fields: [
    { name: 'depth', label: 'Overall depth h', ...mm, start: '300', help: 'Over both flanges.' },
    { name: 'flange_width', label: 'Flange width b', ...mm, start: '150' },
    { name: 'flange_thickness', label: 'Flange thickness t_f', ...mm, start: '10' },
    { name: 'web_thickness', label: 'Web thickness t_w', ...mm, start: '8' },
  ],
  results: [
    { name: 'moment_of_inertia_x', label: 'Moment of inertia I_x, strong axis', ...fourth, main: true },
    { name: 'moment_of_inertia_y', label: 'Moment of inertia I_y, weak axis', ...fourth, main: true },
    { name: 'elastic_modulus_x', label: 'Elastic section modulus, strong axis', ...third, main: true },
    { name: 'elastic_modulus_y', label: 'Elastic section modulus, weak axis', ...third },
    { name: 'plastic_modulus_x', label: 'Plastic section modulus, strong axis', ...third },
    { name: 'plastic_modulus_y', label: 'Plastic section modulus, weak axis', ...third },
    { name: 'area', label: 'Area A', quantity: 'area', metric: 'mm**2', us: 'inch**2' },
    { name: 'mass_per_length', label: 'Weight in steel', quantity: 'mass_per_length', metric: 'kg/m', us: 'lb/ft' },
    { name: 'radius_of_gyration_x', label: 'Radius of gyration, strong axis', ...length },
    { name: 'radius_of_gyration_y', label: 'Radius of gyration, weak axis', ...length },
    { name: 'torsion_constant', label: 'Torsion constant', ...fourth },
    { name: 'warping_constant', label: 'Warping constant', quantity: 'warping_constant', metric: 'cm**6', us: 'inch**6' },
    { name: 'web_clear_depth', label: 'Depth of the web between the flanges', ...length },
    { name: 'flange_centre_distance', label: 'Distance between the flange centre lines', ...length },
  ],
  run(v): Outcome {
    const { depth: h, flange_width: b, flange_thickness: tf, web_thickness: tw } = v as Record<string, number>;
    if (2 * tf >= h) throw new InputError('out_of_scope', 'The two flanges fill the whole depth, so there is no web. The depth is measured over both flanges.');
    if (tw > b) throw new InputError('out_of_scope', 'The web is thicker than the flange is wide. Check that the two are not swapped.');
    const hw = h - 2 * tf, h0 = h - tf;
    const area = 2 * b * tf + hw * tw;
    const ix = (b * h ** 3 - (b - tw) * hw ** 3) / 12, iy = (2 * tf * b ** 3 + hw * tw ** 3) / 12;
    const warnings: Outcome['warnings'] = [];
    if (Math.max(tf / b, tw / hw) > 0.25) warnings.push({ code: 'stocky_plates', message: 'A plate is thicker than a quarter of its width. The torsion and warping constants are for thin plates and lose accuracy here; the other results are exact.' });
    return {
      results: {
        area, mass_per_length: (area * STEEL_DENSITY) / 1e6, moment_of_inertia_x: ix, moment_of_inertia_y: iy,
        elastic_modulus_x: ix / (h / 2), elastic_modulus_y: iy / (b / 2), radius_of_gyration_x: Math.sqrt(ix / area), radius_of_gyration_y: Math.sqrt(iy / area),
        plastic_modulus_x: b * tf * h0 + (tw * hw ** 2) / 4, plastic_modulus_y: (tf * b ** 2) / 2 + (hw * tw ** 2) / 4,
        torsion_constant: (2 * b * tf ** 3 + h0 * tw ** 3) / 3, warping_constant: (tf * b ** 3 * h0 ** 2) / 24, web_clear_depth: hw, flange_centre_distance: h0,
      },
      warnings,
    };
  },
};

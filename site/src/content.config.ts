// Notes: articles kept as MDX files in src/content/notes/. A note may have a <slug>.runs.json next to it,
// listing the calculations it quotes; the engine runs them when the site is built.
import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

const notes = defineCollection({
  loader: glob({ base: './src/content/notes', pattern: '*.mdx' }),
  schema: z.object({
    title: z.string().max(90),
    description: z.string().min(70).max(170),
    pubDate: z.coerce.date(),
    updatedDate: z.coerce.date().optional(),
    author: z.string().default('Richard'),
    /** Calculation ids this note is about, e.g. "mechanical/W-10". Each must exist; each calculation page links back. */
    calcs: z.array(z.string()).default([]),
    /** Two to four engine results drawn as bars on the note's share image; `value` is a key of the note's runs, e.g. "en-simplified.resistance_per_length". */
    shareBars: z.array(z.object({
      label: z.string().max(16), value: z.string(),
      /** Divide by this run value (e.g. a force by the weld length) and print `unit` after the quotient. */
      per: z.string().optional(), unit: z.string().optional(),
    }).refine((x) => !x.per || !!x.unit, 'a bar with `per` needs `unit`')).min(2).max(4).optional(),
    draft: z.boolean().default(false),
  }),
});

export const collections = { notes };

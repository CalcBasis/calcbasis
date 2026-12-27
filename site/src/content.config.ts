// Notes and comparisons.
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

/** A row of a comparison's main table, one entry per code. `values` and `of` are keys of the page's runs. */
const row = z.object({ label: z.string() }).and(z.union([
  z.object({ values: z.array(z.string()), decimals: z.number().default(1) }),
  z.object({ text: z.array(z.string()) }),
  /** Each value divided by the one of `by`, in percent. */
  z.object({ percent: z.array(z.string()), by: z.array(z.string()) }),
  /** How far each value is above the smallest one, in percent. */
  z.object({ aboveLowest: z.array(z.string()) }),
]));

// Comparisons (/compare/): one design task worked to several codes. The main table is data, so that the page,
// the copy block and the CSV file show the same numbers.
const compare = defineCollection({
  loader: glob({ base: './src/content/compare', pattern: '*.mdx' }),
  schema: z.object({
    title: z.string().max(90),
    description: z.string().min(70).max(170),
    /** What the comparison is listed under on /compare/. */
    area: z.string(),
    pubDate: z.coerce.date(),
    updatedDate: z.coerce.date().optional(),
    /** Calculation ids used on the page. An old edition of a standard is refused. */
    calcs: z.array(z.string()).min(2),
    given: z.array(z.object({ label: z.string(), value: z.string(), digits: z.number().default(4), note: z.string().optional() })),
    columns: z.array(z.string().max(16)).min(2).max(4),
    rows: z.array(row).min(3),
    /** The row of the table that is drawn on the share image, by its label. */
    shareRow: z.string(),
    draft: z.boolean().default(false),
  }),
});

export const collections = { notes, compare };

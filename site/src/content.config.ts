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
    draft: z.boolean().default(false),
  }),
});

export const collections = { notes };

import { defineCollection, z } from 'astro:content';
import { glob } from 'astro/loaders';

const errors = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/errors' }),
  schema: z.object({
    title: z.string(),
    slug: z.string(),
    error_code: z.string(),
    description: z.string(),
    keywords: z.array(z.string()).default([]),
    category: z.string().default(''),
    severity: z.enum(['critical', 'warning', 'info']).default('info'),
    related_errors: z.array(z.string()).default([]),
    created_at: z.string().optional(),
  }),
});

export const collections = { errors };

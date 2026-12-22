import { defineCollection } from 'astro:content';
import { file, glob } from 'astro/loaders';
import { z } from 'astro/zod';

const markdown = (folder: string) =>
  glob({ base: `src/content/${folder}`, pattern: '*.md', generateId: ({ entry }) => entry.replace(/\.md$/, '') });

export const collections = {
  // File name = YYYY-MM-DD-slug.md and sets the address /YYYY/MM/DD/slug/.
  news: defineCollection({
    loader: markdown('news'),
    schema: ({ image }) => z.strictObject({ title: z.string().min(1), date: z.coerce.date(), cover: image().optional() }),
  }),
  projects: defineCollection({
    loader: markdown('projects'),
    schema: ({ image }) => z.strictObject({
        title: z.string().min(1),
        order: z.number(),
        homeTitle: z.string().optional(),
        summary: z.string().max(110).optional(),
        logo: image().optional(),
      }),
  }),
  publications: defineCollection({
    loader: file('src/data/publications.yaml'),
    schema: z.strictObject({
      id: z.string(), // PMID when there is one
      order: z.number(),
      title: z.string().min(1),
      url: z.url(),
      citation: z.string().min(1),
      year: z.number().int().min(2000).max(2100),
      groups: z.array(z.enum(['lungnenomics', 'mesomics', 'image-based-ai', 'evolution-of-cancer-ecosystems', 'other-publications'])).min(1),
      highlight: z.boolean().default(false),
    }),
  }),
  pages: defineCollection({ loader: markdown('pages'), schema: z.strictObject({ title: z.string().min(1) }) }),
  people: defineCollection({
    loader: file('src/data/people.yaml'),
    schema: ({ image }) =>
      z.strictObject({
        id: z.string(),
        name: z.string().min(1),
        order: z.number(),
        group: z.enum(['team', 'collaborator']),
        role: z.string().optional(),
        links: z.array(z.strictObject({ label: z.string(), url: z.url() })).default([]),
        photo: image().optional(),
      }),
  }),
  gallery: defineCollection({
    loader: file('src/data/gallery.yaml'),
    schema: ({ image }) => z.strictObject({ id: z.string(), title: z.string(), date: z.string(), photo: image() }),
  }),
  home: defineCollection({
    loader: file('src/data/home.yaml'),
    schema: ({ image }) =>
      z.strictObject({
        id: z.string(),
        aim: z.string(),
        approachIntro: z.string(),
        approaches: z.array(z.strictObject({ text: z.string(), lead: z.string() })),
        openScience: z.string(),
        techniques: z.array(z.string()),
        videos: z.array(z.strictObject({ title: z.string(), url: z.url(), image: image() })),
      }),
  }),
};

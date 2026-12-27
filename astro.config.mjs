import { defineConfig } from 'astro/config';

export default defineConfig({
  site: 'https://computationalcancergenomics.com',
  trailingSlash: 'always',
  // Published addresses of the former WordPress site that moved. Papers and grants cite several of them: never remove one.
  redirects: {
    '/lungnenomics/': '/projects/lungnenomics/',
    '/mesomics/': '/projects/mesomics/',
    '/image-based-ai/': '/projects/image-based-ai/',
    '/cancer-ecology-and-evolution/': '/projects/evolution-of-cancer-ecosystems/',
    '/people/': '/team-collaborators/',
    '/team/': '/team-collaborators/',
    '/category/news/': '/news/',
  },
});

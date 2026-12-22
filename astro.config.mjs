import { defineConfig } from 'astro/config';

export default defineConfig({
  site: 'https://rarecancersgenomics.com',
  trailingSlash: 'always',
  // Published addresses of the former WordPress site that moved.
  redirects: {
    '/lungnenomics/': '/projects/lungnenomics/',
    '/mesomics/': '/projects/mesomics/',
    '/category/news/': '/news/',
  },
});

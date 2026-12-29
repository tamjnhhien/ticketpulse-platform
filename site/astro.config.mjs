import { defineConfig } from 'astro/config';

export default defineConfig({
  site: 'https://tamjnhhien.github.io',
  base: '/ticketpulse-platform',
  trailingSlash: 'always',
  build: {
    format: 'directory',
    inlineStylesheets: 'never',
  },
});

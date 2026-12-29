import { defineConfig } from 'astro/config';

export default defineConfig({
  site: 'https://tamjnhhien.github.io',
  base: '/ticketpulse-platform',
  // GitHub Pages serves /evidence/ from evidence/index.html; keep links identical to that.
  trailingSlash: 'always',
  build: { format: 'directory' },
});

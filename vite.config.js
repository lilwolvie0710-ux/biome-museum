import { defineConfig } from 'vite'; import i18n from './tools/i18n/plugin.mjs';
export default defineConfig({ base: './', plugins: [i18n()], build: { target: 'es2022', chunkSizeWarningLimit: 1600, assetsInlineLimit: 2048 }, server: { host: '127.0.0.1', port: 5173 } });

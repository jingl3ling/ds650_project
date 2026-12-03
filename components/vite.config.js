import { fileURLToPath, URL } from 'node:url';
import { defineConfig } from 'vite';

export default defineConfig({
  build: {
    outDir: fileURLToPath(new URL('../student_dashboard_components', import.meta.url)),
    emptyOutDir: false,
    license: { fileName: 'third-party-licenses.md' },
    lib: {
      entry: fileURLToPath(new URL('./src/ParallelCoordinates.js', import.meta.url)),
      name: 'student_dashboard_components',
      formats: ['iife'],
      fileName: () => 'parallel-coordinates.js',
    },
    rolldownOptions: {
      external: ['react'],
      output: { globals: { react: 'React' } },
    },
  },
});

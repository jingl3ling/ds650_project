import { fileURLToPath } from 'node:url';
import { defineConfig } from 'vite';

export default defineConfig({
  build: {
    lib: {
      entry: fileURLToPath(new URL('./src/ParallelCoordinates.js', import.meta.url)),
      formats: ['es'],
      fileName: () => 'parallel-coordinates.js',
    },
    rolldownOptions: {
      external: [/^react(?:-dom)?(?:\/|$)/],
    },
  },
});

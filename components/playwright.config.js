import { fileURLToPath } from 'node:url';
import { defineConfig } from '@playwright/test';

const baseURL = 'http://127.0.0.1:8061';

export default defineConfig({
  testDir: './tests',
  use: { baseURL, channel: process.env.PLAYWRIGHT_CHANNEL },
  webServer: {
    command: 'python -B -c "from app import app; app.run(port=8061)"',
    cwd: fileURLToPath(new URL('..', import.meta.url)),
    url: baseURL,
  },
});

import { fileURLToPath } from 'node:url';
import { expect, test } from '@playwright/test';

async function expectPlotsFitCards(page) {
  await expect.poll(() => page.locator('.chart-plot').evaluateAll((frames) => (
    frames.length === 3 && frames.every((frame) => {
      const plot = frame.querySelector('.js-plotly-plot');
      const height = frame.getBoundingClientRect().height;
      return plot?.data?.length > 0 && height >= 240
        && Math.abs(plot._fullLayout?.height - height) <= 2;
    })
  ))).toBe(true);
}

test('dashboard shows the latest chart layout on desktop and stacks charts on narrow screens', async ({ page }) => {
  await page.setViewportSize({ width: 1280, height: 900 });
  await page.goto('/');
  const body = page.locator('#dashboard-body');
  const picker = page.locator('#csv-upload input[type=file]');
  await expect(page.getByRole('button', { name: 'Select CSV file' })).toBeVisible();
  await expect(body).toBeHidden();

  await picker.setInputFiles({
    name: 'invalid.csv',
    mimeType: 'text/csv',
    buffer: Buffer.from('Exam_Score\n82'),
  });
  await expect(page.locator('#upload-status')).toContainText('Missing required columns');
  await expect(body).toBeHidden();

  const sample = fileURLToPath(new URL('../../data/StudentPerformanceFactors.csv', import.meta.url));
  await picker.setInputFiles(sample);
  await expect(body).toBeVisible();
  await expect(page.locator('#summary-students')).toHaveText('6,607');
  await expectPlotsFitCards(page);

  const controls = ['#school-type', '#motivation-level', '#reset-filters']
    .map((id) => page.locator(id));
  const [school, motivation, reset] = await Promise.all(
    controls.map((control) => control.boundingBox()),
  );
  expect(school.x + school.width).toBeLessThan(motivation.x);
  expect(motivation.x + motivation.width).toBeLessThan(reset.x);
  expect(school.y + school.height).toBeCloseTo(reset.y + reset.height, 0);

  const [scatter, boxplot, histogram, explorer] = [
    '#scatter-card', '#boxplot-card', '#histogram-card', '#explorer-card',
  ].map((id) => page.locator(id));
  const [scatterBox, boxplotBox, histogramBox, explorerBox] = await Promise.all(
    [scatter, boxplot, histogram, explorer].map((card) => card.boundingBox()),
  );
  expect(scatterBox.y).toBeCloseTo(boxplotBox.y);
  expect(scatterBox.x + scatterBox.width).toBeLessThan(boxplotBox.x);
  expect(histogramBox.y).toBeGreaterThan(boxplotBox.y + boxplotBox.height);
  expect(explorerBox.y).toBeGreaterThan(histogramBox.y + histogramBox.height);
  expect(explorerBox.width).toBeCloseTo(boxplotBox.x + boxplotBox.width - scatterBox.x);

  await page.setViewportSize({ width: 390, height: 844 });
  await expect(page.locator('.parallel-axis-label tspan')).toHaveCount(10);
  await expectPlotsFitCards(page);
  const cards = await Promise.all(
    [scatter, boxplot, histogram, explorer].map((card) => card.boundingBox()),
  );
  for (let i = 1; i < cards.length; i += 1) {
    expect(cards[i].x).toBeCloseTo(cards[0].x);
    expect(cards[i].width).toBeCloseTo(cards[0].width);
    expect(cards[i].y).toBeGreaterThan(cards[i - 1].y + cards[i - 1].height);
  }
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(390);
});

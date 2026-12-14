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
  await page.setViewportSize({ width: 1920, height: 900 });
  await page.goto('/');
  const shell = page.locator('.dashboard-shell');
  const wideShell = await shell.boundingBox();
  expect(wideShell.width).toBeCloseTo(1600);
  expect(wideShell.x).toBeCloseTo(160);
  await page.setViewportSize({ width: 1280, height: 900 });
  expect((await shell.boundingBox()).width).toBeCloseTo(1280 * 0.96, 0);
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
  await expect(page.locator('#summary-high-score-rate')).toHaveText('24.6%');
  await expect(page.locator('#summary-high-score-rate-detail')).toContainText('Score > 69');
  await expectPlotsFitCards(page);

  const controls = ['#school-type', '#motivation-level', '#parental-involvement', '#reset-filters']
    .map((id) => page.locator(id));
  const [school, motivation, involvement, reset] = await Promise.all(
    controls.map((control) => control.boundingBox()),
  );
  expect(school.x + school.width).toBeLessThan(motivation.x);
  expect(motivation.x + motivation.width).toBeLessThan(involvement.x);
  expect(involvement.x + involvement.width).toBeLessThan(reset.x);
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

  await expect(page.locator('.chart-grid .chart-insight')).toHaveCount(4);
  await expect(page.locator('.chart-grid h2')).toHaveText([
    'More Study Hours Are Associated with Higher Exam Scores',
    'Median Exam Scores Are Similar Across Income Levels',
    'Exam Scores Concentrate Between 65 and 70',
    'Explore How Student Habits and Academic Performance Vary Together',
  ]);
  await expect(scatter.locator('.chart-insight')).toContainText('across 6,607 students');
  await expect(boxplot.locator('.chart-insight')).toContainText('median exam scores', { ignoreCase: true });
  await expect(histogram.locator('.chart-insight')).toContainText('most populated score interval');
  await expect(explorer.locator('.chart-insight')).toContainText('median attendance is 80%');
  await expect(scatter.locator('.legend')).toBeVisible();
  await expect(scatter.locator('.legend')).toContainText('Motivation');
  await expect(scatter.locator('.legendtext').filter({ hasText: /^Low$/ })).toBeVisible();
  await expect(page.getByRole('heading', { name: 'Data Notes & Limitations' })).toBeVisible();

  const scatterHelp = scatter.locator('.chart-help');
  await expect(scatterHelp.locator('p')).toBeHidden();
  await scatterHelp.locator('summary').focus();
  await page.keyboard.press('Enter');
  await expect(scatterHelp.locator('p')).toBeVisible();
  await page.keyboard.press('Space');
  await expect(scatterHelp.locator('p')).toBeHidden();

  await page.setViewportSize({ width: 390, height: 844 });
  const [mobileMotivation, mobileInvolvement, mobileReset] = await Promise.all(
    controls.slice(1).map((control) => control.boundingBox()),
  );
  expect(mobileInvolvement.y).toBeGreaterThan(mobileMotivation.y + mobileMotivation.height);
  expect(mobileReset.y).toBeGreaterThan(mobileInvolvement.y + mobileInvolvement.height);
  expect(mobileInvolvement.width).toBeCloseTo(mobileMotivation.width);
  const summaryGrid = page.locator('.summary-grid');
  const highScoreCard = summaryGrid.locator('.summary-card').last();
  expect((await highScoreCard.boundingBox()).width).toBeCloseTo((await summaryGrid.boundingBox()).width);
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
  const boxHelp = boxplot.locator('.chart-help');
  await boxHelp.locator('summary').click();
  await expect(boxHelp.locator('p')).toBeVisible();
  await expect(boxHelp.locator('p')).toContainText('Whiskers');
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(390);
});

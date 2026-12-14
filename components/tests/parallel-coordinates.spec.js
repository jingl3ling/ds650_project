import { expect, test } from '@playwright/test';
import { fileURLToPath } from 'node:url';

const HEADER = 'Hours_Studied,Attendance,Sleep_Hours,Previous_Scores,Exam_Score,'
  + 'Motivation_Level,School_Type,Family_Income,Parental_Involvement';

async function uploadStudents(page, name, rows) {
  await page.locator('#csv-upload input[type=file]').setInputFiles({
    name,
    mimeType: 'text/csv',
    buffer: Buffer.from([HEADER, ...rows].join('\n')),
  });
}

async function dragAxis(page, dimension, start, end) {
  const axis = page.locator(`#parallel-coordinates [data-dimension="${dimension}"] .overlay`);
  await axis.scrollIntoViewIfNeeded();
  const { x, y, width, height } = await axis.boundingBox();
  await page.mouse.move(x + width / 2, y + height * start);
  await page.mouse.down();
  await page.mouse.move(x + width / 2, y + height * end, { steps: 8 });
  await page.mouse.up();
}

test('D3 brushing filters the histogram and clears on request or replacement upload', async ({ page }) => {
  await page.goto('/');
  await uploadStudents(page, 'students.csv', [
    '6,50,7,60,60,Low,Public,Low,Low',
    '9,70,7,70,63,Medium,Public,Medium,Medium',
    '15,90,8,82,80,High,Public,Medium,Medium',
    '20,100,8,90,100,High,Private,High,High',
  ]);

  const explorer = page.locator('#parallel-coordinates');
  const count = explorer.getByRole('status');
  const histogram = page.locator('#exam-score-histogram .js-plotly-plot');
  const bars = histogram.locator('.barlayer .point');
  const axisRanges = () => histogram.evaluate((plot) => [
    plot._fullLayout.xaxis.range, plot._fullLayout.yaxis.range,
  ]);
  await expect(count).toHaveText('4 of 4 charted students selected');
  await expect(bars).toHaveCount(3);
  await expect.poll(axisRanges).toEqual([[60, 105], [0, 2.1]]);

  async function brushAttendance() {
    await dragAxis(page, 'Attendance', 0.13, 0.32);
    await expect(count).toHaveText('1 of 4 charted students selected');
    await expect(bars).toHaveCount(1);
    await expect.poll(axisRanges).toEqual([[60, 105], [0, 1.05]]);
    await expect(page.locator('#brush-status')).toContainText(/D3 brush.*Attendance .*%–.*%/);
    await expect(explorer.locator('.parallel-active-axes')).toContainText('Attendance (%)');
    await expect(explorer.locator('.parallel-line.is-selected')).toHaveCount(1);
    await expect(explorer.locator('.parallel-line.is-muted')).toHaveCount(3);
    await expect(explorer.locator('.parallel-lines path:last-child')).toHaveClass(/is-selected/);
  }

  await brushAttendance();
  await explorer.getByRole('button', { name: 'Clear Brushes' }).click();
  await expect(count).toHaveText('4 of 4 charted students selected');
  await expect(bars).toHaveCount(3);
  await expect.poll(axisRanges).toEqual([[60, 105], [0, 2.1]]);
  await expect(page.locator('#brush-status')).toContainText('D3 brush: None.');
  await expect(explorer.locator('.parallel-active-axes')).toHaveCount(0);
  await expect(explorer.locator('.parallel-line.is-muted')).toHaveCount(0);

  await dragAxis(page, 'Attendance', 0.45, 0.55);
  await expect(count).toHaveText('0 of 4 charted students selected');
  await expect(bars).toHaveCount(0);
  await explorer.getByRole('button', { name: 'Clear Brushes' }).click();
  await expect(count).toHaveText('4 of 4 charted students selected');

  await brushAttendance();
  await uploadStudents(page, 'replacement.csv', [
    '8,75,7,70,72,Medium,Public,Medium,Medium',
    '16,85,8,80,84,High,Public,High,High',
  ]);
  await expect(count).toHaveText('2 of 2 charted students selected');
  await expect(bars).toHaveCount(2);
  await expect(page.locator('#summary-exam-score-comparison')).toHaveText('Full upload: 78.00 · Change: 0.00 pts');
  await expect(page.locator('#summary-high-score-rate')).toHaveText('50.0%');
  await expect(page.locator('#summary-high-score-rate-detail')).toContainText('Score > 81');
  await expect(explorer.locator('.chart-insight')).toContainText('median study time is 12 hours');

  const sample = fileURLToPath(new URL('../../data/StudentPerformanceFactors.csv', import.meta.url));
  await page.locator('#csv-upload input[type=file]').setInputFiles(sample);
  await expect(count).toHaveText('6,607 of 6,607 charted students selected');
  await expect(explorer.locator('.parallel-line')).toHaveCount(6607);
  await expect(page.locator('#upload-interpretation')).toContainText('64.33');
  await expect(page.locator('#upload-interpretation')).toContainText('70.16');
});

test('global filters and brushing update the summary, and reset restores the upload', async ({ page }) => {
  await page.goto('/');
  const reset = page.locator('#reset-filters');
  await expect(reset).toBeHidden();
  await uploadStudents(page, 'students.csv', [
    '6,50,7,60,60,Low,Public,Low,Low',
    '7,70,7,70,70,High,Public,Medium,Medium',
    '12,80,8,82,80,High,Public,Medium,Medium',
    '20,90,8,86,90,High,Public,High,High',
    '25,100,8,90,100,High,Private,High,High',
  ]);

  const summaryCount = page.locator('#summary-students');
  const highScoreRate = page.locator('#summary-high-score-rate');
  const school = page.locator('#school-type');
  const motivation = page.locator('#motivation-level');
  const involvement = page.locator('#parental-involvement');
  const binWidth = page.locator('#score-bin-width');
  const explorer = page.locator('#parallel-coordinates');
  await expect(summaryCount).toHaveText('5');
  await expect(highScoreRate).toHaveText('20.0%');
  await school.click();
  await page.getByRole('listbox').getByText('Public', { exact: true }).click();
  await expect(summaryCount).toHaveText('4');
  await expect(explorer.locator('.chart-insight')).toContainText('median attendance is 75%');
  await motivation.click();
  await page.getByRole('listbox').getByText('High', { exact: true }).click();
  await expect(summaryCount).toHaveText('3');
  await expect(explorer.getByRole('status')).toHaveText('3 of 3 charted students selected');

  await binWidth.click();
  await page.getByRole('listbox').getByText('10 points', { exact: true }).click();
  await dragAxis(page, 'Attendance', 0.34, 0.46);
  await expect(summaryCount).toHaveText('1');
  await expect(highScoreRate).toHaveText('0.0%');
  await expect(page.locator('#summary-high-score-rate-comparison')).toHaveText('Full upload: 20.0% · Change: -20.0 pp');
  await expect(page.locator('#summary-high-score-rate-detail')).toContainText('Score > 90');
  await expect(explorer.locator('.chart-insight')).toHaveText('Five measures describe each complete student profile.');
  await expect(page.locator('#summary-study-hours')).toHaveText('12.0');
  await expect(page.locator('#summary-attendance')).toHaveText('80.0%');
  await expect(page.locator('#summary-attendance-comparison')).toHaveText('Full upload: 78.0% · Change: +2.0 pp');
  await involvement.click();
  const options = page.getByRole('listbox').getByRole('option');
  await expect(options).toHaveText(['All involvement levels', 'Low', 'Medium', 'High']);
  await options.getByText('Medium', { exact: true }).click();
  await expect(explorer.getByRole('status')).toHaveText('2 of 2 charted students selected');
  await expect(summaryCount).toHaveText('2');
  await expect(page.locator('#brush-status')).toContainText('D3 brush: None.');
  await expect(page.locator('#upload-interpretation')).toContainText(
    'Low 60.00 (n=1), Medium 75.00 (n=2), High 95.00 (n=2). The highest and lowest means differ by 35.00 points',
  );
  await dragAxis(page, 'Attendance', 0.34, 0.46);
  await expect(summaryCount).toHaveText('1');
  await expect(page.locator('#brush-status')).toContainText('School Type: Public · Motivation Level: High · Parental Involvement: Medium · Selected: 1 of 5 students');

  await reset.click();
  await expect(summaryCount).toHaveText('5');
  await expect(highScoreRate).toHaveText('20.0%');
  await expect(page.locator('#summary-high-score-rate-comparison')).toHaveText('Full upload: 20.0% · Change: 0.0 pp');
  await expect(school).toContainText('All school types');
  await expect(motivation).toContainText('All motivation levels');
  await expect(involvement).toContainText('All involvement levels');
  await expect(binWidth).toContainText('5 points');
  await expect(explorer.getByRole('button', { name: 'Clear Brushes' })).toBeDisabled();
  await expect(page.locator('#summary-attendance-comparison')).toHaveText('Full upload: 78.0% · Change: 0.0 pp');
  await expect(page.locator('#brush-status')).toContainText('School Type: All · Motivation Level: All · Parental Involvement: All · Selected: 5 of 5 students');
  await expect(page.locator('#brush-status')).toContainText('D3 brush: None.');

  await dragAxis(page, 'Attendance', 0.34, 0.46);
  await expect(summaryCount).toHaveText('1');
  await reset.click();
  await expect(summaryCount).toHaveText('5');

  await involvement.click();
  await options.getByText('High', { exact: true }).click();
  await expect(summaryCount).toHaveText('2');
  await uploadStudents(page, 'invalid.csv', ['8,75,7,70,72,Medium,Public,Medium']);
  await expect(page.locator('#upload-status')).toContainText('Upload failed');
  await expect(involvement).toContainText('High');
  await expect(summaryCount).toHaveText('2');
  await uploadStudents(page, 'replacement.csv', [
    '8,75,7,70,72,Medium,Public,Medium,Low',
    '16,85,8,80,84,High,Public,High,',
  ]);
  await expect(involvement).toContainText('All involvement levels');
  await expect(summaryCount).toHaveText('2');
  await involvement.click();
  await expect(options).toHaveText(['All involvement levels', 'Low']);
});

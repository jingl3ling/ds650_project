import { expect, test } from '@playwright/test';
import { fileURLToPath } from 'node:url';

const HEADER = 'Hours_Studied,Attendance,Sleep_Hours,Previous_Scores,Exam_Score,'
  + 'Motivation_Level,School_Type,Family_Income';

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
    '6,50,7,60,60,Low,Public,Low',
    '9,70,7,70,70,Medium,Public,Medium',
    '15,90,8,82,80,High,Public,Medium',
    '20,100,8,90,100,High,Private,High',
  ]);

  const explorer = page.locator('#parallel-coordinates');
  const count = explorer.getByRole('status');
  const bars = page.locator('#exam-score-histogram .barlayer .point');
  await expect(count).toHaveText('4 of 4 charted students selected');
  await expect(bars).toHaveCount(4);

  async function brushAttendance() {
    await dragAxis(page, 'Attendance', 0.13, 0.32);
    await expect(count).toHaveText('1 of 4 charted students selected');
    await expect(bars).toHaveCount(1);
    await expect(page.locator('#brush-status')).toContainText('Active brush: Attendance.');
    await expect(explorer.locator('.parallel-active-axes')).toContainText('Attendance (%)');
    await expect(explorer.locator('.parallel-line.is-selected')).toHaveCount(1);
    await expect(explorer.locator('.parallel-line.is-muted')).toHaveCount(3);
    await expect(explorer.locator('.parallel-lines path:last-child')).toHaveClass(/is-selected/);
  }

  await brushAttendance();
  await explorer.getByRole('button', { name: 'Clear Brushes' }).click();
  await expect(count).toHaveText('4 of 4 charted students selected');
  await expect(bars).toHaveCount(4);
  await expect(page.locator('#brush-status')).toBeHidden();
  await expect(explorer.locator('.parallel-active-axes')).toHaveCount(0);
  await expect(explorer.locator('.parallel-line.is-muted')).toHaveCount(0);

  await dragAxis(page, 'Attendance', 0.45, 0.55);
  await expect(count).toHaveText('0 of 4 charted students selected');
  await expect(bars).toHaveCount(0);
  await explorer.getByRole('button', { name: 'Clear Brushes' }).click();
  await expect(count).toHaveText('4 of 4 charted students selected');

  await brushAttendance();
  await uploadStudents(page, 'replacement.csv', [
    '8,75,7,70,72,Medium,Public,Medium',
    '16,85,8,80,84,High,Public,High',
  ]);
  await expect(count).toHaveText('2 of 2 charted students selected');
  await expect(bars).toHaveCount(2);

  const sample = fileURLToPath(new URL('../../data/StudentPerformanceFactors.csv', import.meta.url));
  await page.locator('#csv-upload input[type=file]').setInputFiles(sample);
  await expect(count).toHaveText('6,607 of 6,607 charted students selected');
  await expect(explorer.locator('.parallel-line')).toHaveCount(6607);
});

test('global filters and brushing update the summary, and reset restores the upload', async ({ page }) => {
  await page.goto('/');
  const reset = page.locator('#reset-filters');
  await expect(reset).toBeHidden();
  await uploadStudents(page, 'students.csv', [
    '6,50,7,60,60,Low,Public,Low',
    '7,70,7,70,70,High,Public,Medium',
    '12,80,8,82,80,High,Public,Medium',
    '20,90,8,86,90,High,Public,High',
    '25,100,8,90,100,High,Private,High',
  ]);

  const summaryCount = page.locator('#summary-students');
  const school = page.locator('#school-type');
  const motivation = page.locator('#motivation-level');
  const binWidth = page.locator('#score-bin-width');
  const explorer = page.locator('#parallel-coordinates');
  await expect(summaryCount).toHaveText('5');
  await school.click();
  await page.getByRole('listbox').getByText('Public', { exact: true }).click();
  await expect(summaryCount).toHaveText('4');
  await motivation.click();
  await page.getByRole('listbox').getByText('High', { exact: true }).click();
  await expect(summaryCount).toHaveText('3');
  await expect(explorer.getByRole('status')).toHaveText('3 of 3 charted students selected');

  await binWidth.click();
  await page.getByRole('listbox').getByText('10 points', { exact: true }).click();
  await dragAxis(page, 'Attendance', 0.40, 0.60);
  await expect(summaryCount).toHaveText('1');
  await expect(page.locator('#summary-study-hours')).toHaveText('12.0');
  await expect(page.locator('#summary-attendance')).toHaveText('80.0%');

  await reset.click();
  await expect(summaryCount).toHaveText('5');
  await expect(school).toContainText('All school types');
  await expect(motivation).toContainText('All motivation levels');
  await expect(binWidth).toContainText('5 points');
  await expect(explorer.getByRole('button', { name: 'Clear Brushes' })).toBeDisabled();

  await dragAxis(page, 'Attendance', 0.34, 0.46);
  await expect(summaryCount).toHaveText('1');
  await reset.click();
  await expect(summaryCount).toHaveText('5');
});

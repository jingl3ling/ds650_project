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
    const axis = explorer.locator('[data-dimension="Attendance"] .overlay');
    await axis.scrollIntoViewIfNeeded();
    const { x, y, width, height } = await axis.boundingBox();
    await page.mouse.move(x + width / 2, y + height * 0.13);
    await page.mouse.down();
    await page.mouse.move(x + width / 2, y + height * 0.32, { steps: 8 });
    await page.mouse.up();
    await expect(count).toHaveText('1 of 4 charted students selected');
    await expect(bars).toHaveCount(1);
  }

  await brushAttendance();
  await explorer.getByRole('button', { name: 'Clear Brushes' }).click();
  await expect(count).toHaveText('4 of 4 charted students selected');
  await expect(bars).toHaveCount(4);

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

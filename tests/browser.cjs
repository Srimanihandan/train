const { chromium } = require('playwright-core');
const assert = require('node:assert/strict');
const base = process.env.TEST_ORIGIN || 'http://127.0.0.1:4173';

async function main() {
  const browser = await chromium.launch({ channel: 'chrome', headless: true });
  try {
    const page = await browser.newPage({ viewport: { width: 1366, height: 850 } });
    const errors = [];
    page.setDefaultTimeout(10_000);
    page.on('pageerror', e => errors.push(e.message));
    // Keep CI independent of image hosts, fonts and external integrations.
    await page.route('**/*', route => {
      const origin = new URL(route.request().url()).origin;
      return origin === base ? route.continue() : route.abort();
    });
    await page.goto(base);
    await page.locator('#previous_delay_min').fill('10');
    await page.getByRole('button', { name:'Predict Delay' }).click();
    await page.getByText('Browser demo · 8 trees', {exact:true}).waitFor();
    await page.getByText('10.2', {exact:true}).waitFor();
    await page.getByRole('button', {name:'Reset'}).click();
    await page.getByText('Ready to predict').waitFor();
    assert.deepEqual(errors, []);
    console.log('Browser check passed');
  } finally {
    await browser.close();
  }
}
main().catch(error => { console.error(error); process.exitCode = 1; });

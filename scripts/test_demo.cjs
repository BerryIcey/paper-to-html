const path = require('node:path');
const assert = require('node:assert/strict');
const { pathToFileURL } = require('node:url');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');

async function checkDemo(browser, relativePath) {
  const page = await browser.newPage({viewport:{width:1280,height:900}});
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  try {
    await page.goto(pathToFileURL(path.resolve(__dirname, '../demo', relativePath)).href);
    const image = page.locator('[data-reader-panel]:not([hidden]) [data-reader-zoom]').first();
    const preview = page.locator('#reader-zoom');
    await image.press('Enter');
    assert.ok(await preview.evaluate(dialog => dialog.open), 'Enter opens the preview');
    await page.keyboard.press('Escape');
    await image.click();
    assert.ok(await preview.evaluate(dialog => dialog.open), 'Click opens the preview');
    await page.keyboard.press('Escape');
    assert.ok(await image.evaluate(element => element === document.activeElement), 'Preview restores focus');

    const tabs = page.locator('[data-reader-tab]');
    await tabs.first().press('ArrowRight');
    assert.equal(await tabs.nth(1).getAttribute('aria-selected'), 'true', 'Arrow key switches the demo panel');
    assert.equal(await page.locator('.reader-legend-grid span').count(), 1, 'Show the single category used by the synthetic demo');
    await page.setViewportSize({width:390,height:844});
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1), false);
    assert.deepEqual(errors, []);
  } finally {
    await page.close();
  }
}

(async () => {
  const browser = await chromium.launch({
    headless:true, executablePath:process.env.READER_BROWSER_EXECUTABLE || undefined,
  });
  try {
    await checkDemo(browser, 'paper-reading.html');
    await checkDemo(browser, 'en/paper-reading.html');
    console.log('PASS both demos: keyboard and click preview, focus return, arrow tabs, legend, and narrow layout.');
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error);process.exitCode=1; });

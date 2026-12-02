import { chromium } from 'playwright';
import assert from 'node:assert/strict';

const browser = await chromium.launch({
  headless: true,
  args: ['--enable-webgl', '--ignore-gpu-blocklist', '--use-gl=angle', '--use-angle=swiftshader']
});
const errors = [];
const failedRequests = [];
try {
  const context = await browser.newContext({
    viewport: { width: 393, height: 852 },
    screen: { width: 393, height: 852 },
    deviceScaleFactor: 1,
    isMobile: true,
    hasTouch: true
  });
  const page = await context.newPage();
  page.on('pageerror', error => errors.push(error.message));
  page.on('requestfailed', request => failedRequests.push({
    url: request.url(),
    error: request.failure()?.errorText ?? 'unknown'
  }));

  const response = await page.goto('http://127.0.0.1:4173/', {
    waitUntil: 'domcontentloaded',
    timeout: 45000
  });
  assert.equal(response?.status(), 200, 'The app must return HTTP 200');

  await page.waitForSelector('#scene canvas', { state: 'attached', timeout: 60000 });
  await page.waitForFunction(() => {
    const canvas = document.querySelector('#scene canvas');
    return canvas && canvas.width > 0 && canvas.height > 0;
  }, { timeout: 60000 });

  assert.equal(await page.locator('#objectName').textContent(), 'الشمس');
  assert.ok(await page.locator('#planetList .planet').count() >= 9,
    'The celestial-body list should contain the Sun and planets');

  await page.locator('#objectSearch').fill('المريخ');
  const mars = page.locator('#planetList button[aria-label="انتقال إلى المريخ"]');
  await mars.waitFor({ state: 'visible', timeout: 10000 });
  await mars.click();
  await page.waitForFunction(() => document.querySelector('#objectName')?.textContent === 'المريخ');

  await page.locator('#pause').click();
  assert.match(await page.locator('#pause').textContent(), /استئناف/);
  await page.locator('#zoomIn').click();
  await page.locator('#home').click();

  assert.deepEqual(errors, [], 'No uncaught JavaScript exceptions should occur');
  const externalAssetFailures = failedRequests.filter(item => !item.url.startsWith('http://127.0.0.1:4173/'));
  console.log(JSON.stringify({
    result: 'PASS',
    viewport: '393x852 mobile',
    httpStatus: response.status(),
    canvas: await page.locator('#scene canvas').evaluate(c => ({ width: c.width, height: c.height })),
    bodySelection: await page.locator('#objectName').textContent(),
    visibleBodyButtons: await page.locator('#planetList .planet:not([hidden])').count(),
    uncaughtErrors: errors,
    failedRequests
  }, null, 2));
  await context.close();
} catch (error) {
  console.error(JSON.stringify({ result: 'FAIL', message: error.message, uncaughtErrors: errors, failedRequests }, null, 2));
  process.exitCode = 1;
} finally {
  await browser.close();
}

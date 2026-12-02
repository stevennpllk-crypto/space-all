import { chromium } from 'playwright';
import assert from 'node:assert/strict';

const browser = await chromium.launch({
  headless: true,
  args: ['--enable-webgl', '--ignore-gpu-blocklist', '--use-gl=angle', '--use-angle=swiftshader']
});
const errors = [];
const failedRequests = [];
const expectedLocalTextures = [
  'sun.jpg', 'mercury.jpg', 'venus.jpg', 'earth.jpg', 'mars.jpg',
  'jupiter.jpg', 'saturn.jpg', 'uranus.jpg', 'neptune.jpg', 'moon.jpg',
  'io.jpg', 'europa.jpg', 'ganymede.jpg', 'callisto.jpg', 'titan.jpg', 'triton.jpg',
  'enceladus.jpg', 'rhea.jpg', 'miranda.jpg', 'ariel.jpg', 'umbriel.jpg', 'titania.jpg', 'oberon.jpg', 'lunar_elevation.jpg'
];
const localTextureResponses = [];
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
  const localTextureReady = new Promise((resolve, reject) => {
    const timeout = setTimeout(() => reject(new Error('Timed out waiting for bundled local textures')), 30000);
    page.on('response', response => {
      const marker = '/assets/textures/';
      const index = response.url().indexOf(marker);
      if (index < 0) return;
      const file = response.url().slice(index + marker.length).split('?')[0];
      localTextureResponses.push({ file, status: response.status() });
      if (expectedLocalTextures.every(name => localTextureResponses.some(item => item.file === name))) {
        clearTimeout(timeout);
        resolve();
      }
    });
  });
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
  const lighting = page.locator('#lighting');
  assert.equal(await lighting.getAttribute('aria-pressed'), 'false');
  await lighting.click();
  assert.equal(await lighting.getAttribute('aria-pressed'), 'true', 'High-contrast lighting must enable');
  await lighting.click();
  assert.equal(await lighting.getAttribute('aria-pressed'), 'false', 'Balanced lighting must restore');
  await page.locator('#navObjects').click();
  assert.equal(await page.locator('#navObjects').getAttribute('aria-pressed'), 'true');
  await page.locator('.panel').waitFor({ state: 'visible' });
  await page.locator('#navInfo').click();
  assert.equal(await page.locator('#navInfo').getAttribute('aria-pressed'), 'true');
  await page.locator('.panel').waitFor({ state: 'hidden' });
  await page.locator('#navControls').click();
  assert.equal(await page.locator('#navControls').getAttribute('aria-pressed'), 'true');
  const joystick = page.locator('#moveStick');
  await joystick.waitFor({ state: 'visible' });
  const stickBox = await joystick.boundingBox();
  assert.ok(stickBox, 'Mobile virtual joystick must be visible');
  await page.mouse.move(stickBox.x + stickBox.width / 2, stickBox.y + stickBox.height / 2);
  await page.mouse.down();
  await page.mouse.move(stickBox.x + stickBox.width * .78, stickBox.y + stickBox.height / 2, { steps: 3 });
  assert.notEqual(await page.locator('#moveKnob').evaluate(el => el.style.transform), 'translate(0px,0px)', 'Joystick knob must respond to pointer movement');
  await page.mouse.up();
  assert.equal(await page.locator('#moveKnob').evaluate(el => el.style.transform), 'translate(0px,0px)', 'Joystick must recenter after release');
  await page.locator('#stopMove').click();
  const allBodies = await page.locator('#planetList .planet').allTextContents();
  assert.ok(allBodies.length >= 20,
    'The celestial-body list should include planets and the documented moons');

  await page.locator('#objectSearch').fill('المريخ');
  const mars = page.locator('#planetList button[aria-label="انتقال إلى المريخ"]');
  await mars.waitFor({ state: 'visible', timeout: 10000 });
  await mars.click();
  await page.waitForFunction(() => document.querySelector('#objectName')?.textContent === 'المريخ');
  const marsSelectionVerified = await page.locator('#objectName').textContent();
  assert.equal(marsSelectionVerified, 'المريخ');

  // Exercise every celestial body while remote texture hosts may be unavailable.
  await page.locator('#objectSearch').fill('');
  for (const name of allBodies) {
    const bodyButton = page.locator('#planetList button').filter({ hasText: name }).first();
    await bodyButton.click();
    await page.waitForFunction(expected => document.querySelector('#objectName')?.textContent === expected, name);
  }

  await page.locator('#pause').click();
  assert.match(await page.locator('#pause').textContent(), /استئناف/);
  await page.locator('#zoomIn').click();
  await page.locator('#home').click();
  await localTextureReady;
  const missingOrFailedLocalTextures = expectedLocalTextures.filter(name =>
    !localTextureResponses.some(item => item.file === name && item.status === 200)
  );
  assert.deepEqual(missingOrFailedLocalTextures, [],
    'All bundled 2K planet and selected moon maps must load locally with HTTP 200');

  assert.deepEqual(errors, [], 'No uncaught JavaScript exceptions should occur');
  const externalAssetFailures = failedRequests.filter(item => !item.url.startsWith('http://127.0.0.1:4173/'));
  // Repeat the core journey with remote texture hosts blocked. The Three.js module CDN remains available.
  const offlinePage = await context.newPage();
  const offlineErrors = [];
  offlinePage.on('pageerror', error => offlineErrors.push(error.message));
  const blockedTextureHosts = new Set([
    'cdn.solarsystemscope.com',
    'svs.gsfc.nasa.gov',
    'space.jpl.nasa.gov'
  ]);
  await offlinePage.route('https://**/*', route => {
    const host = new URL(route.request().url()).hostname;
    return blockedTextureHosts.has(host) ? route.abort('internetdisconnected') : route.continue();
  });
  const offlineResponse = await offlinePage.goto('http://127.0.0.1:4173/', {
    waitUntil: 'domcontentloaded',
    timeout: 45000
  });
  assert.equal(offlineResponse?.status(), 200, 'Offline-texture mode must return HTTP 200');
  await offlinePage.waitForSelector('#scene canvas', { state: 'attached', timeout: 60000 });
  await offlinePage.waitForFunction(() => {
    const canvas = document.querySelector('#scene canvas');
    return canvas && canvas.width > 0 && canvas.height > 0;
  }, { timeout: 60000 });
  const offlineBodies = await offlinePage.locator('#planetList .planet').allTextContents();
  assert.ok(offlineBodies.length >= 20, 'Offline-texture mode must expose the celestial-body list');
  for (const name of offlineBodies) {
    const bodyButton = offlinePage.locator('#planetList button').filter({ hasText: name }).first();
    await bodyButton.click();
    await offlinePage.waitForFunction(expected => document.querySelector('#objectName')?.textContent === expected, name);
  }
  assert.deepEqual(offlineErrors, [], 'Offline texture fallback must not cause uncaught JavaScript exceptions');
  await offlinePage.close();

  console.log(JSON.stringify({
    result: 'PASS',
    viewport: '393x852 mobile',
    httpStatus: response.status(),
    canvas: await page.locator('#scene canvas').evaluate(c => ({ width: c.width, height: c.height })),
    marsSelectionVerified,
    celestialBodiesSelected: allBodies.length,
    finalSelection: await page.locator('#objectName').textContent(),
    visibleBodyButtons: await page.locator('#planetList .planet:not([hidden])').count(),
    externalAssetFailures,
    localTextureResponses,
    offlineTextureFallback: { result: 'PASS', celestialBodiesSelected: offlineBodies.length, blockedHosts: [...blockedTextureHosts], uncaughtErrors: offlineErrors },
    uncaughtErrors: errors,
    failedRequests
  }, null, 2));
  await context.close();
} catch (error) {
  console.error(JSON.stringify({ result: 'FAIL', message: error.message, uncaughtErrors: errors, localTextureResponses, failedRequests }, null, 2));
  process.exitCode = 1;
} finally {
  await browser.close();
}

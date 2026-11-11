/* Print the static script HTML using the repository's existing Playwright. */
const fs = require('node:fs');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium } = require(path.resolve(__dirname, '../../../apps/client/node_modules/playwright'));

async function main() {
  const data = JSON.parse(fs.readFileSync(path.join(__dirname, 'script.json'), 'utf8'));
  const browser = await chromium.launch({ headless: true, ...(process.platform === 'win32' ? { channel: 'msedge' } : {}) });
  try {
    const page = await browser.newPage({ viewport: { width: 794, height: 1123 } });
    for (const person of data.presenters) {
      const stem = path.join(__dirname, person.file);
      await page.goto(pathToFileURL(`${stem}.html`).href);
      await page.pdf({ path: `${stem}.pdf`, preferCSSPageSize: true, printBackground: true });
      console.log(`${person.file}.pdf`);
    }
  } finally {
    await browser.close();
  }
}

main().catch(error => { console.error(error); process.exitCode = 1; });

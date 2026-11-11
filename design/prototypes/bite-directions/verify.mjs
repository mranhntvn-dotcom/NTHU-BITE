// Browser verification uses the project's installed Playwright without new packages.
import {createRequire} from 'node:module';
import {mkdir,writeFile} from 'node:fs/promises';
import assert from 'node:assert/strict';
const require=createRequire(new URL('../../../apps/client/package.json',import.meta.url));
const {chromium}=require('playwright');
const target=process.env.BITE_DESIGN_URL||'http://127.0.0.1:4178';
const out=new URL('../../../.cache/bite-design-directions/',import.meta.url);
await mkdir(out,{recursive:true});
const browser=await chromium.launch({headless:true});
const errors=[];
const checks=[];
try {
  const page=await browser.newPage({viewport:{width:1440,height:1000}});
  page.on('pageerror',e=>errors.push(e.message));
  page.on('console',m=>{if(m.type()==='error')errors.push(m.text());});
  for(let v=1;v<=3;v++) {
    await page.goto(`${target}/?v=${v}`);
    await page.waitForLoadState('networkidle');
    await page.locator('h1').waitFor();
    await page.evaluate(()=>document.fonts.ready);
    await page.waitForFunction(()=>!window.gsap?.isTweening(document.querySelector('h1')));
    await page.screenshot({path:new URL(`direction-${v}-desktop.png`,out).pathname,fullPage:true});
    const missing=await page.locator('img').evaluateAll(imgs=>imgs.filter(i=>!i.complete||i.naturalWidth===0).map(i=>i.src));
    assert.deepEqual(missing,[],`Missing images in ${v}`);
    for(const tab of ['planner','feed','table','profile','discover']) {
      await page.locator(`.app-nav [data-tab="${tab}"]`).click();
      await page.locator('h1').waitFor();
      assert.equal(await page.locator(`.app-nav [aria-current="page"]`).getAttribute('data-tab'),tab);
    }
    for(const width of [320,390,768,1280,1440]) {
      await page.setViewportSize({width,height:width<800?844:1000});
      for(const tab of ['discover','planner','feed','table','profile']) {
        await page.locator(`.app-nav [data-tab="${tab}"]`).click();
        const overflow=await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1);
        assert.equal(overflow,false,`Overflow: variant ${v}, ${tab}, width ${width}`);
      }
      await page.locator('.app-nav [data-tab="discover"]').click();
      if(width===390){await page.waitForFunction(()=>!window.gsap?.isTweening(document.querySelector('h1')));await page.screenshot({path:new URL(`direction-${v}-mobile.png`,out).pathname});}
    }
    checks.push(`Direction ${v}: all 5 tabs, 5 widths, images and desktop/mobile screenshots`);
  }
  await page.setViewportSize({width:1440,height:1000});
  await page.goto(`${target}/?v=2`);await page.waitForLoadState('networkidle');
  await page.keyboard.press('3');await page.waitForFunction(()=>document.body.dataset.direction==='night');
  await page.reload();await page.waitForFunction(()=>document.body.dataset.direction==='night');
  assert.equal(await page.locator('.proto-picker [aria-current=true]').textContent(),'Night');
  await page.locator('#bibi-input').fill('noodles under 80');
  await page.keyboard.press('1');
  assert.equal(await page.locator('#bibi-input').inputValue(),'noodles under 801');
  assert.equal(await page.locator('.proto-picker [aria-current=true]').textContent(),'Night');
  await page.locator('#bibi-input').fill('under 65');
  await page.locator('#bibi-form button').click();
  const prices=await page.locator('.dish-bottom b').allTextContents();
  assert(prices.length>0&&prices.every(p=>Number(p.replace(/\D/g,''))<=65));
  await page.locator('[data-filter=all]').click();
  await page.locator('[data-dish="1"]').first().click();
  await page.locator('dialog [data-add="1"]').click();
  assert.equal(await page.locator('.app-nav [aria-current=page]').getAttribute('data-tab'),'planner');
  await page.locator('[data-attend]').first().click();
  assert.equal(await page.locator('[data-attend]').first().getAttribute('aria-pressed'),'true');
  const plannedCount=await page.locator('.meal-slot').count();
  await page.locator('[data-action=copy-plan]').click();
  assert.equal(await page.locator('[data-day="1"]').getAttribute('aria-pressed'),'true');
  assert.equal(await page.locator('.meal-slot').count(),plannedCount);
  await page.locator('.app-nav [data-tab=table]').click();
  await page.locator('[data-party="1"]').first().click();
  await page.locator('[data-join="1"]').click();
  await page.locator('#chat-form input').fill('See you at lunch!');await page.locator('#chat-form button').click();
  assert.match(await page.locator('#party-messages').textContent(),/See you at lunch/);
  await page.keyboard.press('Escape');
  await page.locator('[data-action=create-table]').click();
  await page.locator('#table-form [name=name]').fill('Prototype lunch club');
  await page.locator('#table-form button').click();
  assert(await page.getByRole('heading',{name:'Prototype lunch club'}).isVisible());
  await page.locator('.app-nav [data-tab=feed]').click();
  await page.locator('[data-like=m]').click();assert.equal(await page.locator('[data-like=m]').getAttribute('aria-pressed'),'true');
  await page.locator('[data-comment=m]').click();await page.locator('#comment-form textarea').fill('A lovely lunch.');await page.locator('#comment-form button').click();
  assert.match(await page.locator('.post').first().textContent(),/A lovely lunch/);
  await page.locator('[data-action=compose]').click();
  await page.locator('#post-form [name=title]').fill('<img src=x onerror=alert(1)>');
  await page.locator('#post-form textarea').fill('Escaped sample content');await page.locator('#post-form button').click();
  assert.equal(await page.locator('.post h3').first().textContent(),'<img src=x onerror=alert(1)>');
  assert.equal(await page.locator('.post h3 img').count(),0);
  await page.locator('.app-nav [data-tab=profile]').click();
  await page.locator('[data-rank=guild]').click();assert.equal(await page.locator('.rank-row').count(),3);
  await page.locator('[data-map=XiaoChiBu]').click();assert.match(await page.locator('.map-info').textContent(),/XiaoChiBu/);
  await page.locator('[data-action=photobooth]').first().click();await page.locator('[data-action=share-strip]').click();
  await page.locator('[data-action=confirm-strip]').click();assert.match(await page.locator('#consent-error').textContent(),/Confirm permission/);
  await page.locator('#photo-consent').check();await page.locator('[data-action=confirm-strip]').click();
  assert.equal(await page.locator('.app-nav [aria-current=page]').getAttribute('data-tab'),'feed');
  checks.push('Picker persistence, input keyboard isolation, sample search, planner, attendance, tables, chat, likes, comments, escaped content, leaderboard, heatmap, sharing consent');
  await page.locator('.app-nav [data-tab=profile]').click();
  await page.locator('[data-action=photobooth]').first().click();
  const download=page.waitForEvent('download');await page.locator('[data-action=download-strip]').click();
  assert.equal((await download).suggestedFilename(),'bite-sample-photobooth.png');await page.keyboard.press('Escape');
  await page.emulateMedia({reducedMotion:'reduce'});
  await page.goto(`${target}/?v=2`);await page.waitForLoadState('networkidle');
  assert.equal(await page.locator('h1').evaluate(e=>getComputedStyle(e).opacity),'1');
  await page.locator('.app-nav [data-tab=profile]').click();
  await page.locator('[data-action=settings]').click();
  await page.keyboard.press('Tab');
  assert(await page.evaluate(()=>document.activeElement.closest('dialog')!==null));
  await page.keyboard.press('Escape');assert.equal(await page.locator('dialog').evaluate(d=>d.open),false);
  checks.push('PNG download, reduced motion visibility, modal keyboard containment and Escape');
  assert.deepEqual(errors,[],'Browser console/page errors');
  console.log(JSON.stringify({passed:true,checks,errors,screenshots:out.pathname},null,2));
  await writeFile(new URL('result.json',out),JSON.stringify({passed:true,checks,errors},null,2)+'\n');
} finally {await browser.close();}

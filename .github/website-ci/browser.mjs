import { chromium, expect } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';
import assert from 'node:assert/strict';
import { mkdir } from 'node:fs/promises';
import path from 'node:path';
import { engagementTests } from './engagement-test.mjs';
const origin = process.env.SITE_ORIGIN ?? 'http://127.0.0.1:8765';
assert.match(origin, /^http:\/\/127\.0\.0\.1:\d+$/);
const widths = [320,390,768,1440];
const pages = [
  ['/', 'home'],['/about/','about'],['/products/','products'],
  ['/products/smart-campus/','smart-campus'],['/contact/','contact'],['/request-demo/','request-demo'],
  ['/privacy/','privacy'],['/about.html','legacy-about'],['/contact.html','legacy-contact'],['/projects.html','legacy-projects'],['/404.html','not-found']
];
const save = process.env.SCREENSHOT_DIR;
if (save) await mkdir(save,{recursive:true});
const browser = await chromium.launch({headless:true, ...(process.env.CHROMIUM_BIN ? {executablePath:process.env.CHROMIUM_BIN} : {}),args:['--disable-dev-shm-usage']});
let count=0;
try {
  for (const width of widths) {
    const context=await browser.newContext({viewport:{width,height:width===1440?1000:844},deviceScaleFactor:1});
    const external=[];
    await context.route('**/*', async route => {
      if (route.request().url().startsWith(origin+'/')) await route.continue();
      else { external.push(route.request().url()); await route.abort(); }
    });
    const page=await context.newPage();
    const errors=[],bad=[];
    page.on('pageerror',error=>errors.push(error.name));
    page.on('response',res=>{if(res.status()>=400)bad.push(res.status());});
    for (const [url,label] of pages) {
      const response=await page.goto(origin+url,{waitUntil:'networkidle'});
      assert.equal(response.status(),200);
      await page.evaluate(()=>document.fonts.ready);
      await expect(page.locator('h1')).toHaveCount(1);
      assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true, label+' horizontal overflow '+width);
      const axe=await new AxeBuilder({page}).withTags(['wcag2a','wcag2aa','wcag21aa']).analyze();
      assert.deepEqual(axe.violations.map(v=>({id:v.id,targets:v.nodes.map(n=>n.target)})),[],label+' axe '+width);
      await page.keyboard.press('Tab');
      await expect(page.getByRole('link',{name:'Skip to content'})).toBeFocused();
      await page.keyboard.press('Enter');
      await expect(page.locator('#main')).toBeFocused();
      if(width<=950){
        const menu=page.getByRole('button',{name:'Menu'});
        await expect(menu).toBeVisible();
        await menu.focus();await page.keyboard.press('Enter');
        await expect(menu).toHaveAttribute('aria-expanded','true');
        await expect(page.getByRole('navigation',{name:'Main navigation'}).getByRole('link',{name:'Products',exact:true})).toBeVisible();
        const menuAxe=await new AxeBuilder({page}).withTags(['wcag2a','wcag2aa','wcag21aa']).analyze();
        assert.deepEqual(menuAxe.violations.map(v=>v.id),[],label+' open menu axe');
        await page.keyboard.press('Escape');await expect(menu).toBeFocused();await expect(menu).toHaveAttribute('aria-expanded','false');
      }else await expect(page.getByRole('navigation',{name:'Main navigation'})).toBeVisible();
      assert.equal(await page.locator('form').count(),url==='/request-demo/'?1:0);
      assert.equal(await page.evaluate(()=>localStorage.length+sessionStorage.length),0);
      if(url==='/products/smart-campus/'){
        await page.getByText('Is the full school ERP available?',{exact:true}).focus();
        await page.keyboard.press('Enter');
        await expect(page.getByText('The arranged demonstration focuses on verified sign-in and authorized school access.',{exact:false})).toBeVisible();
      }
      if(url==='/request-demo/'){
        const form=page.locator('#demo-enquiry');
        await expect(form).toHaveAttribute('data-accepting','false');
        await expect(form.locator('input,select')).toHaveCount(6);
        for (const field of await form.locator('input,select,button').all()) await expect(field).toBeDisabled();
        await expect(page.locator('.enquiry-received')).toBeHidden();
        await expect(page.getByText('Enquiries are not open at present.')).toBeVisible();
        await expect(page.locator('.journey-scene:not([hidden])')).toHaveCount(1);
        await page.getByRole('button',{name:'Examinations',exact:true}).click();
        await expect(page.locator('#journey-5')).toBeVisible();
        await expect(page.locator('#journey-5').getByText('Planned solution illustration')).toBeVisible();
      }
      if(url==='/contact/') assert.match(await page.getByRole('link',{name:'Email LANIEX'}).getAttribute('href'),/^mailto:sales@laniex\.com/);
      if(save && (width===390||width===1440) && !label.startsWith('legacy-') && label!=='not-found'){
        await page.goto(origin+url,{waitUntil:'networkidle'});
        await page.evaluate(()=>document.fonts.ready);
        await page.screenshot({path:path.join(save,label+'-'+width+'.png'),fullPage:true,animations:'disabled'});
      }
      assert.deepEqual(errors,[]);assert.deepEqual(bad,[]);assert.deepEqual(external,[]);
      console.log('PASS:',label,width+'px','navigation, layout, axe, keyboard, local-only resources');
      count++;
    }
    await context.close();
  }
  // Real navigation, no mail is sent. Javascript-disabled links still work.
  const c=await browser.newContext({javaScriptEnabled:false,viewport:{width:390,height:844}});
  const p=await c.newPage();await p.goto(origin+'/');
  await p.getByRole('navigation',{name:'Main navigation'}).getByRole('link',{name:'Products',exact:true}).click();
  await expect(p).toHaveURL(origin+'/products/');await c.close();
  const c2=await browser.newContext({viewport:{width:1440,height:900}});
  const p2=await c2.newPage();await p2.goto(origin+'/');
  await p2.getByRole('navigation',{name:'Main navigation'}).getByRole('link',{name:'Smart Campus',exact:true}).click();
  await expect(p2).toHaveURL(origin+'/products/smart-campus/');
  await p2.locator('.sc-hero').getByRole('link',{name:'Request a Demo',exact:true}).click();
  await expect(p2).toHaveURL(origin+'/request-demo/');await c2.close();
  // Cold mobile navigation must not paint the expanded no-JS menu and then
  // collapse after the external script arrives; assert actual layout shifts.
  const c3=await browser.newContext({viewport:{width:390,height:844}});
  const p3=await c3.newPage();
  await p3.addInitScript(()=>{
    window.__websiteShift=0;
    new PerformanceObserver(list=>{
      for(const entry of list.getEntries()) if(!entry.hadRecentInput) window.__websiteShift+=entry.value;
    }).observe({type:'layout-shift',buffered:true});
  });
  await p3.route('**/assets/site.js',async route=>{
    await new Promise(resolve=>setTimeout(resolve,350));
    await route.continue();
  });
  await p3.goto(origin+'/',{waitUntil:'networkidle'});
  await p3.evaluate(()=>document.fonts.ready);
  await expect(p3.getByRole('button',{name:'Menu'})).toHaveAttribute('aria-expanded','false');
  await expect(p3.locator('#site-nav')).toBeHidden();
  const shift=await p3.evaluate(()=>window.__websiteShift);
  assert.ok(Number.isFinite(shift)&&shift<=0.1,'Cold mobile layout shift '+shift);
  console.log('PASS: delayed navigation script, cold mobile cumulative layout shift',shift);
  await c3.close();
  console.log('PASS: '+count+' page/viewport cases, JS-off navigation and real home → product → demo journey');
  await engagementTests(browser,origin);
}finally{await browser.close();}

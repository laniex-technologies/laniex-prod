import lighthouse from 'lighthouse';
import { launch } from 'chrome-launcher';
import { chromium } from '@playwright/test';
import assert from 'node:assert/strict';
const base=process.env.SITE_ORIGIN??'http://127.0.0.1:8765';
assert.match(base,/^http:\/\/127\.0\.0\.1:\d+$/);
const chrome=await launch({chromePath:process.env.CHROMIUM_BIN??chromium.executablePath(),chromeFlags:['--headless=new','--no-sandbox','--disable-dev-shm-usage']});
try {
  for(const route of ['/','/products/smart-campus/','/request-demo/']){
    const {lhr}=await lighthouse(base+route,{port:chrome.port,output:'json',logLevel:'error',onlyCategories:['performance','accessibility','seo']});
    const scores=Object.fromEntries(Object.entries(lhr.categories).map(([k,v])=>[k,Math.round(v.score*100)]));
    console.log('Lighthouse mobile simulated',route,JSON.stringify(scores),'LCP ms',Math.round(lhr.audits['largest-contentful-paint'].numericValue),'CLS',lhr.audits['cumulative-layout-shift'].numericValue);
    assert.ok(scores.performance>=85,route+' mobile performance below 85');
    assert.ok(scores.accessibility>=90,route+' accessibility below 90');
    assert.ok(scores.seo>=90,route+' SEO below 90');
    assert.ok(lhr.audits['cumulative-layout-shift'].numericValue<=0.1,route+' mobile CLS above 0.1');
  }
}finally{await chrome.kill();}

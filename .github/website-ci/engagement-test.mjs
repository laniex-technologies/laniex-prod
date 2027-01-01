import assert from 'node:assert/strict';
import { expect } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';

// The receiving service is mocked only in a loopback browser test. No
// submission, email, customer account, persistence or production call.
export async function engagementTests(browser, origin) {
  const disabled = await browser.newContext({viewport:{width:390,height:844}});
  let requests=0;
  await disabled.route('**/api/enquiries', async route=>{requests++;await route.abort();});
  const d=await disabled.newPage();
  await d.goto(origin+'/request-demo/?accepting=true');
  const closed=d.locator('#demo-enquiry');
  await expect(closed).toHaveAttribute('data-accepting','false');
  await expect(closed.locator('fieldset')).toHaveJSProperty('disabled',true);
  for(const control of await closed.locator('input,select,button').all()) await expect(control).toBeDisabled();
  await closed.dispatchEvent('submit');
  await expect(d.locator('.enquiry-received')).toBeHidden();
  assert.equal(requests,0);
  await expect(d.locator('#journey-1')).toBeVisible();
  const keys=['Admissions','Administration','Teacher','Accounts','Examinations','Family','Leadership','Access'];
  for(let i=0;i<keys.length;i++){
    const choice=d.getByRole('button',{name:keys[i],exact:true});
    await choice.focus();await d.keyboard.press('Enter');
    await expect(choice).toHaveAttribute('aria-pressed','true');
    await expect(d.locator('.journey-scene:not([hidden])')).toHaveCount(1);
    await expect(d.locator('#journey-'+(i+1))).toBeVisible();
    await expect(d.locator('#journey-'+(i+1)).getByText(i===7?'Illustration of verified access':'Planned solution illustration')).toBeVisible();
  }
  await expect(d.getByRole('button',{name:'Next',exact:true})).toBeDisabled();
  await d.getByRole('button',{name:'Previous',exact:true}).click();
  await expect(d.locator('#journey-7')).toBeVisible();
  await d.goto(origin+'/request-demo/#journey-5');
  await expect(d.locator('#journey-5')).toBeVisible();
  assert.equal(await d.evaluate(()=>localStorage.length+sessionStorage.length),0);
  await disabled.close();
  const nojs=await browser.newContext({javaScriptEnabled:false,viewport:{width:390,height:844}});
  const nj=await nojs.newPage();await nj.goto(origin+'/request-demo/');
  await expect(nj.locator('#demo-enquiry fieldset')).toHaveJSProperty('disabled',true);
  for(const control of await nj.locator('#demo-enquiry input,#demo-enquiry select,#demo-enquiry button').all()) await expect(control).toBeDisabled();
  await expect(nj.locator('.journey-scene:visible')).toHaveCount(8);
  await nojs.close();
  console.log('PASS: closed-by-default form (query cannot open, no POST), 8 keyboard-selected role illustrations, previous/next, direct role link and no-JS fallback');

  const active=await browser.newContext({viewport:{width:390,height:844}});
  let mode='success', posts=[], external=[];
  await active.route('**/*',async route=>{
    const url=route.request().url();
    if(!url.startsWith(origin+'/')){external.push(url);await route.abort();return;}
    if(url===origin+'/request-demo/'){
      const actual=await route.fetch();
      const html=await actual.text();
      assert.ok(html.includes('data-accepting="false"'));
      await route.fulfill({response:actual,body:html.replace('data-accepting="false"','data-accepting="true"')});
      return;
    }
    if(url===origin+'/api/enquiries'){
      const req=route.request();
      assert.equal(req.method(),'POST');
      assert.match(req.headers()['content-type'],/^application\/json/);
      const body=req.postDataJSON();
      assert.deepEqual(Object.keys(body).sort(),['designation','email','fullName','institutionName','institutionType','phone'].sort());
      assert.match(req.headers()['idempotency-key'],/^[\da-f-]{36}$/i);
      posts.push({id:req.headers()['idempotency-key'],body});
      if(mode==='abort'){await route.abort();return;}
      if(mode==='rate'){await route.fulfill({status:429,contentType:'application/json',body:'{}'});return;}
      if(mode==='error'){await route.fulfill({status:503,contentType:'application/json',body:'{}'});return;}
      if(mode==='html'){await route.fulfill({status:201,contentType:'text/html',body:'<p>Not an acknowledgement</p>'});return;}
      if(mode==='bad'){await route.fulfill({status:201,contentType:'application/json',body:'{"status":"accepted"}'});return;}
      await new Promise(resolve=>setTimeout(resolve,250));
      await route.fulfill({status:201,contentType:'application/json',body:'{"status":"accepted","receiptId":"synthetic_only_12345"}'});
      return;
    }
    await route.continue();
  });
  const a=await active.newPage();
  await a.goto(origin+'/request-demo/');
  const form=a.locator('#demo-enquiry'), fields=form.locator('fieldset'), submit=form.getByRole('button',{name:'Request a personalized demo'});
  await expect(fields).toHaveJSProperty('disabled',false);
  await expect(submit).toBeEnabled();
  const fill=async()=>{
    await form.getByLabel('Full name').fill('Synthetic Person');
    await form.getByLabel('Institution name').fill('Synthetic Institution');
    await form.getByLabel('Institution type').selectOption('school');
    await form.getByLabel('Designation').fill('Sample Role');
    await form.getByLabel('Email address').fill('synthetic@example.invalid');
    await form.getByLabel('Contact number').fill('+910000000000');
  };
  await fill();
  await form.getByLabel('Contact number').fill('not a phone');
  await submit.click();
  await expect(form.getByRole('status')).toContainText('Please check');
  assert.equal(posts.length,0);
  await fill();
  await form.getByLabel('Email address').fill('not-an-email');
  await submit.click();
  assert.equal(posts.length,0);
  await fill();
  for(const type of ['rate','error','html','bad','abort']){
    mode=type;
    await submit.click();
    await expect(form.getByRole('status')).toContainText(type==='rate'?'not been confirmed':'could not confirm receipt');
    await expect(a.locator('.enquiry-received')).toBeHidden();
    await expect(fields).toHaveJSProperty('disabled',false);
  await expect(submit).toBeEnabled();
    await expect(form.getByLabel('Full name')).toHaveValue('Synthetic Person');
  }
  assert.equal(posts.length,5);
  assert.equal(new Set(posts.map(p=>p.id)).size,1,'Retry must reuse idempotency key');
  mode='success';
  await submit.click();
  await expect(fields).toHaveJSProperty('disabled',true);
  await expect(submit).toBeDisabled();
  await form.dispatchEvent('submit');
  await expect(a.locator('.enquiry-received')).toBeVisible();
  assert.equal(posts.length,6,'Pending duplicate submit must not POST');
  await expect(a.locator('.enquiry-received h3')).toBeFocused();
  await expect(form).toBeHidden();
  await expect(form.getByLabel('Full name')).toHaveValue('');
  await a.locator('.enquiry-received').getByRole('link',{name:'Start guided walkthrough'}).click();
  await expect(a).toHaveURL(origin+'/request-demo/#walkthrough');
  assert.equal(await a.evaluate(()=>localStorage.length+sessionStorage.length),0);
  assert.deepEqual(external,[]);
  const result=await new AxeBuilder({page:a}).withTags(['wcag2a','wcag2aa','wcag21aa']).analyze();
  assert.deepEqual(result.violations.map(v=>v.id),[]);
  console.log('PASS: synthetic activated state — invalid email/phone blocked; 429/503/invalid receipt/non-JSON/network failures deny confirmation; retry ID reused; duplicate pending submit blocked; exact 201 accepted receipt clears form, focuses confirmation and opens walkthrough; no external requests/storage');
  await active.close();
}

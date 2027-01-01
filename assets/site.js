'use strict';
// A blocking, local 1KB script establishes the enhanced layout before body
// rendering. This avoids a visible open-to-closed menu layout shift. With JS
// disabled, CSS keeps the navigation fully visible and hides the toggle.
document.documentElement.classList.add('js');
document.addEventListener('DOMContentLoaded', () => {
const menu = document.querySelector('.menu-toggle');
const nav = document.querySelector('#site-nav');
const small = matchMedia('(max-width: 950px)');
if (menu && nav) {
  function closeMenu(restoreFocus = false) {
    nav.dataset.collapsed = String(small.matches);
    menu.setAttribute('aria-expanded', 'false');
    if (restoreFocus) menu.focus();
  }
  function adapt() {
    menu.hidden = !small.matches;
    const focusWasInside = nav.contains(document.activeElement);
    closeMenu(small.matches && focusWasInside);
  }
  menu.addEventListener('click', () => {
    const expanded = menu.getAttribute('aria-expanded') === 'true';
    if (expanded) closeMenu();
    else {
      nav.dataset.collapsed = 'false';
      menu.setAttribute('aria-expanded', 'true');
    }
  });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && menu.getAttribute('aria-expanded') === 'true') closeMenu(true);
  });
  small.addEventListener('change', adapt);
  adapt();
}
});

// Static, keyboard-accessible concept walkthrough. No ERP connection, data or storage.
document.addEventListener('DOMContentLoaded', () => {
  for (const walk of document.querySelectorAll('[data-walkthrough]')) {
    const choices = [...walk.querySelectorAll('[data-journey-choice]')];
    const panels = [...walk.querySelectorAll('[data-journey-panel]')];
    const prev = walk.querySelector('[data-journey-prev]');
    const next = walk.querySelector('[data-journey-next]');
    const counter = walk.querySelector('[data-journey-counter]');
    if (!panels.length || choices.length !== panels.length || !prev || !next || !counter) continue;
    let current = 0;
    function select(index) {
      if (!Number.isInteger(index) || index < 0 || index >= panels.length) return;
      current = index;
      panels.forEach((panel, i) => { panel.hidden = i !== index; });
      choices.forEach((choice, i) => choice.setAttribute('aria-pressed', String(i === index)));
      prev.disabled = index === 0;
      next.disabled = index === panels.length - 1;
      counter.textContent = (index + 1) + ' of ' + panels.length + ' — ' + choices[index].textContent;
    }
    function fromHash() {
      const match = /^#journey-([1-8])$/.exec(location.hash);
      if (match) {
        select(Number(match[1]) - 1);
        panels[current].scrollIntoView({block:'start'});
      }
    }
    choices.forEach((choice, i) => choice.addEventListener('click', () => select(i)));
    prev.addEventListener('click', () => select(current - 1));
    next.addEventListener('click', () => select(current + 1));
    walk.querySelector('.journey-nav').hidden = false;
    walk.querySelector('.journey-controls').hidden = false;
    select(0);
    fromHash();
    addEventListener('hashchange', fromHash);
  }
});

// Enquiry contract. The checked-in static candidate is closed by design.
// Only a separate, reviewed activation can set data-accepting to true.
// Client validation and duplicate-click protection are UX controls, NOT abuse
// prevention; the real receiver must enforce validation, rate limiting and
// idempotency, and acknowledge receipt only after durable acceptance.
document.addEventListener('DOMContentLoaded', () => {
  const form = document.querySelector('#demo-enquiry');
  if (!form) return;
  // Always prevent native submission, including accidental Enter.
  form.addEventListener('submit', event => event.preventDefault());
  if (form.dataset.accepting !== 'true') return;
  const fields = form.querySelector('fieldset');
  const submit = form.querySelector('button[type="submit"]');
  const availability = document.querySelector('#enquiry-availability');
  const feedback = form.querySelector('.enquiry-feedback');
  const received = document.querySelector('.enquiry-received');
  if (!fields || !submit || !availability || !feedback || !received || !window.isSecureContext || !crypto.randomUUID) return;
  let pending = false, completed = false, retryId = null, lastPayload = null;
  function status(message) {
    feedback.hidden = false;
    feedback.textContent = message;
  }
  function collect() {
    const source = new FormData(form);
    const values = {};
    for (const key of ['fullName','institutionName','institutionType','designation','email','phone']) {
      values[key] = String(source.get(key) || '').trim();
    }
    const safeText = (value, max) => value.length >= 2 && value.length <= max && !/[\x00-\x1f\x7f<>]/.test(value);
    if (!safeText(values.fullName,100) || !safeText(values.institutionName,160) ||
        !safeText(values.designation,100) ||
        !['school','college','university','other'].includes(values.institutionType) ||
        !safeText(values.email,254) || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(values.email) ||
        !/^\+?[0-9 ()-]{7,25}$/.test(values.phone) ||
        values.phone.replace(/\D/g,'').length < 7 || values.phone.replace(/\D/g,'').length > 15) return null;
    return values;
  }
  form.addEventListener('submit', async event => {
    event.preventDefault();
    if (pending || completed) return;
    if (!form.reportValidity()) return;
    const values = collect();
    if (!values) { status('Please check the six contact fields. Use a valid email and contact number.'); return; }
    const payload = JSON.stringify(values);
    if (lastPayload !== payload || !retryId) { retryId = crypto.randomUUID(); lastPayload = payload; }
    pending = true;
    fields.disabled = true;
    form.setAttribute('aria-busy','true');
    status('Sending your enquiry…');
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 12000);
    try {
      const response = await fetch('/api/enquiries', {
        method:'POST', headers:{'Content-Type':'application/json','Accept':'application/json','Idempotency-Key':retryId},
        body:payload, credentials:'omit', cache:'no-store', redirect:'error', signal:controller.signal
      });
      if (response.status === 429) { status('Too many requests. Please wait before trying again. Your enquiry has not been confirmed.'); return; }
      if (response.status !== 201 || !/^application\/json(?:;|$)/i.test(response.headers.get('content-type') || '')) {
        status('We could not confirm receipt of your enquiry. Please try again later or explore the walkthrough.'); return;
      }
      const result = await response.json();
      if (!result || result.status !== 'accepted' || typeof result.receiptId !== 'string' || !/^[A-Za-z0-9_-]{16,80}$/.test(result.receiptId)) {
        status('We could not confirm receipt of your enquiry. Please try again later or explore the walkthrough.'); return;
      }
      completed = true;
      form.reset();
      lastPayload = retryId = null;
      form.hidden = true;
      availability.hidden = true;
      received.hidden = false;
      received.querySelector('h3').focus();
    } catch {
      status('We could not confirm receipt of your enquiry. Please try again later or explore the walkthrough.');
    } finally {
      clearTimeout(timeout);
      form.removeAttribute('aria-busy');
      pending = false;
      if (!completed) fields.disabled = false;
    }
  });
  // Enable controls only after wiring the handler; no JavaScript = closed.
  availability.hidden = true;
  fields.disabled = false;
});

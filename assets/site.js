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

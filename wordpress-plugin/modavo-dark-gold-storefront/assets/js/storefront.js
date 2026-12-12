(function () {
  'use strict';
  document.addEventListener('click', function (event) {
    var toggle = event.target.closest('.modavo-menu-toggle');
    if (!toggle) return;
    var nav = document.getElementById(toggle.getAttribute('aria-controls'));
    if (!nav) return;
    var expanded = toggle.getAttribute('aria-expanded') === 'true';
    toggle.setAttribute('aria-expanded', expanded ? 'false' : 'true');
    nav.classList.toggle('is-open', !expanded);
  });
  document.addEventListener('click', function (event) {
    var link = event.target.closest('.modavo-navigation a');
    if (!link) return;
    var nav = link.closest('.modavo-navigation');
    var toggle = document.querySelector('.modavo-menu-toggle');
    if (nav) nav.classList.remove('is-open');
    if (toggle) toggle.setAttribute('aria-expanded', 'false');
  });
})();
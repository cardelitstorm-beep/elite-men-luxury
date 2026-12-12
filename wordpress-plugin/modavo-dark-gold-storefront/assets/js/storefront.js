(function () {
  'use strict';
  document.addEventListener('click', function (event) {
    var zoomButton = event.target.closest('.modavo-product-zoom');
    if (zoomButton) {
      event.preventDefault();
      event.stopPropagation();
      var photo = zoomButton.closest('.modavo-product-photo');
      var image = photo ? photo.querySelector('img') : null;
      if (!image) return;
      var viewer = document.querySelector('.modavo-zoom-viewer');
      if (!viewer) {
        viewer = document.createElement('div');
        viewer.className = 'modavo-zoom-viewer';
        viewer.setAttribute('role', 'dialog');
        viewer.setAttribute('aria-modal', 'true');
        viewer.setAttribute('aria-label', 'Imagem ampliada do produto');
        viewer.innerHTML = '<button class="modavo-zoom-close" type="button" aria-label="Fechar zoom">×</button><img alt="">';
        document.body.appendChild(viewer);
      }
      var enlarged = viewer.querySelector('img');
      enlarged.src = zoomButton.getAttribute('data-full-image') || image.currentSrc || image.src;
      enlarged.alt = image.alt || 'Foto ampliada do produto';
      viewer.classList.add('is-open');
      document.body.style.overflow = 'hidden';
      viewer.querySelector('.modavo-zoom-close').focus();
      return;
    }
    if (event.target.closest('.modavo-zoom-close') || event.target.classList.contains('modavo-zoom-viewer')) {
      var openViewer = document.querySelector('.modavo-zoom-viewer.is-open');
      if (openViewer) {
        openViewer.classList.remove('is-open');
        document.body.style.overflow = '';
      }
    }
  });
  document.addEventListener('keydown', function (event) {
    if (event.key !== 'Escape') return;
    var viewer = document.querySelector('.modavo-zoom-viewer.is-open');
    if (viewer) {
      viewer.classList.remove('is-open');
      document.body.style.overflow = '';
    }
  });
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
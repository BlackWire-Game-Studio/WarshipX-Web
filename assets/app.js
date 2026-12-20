// Small client-side router: History API, clean routes, in-page anchors.
(function () {
  'use strict';

  var ROUTES = {
    '/': 'view-home',
    '/adi': 'view-adi',
    '/jd': 'view-jd',
    '/jd/clan-house': 'view-jd-clan-house',
    '/jd/saint-seller': 'view-jd-saint-seller',
    '/jd/pirate-shack': 'view-jd-pirate-shack',
    '/jd/islets': 'view-jd-islets',
    '/jd/sea': 'view-jd-sea',
    '/jd/brigantine': 'view-jd-brigantine',
    '/jd/sloop': 'view-jd-sloop',
    '/jd/shallop': 'view-jd-shallop',
    '/jd/arsenal': 'view-jd-arsenal',
    '/adi/looty-island': 'view-looty',
    '/adi/british-colony': 'view-british-colony',
    '/adi/main-game': 'view-main-game',
    '/naim': 'view-naim'
  };

  var app = document.getElementById('app');

  function normalize(path) {
    if (path.length > 1) path = path.replace(/\/+$/, '');
    return path || '/';
  }

  function render(path, hash, isFirst) {
    // A /jd/<project> or /naim/<project> page exists when its template does: index.html is always fresh, so a cached copy of this
    // script never turns a new project into a 404.
    var sub = /^\/(jd|naim)\/([a-z0-9-]+)$/.exec(path);
    var id = ROUTES[path] || (sub && document.getElementById('view-' + sub[1] + '-' + sub[2]) ? 'view-' + sub[1] + '-' + sub[2] : 'view-notfound');
    var tpl = document.getElementById(id);
    app.replaceChildren(tpl.content.cloneNode(true));
    document.title = tpl.dataset.title || 'WarshipX Work';
    if (id === 'view-notfound') {
      var slot = app.querySelector('[data-path]');
      if (slot) slot.textContent = path;
    }
    var target = hash ? document.getElementById(decodeURIComponent(hash.slice(1))) : null;
    if (target) {
      target.scrollIntoView();
    } else {
      window.scrollTo(0, 0);
    }
    if (!isFirst) app.focus({ preventScroll: true });
  }

  function go(url, replace) {
    var path = normalize(url.pathname);
    var next = path + url.search + url.hash;
    if (replace) history.replaceState(null, '', next);
    else history.pushState(null, '', next);
    render(path, url.hash, false);
  }

  document.addEventListener('click', function (e) {
    if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    var a = e.target.closest('a[href]');
    if (!a || a.target || a.hasAttribute('download')) return;
    var url = new URL(a.getAttribute('href'), location.href);
    if (url.origin !== location.origin) return;
    // Files (images and so on) open as normal links.
    if (/\.[a-z0-9]+$/i.test(url.pathname)) return;
    e.preventDefault();
    // Same-page anchor: scroll, keep the route.
    if (normalize(url.pathname) === normalize(location.pathname) && url.hash) {
      var el = document.getElementById(decodeURIComponent(url.hash.slice(1)));
      if (el) {
        history.replaceState(null, '', url.pathname + url.hash);
        el.scrollIntoView({ behavior: 'smooth' });
        if (!el.hasAttribute('tabindex')) el.setAttribute('tabindex', '-1');
        el.focus({ preventScroll: true });
      }
      return;
    }
    if (url.href === location.href) { window.scrollTo(0, 0); return; }
    go(url, false);
  });

  window.addEventListener('popstate', function () {
    render(normalize(location.pathname), location.hash, false);
  });

  if ('scrollRestoration' in history) history.scrollRestoration = 'manual';

  var start = normalize(location.pathname);
  if (start !== location.pathname) {
    history.replaceState(null, '', start + location.search + location.hash);
  }
  render(start, location.hash, true);
})();

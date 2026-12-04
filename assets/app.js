// Teilen: natives Teilen-Menü (Handy), sonst Link kopieren.
(function () {
  var toast = document.querySelector('.toast');
  function show(msg) {
    if (!toast) return;
    toast.textContent = msg;
    toast.classList.add('show');
    setTimeout(function () { toast.classList.remove('show'); }, 2200);
  }
  document.querySelectorAll('[data-share]').forEach(function (b) {
    b.addEventListener('click', function () {
      var url = b.getAttribute('data-share');
      var title = b.getAttribute('data-title') || document.title;
      if (navigator.share) {
        navigator.share({ title: title, url: url }).catch(function () {});
      } else if (navigator.clipboard) {
        navigator.clipboard.writeText(url).then(function () { show(b.getAttribute('data-copied')); });
      } else {
        window.prompt('', url);
      }
    });
  });
  // Startseite: passende Sprache des Geräts hervorheben
  var langs = document.querySelectorAll('.lang[data-code]');
  if (langs.length) {
    var pref = (navigator.languages || [navigator.language || '']).map(function (l) { return (l || '').slice(0, 2).toLowerCase(); });
    for (var i = 0; i < pref.length; i++) {
      var hit = document.querySelector('.lang[data-code="' + pref[i] + '"]');
      if (hit) { hit.classList.add('hint'); break; }
    }
  }
})();

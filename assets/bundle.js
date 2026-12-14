// Für Behandelnde: ausgewählte PDFs im Browser zu einer ZIP bündeln (fflate, ohne Server).
(function () {
  var files = window.KK_FILES || [];
  var btn = document.getElementById('zipbtn');
  var sum = document.getElementById('sum');
  var label = btn.querySelector('span');
  function checked(name) {
    return Array.prototype.map.call(document.querySelectorAll('input[name="' + name + '"]:checked'), function (i) { return i.value; });
  }
  function selection() {
    var s = checked('s'), l = checked('l');
    return files.filter(function (f) { return s.indexOf(f.s) > -1 && l.indexOf(f.l) > -1; });
  }
  function mb(b) { return (b / 1048576).toFixed(1).replace('.', ',') + ' MB'; }
  function update() {
    var sel = selection(), size = sel.reduce(function (a, f) { return a + f.size; }, 0);
    sum.textContent = sel.length ? sel.length + ' Dateien · ca. ' + mb(size) : 'Bitte mindestens ein Blatt und eine Sprache wählen.';
    btn.setAttribute('aria-disabled', sel.length ? 'false' : 'true');
  }
  document.querySelectorAll('input[type=checkbox]').forEach(function (i) { i.addEventListener('change', update); });
  document.querySelectorAll('[data-preset]').forEach(function (b) {
    b.addEventListener('click', function () {
      var p = b.getAttribute('data-preset');
      document.querySelectorAll('input[name="s"]').forEach(function (i) { i.checked = p !== 'none'; });
      document.querySelectorAll('input[name="l"]').forEach(function (i) { i.checked = p === 'all' || (p === 'de' && i.value === 'de'); });
      update();
    });
  });
  btn.addEventListener('click', async function () {
    var sel = selection();
    if (!sel.length) return;
    var withQr = document.getElementById('qr').checked;
    var langs = [];
    sel.forEach(function (f) { if (langs.indexOf(f.l) < 0) langs.push(f.l); });
    var out = {}, done = 0, total = sel.length + (withQr ? langs.length : 0);
    btn.setAttribute('aria-disabled', 'true');
    try {
      for (var k = 0; k < sel.length; k++) {
        var f = sel[k];
        label.textContent = 'Lade ' + (++done) + ' / ' + total + ' …';
        var r = await fetch('../' + f.path);
        if (!r.ok) throw new Error(f.path);
        out[f.name] = [new Uint8Array(await r.arrayBuffer()), { level: 0 }];
      }
      if (withQr) {
        for (var j = 0; j < langs.length; j++) {
          var l = langs[j];
          label.textContent = 'Lade ' + (++done) + ' / ' + total + ' …';
          var q = await fetch('../pdf/qr-uebersicht/' + l + '.pdf');
          if (q.ok) out['KopfKompass/QR-Uebersicht/KopfKompass_QR-Uebersicht_' + ((window.KK_LANGFILE || {})[l] || l) + '.pdf'] = [new Uint8Array(await q.arrayBuffer()), { level: 0 }];
        }
      }
      label.textContent = 'Packe ZIP …';
      var zip = fflate.zipSync(out);
      var blob = new Blob([zip], { type: 'application/zip' });
      var a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = 'KopfKompass_Infoblaetter.zip';
      document.body.appendChild(a); a.click(); a.remove();
      setTimeout(function () { URL.revokeObjectURL(a.href); }, 10000);
      label.textContent = 'Fertig – ZIP wird gespeichert';
    } catch (err) {
      label.textContent = 'Fehler beim Laden – bitte erneut versuchen';
    }
    setTimeout(function () { label.textContent = 'ZIP herunterladen'; update(); }, 3000);
  });
  update();
})();

/* Local help only. No HTTP requests, stored credentials or collector actions. */
(function () {
  document.addEventListener('click', function (event) {
    const trigger = event.target.closest('.help-trigger');
    document.querySelectorAll('.help.is-open').forEach(function (item) {
      if (!trigger || trigger.parentElement !== item) item.classList.remove('is-open');
    });
    if (trigger) {
      const help = trigger.parentElement;
      const closing = help.classList.contains('is-open');
      help.classList.toggle('is-open', !closing);
      help.classList.toggle('dismissed', closing);
    }
  });
  document.addEventListener('keydown', function (event) {
    if (event.key === 'Escape') {
      document.querySelectorAll('.help').forEach(function (help) {
        help.classList.remove('is-open'); help.classList.add('dismissed');
      });
    }
  });
  document.addEventListener('focusin', function (event) {
    const help = event.target.closest('.help'); if (help) help.classList.remove('dismissed');
  });
  document.addEventListener('mouseover', function (event) {
    const help = event.target.closest('.help');
    if (help && (!event.relatedTarget || !help.contains(event.relatedTarget))) help.classList.remove('dismissed');
  });
}());

window.dash_clientside = Object.assign({}, window.dash_clientside, {
  mapper: {interfaceDefault: function (name, rows, cidr) {
    const unchanged = window.dash_clientside.no_update;
    const candidates = (rows || []).filter(function (row) {return row.interface === name;});
    if (candidates.length !== 1) return [unchanged, 'Źródło nieustalone — sprawdź połączenie w podglądzie.'];
    const row = candidates[0];
    const ip = row.ip.split('.').map(Number), mask = row.netmask.split('.').map(Number);
    if (ip.length !== 4 || mask.length !== 4) return [unchanged, 'Sprawdź połączenie w podglądzie.'];
    const bits = mask.reduce(function (n, octet) {return n + octet.toString(2).split('1').length - 1;}, 0);
    const prefix = ip.map(function (octet, i) {return octet & mask[i];}).join('.') + '/' + bits;
    return [cidr ? unchanged : prefix, 'Źródło ' + row.ip + ' · maska ' + row.netmask + ' · lokalna podsieć ' + prefix];
  }}
});

/* Integration with the single Cytoscape instance exposed by pinned dash-cytoscape 1.0.2.
 * Uses public Cytoscape APIs only. No network calls, collectors or source mutations.
 */
(function () {
  let serial = 0, previous = null, pendingObserver = null;
  function arrange(clicks, elements) {
    const rows = elements || [];
    const signature = JSON.stringify(rows.map(function (row) {return row.data;})) + String(clicks);
    if (signature === previous) return window.dash_clientside.no_update;
    previous = signature;
    if (pendingObserver) {pendingObserver.disconnect(); pendingObserver = null;}
    const generation = ++serial;
    const ids = rows.map(function (row) {return row.data.id;}).sort();
    // add/remove feedback in dash-cytoscape is debounced by 100 ms. Fit after
    // that commit, rather than racing React's first empty render.
    let remaining = 60;
    function fit() {
      if (generation !== serial) return;
      const cy = window.cy;
      if (!cy || cy.destroyed() || !cy.container() || cy.container().id !== 'map') {
        if (--remaining > 0) setTimeout(fit, 50);
        return;
      }
      const actual = cy.elements().map(function (el) {return el.id();}).sort();
      if (JSON.stringify(ids) !== JSON.stringify(actual) || cy.width() < 1 || cy.height() < 1) {
        if (--remaining > 0) setTimeout(fit, 50);
        return;
      }
      if (ids.length) {
        cy.resize();
        cy.layout({name:'circle', padding:35, animate:false, fit:true}).run();
      }
    }
    const container = document.getElementById('map');
    if (container && window.IntersectionObserver) {
      const observer = new IntersectionObserver(function (entries) {
        if (generation !== serial) {observer.disconnect(); return;}
        if (entries.some(function (entry) {return entry.isIntersecting && entry.intersectionRatio >= 0.2;})) {
          observer.disconnect(); setTimeout(fit, 150);
        }
      }, {threshold:0.2});
      pendingObserver = observer;
      observer.observe(container);
    } else setTimeout(fit, 150);
    return window.dash_clientside.no_update;
  }
  window.dash_clientside = Object.assign({}, window.dash_clientside, {
    mapper:Object.assign({}, window.dash_clientside.mapper, {arrange:arrange})
  });
}());

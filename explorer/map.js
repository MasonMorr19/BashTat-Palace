/* BashTat offline map: Leaflet + Natural Earth outlines (window.BASHTAT_GEO from map/volga-map.js).
   No web tiles, so it works behind a VPN and with no internet, like Diwa ng Tahanan's Mapa.
   BashTatMap.draw(element, {palace: "bashkir"|"tatar", places: {bashkir: [...], tatar: [...]}}) */
(function () {
  var live = null;
  var COLORS = { bashkir: "#1f7a4d", tatar: "#b0372b" };
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }

  function draw(el, opt) {
    var G = window.BASHTAT_GEO, L = window.L;
    if (live) { try { live.remove(); } catch (e) { /* its element was already replaced */ } live = null; }
    if (!G || !L || !el) { if (el) el.textContent = "The map files are missing."; return null; }
    var map = live = L.map(el, { zoomSnap: 0.25, attributionControl: true, preferCanvas: false });
    map.attributionControl.setPrefix(false).addAttribution("Outlines: Natural Earth (public domain) · offline, no web tiles");
    var home = opt.palace || "bashkir", focus = null, b = G.box;
    map.fitBounds([[b[1], b[0]], [b[3], b[2]]]);  // a view first: permanent labels need one
    L.geoJSON({ type: "FeatureCollection", features: G.regions }, {
      style: function (f) {
        var h = f.properties.home;
        return h ? { color: COLORS[h], weight: h === home ? 3 : 2, fillColor: COLORS[h], fillOpacity: h === home ? 0.22 : 0.12 }
                 : { color: "#9aa39b", weight: 1, fillColor: "#f4f1e6", fillOpacity: 1 };
      },
      onEachFeature: function (f, layer) {
        var p = f.properties;
        layer.bindTooltip(esc(p.name) + (p.name !== p.en ? " · " + esc(p.en) : ""), p.home ? { permanent: true, direction: "center", className: "maplabel " + p.home } : { sticky: true });
        if (p.home === home) focus = layer.getBounds();
      }
    }).addTo(map);
    L.geoJSON({ type: "FeatureCollection", features: G.lakes }, { style: { color: "#5b8fb9", weight: 1, fillColor: "#a9c9e2", fillOpacity: 1 } }).addTo(map);
    L.geoJSON({ type: "FeatureCollection", features: G.rivers }, {
      style: { color: "#3f7fb5", weight: 2.2, opacity: 0.9 },
      onEachFeature: function (f, layer) { layer.bindTooltip(esc(f.properties.name), { sticky: true }); }
    }).addTo(map);
    var marks = {};
    ["bashkir", "tatar"].forEach(function (pal) {
      ((opt.places || {})[pal] || []).forEach(function (pl, i) {
        var mine = pal === home, big = pl.kind === "city" && /Ufa|Kazan/.test(pl.name);
        var m = L.circleMarker([pl.lat, pl.lon], {
          radius: mine ? (big ? 8 : 6) : 4, color: "#fff", weight: 1.5, fillColor: pl.kind === "landmark" || pl.kind === "pook" ? "#b7892f" : COLORS[pal], fillOpacity: mine ? 1 : 0.6
        }).addTo(map);
        m.bindPopup('<div class="mpop"><b lang="' + (pal === "tatar" ? "tt" : "ba") + '">' + esc(pl.icon || "") + " " + esc(pl.native) + "</b> " +
          (pl.native ? '<button data-say="' + esc(pl.native) + '">🔊</button>' : "") + "<br>" + esc(pl.name) +
          (pl.note ? '<div class="meta">' + esc(pl.note) + "</div>" : "") + (pl.check ? '<div class="meta">⚠️ name still to check</div>' : "") + "</div>");
        if (mine) m.bindTooltip(esc(pl.native || pl.name), { permanent: big, direction: "right", offset: [6, 0] });
        marks[pal + ":" + i] = m;
      });
    });
    map.setMaxBounds([[b[1] - 2, b[0] - 4], [b[3] + 2, b[2] + 4]]);
    if (focus) map.fitBounds(focus.pad(0.08)); else map.fitBounds([[b[1], b[0]], [b[3], b[2]]]);
    map.setMinZoom(map.getZoom() - 2);
    document.querySelectorAll("[data-mplace]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var m = marks[btn.dataset.mplace]; if (!m) return;
        map.flyTo(m.getLatLng(), Math.max(map.getZoom(), 8), { duration: 0.6 }); m.openPopup();
      });
    });
    return map;
  }
  window.BashTatMap = { draw: draw };
})();

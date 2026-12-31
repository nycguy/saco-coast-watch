/* Compact client-side terrain renderer for static elevation screening.
   This is not a flood forecast. */
(() => {
  "use strict";

  const CONFIG_URL = "./config.json";
  const MANIFEST_URL = new URLSearchParams(location.search).get("fixture") === "1"
    ? "./fixtures/terrain-manifest.json"
    : "./terrain-manifest.json";
  const state = { config: null, manifest: null, index: 0, map: null, layer: null, overlays: [] };
  const $ = (id) => document.getElementById(id);
  const levelCount = (cfg) => cfg.elevation_scenarios.count;
  const levelFt = (cfg, index) => cfg.elevation_scenarios.min_ft_navd88 + index * (cfg.elevation_scenarios.increment_inches / 12);
  const formatLevel = (ft) => {
    const totalHalfInches = Math.round(ft * 24);
    const feet = Math.floor(totalHalfInches / 24);
    const halfInches = totalHalfInches % 24;
    return String(feet) + " ft " + String(Math.floor(halfInches / 2)) + (halfInches % 2 ? "½" : "") + " in";
  };

  function setNotice(text, error) {
    $("notice").textContent = text;
    $("notice").classList.toggle("error", Boolean(error));
  }

  function updateReadout() {
    const ft = levelFt(state.config, state.index);
    $("level").textContent = formatLevel(ft);
    $("level-detail").textContent = ft.toFixed(6) + " ft NAVD88 · scenario " + (state.index + 1) + " of " + levelCount(state.config);
    $("scenario").value = String(state.index);
    $("scenario-select").value = String(state.index);
    $("previous").disabled = state.index === 0;
    $("next").disabled = state.index === levelCount(state.config) - 1;
  }

  function clearMapLayers() {
    if (!state.map) return;
    if (state.layer) state.map.removeLayer(state.layer);
    state.overlays.forEach((layer) => state.map.removeLayer(layer));
    state.layer = null;
    state.overlays = [];
  }

  function cellBounds(grid, row, col) {
    const west = grid.bbox_wgs84[0];
    const south = grid.bbox_wgs84[1];
    const east = grid.bbox_wgs84[2];
    const north = grid.bbox_wgs84[3];
    const dx = (east - west) / grid.width;
    const dy = (north - south) / grid.height;
    return [[north - (row + 1) * dy, west + col * dx], [north - row * dy, west + (col + 1) * dx]];
  }

  function renderGrid() {
    clearMapLayers();
    const grid = state.manifest && state.manifest.grid;
    if (!grid || !Array.isArray(grid.elevations_m) || !state.map) return;
    const selectedM = levelFt(state.config, state.index) * 0.3048;
    const cells = [];
    const water = grid.permanent_water_mask || [];
    for (let row = 0; row < grid.height; row += 1) {
      for (let col = 0; col < grid.width; col += 1) {
        const i = row * grid.width + col;
        const elevation = grid.elevations_m[i];
        if (!Number.isFinite(elevation) || water[i] || elevation <= grid.nodata) continue;
        if (elevation <= selectedM) {
          cells.push(L.rectangle(cellBounds(grid, row, col), {
            color: "#0879b8", weight: 1, fillColor: "#19a4d9", fillOpacity: 0.42,
          }).bindPopup("Terrain: " + (elevation / 0.3048).toFixed(2) + " ft NAVD88<br>Screened depth: " +
            ((selectedM - elevation) / 0.3048).toFixed(2) + " ft<br><small>Static screening only</small>"));
        }
      }
    }
    state.layer = L.layerGroup(cells).addTo(state.map);
    setNotice(String(cells.length) + " terrain cells are below " + formatLevel(levelFt(state.config, state.index)) +
      ". Permanent mapped water is excluded; no ocean-connectivity assumption is used.");
  }

  function addOverlays() {
    const overlays = state.manifest.overlays || {};
    if (overlays.parcels) {
      const parcels = L.geoJSON(overlays.parcels, {
        style: (feature) => feature && feature.properties && feature.properties.subject
          ? { color: "#d36b00", weight: 3, fill: false }
          : { color: "#5c6d78", weight: 1, fill: false },
        onEachFeature: (feature, layer) => layer.bindPopup("Parcel " +
          ((feature.properties && feature.properties.parcel_id) || "unidentified") +
          (feature.properties && feature.properties.subject ? " · subject property" : "")),
      }).addTo(state.map);
      state.overlays.push(parcels);
    }
    if (overlays.buildings) {
      const buildings = L.geoJSON(overlays.buildings, { style: { color: "#242424", weight: 2, fill: false } }).addTo(state.map);
      state.overlays.push(buildings);
    }
  }

  function initMap() {
    if (!window.L) {
      $("map").textContent = "Map library unavailable. The elevation controls remain usable, but no map can be rendered.";
      setNotice("Leaflet did not load. Check network access or use the official source links.", true);
      return;
    }
    const bbox = state.manifest.bbox_wgs84 || state.config.study_area.bbox_wgs84;
    state.map = L.map("map", { zoomControl: true }).fitBounds([[bbox[1], bbox[0]], [bbox[3], bbox[2]]]);
    const streets = L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 19, attribution: "© OpenStreetMap contributors",
    });
    streets.addTo(state.map);
    L.control.layers({ Streets: streets }).addTo(state.map);
    addOverlays();
    renderGrid();
  }

  function bindControls() {
    $("scenario").max = String(levelCount(state.config) - 1);
    $("scenario").addEventListener("input", () => {
      state.index = Number($("scenario").value);
      updateReadout();
      renderGrid();
    });
    $("scenario-select").innerHTML = Array.from({ length: levelCount(state.config) }, (_, index) =>
      "<option value=\"" + index + "\">" + (index + 1) + ": " + formatLevel(levelFt(state.config, index)) + "</option>").join("");
    $("scenario-select").addEventListener("change", () => {
      state.index = Number($("scenario-select").value);
      updateReadout();
      renderGrid();
    });
    $("previous").addEventListener("click", () => {
      if (state.index > 0) state.index -= 1;
      updateReadout();
      renderGrid();
    });
    $("next").addEventListener("click", () => {
      if (state.index < levelCount(state.config) - 1) state.index += 1;
      updateReadout();
      renderGrid();
    });
    document.querySelectorAll("[data-level-ft]").forEach((button) => button.addEventListener("click", () => {
      const incrementFt = state.config.elevation_scenarios.increment_inches / 12;
      state.index = Math.round((Number(button.dataset.levelFt) - state.config.elevation_scenarios.min_ft_navd88) / incrementFt);
      updateReadout();
      renderGrid();
    }));
  }

  async function start() {
    try {
      const responses = await Promise.all([fetch(CONFIG_URL), fetch(MANIFEST_URL)]);
      if (!responses[0].ok || !responses[1].ok) throw new Error("Configuration or terrain manifest could not be loaded.");
      state.config = await responses[0].json();
      state.manifest = await responses[1].json();
      if (levelCount(state.config) !== 97) throw new Error("Elevation configuration must contain exactly 97 scenarios.");
      bindControls();
      updateReadout();
      $("source-status").textContent = state.manifest.status === "validated_fixture" ? "Synthetic fixture" : state.manifest.status;
      $("coverage").textContent = state.config.study_area.name;
      if (state.manifest.status === "unavailable") setNotice(state.manifest.limitations.join(" "), true);
      initMap();
    } catch (error) {
      setNotice("Explorer unavailable: " + error.message, true);
    }
  }
  start();
})();

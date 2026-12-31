/* Compact client-side terrain renderer for static elevation screening.
   This is not a flood forecast. */
(() => {
  "use strict";

  const CONFIG_URL = "./config.json";
  const SOURCE_EVIDENCE_URL = "./source-qualification.json";
  const ROAD_EVIDENCE_URL = "./road-evidence.json";
  const MANIFEST_URL = new URLSearchParams(location.search).get("fixture") === "1"
    ? "./fixtures/terrain-manifest.json"
    : "./native-terrain-manifest.json";
  const state = {
    config: null,
    manifest: null,
    sourceEvidence: null,
    roadEvidence: null,
    grid: null,
    native: null,
    compactRequested: new URLSearchParams(location.search).get("compact") === "1",
    index: 0,
    map: null,
    layer: null,
    renderer: null,
    overlays: [],
    requestId: 0,
  };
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

  function renderEvidence() {
    const source = state.sourceEvidence;
    const road = state.roadEvidence;
    if (source) {
      const preferred = source.preferred_sources && source.preferred_sources[0];
      const active = source.application_source;
      $("source-evidence").textContent = preferred
        ? "Qualified candidate: " + preferred.name + " (" + preferred.resolution_m + " m, " + preferred.vertical_datum + "). Active map: " + active.status + ". " + active.source_qualification
        : "Source qualification record loaded; preferred source details are unavailable.";
    }
    const body = $("road-table").querySelector("tbody");
    body.textContent = "";
    (road && road.profiles || []).forEach((profile) => {
      const row = document.createElement("tr");
      const range = profile.min_ft_navd88.toFixed(2) + "–" + profile.max_ft_navd88.toFixed(2) + " ft";
      row.innerHTML = "<td>" + profile.road + "</td><td>" + range + "<br><small>" + profile.samples + " samples</small></td><td>" + profile.classification + "</td>";
      body.appendChild(row);
    });
    if (road) $("road-evidence-status").textContent = road.method + " Infrastructure status: " +
      Object.entries(road.infrastructure_evidence).filter(([, value]) => value === "not_verified").map(([key]) => key.replaceAll("_", " ")).join(", ") + " not verified.";
  }

  function gridElevationM(grid, index) {
    if (Array.isArray(grid.elevations_cm)) return grid.elevations_cm[index] / 100;
    return grid.elevations_m[index];
  }

  function clearMapLayers() {
    if (!state.map) return;
    clearScenarioLayer();
    state.overlays.forEach((layer) => state.map.removeLayer(layer));
    state.overlays = [];
  }

  function clearScenarioLayer() {
    if (state.map && state.layer) state.map.removeLayer(state.layer);
    state.layer = null;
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
    clearScenarioLayer();
    const grid = state.grid;
    if (!grid || (!Array.isArray(grid.elevations_m) && !Array.isArray(grid.elevations_cm)) || !state.map) return;
    const selectedM = levelFt(state.config, state.index) * 0.3048;
    const cells = [];
    const water = grid.permanent_water_mask || [];
    const renderer = state.renderer || L.canvas({ padding: 0 });
    for (let row = 0; row < grid.height; row += 1) {
      for (let col = 0; col < grid.width; col += 1) {
        const i = row * grid.width + col;
        const elevation = gridElevationM(grid, i);
        if (!Number.isFinite(elevation) || water[i] || elevation <= grid.nodata) continue;
        if (elevation <= selectedM) {
          cells.push(L.rectangle(cellBounds(grid, row, col), {
            color: "#0879b8", weight: 0.5, fillColor: "#19a4d9", fillOpacity: 0.42,
            renderer,
          }));
        }
      }
    }
    state.layer = L.layerGroup(cells).addTo(state.map);
    setNotice(String(cells.length) + " compact terrain cells are below " + formatLevel(levelFt(state.config, state.index)) +
      ". Permanent mapped water is excluded; no ocean-connectivity assumption is used. " +
      "This candidate covers only the recovered OGIS overlap; the full-coverage threshold fallback remains available without ?compact=1.");
  }

  function intersects(a, b) {
    return !(a[2] < b[0] || a[0] > b[2] || a[3] < b[1] || a[1] > b[3]);
  }

  async function decodeNativeTile(tile) {
    if (tile.data) return tile;
    const response = await fetch(state.native.base + tile.path, { cache: "force-cache" });
    if (!response.ok) throw new Error("native terrain tile returned HTTP " + response.status + ".");
    if (!("DecompressionStream" in window)) throw new Error("This browser cannot decompress native terrain tiles.");
    const stream = new Response(new Blob([await response.arrayBuffer()]).stream().pipeThrough(new DecompressionStream("gzip")));
    const bytes = new Uint8Array(await stream.arrayBuffer());
    const count = state.native.tileSize * state.native.tileSize;
    tile.data = { elevations: new Int16Array(bytes.buffer, bytes.byteOffset, count), water: new Uint8Array(bytes.buffer, bytes.byteOffset + count * 2, count) };
    return tile;
  }

  function nativeTileImage(tile, selectedM) {
    const canvas = document.createElement("canvas");
    canvas.width = state.native.tileSize; canvas.height = state.native.tileSize;
    const ctx = canvas.getContext("2d");
    const image = ctx.createImageData(canvas.width, canvas.height);
    const depthMax = Math.max(0.5, selectedM - 2.5);
    for (let i = 0; i < tile.data.elevations.length; i += 1) {
      const elevation = tile.data.elevations[i] / 100;
      if (tile.data.water[i] || tile.data.elevations[i] === -32768 || elevation > selectedM) continue;
      image.data[i * 4] = 25; image.data[i * 4 + 1] = 164; image.data[i * 4 + 2] = 217;
      image.data[i * 4 + 3] = Math.min(190, 55 + Math.round(135 * Math.min(1, (selectedM - elevation) / depthMax)));
    }
    ctx.putImageData(image, 0, 0);
    return canvas.toDataURL("image/png");
  }

  async function loadNativeIndex() {
    const resolution = state.map && state.map.getZoom() < 17 ? "1m" : "25cm";
    if (state.native.index && state.native.resolution === resolution) return state.native.index;
    const response = await fetch(state.native.manifest[resolution === "1m" ? "tile_index_1m_url" : "tile_index_25cm_url"], { cache: "force-cache" });
    if (!response.ok) throw new Error("native terrain index returned HTTP " + response.status + ".");
    state.native.index = await response.json();
    state.native.resolution = resolution;
    state.native.tileSize = state.native.index.tile_size;
    state.native.base = state.native.manifest.delivery_base;
    state.native.layers.forEach((layer) => { if (state.map.hasLayer(layer)) state.map.removeLayer(layer); });
    state.native.layers.clear();
    return state.native.index;
  }

  async function renderNativeTerrain() {
    if (!state.map || !state.native) return;
    const token = ++state.requestId;
    try {
      const index = await loadNativeIndex();
      const bounds = state.map.getBounds();
      const view = [bounds.getWest(), bounds.getSouth(), bounds.getEast(), bounds.getNorth()];
      const selectedM = levelFt(state.config, state.index) * 0.3048;
      const visible = index.tiles.filter((tile) => intersects(tile.bbox_wgs84, view));
      for (const tile of visible) {
        await decodeNativeTile(tile);
        if (token !== state.requestId) return;
        const layer = state.native.layers.get(tile.path) || L.imageOverlay("", [[tile.bbox_wgs84[1], tile.bbox_wgs84[0]], [tile.bbox_wgs84[3], tile.bbox_wgs84[2]]], { opacity: 1, interactive: false });
        layer.setUrl(nativeTileImage(tile, selectedM));
        if (!state.map.hasLayer(layer)) layer.addTo(state.map);
        state.native.layers.set(tile.path, layer);
      }
      state.native.layers.forEach((layer, path) => { if (!visible.some((tile) => tile.path === path)) state.map.removeLayer(layer); });
      setNotice(visible.length + " native " + state.native.resolution + " terrain tiles loaded below " + formatLevel(levelFt(state.config, state.index)) + ". Permanent water is masked; no ocean-connectivity assumption is used. Depth is a static terrain proxy.");
    } catch (error) {
      if (token === state.requestId) setNotice("Native terrain unavailable: " + error.message, true);
    }
  }

  function inspectGridAt(event) {
    if (state.native && state.native.index) {
      const tile = state.native.index.tiles.find((candidate) => event.latlng.lng >= candidate.bbox_wgs84[0] && event.latlng.lng <= candidate.bbox_wgs84[2] && event.latlng.lat >= candidate.bbox_wgs84[1] && event.latlng.lat <= candidate.bbox_wgs84[3]);
      if (!tile || !tile.data) return;
      const col = Math.max(0, Math.min(state.native.tileSize - 1, Math.floor((event.latlng.lng - tile.bbox_wgs84[0]) / (tile.bbox_wgs84[2] - tile.bbox_wgs84[0]) * state.native.tileSize)));
      const row = Math.max(0, Math.min(state.native.tileSize - 1, Math.floor((tile.bbox_wgs84[3] - event.latlng.lat) / (tile.bbox_wgs84[3] - tile.bbox_wgs84[1]) * state.native.tileSize)));
      const i = row * state.native.tileSize + col;
      if (tile.data.water[i]) { L.popup().setLatLng(event.latlng).setContent("Permanent mapped water excluded from terrain screening.<br><small>USGS NHD waterbody mask; no ocean-connectivity assumption.</small>").openOn(state.map); return; }
      const elevation = tile.data.elevations[i] / 100;
      const content = tile.data.elevations[i] === -32768 ? "No supported terrain value is available at this location." : "Ground elevation: " + (elevation / 0.3048).toFixed(2) + " ft NAVD88<br>Potential static depth: " + Math.max(0, levelFt(state.config, state.index) - elevation / 0.3048).toFixed(2) + " ft<br><small>Native " + state.native.resolution + " terrain; not a floor, pavement or flood prediction.</small>";
      L.popup().setLatLng(event.latlng).setContent(content).openOn(state.map); return;
    }
    const grid = state.grid;
    if (!grid || !state.map) return;
    const west = grid.bbox_wgs84[0];
    const south = grid.bbox_wgs84[1];
    const east = grid.bbox_wgs84[2];
    const north = grid.bbox_wgs84[3];
    const col = Math.floor((event.latlng.lng - west) / ((east - west) / grid.width));
    const row = Math.floor((north - event.latlng.lat) / ((north - south) / grid.height));
    if (row < 0 || col < 0 || row >= grid.height || col >= grid.width) return;
    const index = row * grid.width + col;
    const elevation = gridElevationM(grid, index);
    const water = Boolean((grid.permanent_water_mask || [])[index]);
    const popup = water
      ? "Permanent mapped water excluded from screening.<br><small>No ocean-connectivity assumption is used.</small>"
      : Number.isFinite(elevation) && elevation > (Number.isFinite(grid.nodata_cm) ? grid.nodata_cm / 100 : -Infinity)
        ? "Ground elevation: " + (elevation / 0.3048).toFixed(2) + " ft NAVD88<br>Potential screened depth: " +
          Math.max(0, levelFt(state.config, state.index) - elevation / 0.3048).toFixed(2) + " ft<br><small>8 m averaged terrain representation; static screening only.</small>"
        : "No terrain value is available at this location.";
    L.popup().setLatLng(event.latlng).setContent(popup).openOn(state.map);
  }

  async function fetchGeoJSON(source) {
    const url = typeof source === "string" ? source : source && source.url;
    if (!url) throw new Error("GeoJSON source URL is missing.");
    const response = await fetch(url, { cache: "force-cache" });
    if (!response.ok) throw new Error("GeoJSON source returned HTTP " + response.status + ".");
    const data = await response.json();
    if (!data || data.type !== "FeatureCollection" || !Array.isArray(data.features)) {
      throw new Error("GeoJSON source is not a FeatureCollection.");
    }
    return data;
  }

  async function renderScenarioLayer() {
    if (state.native) { renderNativeTerrain(); return; }
    if (!state.map || state.grid) {
      renderGrid();
      return;
    }
    clearScenarioLayer();
    const scenario = (state.manifest.scenario_layers || [])[state.index];
    if (!scenario) {
      setNotice("No terrain layer is available for this scenario.", true);
      return;
    }
    const requestId = ++state.requestId;
    try {
      const data = await fetchGeoJSON(scenario);
      if (requestId !== state.requestId) return;
      state.layer = L.geoJSON(data, {
        style: { color: "#0879b8", weight: 1, fillColor: "#19a4d9", fillOpacity: 0.42 },
        onEachFeature: (feature, layer) => layer.bindPopup(
          "Screened terrain below " + formatLevel(levelFt(state.config, state.index)) +
          "<br><small>Static screening only; not a predicted flood depth.</small>"
        ),
      }).addTo(state.map);
      const count = data.features.length;
      setNotice(count + " reused preliminary terrain polygons loaded for " + formatLevel(levelFt(state.config, state.index)) +
        ". Permanent mapped water is inherited from the prior artifact; no ocean-connectivity assumption is used. " +
        "Source qualification remains open.");
    } catch (error) {
      if (requestId === state.requestId) setNotice("Terrain layer unavailable: " + error.message, true);
    }
  }

  async function addOverlays() {
    const overlays = state.manifest.overlays || {};
    if (overlays.parcels) {
      try {
        const parcels = L.geoJSON(await fetchGeoJSON(overlays.parcels), {
          style: (feature) => feature && feature.properties && feature.properties.subject
            ? { color: "#d36b00", weight: 3, fill: false }
            : { color: "#5c6d78", weight: 1, fill: false },
          onEachFeature: (feature, layer) => layer.bindPopup("Parcel " +
            ((feature.properties && feature.properties.parcel_id) || "unidentified") +
            (feature.properties && feature.properties.subject ? " · subject property" : "")),
        }).addTo(state.map);
        state.overlays.push(parcels);
      } catch (error) {
        setNotice("Parcel overlay unavailable: " + error.message, true);
      }
    }
    if (overlays.buildings) {
      try {
        const buildings = L.geoJSON(await fetchGeoJSON(overlays.buildings), { style: { color: "#242424", weight: 2, fill: false } }).addTo(state.map);
        state.overlays.push(buildings);
      } catch (error) {
        setNotice("Building overlay unavailable: " + error.message, true);
      }
    }
    if (overlays.permanent_water) {
      try {
        const water = L.geoJSON(await fetchGeoJSON(overlays.permanent_water), { style: { color: "#315b7d", weight: 1, fillColor: "#4d84a8", fillOpacity: 0.35 }, onEachFeature: (feature, layer) => layer.bindPopup("Permanent water excluded from terrain screening.") }).addTo(state.map);
        state.overlays.push(water);
      } catch (error) {
        setNotice("Permanent-water mask unavailable: " + error.message, true);
      }
    }
    if (state.compactRequested && overlays.road_profiles_acquired) {
      try {
        const roads = L.geoJSON(await fetchGeoJSON(overlays.road_profiles_acquired), {
          style: { color: "#8a3d00", weight: 3 },
          onEachFeature: (feature, layer) => layer.bindPopup(
            (feature.properties && feature.properties.road || "Road") + " terrain profile" +
            "<br>Range: " + Number(feature.properties.min_ft_navd88).toFixed(2) + "–" + Number(feature.properties.max_ft_navd88).toFixed(2) + " ft NAVD88" +
            "<br><small>Bare-earth terrain evidence; not pavement or drainage survey.</small>"
          ),
        }).addTo(state.map);
        state.overlays.push(roads);
      } catch (error) {
        setNotice("Road profile overlay unavailable: " + error.message, true);
      }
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
    state.renderer = L.canvas({ padding: 0 });
    const streets = L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 19, attribution: "© OpenStreetMap contributors",
    });
    const aerial = L.tileLayer("https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}", {
      maxZoom: 19, attribution: "Tiles © Esri",
    });
    streets.addTo(state.map);
    L.control.layers({ Streets: streets, Aerial: aerial }).addTo(state.map);
    state.map.on("click", inspectGridAt);
    state.map.on("moveend", () => { if (state.native) renderNativeTerrain(); });
    addOverlays().catch((error) => setNotice("Overlay data unavailable: " + error.message, true));
    renderScenarioLayer();
  }

  function bindControls() {
    $("scenario").max = String(levelCount(state.config) - 1);
    $("scenario").addEventListener("input", () => {
      state.index = Number($("scenario").value);
      updateReadout();
      renderScenarioLayer();
    });
    $("scenario-select").innerHTML = Array.from({ length: levelCount(state.config) }, (_, index) =>
      "<option value=\"" + index + "\">" + (index + 1) + ": " + formatLevel(levelFt(state.config, index)) + "</option>").join("");
    $("scenario-select").addEventListener("change", () => {
      state.index = Number($("scenario-select").value);
      updateReadout();
      renderScenarioLayer();
    });
    $("previous").addEventListener("click", () => {
      if (state.index > 0) state.index -= 1;
      updateReadout();
      renderScenarioLayer();
    });
    $("next").addEventListener("click", () => {
      if (state.index < levelCount(state.config) - 1) state.index += 1;
      updateReadout();
      renderScenarioLayer();
    });
    document.querySelectorAll("[data-level-ft]").forEach((button) => button.addEventListener("click", () => {
      const incrementFt = state.config.elevation_scenarios.increment_inches / 12;
      state.index = Math.round((Number(button.dataset.levelFt) - state.config.elevation_scenarios.min_ft_navd88) / incrementFt);
      updateReadout();
      renderScenarioLayer();
    }));
  }

  async function start() {
    try {
      const responses = await Promise.all([fetch(CONFIG_URL), fetch(MANIFEST_URL), fetch(SOURCE_EVIDENCE_URL), fetch(ROAD_EVIDENCE_URL)]);
      if (responses.some((response) => !response.ok)) throw new Error("Configuration, terrain manifest or qualification record could not be loaded.");
      state.config = await responses[0].json();
      state.manifest = await responses[1].json();
      state.sourceEvidence = await responses[2].json();
      state.roadEvidence = await responses[3].json();
      if (levelCount(state.config) !== 97) throw new Error("Elevation configuration must contain exactly 97 scenarios.");
      if (state.manifest.grid) state.grid = state.manifest.grid;
      if (state.manifest.native_terrain) state.native = { manifest: state.manifest.native_terrain, layers: new Map(), index: null };
      else if (state.compactRequested && state.manifest.compact_grid && state.manifest.compact_grid.url) {
        const compactResponse = await fetch(state.manifest.compact_grid.url, { cache: "force-cache" });
        if (!compactResponse.ok) throw new Error("Compact terrain grid returned HTTP " + compactResponse.status + ".");
        state.grid = await compactResponse.json();
      }
      bindControls();
      updateReadout();
      renderEvidence();
      $("source-status").textContent = state.native
        ? "Native classified-ground terrain: 25 cm detail / 1 m overview"
        : state.grid
        ? "Acquired OGIS compact candidate (8 m averaged overlap); full threshold fallback remains available"
        : state.manifest.status === "validated_fixture" ? "Synthetic fixture" : state.manifest.status;
      const multiresolution = state.manifest.multiresolution;
      if (state.native) $("resolution-status").textContent = "Native terrain delivery: 1 m overview · 25 cm detail · dynamic visible-tile thresholding"
      else if (multiresolution) $("resolution-status").textContent = multiresolution.status === "validated_pointcloud_products"
        ? "Native terrain delivery: 1 m overview · 50 cm intermediate · 25 cm detail"
        : "Native 25 cm / 50 cm products are blocked until classified point-cloud acquisition and validation; no raster resampling is presented as measured detail.";
      $("coverage").textContent = state.config.study_area.name;
      if (state.manifest.status === "unavailable") setNotice(state.manifest.limitations.join(" "), true);
      else if (Array.isArray(state.manifest.limitations)) setNotice(state.manifest.limitations.join(" "), false);
      initMap();
    } catch (error) {
      setNotice("Explorer unavailable: " + error.message, true);
    }
  }
  start();
})();

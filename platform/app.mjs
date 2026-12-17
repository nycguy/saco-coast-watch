import {
  PORTLAND_THRESHOLDS,
  classifyEpisode,
  contiguousSegments,
  featureStatus,
  normalizeHistoricalEvents,
  separateSeries,
  sourceState,
  thresholdScope,
} from './data-contract.mjs';
import {
  DEFAULT_NOTIFICATION_PREFERENCES,
  normalizeNotificationPreferences,
  permissionState,
} from './controls.mjs';
import { formatEastern } from './time-format.mjs';

const $ = (selector, root = document) => root.querySelector(selector);
const esc = value => String(value ?? '').replace(/[&<>"']/g, char => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#039;' }[char]));
const DATA = {
  registry: './data/regions/v1.json',
  locationRegistry: './data/locations/v1.json',
  region: './data/regions/saco-bay.json',
  wave: './data/wave-intelligence.json',
  forecast: './data/forecast-archive.json',
  geo: './data/geographic-context.json',
  shoreline: './data/map-layers/mgs-shoreline-saco-bay.geojson',
  zone: './data/map-layers/anz154-marine-zone.geojson',
  alerts: './data/coastal-alerts.json',
  catalog: './data/historical-catalog.json',
  statistics: './data/historical-statistics.json',
  storms: './data/historical-storms.json',
  camp: './data/usgs-camp-ellis.json',
  sourceRegister: './data/source-register.json',
  exportManifest: './data/historical-export-manifest.json',
  historicalProvenance: './data/historical-provenance.json',
  forecastVerification: './data/forecast-verification.json',
  operational: './data/research/live-001/neracoos-qualification.json',
  operationalEvidence: './data/research/live-001/live-001-source-evidence.json',
  impactDossiers: './data/research/impact-001/event-dossiers.json',
  impactEvidence: './data/research/impact-001/evidence-records.json',
  impactSupplemental: './data/research/impact-001/supplemental-evidence.json',
  impactSources: './data/research/impact-001/source-register.json',
  gisAoi: './data/research/gis-005/primary-aoi.geojson',
  gisDomain: './data/research/gis-005/computational-domain.geojson',
  gisRoads: './data/research/gis-005/road-elevation-profiles.json',
  gisLowPoints: './data/research/gis-005/road-low-points.geojson',
  gisRoadQc: './data/research/gis-005/road-elevation-qc.json',
  islandViewStreetIdentity: './data/research/sci-002-full-backlog/island-view-street-identity-consumer.json',
  islandViewStreetProfile: './data/research/sci-002-full-backlog/results/continuation/roads/island-view-street-longitudinal-profile.csv',
  sci002ExtensionIv: './data/research/sci-002-extension-iv/pavement-ground-consumer.json',
  sci002ExtensionV: './data/research/sci-002-extension-v/consumer.json',
  sci002ExtensionVI: './data/research/sci-002-extension-vi/consumer.json',
  sci002ExtensionVII: './data/research/sci-002-extension-vii/consumer.json',
  sci002ExtensionVIII: './data/research/sci-002-extension-viii/consumer.json',
  sci002ExtensionVIIIAtlas: './data/research/sci-002-extension-viii/results/archive-wide-event-atlas.json',
  sci002ExtensionVIIIEvents: './data/research/sci-002-extension-viii/results/archive-wide-event-catalog.csv',
  sci002ExtensionVIIICrossStation: './data/research/sci-002-extension-viii/results/cross-station-wave-qualification.json',
  sci002ExtensionVIIINetwork: './data/research/sci-002-extension-viii/results/road-terrain-network-qualification.json',
  sci002ExtensionVIIIExposure: './data/research/sci-002-extension-viii/results/building-and-protective-infrastructure.json',
  sci002ExtensionVIIIGates: './data/research/sci-002-extension-viii/results/scientific-gate-matrix.json',
  sci002ExtensionVIIISourceManifest: './data/research/sci-002-extension-viii/results/source-manifest.json',
  sci002FullBacklog: './data/research/sci-002-full-backlog/consumer.json',
  sci002Continuation: './data/research/sci-002-full-backlog/continuation-consumer.json',
  gisTerrain: './data/research/gis-005/terrain-metadata.json',
  gisTerrainCoverage: './data/research/gis-005/terrain-coverage-masks.geojson',
  gisHydrography: './data/research/gis-005/3dhp-flowline.geojson',
  gisInfrastructure: './data/research/gis-005/enc-coastal-infrastructure.geojson',
  gisScenarios: './data/research/gis-005/scenario-summary-six-inch.json',
  publicationManifest: './data/publication-manifest.json',
};
const PRODUCT = 'coastal-intelligence-platform';
const STORAGE = 'cip:verified-publication:v1';
const PREFERENCES = 'cip:notification-preferences:v1';
const NOTIFICATION_HISTORY = 'cip:notification-history:v1';
const LEDGER_DATASET_KEYS = Object.freeze(['catalog', 'statistics']);
const LEDGER_DATASET_SPECS = Object.freeze({
  catalog: { path: 'data/historical-catalog.json', identity: 'portland-full-historical-v2' },
  statistics: { path: 'data/historical-statistics.json', identity: 'portland-full-descriptive-v2' },
});
const state = {
  data: {}, failures: {}, view: 'signal',
  selectedLocation: 'ferry-beach-saco', selectedEvent: null, selectedFeature: null,
  extensionViiWindow: 'january_2024_fixed_window',
  extensionViiiQuery: '', extensionViiiSeverity: 'all', selectedExtensionViiiEvent: null,
  fullBacklogFocus: 'all',
  continuationFocus: 'all',
  mapFailed: false, layers: { shoreline: true, zone: true, stations: true, grid: true },
  localMonitor: {}, map: null,
  notification: { permission: 'default', serviceWorker: 'not_registered', install: 'manual', message: '' },
  notificationHistory: [],
  lkgKeys: [],
  ledgerVerification: null,
  ledgerReceipt: null,
  ledgerRenderGeneration: 0,
  islandViewStreetAssetState: 'pending',
  islandViewStreetIntegrity: null,
  islandViewStreetVerifiedAssets: {},
  islandViewStreetAssetPromises: new Map(),
  islandViewStreetAssetGeneration: 0,
};
const ISLAND_VIEW_STREET_SOURCE = '9cf8348035369f4a9499f7f269b07186f9601614';
const ISLAND_VIEW_STREET_ARTIFACTS = Object.freeze({
  'ROAD-DERIVATIVE-IDENTITY-HANDOFF.md': { source_path: 'research/sci-002-full-backlog/results/continuation/roads/ROAD-DERIVATIVE-IDENTITY-HANDOFF.md', candidate_path: 'data/research/sci-002-full-backlog/results/continuation/roads/ROAD-DERIVATIVE-IDENTITY-HANDOFF.md', git_blob_sha: 'da5fa27a22ea64727bbd8e51400629a3a44c337c', bytes: 3580, sha256: '4b27369ffd4a366730edb3d98bd7bbe5da28d09bdccb85d0ab64680591483f48' },
  'island-view-street-derivative-identity.json': { source_path: 'research/sci-002-full-backlog/results/continuation/roads/island-view-street-derivative-identity.json', candidate_path: 'data/research/sci-002-full-backlog/results/continuation/roads/island-view-street-derivative-identity.json', git_blob_sha: '4c61b70e219db0e1248aae8e1d48b113443881b9', bytes: 4893, sha256: '5ef074ca6387e4294e49263e957134be9f9a35d394321a8cd95ee889e9819936' },
  'island-view-street-longitudinal-profile.csv': { source_path: 'research/sci-002-full-backlog/results/continuation/roads/island-view-street-longitudinal-profile.csv', candidate_path: 'data/research/sci-002-full-backlog/results/continuation/roads/island-view-street-longitudinal-profile.csv', git_blob_sha: 'eb3b8d83a46e4e41e2e3664308b3b7fc1e4b3ea3', bytes: 10377, sha256: '52c0b2c19411d41c1a6da8ffdd520e2f300ec08a41bdd8470124c268b015d1f4' },
  'island-view-street-longitudinal-profile.png': { source_path: 'research/sci-002-full-backlog/results/continuation/roads/island-view-street-longitudinal-profile.png', candidate_path: 'data/research/sci-002-full-backlog/results/continuation/roads/island-view-street-longitudinal-profile.png', git_blob_sha: '279bf64b68859f5793264bb1187a1ae8e2e88dd4', bytes: 128032, sha256: '2527d57dc17002dfaa2c0910d9ac6443007e9ff34518b777d6b09386190a15b4' },
  'island-view-street-verified-locations-map.png': { source_path: 'research/sci-002-full-backlog/results/continuation/roads/island-view-street-verified-locations-map.png', candidate_path: 'data/research/sci-002-full-backlog/results/continuation/roads/island-view-street-verified-locations-map.png', git_blob_sha: '097b2383f5bdd92e66b27aff3c451788c08e54ed', bytes: 109878, sha256: '68fa999a56f69e92cdfd3874d3fb023d7ab7fea0adbe959696547b48f7ab07de' },
});
const ISLAND_VIEW_STREET_PUBLICATION = Object.freeze({
  consumer: { path: 'data/research/sci-002-full-backlog/island-view-street-identity-consumer.json', bytes: 5349, sha256: '46ee6d8c8ad7a42befee3688812117547c810314c1e998e209a550e311722df4' },
  profile: { path: 'data/research/sci-002-full-backlog/results/continuation/roads/island-view-street-longitudinal-profile.csv', bytes: 10377, sha256: '52c0b2c19411d41c1a6da8ffdd520e2f300ec08a41bdd8470124c268b015d1f4' },
});
const ISLAND_VIEW_STREET_IMAGES = Object.freeze({
  'verified-locations-map': { artifact: 'island-view-street-verified-locations-map.png', path: './data/research/sci-002-full-backlog/results/continuation/roads/island-view-street-verified-locations-map.png', bytes: 109878, sha256: '68fa999a56f69e92cdfd3874d3fb023d7ab7fea0adbe959696547b48f7ab07de', width: 1601, height: 526 },
  'longitudinal-profile': { artifact: 'island-view-street-longitudinal-profile.png', path: './data/research/sci-002-full-backlog/results/continuation/roads/island-view-street-longitudinal-profile.png', bytes: 128032, sha256: '2527d57dc17002dfaa2c0910d9ac6443007e9ff34518b777d6b09386190a15b4', width: 1781, height: 882 },
});
const ISLAND_VIEW_STREET_EXPECTED = Object.freeze({
  road: { name: 'Island View Street', e911_objectid: 103539, crs: 'EPSG:26919', vertical_reference: 'NAVD88 with project Geoid18 context; no datum conversion', chainage_direction: 'northwest_to_southeast', valid_profile_sample_count: 115 },
  roles: { native_raster_minimum: 'native 1 m raster centerline sample; terrain-centerline candidate', published_low_point_derivative: 'producer-published terrain derivative at the E911 alignment' },
  native: { m: 3.5399999618530273, ft: 11.614173103192346, coordinate: [388091.46652529854, 4813504.68744064], cell_center: [388091.5, 4813504.5], nw: 2.986129866539705, se: 110.48680506196908 },
  published: { m: 3.7100000381469727, ft: 12.171916135652797, coordinate: [388197.71476400265, 4813490.222684416], nw: 110.48680506196908, se: 2.9861298665396987 },
  distances: { cell_center_to_published_point: 107.17004167408255, centerline_sample_to_published_point: 107.228342337, cell_center_to_alignment_offset: 0.1769265784735297, sample_to_cell_center_offset: 0.19000000000000003 },
});
const VIEWS = new Set(['signal', 'outlook', 'atlas', 'ledger', 'science', 'monitor']);

function readStoredJson(key, fallback) {
  try { return JSON.parse(localStorage.getItem(key) || 'null') || fallback; } catch { return fallback; }
}

function routeState(url = window.location) {
  const query = new URLSearchParams(url.search);
  return {
    // Query-form panel links are the canonical route. Hash-form links remain
    // a supported legacy bookmark and are used only when `view` is absent.
    view: query.get('view') || url.hash.replace(/^#/, '') || 'signal',
    location: query.get('location') || null,
    event: query.get('event') || null,
  };
}

function canonicalViewUrl(view, current = window.location) {
  const url = new URL(current.href);
  url.searchParams.set('view', view);
  url.hash = '';
  return url;
}

function navigateToView(view) {
  if (!VIEWS.has(view)) return false;
  const current = new URL(window.location.href);
  const route = routeState(current);
  const canonical = canonicalViewUrl(view, current);
  if (route.view === view) {
    // A legacy hash bookmark for the current panel is normalized without
    // creating a duplicate Back/Forward entry.
    if (current.href !== canonical.href) history.replaceState(null, '', canonical);
    state.view = view;
    return false;
  }
  history.pushState(null, '', canonical);
  state.view = view;
  return true;
}

function syncRouteFromLocation({ focus = false } = {}) {
  const route = routeState();
  state.view = VIEWS.has(route.view) ? route.view : 'signal';
  if (route.location && allowedLocationIds().includes(route.location)) state.selectedLocation = route.location;
  if (route.event) state.selectedEvent = route.event;
  renderView();
  if (focus) $('#main').focus({ preventScroll: true });
}

function allowedLocationIds() { return (state.data.locationRegistry?.locations || []).map(item => item.id); }

function number(value, digits = 1) { return Number.isFinite(Number(value)) ? Number(value).toFixed(digits) : 'Unavailable'; }
function date(value, options = {}) { return formatEastern(value, options); }
function shortDate(value) { return date(value, { year: 'numeric', hour: undefined, minute: undefined, timeZoneName: undefined }); }
function latest(rows = [], key = 'observed_at') {
  return rows.filter(row => row && Number.isFinite(Number(row.v ?? row.value ?? row.value_ft_mllw))).sort((a, b) => Date.parse(a[key]) - Date.parse(b[key])).at(-1) || null;
}
function region() { return state.data.registry?.regions?.find(item => item.id === 'saco-bay') || state.data.registry?.regions?.[0] || {}; }
function selectedLocation() { return state.data.locationRegistry?.locations?.find(item => item.id === state.selectedLocation) || state.data.locationRegistry?.locations?.[0] || {}; }
function waterRows() { return state.data.region?.water_level?.observations || []; }
function waveLane(id = 'wave_height') { return state.data.wave?.lanes?.find(lane => lane.id === id) || null; }
function waveRows() { return waveLane()?.points || []; }
function operationalObservation(id) {
  const source = state.data.operational?.observations?.[id];
  return source?.representative_rows?.at(-1) || null;
}
function qualifiedSpotters() {
  return ['UNE_SPOT_32787C', 'UNE_SPOT_32905C'].map(id => ({ id, row: operationalObservation(id), source: state.data.operational?.observations?.[id] })).filter(item => item.source);
}
function impactEvents() { return state.data.impactDossiers?.events || []; }
function impactRecords() { return state.data.impactSupplemental?.evidence || state.data.impactEvidence?.records || []; }
function gisFeatureCount(key) { return Number(state.data[key]?.features?.length || 0); }
function eventGroups() { return normalizeHistoricalEvents(state.data.catalog || {}); }
function selectedEvent() { return eventGroups().find(event => event.id === state.selectedEvent) || eventGroups().at(-1) || null; }
function parseCsv(text = '') {
  const lines = String(text).trim().split(/\r?\n/).filter(Boolean);
  if (lines.length < 2) return [];
  const headers = lines[0].split(',');
  return lines.slice(1).map(line => {
    const values = line.split(',');
    return Object.fromEntries(headers.map((header, index) => [header, values[index] ?? '']));
  });
}
async function sha256Hex(bytes) {
  if (!globalThis.crypto?.subtle) throw new Error('Web Crypto SHA-256 is unavailable');
  return [...new Uint8Array(await crypto.subtle.digest('SHA-256', bytes))].map(byte => byte.toString(16).padStart(2, '0')).join('');
}

async function verifyIslandViewStreetPublication(rawDatasets, manifest) {
  if (!manifest || manifest.product_id !== PRODUCT || !manifest.datasets) return { ok: false, reason: 'publication manifest evidence is missing' };
  const verified = {};
  for (const [key, pin] of Object.entries(ISLAND_VIEW_STREET_PUBLICATION)) {
    const datasetKey = key === 'consumer' ? 'islandViewStreetIdentity' : 'islandViewStreetProfile';
    const dataset = rawDatasets?.[datasetKey];
    const entry = manifest.datasets[pin.path];
    if (!dataset || typeof dataset.text !== 'string' || !entry || entry.path !== pin.path || Number(entry.bytes) !== pin.bytes || entry.sha256 !== pin.sha256) {
      return { ok: false, reason: `integrity manifest evidence is missing or mismatched: ${pin.path}` };
    }
    const bytes = new TextEncoder().encode(dataset.text);
    const digest = await sha256Hex(bytes);
    if (bytes.byteLength !== pin.bytes || digest !== pin.sha256) return { ok: false, reason: `integrity bytes are mismatched: ${pin.path}` };
    verified[datasetKey] = { bytes: bytes.byteLength, sha256: digest };
  }
  return { ok: true, source: rawDatasets === state.data ? 'current' : 'cached', publicationId: manifest.publication_id, datasets: verified };
}

function ledgerInteger(value, { positive = false } = {}) {
  return typeof value === 'number' && Number.isInteger(value) && (positive ? value > 0 : value >= 0);
}

function ledgerTimestamp(value) {
  return typeof value === 'string' && Number.isFinite(Date.parse(value));
}

function ledgerSourceIdentity(source) {
  return source && typeof source === 'object'
    && source.provider === 'NOAA CO-OPS'
    && source.station_id === '8418150'
    && source.datum === 'MLLW'
    && source.role === 'qualified historical observed water levels and astronomical predictions'
    && typeof source.archive_sha256 === 'string'
    && /^[0-9a-f]{64}$/i.test(source.archive_sha256);
}

function ledgerCoverage(value) {
  const countKeys = ['raw_observation_count', 'unique_observation_count', 'qualified_observation_count', 'prediction_count', 'nominal_sample_interval_seconds', 'threshold_episode_count', 'descriptive_cluster_count'];
  if (!value || typeof value !== 'object' || !countKeys.every(key => ledgerInteger(value[key]))) return false;
  if (!ledgerInteger(value.raw_observation_count, { positive: true }) || !ledgerInteger(value.unique_observation_count, { positive: true }) || !ledgerInteger(value.qualified_observation_count, { positive: true }) || !ledgerInteger(value.prediction_count, { positive: true }) || !ledgerInteger(value.nominal_sample_interval_seconds, { positive: true })) return false;
  if (value.unique_observation_count > value.raw_observation_count || value.qualified_observation_count > value.unique_observation_count) return false;
  return ledgerTimestamp(value.start_at) && ledgerTimestamp(value.end_at) && Date.parse(value.start_at) < Date.parse(value.end_at);
}

async function verifyLedgerPublication(rawDatasets, manifest) {
  if (!manifest || manifest.product_id !== PRODUCT || !manifest.datasets) return { ok: false, reason: 'publication manifest evidence is missing' };
  const datasets = {};
  for (const key of LEDGER_DATASET_KEYS) {
    const spec = LEDGER_DATASET_SPECS[key];
    const dataset = rawDatasets?.[key];
    const entry = manifest.datasets[spec.path];
    if (!dataset || !(dataset.bytes instanceof Uint8Array) || !entry || entry.path !== spec.path || !ledgerInteger(Number(entry.bytes), { positive: true }) || typeof entry.sha256 !== 'string' || !/^[0-9a-f]{64}$/i.test(entry.sha256)) return { ok: false, reason: `ledger manifest evidence is missing or malformed: ${spec.path}` };
    let digest;
    try { digest = await sha256Hex(dataset.bytes); } catch (error) { return { ok: false, reason: error?.message || 'Web Crypto SHA-256 is unavailable' }; }
    if (dataset.bytes.byteLength !== Number(entry.bytes) || digest !== entry.sha256) return { ok: false, reason: `ledger bytes or digest mismatch: ${spec.path}` };
    datasets[key] = { path: spec.path, bytes: dataset.bytes.byteLength, sha256: digest };
  }

  const catalog = rawDatasets.catalog.value;
  const statistics = rawDatasets.statistics.value;
  if (!catalog || typeof catalog !== 'object' || !statistics || typeof statistics !== 'object' || catalog.schema_version !== 2 || statistics.schema_version !== 2 || catalog.product_id !== PRODUCT || statistics.product_id !== PRODUCT || catalog.catalog_id !== LEDGER_DATASET_SPECS.catalog.identity || statistics.statistics_id !== LEDGER_DATASET_SPECS.statistics.identity) return { ok: false, reason: 'ledger v2 identities are missing or mismatched' };
  if (!ledgerSourceIdentity(catalog.source) || !ledgerSourceIdentity(statistics.source) || catalog.source.provider !== statistics.source.provider || catalog.source.station_id !== statistics.source.station_id || catalog.source.datum !== statistics.source.datum || catalog.source.archive_sha256 !== statistics.source.archive_sha256) return { ok: false, reason: 'ledger source identities are missing or mismatched' };
  if (!ledgerCoverage(catalog.coverage) || !ledgerCoverage(statistics.coverage)) return { ok: false, reason: 'ledger coverage is not typed positive validated coverage' };
  const coverageKeys = ['raw_observation_count', 'unique_observation_count', 'qualified_observation_count', 'prediction_count', 'start_at', 'end_at', 'nominal_sample_interval_seconds', 'threshold_episode_count', 'descriptive_cluster_count'];
  if (!coverageKeys.every(key => catalog.coverage[key] === statistics.coverage[key]) || !statistics.observation_period || statistics.observation_period.start_at !== statistics.coverage.start_at || statistics.observation_period.end_at !== statistics.coverage.end_at) return { ok: false, reason: 'ledger coverage is not coherent across catalog and statistics' };
  if (!Array.isArray(catalog.episodes) || !Array.isArray(catalog.clusters) || catalog.coverage.threshold_episode_count !== catalog.episodes.length || catalog.coverage.descriptive_cluster_count !== catalog.clusters.length) return { ok: false, reason: 'ledger episode or cluster rows are malformed or incoherent' };
  const empty = catalog.episodes.length === 0;
  if (empty && (catalog.coverage.threshold_episode_count !== 0 || catalog.coverage.descriptive_cluster_count !== 0)) return { ok: false, reason: 'ledger empty state lacks explicit coherent zero counts' };
  if (!empty && (catalog.coverage.threshold_episode_count === 0 || catalog.coverage.descriptive_cluster_count === 0)) return { ok: false, reason: 'ledger populated state has incoherent zero counts' };
  const mode = empty ? 'verified-empty' : 'populated';
  const receipt = mode === 'verified-empty' ? Object.freeze({
    generation: ++state.ledgerRenderGeneration,
    publicationId: manifest.publication_id,
    datasets,
    parsed: Object.freeze({ catalog, statistics }),
  }) : null;
  return { ok: true, mode, publicationId: manifest.publication_id, datasets, receipt };
}

function ledgerReceiptMatches(groups, selected, stats) {
  const receipt = state.ledgerReceipt;
  return Boolean(receipt
    && state.ledgerVerification?.mode === 'verified-empty'
    && receipt.parsed?.catalog === state.data.catalog
    && receipt.parsed?.statistics === state.data.statistics
    && !state.lkgKeys.includes('catalog')
    && !state.lkgKeys.includes('statistics')
    && !state.failures.catalog
    && !state.failures.statistics
    && groups.length === 0
    && !selected
    && stats === state.data.statistics?.coverage);
}

function cachedRawDatasets(cached) {
  const raw = {};
  for (const [key, text] of Object.entries(cached?.raw || {})) {
    if (typeof text !== 'string') continue;
    try { raw[key] = { text, value: DATA[key]?.endsWith('.csv') ? text : JSON.parse(text) }; } catch { /* invalid cached bytes stay unavailable */ }
  }
  return raw;
}

function closeEnough(actual, expected, tolerance = 0.000001) { return Number.isFinite(Number(actual)) && Math.abs(Number(actual) - Number(expected)) <= tolerance; }
function closePair(actual, expected, tolerance = 0.000001) { return Array.isArray(actual) && actual.length === 2 && closeEnough(actual[0], expected[0], tolerance) && closeEnough(actual[1], expected[1], tolerance); }

function islandViewStreetValidation(identity, profileText, integrity = null) {
  if (!integrity?.ok) return { ok: false, reason: integrity?.reason || 'identity and profile integrity evidence is unavailable' };
  if (!identity || typeof identity !== 'object') return { ok: false, reason: 'consumer is missing' };
  if (identity.source_commit !== ISLAND_VIEW_STREET_SOURCE || identity.production_eligible !== false || identity.operational_use !== 'disabled') return { ok: false, reason: 'source or production gate is unverified' };
  const road = identity.road;
  if (!road || road.name !== ISLAND_VIEW_STREET_EXPECTED.road.name || road.e911_objectid !== ISLAND_VIEW_STREET_EXPECTED.road.e911_objectid || road.crs !== ISLAND_VIEW_STREET_EXPECTED.road.crs || road.vertical_reference !== ISLAND_VIEW_STREET_EXPECTED.road.vertical_reference || road.chainage_direction !== ISLAND_VIEW_STREET_EXPECTED.road.chainage_direction || road.valid_profile_sample_count !== ISLAND_VIEW_STREET_EXPECTED.road.valid_profile_sample_count) return { ok: false, reason: 'road, CRS, vertical datum or profile contract is invalid' };
  const roles = identity.measurement_roles || {};
  if (roles.native_raster_minimum !== ISLAND_VIEW_STREET_EXPECTED.roles.native_raster_minimum || roles.published_low_point_derivative !== ISLAND_VIEW_STREET_EXPECTED.roles.published_low_point_derivative) return { ok: false, reason: 'measurement roles are invalid' };
  const artifacts = identity.producer_artifacts || {};
  if (Object.keys(artifacts).sort().join('|') !== Object.keys(ISLAND_VIEW_STREET_ARTIFACTS).sort().join('|')) return { ok: false, reason: 'artifact set is incomplete' };
  for (const [name, expected] of Object.entries(ISLAND_VIEW_STREET_ARTIFACTS)) {
    const actual = artifacts[name];
    if (!actual || actual.source_path !== expected.source_path || actual.candidate_path !== expected.candidate_path || actual.git_blob_sha !== expected.git_blob_sha || actual.bytes !== expected.bytes || actual.sha256 !== expected.sha256) return { ok: false, reason: `artifact pin is invalid: ${name}` };
  }
  const rows = parseCsv(profileText);
  if (rows.length !== 115) return { ok: false, reason: 'profile row count is invalid' };
  const required = ['chainage_from_northwest_m', 'elevation_m_navd88', 'elevation_ft_navd88', 'sample_x_epsg26919', 'sample_y_epsg26919', 'sample_role'];
  if (!required.every(key => Object.prototype.hasOwnProperty.call(rows[0] || {}, key))) return { ok: false, reason: 'profile columns are malformed' };
  const numericRows = rows.map(row => ({ ...row, chainage: Number(row.chainage_from_northwest_m), elevation: Number(row.elevation_m_navd88), x: Number(row.sample_x_epsg26919), y: Number(row.sample_y_epsg26919) }));
  if (numericRows.some(row => !Number.isFinite(row.chainage) || !Number.isFinite(row.elevation) || !Number.isFinite(row.x) || !Number.isFinite(row.y) || !row.sample_role)) return { ok: false, reason: 'profile contains malformed values' };
  if (numericRows[0].chainage !== 0 || !numericRows.every((row, index) => index === 0 || row.chainage > numericRows[index - 1].chainage) || Math.abs(numericRows.at(-1).chainage - 113.472934929) > 0.000001) return { ok: false, reason: 'profile direction or chainage is invalid' };
  const measurements = identity.verified_measurements || {};
  const native = numericRows.find(row => row.sample_role === 'native_raster_minimum');
  const published = numericRows.find(row => row.sample_role === 'published_low_point_derivative');
  if (!native || !published || native.x === published.x && native.y === published.y) return { ok: false, reason: 'measurement roles or distinct points are invalid' };
  const nativeCoordinate = measurements.native_raster_minimum_sample_coordinate_epsg26919 || [];
  const publishedCoordinate = measurements.published_derivative_coordinate_epsg26919 || [];
  const expected = ISLAND_VIEW_STREET_EXPECTED;
  if (!closePair(nativeCoordinate, expected.native.coordinate) || !closePair(publishedCoordinate, expected.published.coordinate) || !closePair([native.x, native.y], expected.native.coordinate) || !closePair([published.x, published.y], expected.published.coordinate)) return { ok: false, reason: 'profile coordinates do not match the immutable role coordinates' };
  if (!closeEnough(native.elevation, expected.native.m, 0.000001) || !closeEnough(published.elevation, expected.published.m, 0.000001) || !closeEnough(measurements.native_raster_minimum_m_navd88, expected.native.m, 0.000001) || !closeEnough(measurements.published_derivative_m_navd88, expected.published.m, 0.000001) || !closeEnough(measurements.native_raster_minimum_ft_navd88, expected.native.ft, 0.000001) || !closeEnough(measurements.published_derivative_ft_navd88, expected.published.ft, 0.000001)) return { ok: false, reason: 'displayed elevations or vertical units are not the immutable values' };
  if (!closePair(measurements.native_raster_minimum_cell_center_epsg26919, expected.native.cell_center) || !closeEnough(measurements.native_raster_minimum_chainage_from_northwest_m, expected.native.nw) || !closeEnough(measurements.native_raster_minimum_chainage_from_southeast_m, expected.native.se) || !closeEnough(measurements.published_derivative_chainage_from_northwest_m, expected.published.nw) || !closeEnough(measurements.published_derivative_chainage_from_southeast_m, expected.published.se)) return { ok: false, reason: 'displayed chainages or cell-center coordinate are not the immutable values' };
  if (!closeEnough(native.chainage, expected.native.nw) || !closeEnough(published.chainage, expected.published.nw) || measurements.source_code !== 2 || measurements.source_name !== 'NOAA_2022_2023') return { ok: false, reason: 'source, direction or role chainage semantics are invalid' };
  const distances = identity.recomputed_distances_m || {};
  const derivedCellCenterDistance = Math.hypot(expected.native.cell_center[0] - expected.published.coordinate[0], expected.native.cell_center[1] - expected.published.coordinate[1]);
  const derivedCenterlineDistance = Math.hypot(expected.native.coordinate[0] - expected.published.coordinate[0], expected.native.coordinate[1] - expected.published.coordinate[1]);
  if (!closeEnough(distances.cell_center_to_published_point, expected.distances.cell_center_to_published_point, 0.001) || !closeEnough(distances.centerline_sample_to_published_point, expected.distances.centerline_sample_to_published_point, 0.001) || !closeEnough(derivedCellCenterDistance, distances.cell_center_to_published_point, 0.001) || !closeEnough(derivedCenterlineDistance, distances.centerline_sample_to_published_point, 0.001) || !closeEnough(distances.cell_center_to_alignment_offset, expected.distances.cell_center_to_alignment_offset, 0.000001) || !closeEnough(distances.sample_to_cell_center_offset, expected.distances.sample_to_cell_center_offset, 0.000001)) return { ok: false, reason: 'distance or offset semantics are invalid' };
  const minimumRows = numericRows.filter(row => closeEnough(row.elevation, expected.native.m, 0.000001));
  if (minimumRows.length < 2) return { ok: false, reason: 'the tied native minima are not both present' };
  return { ok: true, rows, artifacts };
}
function extensionViiiRows() { return parseCsv(state.data.sci002ExtensionVIIIEvents); }
function extensionViiiSeverity(row) {
  if (Number(row.duration_above_14h) > 0) return 'major';
  if (Number(row.duration_above_13h) > 0) return 'moderate';
  return 'minor';
}
function filteredExtensionViiiRows() {
  const query = state.extensionViiiQuery.trim().toLowerCase();
  return extensionViiiRows().filter(row => {
    const severityMatch = state.extensionViiiSeverity === 'all' || extensionViiiSeverity(row) === state.extensionViiiSeverity;
    const queryMatch = !query || Object.values(row).some(value => String(value).toLowerCase().includes(query));
    return severityMatch && queryMatch;
  });
}
function selectedExtensionViiiEvent() {
  const rows = filteredExtensionViiiRows();
  return rows.find(row => row.episode_id === state.selectedExtensionViiiEvent) || rows[0] || null;
}
function fullBacklogConsumer() { return state.data.sci002FullBacklog || {}; }
function continuationConsumer() { return state.data.sci002Continuation || {}; }
function statusClass(status) { return status === 'available' ? 'available' : status === 'stale' ? 'stale' : status === 'research_only' ? 'research' : 'missing'; }
function badge(label, kind = 'observed') { return `<span class="badge badge--${kind}"><i aria-hidden="true"></i>${esc(label)}</span>`; }
function stateBadge(stateName) { return badge(stateName === 'available' ? 'Available' : stateName === 'stale' ? 'Stale' : stateName === 'not_checked' ? 'Not checked' : 'Unavailable', statusClass(stateName)); }
function sourceRow(label, role, meta, status = 'available', action = '') {
  const control = action ? ` data-action="open-source"` : '';
  return `<div class="source-row source-row--${statusClass(status)}"${control}><span class="source-dot" aria-hidden="true"></span><span><strong>${esc(label)}</strong><small>${esc(role)} · ${esc(meta)}</small></span>${stateBadge(status)}</div>`;
}
function panelHeading(kicker, title, trailing = '') { return `<div class="panel-heading"><div><span class="section-label">${esc(kicker)}</span><h2>${esc(title)}</h2></div>${trailing}</div>`; }

async function verifyCachedBundle(rawDatasets, manifest) {
  const failures = {};
  for (const [key, dataset] of Object.entries(rawDatasets)) {
    const relative = DATA[key].replace(/^\.\//, '');
    const expected = manifest?.datasets?.[relative];
    if (!expected) continue;
    if (dataset.text.length > Number(expected.max_bytes || Infinity)) failures[key] = 'bounded byte cap exceeded';
    if (globalThis.crypto?.subtle) {
      const digest = [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(dataset.text)))].map(byte => byte.toString(16).padStart(2, '0')).join('');
      if (digest !== expected.sha256) failures[key] = 'publication hash mismatch';
    }
  }
  return failures;
}

function cacheLastKnownGood(rawDatasets, manifest) {
  try {
    if (!manifest || Object.keys(rawDatasets).length === 0) return;
    const data = Object.fromEntries(Object.entries(rawDatasets).map(([key, dataset]) => [key, dataset.value]));
    const raw = Object.fromEntries(['islandViewStreetIdentity', 'islandViewStreetProfile'].filter(key => rawDatasets[key]).map(key => [key, rawDatasets[key].text]));
    const payload = JSON.stringify({ product: PRODUCT, publication_id: manifest.publication_id, saved_at: new Date().toISOString(), manifest, raw, data });
    if (payload.length <= 4_000_000) localStorage.setItem(STORAGE, payload);
  } catch { /* browser storage is optional */ }
}

function restoreLastKnownGood() {
  try { return JSON.parse(localStorage.getItem(STORAGE) || 'null'); } catch { return null; }
}

function releaseIslandViewStreetAssets({ invalidate = false } = {}) {
  for (const asset of Object.values(state.islandViewStreetVerifiedAssets)) {
    if (asset?.objectUrl) URL.revokeObjectURL(asset.objectUrl);
  }
  state.islandViewStreetVerifiedAssets = {};
  state.islandViewStreetAssetPromises = new Map();
  state.islandViewStreetAssetGeneration += 1;
  if (invalidate) state.islandViewStreetAssetState = 'invalid';
}

function refreshNotificationPermission() {
  const permission = typeof Notification === 'undefined' ? 'default' : Notification.permission;
  const hasServiceWorker = 'serviceWorker' in navigator && state.notification.serviceWorker === 'registered';
  state.notification.permission = permissionState({ permission, hasServiceWorker, secureContext: window.isSecureContext || location.hostname === '127.0.0.1' || location.hostname === 'localhost' });
}

async function registerNotificationWorker() {
  if (!('serviceWorker' in navigator)) {
    state.notification.serviceWorker = 'unsupported';
    refreshNotificationPermission();
    return;
  }
  try {
    await navigator.serviceWorker.register('./push-sw.js', { scope: './' });
    state.notification.serviceWorker = 'registered';
  } catch (error) {
    state.notification.serviceWorker = 'error';
    state.notification.message = error?.message || 'Service worker registration failed.';
  }
  refreshNotificationPermission();
}

function persistMonitor() { localStorage.setItem(PREFERENCES, JSON.stringify(state.localMonitor)); }
function persistNotificationHistory() { localStorage.setItem(NOTIFICATION_HISTORY, JSON.stringify(state.notificationHistory.slice(-10))); }

function installMode() {
  if (window.matchMedia?.('(display-mode: standalone)').matches || window.navigator.standalone === true) return 'standalone';
  return 'browser';
}

function monitorLocationOptions() {
  return (state.data.locationRegistry?.locations || []).map(item => {
    const checked = state.localMonitor.locations.includes(item.id);
    return `<label class="preference-option"><input type="checkbox" data-monitor-location="${esc(item.id)}" ${checked ? 'checked' : ''}><span><strong>${esc(item.display_name)}</strong><small>${esc(item.group || 'Public reference')} · coarse location only</small></span></label>`;
  }).join('');
}

function monitorCategoryOptions() {
  const categories = [
    ['official_alert', 'Official alert changes', 'NWS/official alert lifecycle only'],
    ['water_observed', 'Observed Portland water', 'Portland 8418150 · ft MLLW'],
    ['water_forecast', 'Forecast water threshold', 'Requires qualified forecast pairing'],
  ];
  return categories.map(([id, label, detail]) => `<label class="preference-option"><input type="checkbox" data-monitor-category="${id}" ${state.localMonitor.categories.includes(id) ? 'checked' : ''}><span><strong>${label}</strong><small>${detail}</small></span></label>`).join('');
}

async function loadData() {
  const entries = Object.entries(DATA).filter(([key]) => key !== 'publicationManifest');
  const manifestResult = await fetch(DATA.publicationManifest, { cache: 'no-store' }).then(response => { if (!response.ok) throw new Error(`HTTP ${response.status}`); return response.json(); }).catch(error => { state.failures.publicationManifest = error.message; return null; });
  if (manifestResult) state.data.publication = manifestResult;
  const rawDatasets = {};
  const results = await Promise.allSettled(entries.map(([key, path]) => fetch(path, { cache: 'no-store' }).then(async response => {
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    if (LEDGER_DATASET_KEYS.includes(key)) {
      const bytes = new Uint8Array(await response.arrayBuffer());
      const text = new TextDecoder('utf-8', { fatal: true }).decode(bytes);
      return { key, text, bytes, value: JSON.parse(text) };
    }
    const text = await response.text();
    return { key, text, value: path.endsWith('.csv') ? text : JSON.parse(text) };
  })));
  results.forEach((result, index) => { const key = entries[index][0]; if (result.status === 'fulfilled') { rawDatasets[key] = result.value; state.data[key] = result.value.value; } else state.failures[key] = result.reason?.message || 'Unavailable'; });
  if (Object.keys(rawDatasets).length !== entries.length) state.failures.publication = 'one or more publication datasets could not be loaded';
  Object.assign(state.failures, await verifyCachedBundle(rawDatasets, manifestResult));
  state.ledgerVerification = null;
  state.ledgerReceipt = null;
  const ledgerVerification = await verifyLedgerPublication(rawDatasets, manifestResult);
  if (ledgerVerification.ok) {
    state.ledgerVerification = ledgerVerification;
    state.ledgerReceipt = ledgerVerification.receipt;
  }
  else LEDGER_DATASET_KEYS.forEach(key => {
    if (!state.failures[key]) state.failures[key] = `Ledger verification failed: ${ledgerVerification.reason}`;
    delete state.data[key];
  });
  const currentIslandIntegrity = await verifyIslandViewStreetPublication(rawDatasets, manifestResult);
  if (currentIslandIntegrity.ok) state.islandViewStreetIntegrity = currentIslandIntegrity;
  const verified = !Object.keys(state.failures).length;
  if (verified) cacheLastKnownGood(rawDatasets, manifestResult);
  else {
    const cached = await restoreLastKnownGood();
    const cachedRaw = cachedRawDatasets(cached);
    const cachedIslandIntegrity = await verifyIslandViewStreetPublication(cachedRaw, cached?.manifest);
    if (cached?.product === PRODUCT && cached?.data) {
      Object.entries(cached.data).forEach(([key, value]) => {
        if (!state.failures[key]) return;
        if ((key === 'islandViewStreetIdentity' || key === 'islandViewStreetProfile') && !cachedIslandIntegrity.ok) return;
        state.data[key] = cachedRaw[key]?.value ?? value;
        state.lkgKeys.push(key);
        delete state.failures[key];
      });
      if (!currentIslandIntegrity.ok && cachedIslandIntegrity.ok && cachedRaw.islandViewStreetIdentity && cachedRaw.islandViewStreetProfile) {
        state.data.islandViewStreetIdentity = cachedRaw.islandViewStreetIdentity.value;
        state.data.islandViewStreetProfile = cachedRaw.islandViewStreetProfile.value;
        state.islandViewStreetIntegrity = cachedIslandIntegrity;
        for (const key of ['islandViewStreetIdentity', 'islandViewStreetProfile']) if (!state.lkgKeys.includes(key)) state.lkgKeys.push(key);
      }
    }
  }
  const islandValidation = islandViewStreetValidation(state.data.islandViewStreetIdentity, state.data.islandViewStreetProfile, state.islandViewStreetIntegrity);
  if (!islandValidation.ok || state.failures.islandViewStreetIdentity || state.failures.islandViewStreetProfile) {
    state.failures.islandViewStreetIdentity = islandValidation.reason || state.failures.islandViewStreetIdentity || 'Island View Street dataset is unverified';
    delete state.data.islandViewStreetIdentity;
    delete state.data.islandViewStreetProfile;
    state.islandViewStreetIntegrity = null;
    releaseIslandViewStreetAssets({ invalidate: true });
  } else {
    releaseIslandViewStreetAssets();
    state.islandViewStreetAssetState = 'pending';
  }
}

function setPublicationStatus() {
  const publication = state.data.registry && state.data.geo && state.data.publication ? `Verified ${state.lkgKeys.length ? 'last-known-good' : 'development'} data` : 'Degraded publication';
  const el = $('#publicationStatus'); el.textContent = publication; el.className = `status-tag status-tag--${publication.startsWith('Verified') ? 'ok' : 'warn'}`;
  const retrieved = state.data.region?.retrieved_at;
  const source = sourceState({ status: state.failures.region ? 'missing' : 'available', retrievedAt: retrieved, maxAgeHours: 48 });
  const badgeEl = $('#freshnessBadge'); badgeEl.textContent = source === 'available' ? `Captured ${date(retrieved)}` : source === 'stale' ? 'Stale capture' : 'Source unavailable'; badgeEl.className = `freshness freshness--${source === 'available' ? 'ok' : 'warn'}`;
}

function renderLocationBar() {
  const r = region(); const loc = selectedLocation();
  $('#locationName').textContent = loc.display_name || r.display_name || 'Saco Bay · Maine';
  const ref = loc.reference?.latitude && loc.reference?.longitude ? `${Number(loc.reference.latitude).toFixed(3)}° N · ${Math.abs(Number(loc.reference.longitude)).toFixed(3)}° W` : 'Coordinates intentionally unavailable';
  $('#locationMeta').textContent = `${ref} · ${loc.reference?.role || 'coarse public reference'} · source set ${state.failures.region ? 'degraded' : 'loaded'}`;
}

function renderNavigation() {
  document.querySelectorAll('[data-view]').forEach(button => {
    const active = button.dataset.view === state.view;
    button.classList.toggle('is-active', active);
    if (active) button.setAttribute('aria-current', 'page'); else button.removeAttribute('aria-current');
  });
}

function metricCard(label, value, unit, detail, role = 'Observed', kind = 'observed') {
  return `<article class="metric-card metric-card--${kind}"><div class="metric-label"><span>${esc(label)}</span>${badge(role, kind)}</div><strong>${esc(value)}<small>${esc(unit)}</small></strong><span class="metric-detail">${esc(detail)}</span></article>`;
}

function waterChart(rows = waterRows().slice(-48)) {
  const clean = rows.map(row => ({ ...row, value: Number(row.v) }));
  const values = clean.filter(row => Number.isFinite(row.value)).map(row => row.value);
  if (!values.length) return `<div class="empty-chart"><strong>Observed series unavailable</strong><span>The source did not provide a usable Portland water-level series.</span></div>`;
  const width = 820, height = 250, pad = { left: 48, right: 18, top: 22, bottom: 38 }, min = Math.min(0, ...values), max = Math.max(14.5, ...values), x = index => pad.left + index * (width - pad.left - pad.right) / Math.max(1, clean.length - 1), y = value => height - pad.bottom - (value - min) * (height - pad.top - pad.bottom) / Math.max(1, max - min);
  const line = segment => segment.map((row, index) => `${x(clean.indexOf(row)).toFixed(1)},${y(row.value).toFixed(1)}`).join(' ');
  const paths = contiguousSegments(clean, 'value').map(line).map(points => `<polyline class="chart-line chart-line--observed" points="${points}"/>`).join('');
  const thresholds = Object.entries(PORTLAND_THRESHOLDS).map(([label, value]) => `<line class="threshold threshold--${label}" x1="${pad.left}" x2="${width - pad.right}" y1="${y(value)}" y2="${y(value)}"/><text class="threshold-label threshold-label--${label}" x="${width - pad.right - 2}" y="${y(value) - 5}">${label} ${value.toFixed(1)} ft</text>`).join('');
  const last = clean.at(-1), first = clean[0];
  return `<div class="chart-wrap"><svg class="chart" viewBox="0 0 ${width} ${height}" role="img" aria-labelledby="waterChartTitle waterChartDesc"><title id="waterChartTitle">Observed Portland water level, station 8418150</title><desc id="waterChartDesc">Solid observed line in feet MLLW. Portland thresholds are shown as labeled horizontal guides; gaps are not interpolated.</desc><g class="chart-grid"><line x1="${pad.left}" x2="${pad.left}" y1="${pad.top}" y2="${height - pad.bottom}"/><line x1="${pad.left}" x2="${width - pad.right}" y1="${height - pad.bottom}" y2="${height - pad.bottom}"/></g>${thresholds}${paths}<circle class="selected-point" cx="${x(clean.length - 1)}" cy="${y(last.value)}" r="5"/><text class="chart-axis" x="${pad.left}" y="${height - 12}">${esc(date(first.observed_at, { hour: 'numeric', minute: undefined, timeZoneName: undefined }))}</text><text class="chart-axis" x="${width - pad.right}" y="${height - 12}" text-anchor="end">${esc(date(last.observed_at, { hour: 'numeric', minute: undefined, timeZoneName: undefined }))}</text></svg><div class="chart-legend"><span>${badge('Observed', 'observed')} NOAA CO-OPS · Portland 8418150 · ft MLLW</span><span class="chart-note">No beach, property or road impact is inferred.</span></div></div>`;
}

function waveChart(points = waveRows()) {
  const values = points.filter(point => Number.isFinite(Number(point.value_ft ?? point.value)));
  if (!values.length) return `<div class="empty-chart"><strong>Official guidance unavailable</strong><span>The captured NWS coastal grid did not provide a usable wave-height series.</span></div>`;
  const width = 820, height = 230, pad = { left: 48, right: 18, top: 20, bottom: 42 }, max = Math.max(3, ...values.map(point => Number(point.value_ft ?? point.value))), x = index => pad.left + index * (width - pad.left - pad.right) / Math.max(1, values.length - 1), y = value => height - pad.bottom - value * (height - pad.top - pad.bottom) / max;
  const pointsString = values.map((point, index) => `${x(index)},${y(Number(point.value_ft ?? point.value))}`).join(' ');
  return `<div class="chart-wrap"><svg class="chart" viewBox="0 0 ${width} ${height}" role="img" aria-labelledby="waveChartTitle waveChartDesc"><title id="waveChartTitle">NWS coastal-grid wave-height guidance</title><desc id="waveChartDesc">Dashed official guidance measured in meters and feet. This is a model grid, not a beach breaking-wave forecast.</desc><g class="chart-grid"><line x1="${pad.left}" x2="${pad.left}" y1="${pad.top}" y2="${height - pad.bottom}"/><line x1="${pad.left}" x2="${width - pad.right}" y1="${height - pad.bottom}" y2="${height - pad.bottom}"/></g><polyline class="chart-line chart-line--forecast" points="${pointsString}"/>${values.map((point, index) => `<circle class="forecast-point" cx="${x(index)}" cy="${y(Number(point.value_ft ?? point.value))}" r="3.5"><title>${esc(date(point.valid_at))} · ${number(point.value, 2)} m / ${number(point.value_ft, 1)} ft</title></circle>`).join('')}<text class="chart-axis" x="${pad.left}" y="${height - 14}">${esc(date(values[0].valid_at, { hour: 'numeric', minute: undefined, timeZoneName: undefined }))}</text><text class="chart-axis" x="${width - pad.right}" y="${height - 14}" text-anchor="end">${esc(date(values.at(-1).valid_at, { hour: 'numeric', minute: undefined, timeZoneName: undefined }))}</text></svg><div class="chart-legend"><span>${badge('Official forecast', 'forecast')} NWS GYX/70,49 · native wave height</span><span class="chart-note">The chart does not share a scale with Portland water levels.</span></div></div>`;
}

function alertBanner() {
  const alerts = state.data.alerts;
  if (state.failures.alerts || alerts?.error) return `<div class="notice notice--warn"><span class="notice-icon" aria-hidden="true">!</span><div><strong>Alert retrieval unavailable</strong><span>No active-alert determination is made from this capture. Open the official source when available.</span></div>${badge('Unavailable', 'missing')}</div>`;
  if (alerts?.features?.length) return `<div class="notice notice--danger"><span class="notice-icon" aria-hidden="true">!</span><div><strong>Active now · official alert feed</strong><span>${alerts.features.length} feature${alerts.features.length === 1 ? '' : 's'} returned. Full text and zone scope remain in the official source.</span></div>${badge('Active alert', 'major')}</div>`;
  return `<div class="notice notice--quiet"><span class="notice-icon" aria-hidden="true">○</span><div><strong>No active alert returned in this capture</strong><span>This is a retrieval result, not a statement that no hazard exists.</span></div>${badge('Captured', 'available')}</div>`;
}

function signalView() {
  const r = region(), water = latest(waterRows()), camp = latest(state.data.camp?.observations || []), wave = waveRows()[0];
  const operationalState = state.failures.region ? 'missing' : sourceState({ status: 'available', retrievedAt: state.data.region?.retrieved_at, maxAgeHours: 48 });
  const waterStatus = operationalState === 'available' ? 'observed' : 'missing';
  return `<section class="view-intro"><div><span class="section-label">01 / current conditions</span><h1>Signal Board</h1><p>Read the current signal first, then follow the evidence to its source and scope.</p></div><div class="intro-actions"><button class="button button--primary" type="button" data-view="outlook">Open coastal outlook <span aria-hidden="true">→</span></button><button class="button button--quiet" type="button" data-action="open-source">Source register</button></div></section>
    ${alertBanner()}
    <section class="metric-grid" aria-label="Current coastal metrics">
      ${metricCard('Portland water level', water ? number(water.v, 2) : 'Unavailable', ' ft MLLW', water ? `${date(water.observed_at)} · station ${r.water_level?.station || '8418150'}` : 'NOAA CO-OPS · missing', 'Observed', waterStatus)}
      ${metricCard('Camp Ellis gage', camp ? number(camp.value, 2) : 'Unavailable', ' ft native', camp ? `${date(camp.observed_at)} · provisional` : 'USGS · bounded source sample', 'Observed', camp ? 'observed' : 'missing')}
      ${metricCard('NWS wave height', wave ? number(wave.value_ft, 1) : 'Unavailable', wave ? ' ft' : '', wave ? `Expected later · valid ${date(wave.valid_at)}` : 'Official grid guidance unavailable', 'Official forecast', wave ? 'forecast' : 'missing')}
      ${metricCard('Publication', state.failures.registry ? 'Partial' : 'Verified', '', `${Object.keys(state.data).length} source records loaded · no production writes`, 'Integrity', state.failures.registry ? 'stale' : 'available')}
    </section>
    <div class="content-grid content-grid--signal"><section class="panel panel--wide">${panelHeading('Observed series', 'Portland water level · recent capture', badge('Station-native MLLW', 'observed'))}<p class="panel-lede">One physical variable, one datum, one threshold scope. Portland thresholds are not transferred to beaches or properties.</p>${waterChart()}<div class="data-table"><table><caption>Accessible point table · latest captured rows</caption><thead><tr><th>Time (Eastern)</th><th>Value</th><th>Role</th><th>Quality</th></tr></thead><tbody>${waterRows().slice(-6).reverse().map(row => `<tr><td>${esc(date(row.observed_at))}</td><td>${esc(number(row.v, 3))} ft MLLW</td><td>${badge('Observed', 'observed')}</td><td>${esc(row.sigma ? `σ ${row.sigma} ft` : 'retained')}</td></tr>`).join('')}</tbody></table></div></section><aside class="panel">${panelHeading('Read the status', 'What this capture can say')}
      <div class="reading-list"><div><span class="reading-number">01</span><p><strong>Portland is a regional gauge.</strong><br><span>Its value is observed in station-native ft MLLW; it is not a beach measurement.</span></p></div><div><span class="reading-number">02</span><p><strong>Camp Ellis is a separate variable.</strong><br><span>USGS gage height is provisional and not mapped to MLLW.</span></p></div><div><span class="reading-number">03</span><p><strong>Wave guidance is future evidence.</strong><br><span>NWS native grid values are not combined with water-level thresholds.</span></p></div></div></aside></div>
    <section class="panel outlook-teaser">${panelHeading('Next window', 'Outlook at a glance', `<button class="text-button" type="button" data-view="outlook">View full outlook →</button>`)}<div class="outlook-strip">${waveRows().slice(0, 4).map(point => `<div><span>${esc(date(point.valid_at, { month: 'short', day: 'numeric', hour: 'numeric', minute: undefined, timeZoneName: undefined }))}</span><strong>${number(point.value_ft, 1)} <small>ft</small></strong><em>official wave guidance</em></div>`).join('') || '<p class="muted">Official guidance unavailable.</p>'}</div></section>
    <section class="panel integration-strip">${panelHeading('Qualified operational sources', 'NERACOOS ERDDAP · eligible UNE Spotters', badge(state.data.operational ? 'Captured qualification' : 'Unavailable', state.data.operational ? 'available' : 'missing'))}<p class="panel-lede">The development publication retains source identity, native units, geographic applicability and quality boundaries. Values below are captured evidence, not an unbounded live stream.</p><div class="evidence-stack">${qualifiedSpotters().map(item => { const row = item.row || []; return sourceRow(item.id.replaceAll('_', ' '), 'NERACOOS ERDDAP · UNE Spotter observation', row[0] ? `${row[0]} · ${row[1] || 'station identity retained'} · ${row[4] == null ? 'wave fields missing' : `${row[4]} m significant wave height`}` : 'representative observation unavailable', 'available'); }).join('') || sourceRow('NERACOOS ERDDAP', 'Catalog and qualified source adapters', 'No representative Spotter observations available in this capture', 'missing')}</div><p class="limitation">Spotter observations remain separate from Portland MLLW and from NWS modeled guidance. Missing variables are unavailable; no shoreline transformation or local impact score is derived.</p></section>`;
}

function outlookView() {
  const wave = waveRows(), archive = state.data.forecast?.runs?.[0], max24 = Math.max(...wave.slice(0, 3).map(item => Number(item.value_ft)).filter(Number.isFinite), 0), max72 = Math.max(...wave.slice(0, 8).map(item => Number(item.value_ft)).filter(Number.isFinite), 0);
  return `<section class="view-intro"><div><span class="section-label">02 / coastal outlook</span><h1>Outlook</h1><p>Keep time horizon and source role visible. Future guidance is not current observation.</p></div><div class="intro-actions"><button class="button button--quiet" type="button" data-view="signal">← Back to signal</button><button class="button button--quiet" type="button" data-action="open-source">How to read</button></div></section>
    <div class="window-cards"><article><span>Next 24 hours</span><strong>${max24 ? number(max24, 1) : 'Unavailable'}<small>${max24 ? 'ft max wave height' : ''}</small></strong><em>Official grid guidance</em></article><article><span>Next 72 hours</span><strong>${max72 ? number(max72, 1) : 'Unavailable'}<small>${max72 ? 'ft max wave height' : ''}</small></strong><em>Official grid guidance</em></article><article><span>Forecast archive</span><strong>${archive ? '1' : '—'}<small>${archive ? 'retained issued run' : ''}</small></strong><em>${archive ? esc(archive.geographic_id) : 'Unavailable'}</em></article></div>
    <section class="panel">${panelHeading('Official forecast', 'NWS coastal-grid wave height', badge('Expected later', 'forecast'))}<p class="panel-lede">The data is a native GYX/70,49 model grid in metres. It is not a beach breaking-wave, runup, inundation or exposure estimate.</p>${waveChart(wave)}<div class="data-table"><table><caption>Forecast intervals · no water-level threshold is plotted on this scale</caption><thead><tr><th>Valid start (Eastern)</th><th>Valid end (Eastern)</th><th>Wave height</th><th>Role</th></tr></thead><tbody>${wave.slice(0, 8).map(point => `<tr><td>${esc(date(point.valid_at))}</td><td>${esc(point.valid_end ? date(point.valid_end) : 'not supplied')}</td><td>${number(point.value, 2)} m · ${number(point.value_ft, 1)} ft</td><td>${badge('Official forecast', 'forecast')}</td></tr>`).join('')}</tbody></table></div></section>
    <div class="content-grid"><section class="panel">${panelHeading('Companion evidence', 'Separate current observations', badge('Observed', 'observed'))}<p>Portland water level remains available in its own station-native view. Camp Ellis gage height remains source-native and provisional.</p><div class="evidence-stack">${sourceRow('NOAA CO-OPS · Portland 8418150', 'Observed water level · MLLW', date(state.data.region?.retrieved_at), state.failures.region ? 'missing' : 'available')}${sourceRow('USGS · Camp Ellis', 'Provisional gage height · native units', 'Datum mapping not published', state.failures.camp ? 'missing' : 'available')}</div></section><section class="panel">${panelHeading('Forecast provenance', 'What is retained')}${sourceRow('National Weather Service', 'GYX/70,49 coastal-grid guidance', archive ? `issued ${date(archive.issued_at)}` : 'not captured', archive ? 'available' : 'missing')}${sourceRow('Forecast verification', 'No skill or threshold performance claim', 'Qualification remains open', 'research_only')}<p class="limitation">The archived run is evidence of what was issued and captured; it does not establish forecast skill.</p></section></div>`;
}

function renderLayerControl(key, label, description, checked) { return `<label class="layer-toggle"><input type="checkbox" data-layer="${esc(key)}" ${checked ? 'checked' : ''}><span class="layer-swatch layer-swatch--${esc(key)}" aria-hidden="true"></span><span><strong>${esc(label)}</strong><small>${esc(description)}</small></span></label>`; }

function roadQcPanel() {
  const qc = state.data.gisRoadQc;
  if (!qc) return `<section class="panel"><div class="empty-state"><strong>Roadway QC unavailable</strong><span>The research-only consumer contract could not be loaded.</span></div></section>`;
  const source = qc.source || {};
  const targets = qc.targets || [];
  const audit = qc.audit || {};
  return `<section class="panel road-qc-panel">${panelHeading('Roadway QC · research only', 'Terrain-centerline candidates', badge('Operational use disabled', 'research'))}<p class="panel-lede">SCI-002/GIS-005 handoff <code>${esc(qc.handoff?.checkpoint?.slice(0, 12))}…</code> preserves 145 native-grid terrain values. These are not pavement, curb, drainage, closure, access or safety surveys.</p><div class="ledger-summary"><div><span>Candidate audit</span><strong>${Number(audit.candidate_count || 0).toLocaleString()}</strong><small>${Number(audit['exact_composite_matches_at_1e-5_m'] || 0).toLocaleString()} exact composite matches · ${Number(audit.missing_composite_samples || 0)} missing samples</small></div><div><span>Source precedence</span><strong>NOAA code 2</strong><small>USGS code 1 · NoData code 0</small></div><div><span>Horizontal</span><strong>${esc(source.source_crs)}</strong><small>${esc(source.horizontal_units)} · native-grid nearest neighbor</small></div><div><span>Vertical</span><strong>NAVD88</strong><small>${esc(source.elevation_units)} · Geoid18/18B context retained</small></div></div><div class="data-table"><table><caption>Qualified target interpretations · values unchanged</caption><thead><tr><th>Candidate</th><th>Terrain value</th><th>Location semantics</th><th>Provenance</th></tr></thead><tbody>${targets.map(target => `<tr><td><strong>${esc(target.road_name)}</strong><br><small>ObjectID ${esc(target.objectid)}</small></td><td>${number(target.elevation_m_navd88, 3)} m NAVD88<br><small>${number(target.elevation_ft_navd88, 2)} ft · cell offset ${number(target.cell_center_offset_m, 3)} m</small></td><td><span class="badge badge--research">${esc(qc.semantics?.terrain_centerline_candidate?.label || 'Terrain-centerline candidate')}</span><br><small>${esc(target.location_precision)} · near intersection: ${esc(target.near_intersection)}</small></td><td><small>${esc(target.source_name)} · ${esc(target.source_period)}<br>${esc(source.sampling_method)} · pavement survey unsupported</small></td></tr>`).join('')}</tbody></table></div><p class="limitation">${esc(source.missing_value_policy)}. The compact consumer does not infer pavement elevation, comparative flood risk, road closure or public safety.</p></section>`;
}

function islandViewStreetPanel() {
  const identity = state.data.islandViewStreetIdentity;
  const validation = islandViewStreetValidation(identity, state.data.islandViewStreetProfile || '', state.islandViewStreetIntegrity);
  if (!validation.ok || state.islandViewStreetAssetState === 'invalid') {
    return `<section class="panel island-view-street-panel" data-island-status="unavailable"><div class="empty-state"><strong>Island View Street derivative unavailable</strong><span>${esc(validation.reason || state.failures.islandViewStreetIdentity || 'The local image evidence did not verify; no road interpretation is shown.')}</span></div></section>`;
  }
  const rows = validation.rows;
  const road = identity?.road;
  const measurements = identity?.verified_measurements;
  const artifacts = validation.artifacts;
  if (state.islandViewStreetAssetState !== 'verified') {
    return `<section class="panel island-view-street-panel" data-island-status="pending"><div class="empty-state"><strong>Island View Street evidence is verifying locally</strong><span>Both pinned PNG artifacts must authenticate and decode from the same bytes before measurements or figures are rendered. Invalid or unavailable image evidence stays unavailable.</span></div></section>`;
  }
  const imageTags = `<figure><img data-island-view-asset="verified-locations-map" src="${esc(state.islandViewStreetVerifiedAssets['verified-locations-map']?.objectUrl || '')}" alt="Verified Island View Street locations map showing the native raster minimum near the northwest end and the published low-point derivative near the southeast end of E911 OBJECTID 103539." loading="eager"><figcaption>Verified locations · same E911 road, opposite end-adjacent samples.</figcaption></figure><figure><img data-island-view-asset="longitudinal-profile" src="${esc(state.islandViewStreetVerifiedAssets['longitudinal-profile']?.objectUrl || '')}" alt="Island View Street longitudinal terrain profile from northwest to southeast with 115 monotonic one-metre samples and the native minimum and published derivative marked." loading="eager"><figcaption>Longitudinal profile · native NAVD88 terrain derivative.</figcaption></figure>`;
  const tableRows = [
    ['Native raster minimum', measurements.native_raster_minimum_m_navd88, measurements.native_raster_minimum_ft_navd88, measurements.native_raster_minimum_sample_coordinate_epsg26919, measurements.native_raster_minimum_chainage_from_northwest_m, measurements.native_raster_minimum_chainage_from_southeast_m, 'native 1 m raster centerline sample; not a pavement measurement'],
    ['Published low-point derivative', measurements.published_derivative_m_navd88, measurements.published_derivative_ft_navd88, measurements.published_derivative_coordinate_epsg26919, measurements.published_derivative_chainage_from_northwest_m, measurements.published_derivative_chainage_from_southeast_m, 'producer-published terrain derivative on the E911 alignment'],
  ];
  return `<section class="panel island-view-street-panel" data-island-status="verified">${panelHeading('Island View Street · research only', 'Derivative identity detail', badge('Operational use disabled', 'research'))}<p class="panel-lede"><strong>Island View Street</strong> · E911 OBJECTID ${esc(road.e911_objectid)} · ${esc(road.crs)}. The 0.17 m difference is preserved as two end-adjacent samples on one road, with the producer's northwest-to-southeast chainage direction intact.</p><div class="ledger-summary"><div><span>Profile</span><strong>${Number(road.valid_profile_sample_count).toLocaleString()} rows</strong><small>Monotonic NW chainage · 0 to ${number(rows.at(-1)?.chainage_from_northwest_m, 3)} m</small></div><div><span>Native minimum</span><strong>${number(measurements.native_raster_minimum_m_navd88, 3)} m</strong><small>${number(measurements.native_raster_minimum_ft_navd88, 3)} ft NAVD88 · sample role</small></div><div><span>Published derivative</span><strong>${number(measurements.published_derivative_m_navd88, 3)} m</strong><small>${number(measurements.published_derivative_ft_navd88, 3)} ft NAVD88 · producer role</small></div><div><span>Selection gate</span><strong>Pavement open</strong><small>Bare-earth terrain only · no datum conversion</small></div></div><div class="island-view-street-assets">${imageTags}</div><div class="data-table"><table><caption>Island View Street verified measurements · EPSG:26919 / NAVD88</caption><thead><tr><th>Measurement role</th><th>Elevation</th><th>Coordinate (m)</th><th>Chainage NW / SE (m)</th><th>Interpretation</th></tr></thead><tbody>${tableRows.map(row => `<tr><th scope="row">${esc(row[0])}</th><td>${number(row[1], 9)} m<br><small>${number(row[2], 6)} ft NAVD88</small></td><td>${row[3].map(value => Number(value).toFixed(6)).join(', ')}</td><td>${number(row[4], 9)} / ${number(row[5], 9)}</td><td>${esc(row[6])}</td></tr>`).join('')}</tbody></table></div><p class="limitation">Cell center → published point: ${number(identity.recomputed_distances_m.cell_center_to_published_point, 6)} m. Centerline sample → published point: ${number(identity.recomputed_distances_m.centerline_sample_to_published_point, 6)} m. The ~0.177 m cell-to-alignment offset and ~0.190 m sample-to-cell distance are distinct geometry facts. This is not pavement, curb, drainage, survey, flood, damage, closure, routing, safety or forecast evidence.</p></section>`;
}

function extensionIvPanel() {
  const handoff = state.data.sci002ExtensionIv;
  if (!handoff) return `<section class="panel"><div class="empty-state"><strong>Extension IV unavailable</strong><span>The qualified pavement-specific research handoff could not be loaded.</span></div></section>`;
  const roads = Object.entries(handoff.roads || {});
  const fmt = value => Number.isFinite(Number(value)) ? Number(value).toFixed(2) : 'Unknown';
  return `<section class="panel pavement-qc-panel">${panelHeading('SCI-002 Extension IV · research only', 'Pavement-supported ground check', badge('No operational eligibility', 'research'))}<p class="panel-lede">Checkpoint <code>${esc(handoff.handoff?.checkpoint?.slice(0, 12))}…</code> supports a visible-pavement screening and class-2 ground-return check near the Seaside Avenue approach. This is not a pavement survey and does not relabel the existing terrain candidates as pavement elevations.</p><div class="ledger-summary"><div><span>Access window</span><strong>0–15 m</strong><small>Seaside endpoint approach</small></div><div><span>Interior window</span><strong>20 m → 10 m</strong><small>Separate comparison scenario</small></div><div><span>Ground filter</span><strong>ASPRS class 2</strong><small>Ground returns, not pavement material</small></div><div><span>Vertical reference</span><strong>EPT limitation</strong><small>No vertical CRS declared; no new transform</small></div></div><div class="data-table"><table><caption>Pavement-supported ground-check distributions · metres</caption><thead><tr><th>Road</th><th>Supported stations</th><th>Access median</th><th>Interior median</th><th>Existing candidate</th></tr></thead><tbody>${roads.map(([name, road]) => `<tr><th scope="row">${esc(name)}</th><td>${esc(road.orthophoto_stations?.supported)} / ${esc(road.orthophoto_stations?.total)}<br><small>${esc(road.orthophoto_stations?.ambiguous_or_not_visible)} ambiguous stations remain unknown</small></td><td>${fmt(road.windows?.access_0_15m?.median_m)} m / ${fmt(road.windows?.access_0_15m?.median_ft)} ft<br><small>${esc(road.windows?.access_0_15m?.point_count)} class-2 returns</small></td><td>${fmt(road.windows?.interior_20m_to_end_minus_10m?.median_m)} m / ${fmt(road.windows?.interior_20m_to_end_minus_10m?.median_ft)} ft<br><small>${esc(road.windows?.interior_20m_to_end_minus_10m?.point_count)} class-2 returns</small></td><td>${fmt(road.terrain_centerline_candidate_m_navd88)} m NAVD88<br><small>retained candidate</small></td></tr>`).join('')}</tbody></table></div><p class="limitation">${esc(handoff.provenance?.vertical_reference_limitation)} Access and interior windows remain distinct scenarios. ${esc((handoff.municipal_comparison || {}).scenario_control)} Extensions V and VI are separately qualified research evidence and add no operational eligibility.</p></section>`;
}

function extensionVVIPanel() {
  const v = state.data.sci002ExtensionV;
  const vi = state.data.sci002ExtensionVI;
  if (!v && !vi) return '<section class="panel"><div class="empty-state"><strong>Extension V/VI unavailable</strong><span>The qualified research handoffs could not be loaded; no operational inference is made.</span></div></section>';
  const scenarios = v?.aoi_road_scenarios || {};
  const lengths = scenarios.lengths_m || {};
  const rows = (scenarios.highlights || []).map(item => `<tr><th scope="row">${esc(item.road)}</th><td>${number(item.centerline_m, 3)} m</td><td>${number(item.HAT_plus_1_6_m, 3)} m</td><td>${number(item.HAT_plus_3_9_m, 3)} m</td><td>${Number.isFinite(Number(item.HAT_plus_3_9_fraction)) ? `${(Number(item.HAT_plus_3_9_fraction) * 100).toFixed(2)}%` : 'Unknown'}</td></tr>`).join('');
  const viSnapshot = vi?.camp_ellis_snapshot;
  const viInfra = vi?.infrastructure_exposure;
  return `<section class="panel science-extension-panel">${panelHeading('SCI-002 Extensions V + VI · research only', 'Integrated coastal evidence', badge('No operational eligibility', 'research'))}<p class="panel-lede">Corrected modeled scenarios, dated historical geometry, source contracts and infrastructure derivatives are displayed with their producer refs. Unknown, empty and unavailable states remain distinct; no flood depth, closure, pavement elevation, coastal risk or notification input is inferred.</p><div class="ledger-summary"><div><span>Extension V roads</span><strong>${Number(scenarios.segments || 0).toLocaleString()}</strong><small>${Number(scenarios.named_roads || 0)} named roads · ${number(scenarios.centerline_m, 2)} m centerline</small></div><div><span>Scenario totals</span><strong>${number(lengths.HAT_plus_3_9, 3)} m</strong><small>HAT ${number(lengths.HAT, 3)} · HAT+1.6 ${number(lengths.HAT_plus_1_6, 3)}</small></div><div><span>Camp Ellis snapshot</span><strong>${viSnapshot ? `${number(viSnapshot.value, 2)} ft` : 'Unavailable'}</strong><small>${viSnapshot ? `provisional · ${esc(viSnapshot.vertical_reference)}` : 'No current feed claimed'}</small></div><div><span>AOI footprints</span><strong>${viInfra ? Number(viInfra.exact_aoi_building_footprints).toLocaleString() : 'Unavailable'}</strong><small>${viInfra ? `${number(viInfra.exact_aoi_footprint_area_m2, 2)} m² source geometry` : 'No property inference'}</small></div></div><div class="data-table"><table><caption>Corrected Extension V modeled road scenarios · metres</caption><thead><tr><th>Road</th><th>Centerline</th><th>HAT+1.6</th><th>HAT+3.9</th><th>HAT+3.9 share</th></tr></thead><tbody>${rows || '<tr><td colspan="5">Scenario details unavailable.</td></tr>'}</tbody></table></div><div class="science-extension-notes"><p><strong>Extension V:</strong> ${esc(scenarios.interpretation || 'Scenario-separated modeled geometry only.')} Source <code>${esc(v?.source_checkpoint?.slice(0, 12))}…</code>; handoff <code>${esc(v?.handoff_checkpoint?.slice(0, 12))}…</code>.</p><p><strong>Extension VI:</strong> The provisional Camp Ellis value is one native NAVD88 radar snapshot at ${esc(viSnapshot?.observed_at || 'an unavailable time')}; the two USGS event values are event-level anchors only. H08258 wording remains <em>Mean Low Water</em>, not silently relabeled MLLW. ${viInfra?.tidal_crossing ? `${esc(viInfra.tidal_crossing.road)} crossing MCP ${esc(viInfra.tidal_crossing.mcp_id)} is labeled ${esc(viInfra.tidal_crossing.status)} in the source derivative.` : 'The tidal-crossing derivative is unavailable.'} The exact-AOI critical-building query returned zero, which is an empty query result—not proof of absence.</p><p class="limitation">Producer handoff warning: Extension VI products are verified at actual head <code>${esc(vi?.source_checkpoint?.slice(0, 12))}…</code>; the handoff text names <code>${esc(vi?.handoff_declared_checkpoint?.slice(0, 12))}…</code>. This discrepancy is retained for SCI-002 correction. No raw restricted records are published.</p></div></section>`;
}

function extensionVIIPanel() {
  const vii = state.data.sci002ExtensionVII;
  if (!vii) return '<section class="panel"><div class="empty-state"><strong>Extension VII unavailable</strong><span>The qualified SCI-002 compact handoff could not be loaded; no historical or network inference is made.</span></div></section>';
  const atlas = vii.historical_atlas || {};
  const windowKeys = Object.keys(atlas.windows || {});
  const selectedKey = windowKeys.includes(state.extensionViiWindow) ? state.extensionViiWindow : windowKeys[0];
  const selected = atlas.windows?.[selectedKey] || {};
  const monitoring = vii.monitoring?.ndbc || {};
  const ndbcWindows = Object.entries(monitoring.windows || {});
  const network = vii.network || {};
  const sensitivity = Object.entries(network.scenario_sensitivity || {});
  const terrain = vii.terrain || {};
  const quality = terrain.mgs_point_quality || {};
  const uncertainty = terrain.source_and_raster_uncertainty || {};
  const fmt = value => Number.isFinite(Number(value)) ? Number(value).toFixed(3) : 'Unknown';
  const pct = value => Number.isFinite(Number(value)) ? `${(Number(value) * 100).toFixed(1)}%` : 'Unknown';
  const windowLabel = selectedKey.replaceAll('_', ' ');
  return `<section class="panel extension-vii-panel">${panelHeading('SCI-002 Extension VII · research only', 'Historical storm and coastal intelligence', badge('No operational eligibility', 'research'))}<p class="panel-lede">Five byte-verified compact products add station-scoped storm evidence, offshore wave context, hypothetical road-network sensitivity, exact-AOI building attributes and terrain uncertainty. They are descriptive research evidence only; no closure, route, flood, damage, safety or forecast-skill claim is inferred.</p><div class="ledger-summary"><div><span>Storm inventory</span><strong>${Number(atlas.prior_qualified_catalogue?.portland_threshold_episode_count || 0).toLocaleString()}</strong><small>${Number(atlas.prior_qualified_catalogue?.portland_72h_cluster_count || 0)} reconciled 72-hour clusters</small></div><div><span>Network topology</span><strong>${Number(network.noded_network?.noded_piece_count || 0).toLocaleString()} pieces</strong><small>${Number(network.noded_network?.noded_node_count || 0)} nodes · ${Number(network.noded_network?.base_topology?.component_count || 0)} components</small></div><div><span>Buildings</span><strong>${Number(vii.building_sensitivity?.exact_aoi_features || 0).toLocaleString()}</strong><small>${Number(vii.building_sensitivity?.exact_aoi_area_m2 || 0).toLocaleString()} m² exact-AOI attributes</small></div><div><span>Terrain QC</span><strong>${Number(quality.records || 0).toLocaleString()}</strong><small>${Number(quality.primary_aoi_records || 0).toLocaleString()} primary-AOI records · native EPSG:26919</small></div></div><div class="extension-vii-controls"><label for="extensionViiWindow">Historical window<select id="extensionViiWindow" data-extension-vii-window>${windowKeys.map(key => `<option value="${esc(key)}" ${key === selectedKey ? 'selected' : ''}>${esc(key.replaceAll('_', ' '))}</option>`).join('')}</select></label><span class="field-note">Machine timestamps remain UTC; review dates are rendered in Eastern Time.</span></div><div class="data-table"><table><caption>Station-scoped historical evidence · ${esc(windowLabel)}</caption><thead><tr><th>Portland peak</th><th>Departure</th><th>Coverage</th><th>Camp Ellis native</th></tr></thead><tbody><tr><td>${fmt(selected.portland_peak?.observed_ft_mllw)} ft MLLW<br><small>${esc(selected.portland_peak?.time_utc || 'Unknown')}</small></td><td>${fmt(selected.portland_peak?.departure_ft)} ft<br><small>same-timestamp astronomical prediction</small></td><td>${pct(selected.coverage_fraction)}<br><small>${Number(selected.missing_or_nonqualified_rows || 0)} missing/nonqualified · ${Number(selected.gaps_over_12min_count || 0)} long gaps</small></td><td>${fmt(selected.camp_ellis_native?.gage_height_ft_native)} ft native NAVD88<br><small>${esc(selected.camp_ellis_native?.time_utc || 'Unknown')} · not transferred to MLLW</small></td></tr></tbody></table></div><div class="content-grid extension-vii-subgrid"><section class="panel panel--nested"><div class="panel-heading"><div><span class="section-label">Offshore evidence</span><h2>NDBC 44007 wave context</h2></div>${badge('Offshore observation', 'observed')}</div><div class="data-table"><table><caption>Wave windows · no shoreline transformation</caption><thead><tr><th>Window</th><th>Valid Hs records</th><th>Mean / maximum</th><th>QC codes</th></tr></thead><tbody>${ndbcWindows.map(([key, item]) => `<tr><th scope="row">${esc(key.replaceAll('_', ' '))}</th><td>${Number(item.valid_hs_records || 0)} / ${Number(item.wave_records || 0)}<br><small>gap ${Number(item.longest_wave_gap_minutes || 0)} min</small></td><td>${fmt(item.significant_wave_height_m?.mean)} / ${fmt(item.significant_wave_height_m?.max)} m<br><small>peak ${esc(item.significant_wave_height_m?.max_time_utc || 'Unknown')}</small></td><td>${Object.entries(item.significant_wave_height_qc_code_counts || {}).map(([code,count]) => `${esc(code)}: ${count}`).join(' · ')}</td></tr>`).join('')}</tbody></table></div><p class="limitation">NDBC is offshore context, not a local shoreline sensor. QC code 3 remains suspect context; no runup, splashover or flood causality is derived.</p></section><section class="panel panel--nested"><div class="panel-heading"><div><span class="section-label">Forecast gate</span><h2>Pair qualification</h2></div>${badge('Skill not qualified', 'research')}</div><p class="panel-lede">${Number(vii.monitoring?.forecast_pair_qualification?.candidate_pair_count || 0)} candidate pairs were rejected because of geographic identity mismatch; eligible pairs remain zero.</p><div class="gate-list"><span>Forecast runs: ${Number(vii.monitoring?.forecast_pair_qualification?.forecast_run_count || 0)}</span><span>Observations: ${Number(vii.monitoring?.forecast_pair_qualification?.observation_count || 0)}</span><span>Production and notification eligibility: disabled</span></div></section></div><div class="data-table"><table><caption>Hypothetical terrain-positive network sensitivity · not closures</caption><thead><tr><th>Scenario</th><th>Segments</th><th>Pieces removed</th><th>Length removed</th><th>Components</th></tr></thead><tbody>${sensitivity.map(([key,item]) => `<tr><th scope="row">${esc(key.replaceAll('_',' + '))}</th><td>${Number(item.source_segments_with_nonzero_exposure || 0)}</td><td>${Number(item.noded_pieces_removed_by_segment_proxy || 0)}</td><td>${fmt(item.noded_length_removed_m)} m</td><td>${Number(item.hypothetical_topology?.component_count || 0)}<br><small>largest ${Number(item.hypothetical_topology?.largest_component_nodes || 0)} nodes</small></td></tr>`).join('')}</tbody></table></div><div class="uncertainty-grid"><div><strong>Structural MGS QC</strong><span>${Number(quality.missing_datetime || 0)} missing dates · ${Number(quality.missing_elevation || 0)} missing elevations · ${Number(quality.duplicate_objectids || 0)} duplicate IDs</span></div><div><strong>Same-cell screen</strong><span>${Number(terrain.mgs_multi_year_screen?.candidate_cells || 0).toLocaleString()} candidates · ${Number(terrain.mgs_multi_year_screen?.minimum_delta_m || 0).toFixed(2)} to ${Number(terrain.mgs_multi_year_screen?.maximum_delta_m || 0).toFixed(2)} m</span></div><div><strong>Accuracy status</strong><span>Minimum detectable change: ${uncertainty.minimum_detectable_change_m == null ? 'Unknown' : uncertainty.minimum_detectable_change_m}; source accuracy is not qualified.</span></div><div><strong>Numeric raster gate</strong><span>${esc(uncertainty.mgs_fall_2025_numeric_raster?.qualification || 'Not qualified')} · no numeric elevation array.</span></div></div><p class="limitation">Producer basis <code>${esc(vii.producer_basis_checkpoint?.slice(0, 12))}…</code>; all six compact artifacts are hash-bound in the consumer manifest. ${esc(vii.restrictions?.at(-1) || 'Research-only output.')}</p></section>`;
}

function atlasView() {
  const geo = state.data.geo || {}, layers = geo.layers || {};
  const features = [
    ...(layers.monitoring_station_references?.features || []).map(item => ({ ...item, type: 'Station', description: item.role })),
    ...(geo.layers?.historical_shorelines?.features || []).map(item => ({ ...item, type: 'Historical shoreline', description: `${item.survey_year} survey · geometry-only proxy` })),
    ...(state.data.gisInfrastructure?.features || []).map(item => ({ ...item, type: 'Coastal infrastructure', name: item.properties?.name || item.properties?.type || 'ENC infrastructure feature', description: 'NOAA ENC chart context · native chart datum' })),
    { id: 'anz154', name: 'ANZ154', type: 'Marine zone', description: 'Official coastal-water zone reference · not a beach forecast' },
  ];
  return `<section class="view-intro"><div><span class="section-label">03 / geographic intelligence</span><h1>Coastal Atlas</h1><p>Place the evidence without inventing local geometry, extent or exposure.</p></div><div class="intro-actions"><button class="button button--quiet" type="button" data-action="toggle-map">${state.mapFailed ? 'Restore map' : 'Test map fallback'}</button><button class="button button--quiet" type="button" data-action="open-source">Layer provenance</button></div></section>
    ${state.mapFailed ? '<div class="notice notice--warn"><span class="notice-icon" aria-hidden="true">!</span><div><strong>Map rendering unavailable</strong><span>Text-first index is active. Coordinates and layer semantics remain available without map interaction.</span></div>'+badge('Fallback', 'stale')+'</div>' : ''}
    <div class="atlas-layout"><section class="panel map-panel">${panelHeading('Grounded geometry', 'Saco Bay evidence map', badge(state.mapFailed ? 'Text-first fallback' : 'Vector layers', state.mapFailed ? 'stale' : 'available'))}<div id="atlasMap" class="atlas-map${state.mapFailed ? ' atlas-map--hidden' : ''}" role="application" aria-label="Saco Bay map with qualified geographic layers"></div>${state.mapFailed ? '<div class="map-fallback"><strong>Map tiles or renderer are unavailable.</strong><span>The feature index at right is the accessible source of truth for this view.</span></div>' : ''}<p class="map-caption">Qualified layers are shown with source, vintage and semantics. No floodwater, beach exposure or property impact is drawn from a threshold exceedance.</p></section><aside class="panel layer-panel">${panelHeading('Layers', 'What is on the map')}${renderLayerControl('shoreline', 'Historical shoreline proxy', 'MGS survey geometry · 2006–2017', state.layers.shoreline)}${renderLayerControl('zone', 'ANZ154 marine zone', 'NWS official coastal-water reference', state.layers.zone)}${renderLayerControl('stations', 'Monitoring stations', 'Coarse public station references', state.layers.stations)}${renderLayerControl('grid', 'NWS coastal grid', 'GYX/70,49 · not a beach footprint', state.layers.grid)}<div class="legend-note"><span class="layer-swatch layer-swatch--missing" aria-hidden="true"></span><span><strong>Unavailable is explicit</strong><small>Camp Ellis geometry and qualified structures are not published in this package.</small></span></div></aside></div>
    <section class="panel gis-inventory">${panelHeading('GIS-005 qualified package', 'Terrain, hydrography, roads and infrastructure', badge(state.data.gisAoi ? 'Loaded' : 'Unavailable', state.data.gisAoi ? 'available' : 'missing'))}<div class="ledger-summary"><div><span>Terrain collar</span><strong>${state.data.gisTerrain?.native_shape ? `${esc(state.data.gisTerrain.native_shape.width)} × ${esc(state.data.gisTerrain.native_shape.height)}` : 'Available'}</strong><small>${esc(state.data.gisTerrain?.vertical_reference || 'NAVD88 / Geoid18 context')}</small></div><div><span>Road profiles</span><strong>${state.data.gisRoads?.profiles?.length?.toLocaleString() || 'Unavailable'}</strong><small>Native 1 m terrain samples · not closure or safety claims</small></div><div><span>Roadway QC</span><strong>${state.data.gisRoadQc?.audit?.candidate_count?.toLocaleString() || 'Unavailable'}</strong><small>Research-only centerline candidates · values unchanged</small></div><div><span>Hydrography</span><strong>${gisFeatureCount('gisHydrography').toLocaleString()}</strong><small>USGS 3DHP flowline features · native source geometry</small></div><div><span>Chart infrastructure</span><strong>${gisFeatureCount('gisInfrastructure').toLocaleString()}</strong><small>NOAA ENC context · native chart datum</small></div></div><p class="limitation">The compact package is lazy-loadable and keeps CRS/datum labels beside each layer. Static scenario levels are research-only; no terrain-to-gauge conversion, inundation forecast, road closure, property impact or safety determination is published.</p></section>
    ${roadQcPanel()}
    ${islandViewStreetPanel()}
    ${extensionIvPanel()}
    ${extensionVVIPanel()}
    <section class="panel">${panelHeading('Text-first index', 'Feature register', badge(`${features.length} references`, 'available'))}<div class="feature-list">${features.map((feature, index) => `<button type="button" class="feature-row${state.selectedFeature === feature.id ? ' is-selected' : ''}" data-feature="${esc(feature.id)}"><span class="feature-number">${String(index + 1).padStart(2, '0')}</span><span><strong>${esc(feature.name || feature.properties?.Beach_Name || 'Unnamed feature')}</strong><small>${esc(feature.type)} · ${esc(feature.description || 'Source semantics retained')}</small></span><span aria-hidden="true">→</span></button>`).join('')}</div><div class="atlas-limitations"><strong>Unavailable by design</strong><span>Camp Ellis point geometry, current shoreline, bathymetry, wave transformation, runup, inundation and local exposure are not inferred.</span></div></section>`;
}

function ledgerChart(event) {
  const original = state.data.storms?.events?.find(item => item.id === event.id || item.event_id === event.id);
  const rows = original?.water_level || [];
  if (!rows.length) return '<div class="empty-chart"><strong>Historical series unavailable</strong><span>No compatible Portland observations are published for this event.</span></div>';
  return waterChart(rows.map(row => ({ observed_at: row.observed_at, v: row.value_ft_mllw })).slice(-72));
}

function impactEvidencePanel() {
  const events = impactEvents(), records = impactRecords();
  return `<section class="panel impact-panel">${panelHeading('Permission-cleared historical evidence', 'Impact dossiers · reported facts kept separate', badge(records.length ? `${records.length} records` : 'Unavailable', records.length ? 'available' : 'missing'))}<p class="panel-lede">Impact records are cited historical evidence, not local measurements or mapped flood depth. Location precision, uncertainty, rights status and calibration relevance remain attached.</p><div class="ledger-summary"><div><span>Dossiers</span><strong>${events.length || 'Unavailable'}</strong><small>Event windows with evidence IDs</small></div><div><span>Evidence records</span><strong>${records.length || 'Unavailable'}</strong><small>Derived facts, not raw restricted media</small></div><div><span>Use</span><strong>Validation only</strong><small>No prediction or property inference</small></div></div><div class="data-table"><table><caption>Permission-cleared evidence register · first eight records</caption><thead><tr><th>Event / place</th><th>Reported fact</th><th>Uncertainty</th><th>Rights</th></tr></thead><tbody>${records.slice(0, 8).map(record => `<tr><td><strong>${esc(record.event_id)}</strong><br><small>${esc(record.place_name)} · ${esc(record.location_precision)}</small></td><td>${esc(record.fact)}</td><td>${esc(record.uncertainty || 'Not supplied')}</td><td>${esc(record.rights_status || 'Not supplied')}</td></tr>`).join('') || '<tr><td colspan="4">Impact evidence unavailable.</td></tr>'}</tbody></table></div><p class="limitation">Source-linked narratives may support event validation. They do not establish a depth surface, closure status, causality, return period or forecast skill.</p></section>`;
}

function extensionViiiCatalogPanel() {
  const atlas = state.data.sci002ExtensionVIIIAtlas || {};
  const rows = filteredExtensionViiiRows();
  const selected = selectedExtensionViiiEvent();
  return `<section class="panel extension-viii-catalog"><div class="panel-heading"><div><span class="section-label">SCI-002 Extension VIII · research only</span><h2>Archive-wide event catalogue</h2></div>${badge(`${rows.length} of ${Number(atlas.catalog_reconciliation?.catalog_episode_count || 0)} episodes`, 'research')}</div><p class="panel-lede">A searchable, descriptive catalogue of qualified Portland threshold episodes. The left-endpoint six-minute duration convention, gap termination and same-timestamp departure are retained; this is not a trend, probability, return-period or forecast-skill product.</p><div class="extension-viii-controls"><label for="extensionViiiSearch">Search event, date or value<input id="extensionViiiSearch" type="search" placeholder="e.g. 2024 or 14 ft" value="${esc(state.extensionViiiQuery)}" data-extension-viii-search></label><label for="extensionViiiSeverity">Threshold category<select id="extensionViiiSeverity" data-extension-viii-severity><option value="all" ${state.extensionViiiSeverity === 'all' ? 'selected' : ''}>All episodes</option><option value="minor" ${state.extensionViiiSeverity === 'minor' ? 'selected' : ''}>Minor · ≥12 ft</option><option value="moderate" ${state.extensionViiiSeverity === 'moderate' ? 'selected' : ''}>Moderate · ≥13 ft</option><option value="major" ${state.extensionViiiSeverity === 'major' ? 'selected' : ''}>Major · ≥14 ft</option></select></label><span class="field-note">${Number(atlas.archive_coverage?.qualified_observation_rows || 0).toLocaleString()} qualified of ${Number(atlas.archive_coverage?.raw_observation_rows || 0).toLocaleString()} Portland rows</span></div><div class="ledger-layout extension-viii-layout"><section class="panel panel--nested"><div class="event-list">${rows.map(row => `<button type="button" class="event-row${selected?.episode_id === row.episode_id ? ' is-selected' : ''}" data-extension-viii-event="${esc(row.episode_id)}"><span class="event-year">${esc(row.start_utc.slice(0, 4))}</span><span><strong>${esc(row.episode_id.replace('portland-threshold-episode-', 'Episode '))}</strong><small>${esc(extensionViiiSeverity(row))} · ${esc(row.start_utc.slice(0, 10))} → ${esc(row.end_utc.slice(0, 10))}</small></span><span class="event-peak">${number(row.portland_peak_ft_mllw, 3)} ft<br><small>MLLW</small></span></button>`).join('') || '<div class="empty-state">No matching qualified episodes.</div>'}</div></section><section class="panel panel--nested">${selected ? panelHeading('Selected episode', selected.episode_id.replace('portland-threshold-episode-', 'Episode '), badge(extensionViiiSeverity(selected), extensionViiiSeverity(selected))) : panelHeading('Selected episode', 'Unavailable')}${selected ? `<div class="comparison-callout"><div><span>Peak observed</span><strong>${number(selected.portland_peak_ft_mllw, 3)} ft MLLW</strong><small>${esc(selected.portland_peak_utc)}</small></div><div><span>Departure at peak</span><strong>${number(selected.portland_departure_at_peak_ft, 3)} ft</strong><small>observed minus same-timestamp astronomical prediction</small></div></div><div class="data-table"><table><caption>Selected episode · source-native fields</caption><thead><tr><th>Duration ≥12 / ≥13 / ≥14</th><th>Samples</th><th>Camp Ellis</th><th>Datum comparison</th></tr></thead><tbody><tr><td>${number(selected.duration_above_12h, 1)} / ${number(selected.duration_above_13h, 1)} / ${number(selected.duration_above_14h, 1)} h</td><td>${esc(selected.threshold_exceeding_sample_count)}</td><td>${selected.camp_ellis_peak_utc ? `${esc(selected.camp_ellis_native_peak_ft)} ft native<br><small>${esc(selected.camp_ellis_peak_utc)} · ${esc(selected.peak_timing_difference_minutes)} min</small>` : 'Unavailable'}</td><td>${selected.datum_comparison_allowed === 'True' ? 'Allowed' : 'Not allowed'}</td></tr></tbody></table></div><p class="limitation">Camp Ellis remains native USGS gage height; no Portland MLLW transfer or absolute comparison is made. Missing observations terminate an episode and are not filled.</p>` : '<div class="empty-state">Catalogue unavailable.</div>'}</section></div></section>`;
}

function extensionViiiSciencePanel() {
  const consumer = state.data.sci002ExtensionVIII || {};
  const cross = consumer.cross_station_contract || {};
  const network = state.data.sci002ExtensionVIIINetwork || {};
  const exposure = state.data.sci002ExtensionVIIIExposure || {};
  const scenarios = exposure.scenario_intersections || [];
  const topology = network.endpoint_snapping_sensitivity || [];
  return `<section class="panel extension-viii-science"><div class="panel-heading"><div><span class="section-label">Integrated evidence ledger · Extension VIII</span><h2>Archive, network and exposure controls</h2></div>${badge('Research only', 'research')}</div><p class="panel-lede">Archive counts, station-native references, topology sensitivity and exact geometry intersections stay together without promoting any item to operational hazard, closure, damage or forecast evidence.</p><div class="ledger-summary"><div><span>Archive</span><strong>${Number(consumer.catalog_contract?.catalog_episode_count || 0)} episodes</strong><small>${Number(consumer.catalog_contract?.descriptive_cluster_count || 0)} descriptive clusters · ${Number(consumer.catalog_contract?.qualified_observation_rows || 0).toLocaleString()} qualified rows</small></div><div><span>Cross-station</span><strong>r ${number(cross.centered_level_pearson_r, 4)}</strong><small>centered levels · departure anomaly r ${number(cross.portland_departure_vs_camp_centered_pearson_r, 4)}</small></div><div><span>Buildings</span><strong>2 / 16 / 112</strong><small>HAT scenario intersections · not inundation or damage</small></div><div><span>Road graph</span><strong>${Number(topology[0]?.nodes || 0)} nodes</strong><small>${Number(topology[0]?.edges || 0)} edges at 0.001 m tolerance · sensitivity retained</small></div></div><div class="content-grid extension-viii-subgrid"><section class="panel panel--nested"><div class="panel-heading"><div><span class="section-label">Exact geometry intersections</span><h2>Building scenario sensitivity</h2></div>${badge('No protection data', 'research')}</div><div class="data-table"><table><caption>Building footprints intersected by static scenario geometry</caption><thead><tr><th>Scenario</th><th>Buildings</th><th>Area</th><th>VA scores</th></tr></thead><tbody>${scenarios.map(item => `<tr><th scope="row">${esc(item.scenario)}</th><td>${esc(item.buildings_intersected)}</td><td>${number(item.building_area_intersected_m2, 3)} m²</td><td>${Object.entries(item.va_scores || {}).map(([key, value]) => `${esc(key)}:${esc(value)}`).join(' · ')}</td></tr>`).join('')}</tbody></table></div><p class="limitation">Intersection counts and areas are static geometry results, not observed flooding, depth, occupancy, damage or criticality. Protective vertical fields remain null, not zero.</p></section><section class="panel panel--nested"><div class="panel-heading"><div><span class="section-label">Topology sensitivity</span><h2>Road network assumptions</h2></div>${badge('Not route or closure', 'research')}</div><div class="data-table"><table><caption>Endpoint-snapping sensitivity · exact source graph</caption><thead><tr><th>Tolerance</th><th>Nodes / edges</th><th>Components</th><th>Bridges</th></tr></thead><tbody>${topology.map(item => `<tr><th scope="row">${esc(item.tolerance_m)} m</th><td>${esc(item.nodes)} / ${esc(item.edges)}</td><td>${esc(item.components)}</td><td>${esc(item.bridges)}</td></tr>`).join('')}</tbody></table></div><p class="limitation">Full affected-segment proxy length and exact exposed subsegment length are different metrics. Grade separation, boundary contacts and unsupported pavement semantics remain unresolved.</p></section></div></section>`;
}

function fullBacklogSciencePanel() {
  const consumer = fullBacklogConsumer();
  const archive = consumer.archive_contract || {};
  const cross = consumer.cross_station_contract || {};
  const terrain = consumer.terrain_and_network_contract || {};
  const infra = consumer.infrastructure_contract || {};
  const model = consumer.model_and_monitoring_contract || {};
  const focus = state.fullBacklogFocus;
  const visible = section => focus === 'all' || focus === section;
  const roads = terrain.roads || [];
  const gates = consumer.scientific_gates || [];
  return `<section class="panel full-backlog-panel"><div class="panel-heading"><div><span class="section-label">SCI-002 full backlog · research only</span><h2>Archive-to-gate evidence explorer</h2></div>${badge('Not production eligible', 'research')}</div><p class="panel-lede">A mobile-first summary of the permission-cleared full-backlog products. Use the focus control to inspect archive reconstruction, cross-station identity, terrain/network derivatives and the remaining scientific gates without blending unlike variables.</p><div class="full-backlog-controls"><label for="fullBacklogFocus">Evidence focus<select id="fullBacklogFocus" data-full-backlog-focus><option value="all" ${focus === 'all' ? 'selected' : ''}>All qualified summaries</option><option value="archive" ${focus === 'archive' ? 'selected' : ''}>Archive reconstruction</option><option value="terrain" ${focus === 'terrain' ? 'selected' : ''}>Terrain and network</option><option value="monitoring" ${focus === 'monitoring' ? 'selected' : ''}>Monitoring and gates</option></select></label><span class="field-note">Source ${esc(consumer.source_checkpoint?.slice(0, 12) || 'unavailable')}… · ${esc(consumer.maturity || 'unavailable')}</span></div>
    ${visible('archive') ? `<section class="full-backlog-section"><div class="ledger-summary"><div><span>Qualified Portland rows</span><strong>${Number(archive.qualified_observation_rows || 0).toLocaleString()}</strong><small>of ${Number(archive.raw_observation_rows || 0).toLocaleString()} raw · source QC retained</small></div><div><span>Threshold episodes</span><strong>${esc(archive.episode_count || 'Unavailable')}</strong><small>${esc(archive.cluster_count || 'Unavailable')} descriptive 72-hour clusters</small></div><div><span>Peak</span><strong>${number(archive.highest_peak_ft_mllw, 3)} ft</strong><small>MLLW · ${esc(archive.episodes_at_or_above_14ft || 0)} ≥14 ft episode</small></div><div><span>Gap sensitivity</span><strong>${esc(archive.max_inter_hit_gap_minutes || 'Unavailable')} min</strong><small>episode grouping control</small></div></div><div class="data-table"><table><caption>Archive and cross-station identity controls</caption><thead><tr><th>Evidence</th><th>Value</th><th>Interpretation boundary</th></tr></thead><tbody><tr><th scope="row">Portland station</th><td>NOAA 8418150 · ft MLLW</td><td>Gauge-specific threshold scope</td></tr><tr><th scope="row">Camp Ellis records</th><td>${Number(cross.camp_ellis_unique_rows || 0).toLocaleString()} native rows</td><td>ft above NAVD88; no conversion</td></tr><tr><th scope="row">Native level association</th><td>r ${number(cross.observed_vs_native_level_pearson_r, 4)}</td><td>Descriptive identity check</td></tr><tr><th scope="row">Departure/anomaly association</th><td>r ${number(cross.departure_vs_camp_anomaly_pearson_r, 4)} · ρ ${number(cross.departure_vs_camp_anomaly_spearman_rho, 4)}</td><td>Not causality or forecast skill</td></tr></tbody></table></div></section>` : ''}
    ${visible('terrain') ? `<section class="full-backlog-section"><div class="content-grid"><section class="panel panel--nested"><div class="panel-heading"><div><span class="section-label">Terrain baseline</span><h2>Centerline minima</h2></div>${badge('Research only', 'research')}</div><div class="data-table"><table><caption>Native 1 m terrain sampled on public E911 centerlines</caption><thead><tr><th>Road</th><th>Minimum NAVD88</th><th>Valid samples</th></tr></thead><tbody>${roads.map(road => `<tr><th scope="row">${esc(road.name)}</th><td>${number(road.minimum_centerline_terrain_m_navd88, 3)} m</td><td>${Number(road.valid_samples || 0).toLocaleString()}</td></tr>`).join('')}</tbody></table></div><p class="limitation">These are centerline terrain observations, not pavement crowns, curbs, driveways, drainage, closures or safety determinations. Island View Street retains a ${number(terrain.island_view_street_discrepancy_m, 3)} m ledger discrepancy.</p></section><section class="panel panel--nested"><div class="panel-heading"><div><span class="section-label">Infrastructure derivative</span><h2>Exposure geometry</h2></div>${badge('No impact claim', 'research')}</div><div class="ledger-summary"><div><span>Exact-AOI buildings</span><strong>${Number(infra.building_exact_aoi_features || 0).toLocaleString()}</strong><small>${number(infra.building_exact_aoi_area_m2, 3)} m² source footprints</small></div><div><span>Excluded envelope features</span><strong>${Number(infra.envelope_false_positives_excluded || 0).toLocaleString()}</strong><small>outside exact AOI</small></div><div><span>Protective geometry</span><strong>${number(infra.protective_geometry_intersection_length_m, 1)} m</strong><small>${number(infra.protective_geometry_intersection_area_m2, 1)} m² · vertical fields null</small></div></div><p class="limitation">Geometry intersections are not observed flooding, depth, occupancy, damage, overtopping or criticality.</p></section></div></section>` : ''}
    ${visible('monitoring') ? `<section class="full-backlog-section"><div class="content-grid"><section class="panel panel--nested"><div class="panel-heading"><div><span class="section-label">Monitoring contract</span><h2>Forecast gate remains closed</h2></div>${badge('0 eligible pairs', 'research')}</div><div class="comparison-callout"><div><span>Candidate pairs</span><strong>${esc(model.production_forecast_candidates || 0)}</strong><small>identity-mismatched candidates</small></div><div><span>Eligible</span><strong>${esc(model.production_forecast_eligible || 0)}</strong><small>${esc(model.forecast_rejection_reason || 'rejected')}</small></div></div><p class="limitation">Synthetic fixtures validate eligibility logic only. No as-issued same-location, same-variable, same-datum forecast archive was created or activated.</p></section><section class="panel panel--nested"><div class="panel-heading"><div><span class="section-label">Remaining gates</span><h2>Owner-scoped evidence queue</h2></div>${badge(`${gates.length} open`, 'research')}</div><ul class="gate-list">${gates.map(gate => `<li><strong>${esc(gate)}</strong><span>Evidence or permission remains required before any operational interpretation.</span></li>`).join('')}</ul></section></div></section>` : ''}
    <p class="research-ribbon">Research-only consumer · unknown is not zero · native datum, source role, uncertainty and access restrictions remain attached · no notifications, scheduled collection or production gate changes.</p></section>`;
}

function continuationSciencePanel() {
  const consumer = continuationConsumer();
  const focus = state.continuationFocus;
  const show = key => focus === 'all' || focus === key;
  const roads = consumer.road_alignment?.samples || [];
  const gates = consumer.bathymetry_and_validation || {};
  return `<section class="panel full-backlog-panel continuation-panel"><div class="panel-heading"><div><span class="section-label">SCI-002 continuation · research only</span><h2>Independent-readiness evidence</h2></div>${badge('Not production eligible', 'research')}</div><p class="panel-lede">A compact, source-pinned view of newly qualified continuation evidence. Select a focus to keep benchmark summaries, native terrain candidates and scientific release gates distinct.</p><div class="full-backlog-controls"><label for="continuationFocus">Continuation focus<select id="continuationFocus" data-continuation-focus><option value="all" ${focus === 'all' ? 'selected' : ''}>All new evidence</option><option value="benchmarks" ${focus === 'benchmarks' ? 'selected' : ''}>Wave and building benchmarks</option><option value="terrain" ${focus === 'terrain' ? 'selected' : ''}>Road alignment audit</option><option value="gates" ${focus === 'gates' ? 'selected' : ''}>Bathymetry and gates</option></select></label><span class="field-note">Source ${esc(String(consumer.source_checkpoint || '').slice(0, 12))}… · sanitized handoff</span></div>${show('benchmarks') ? `<section class="full-backlog-section"><div class="ledger-summary"><div><span>NDBC storm-window records</span><strong>${esc(consumer.ndbc_benchmark?.storm_window_records || 'Unavailable')}</strong><small>summary rows; record QC remains unresolved</small></div><div><span>Highest significant wave</span><strong>${number(consumer.ndbc_benchmark?.max_significant_wave_height_m, 3)} m</strong><small>native WVHT units</small></div><div><span>Exact-AOI buildings</span><strong>${esc(consumer.building_geometry?.exact_aoi_features || 'Unavailable')}</strong><small>${number(consumer.building_geometry?.union_area_m2, 3)} m² union</small></div><div><span>Invalid source geometries</span><strong>${esc(consumer.building_geometry?.invalid_source_geometries ?? 'Unavailable')}</strong><small>public recomputation</small></div></div><p class="limitation">NDBC QC1/QC3 and variable missingness remain unknown because raw profile bytes were not materialized. Building geometry and VA_Score are source attributes only; scenario polygons were not regenerated.</p></section>` : ''}${show('terrain') ? `<section class="full-backlog-section"><div class="data-table"><table><caption>Native NAVD88 terrain-centerline candidates</caption><thead><tr><th>Road</th><th>Minimum</th><th>Source</th><th>Interpretation</th></tr></thead><tbody>${roads.map(road => `<tr><th scope="row">${esc(road.road)}</th><td>${number(road.minimum_m_navd88, 3)} m<br><small>${number(road.minimum_ft_navd88, 3)} ft</small></td><td>Code ${esc(road.source_code)}</td><td>${esc(road.role)}</td></tr>`).join('')}</tbody></table></div><p class="limitation">Island View Street and Island View Avenue are separate features. The ${number(consumer.road_alignment?.island_view_street_discrepancy_m, 3)} m Street derivative discrepancy remains open; ±3 m corridor values are screening proxies, not pavement or LiDAR point-class evidence.</p></section>` : ''}${show('gates') ? `<section class="full-backlog-section"><div class="content-grid"><section class="panel panel--nested"><div class="panel-heading"><div><span class="section-label">Bathymetry inventory</span><h2>Native coverage context</h2></div>${badge('Context only', 'research')}</div><div class="ledger-summary"><div><span>ENC depth polygons</span><strong>${esc(gates.noaa_enc_depth_polygons || 'Unavailable')}</strong><small>native chart values</small></div><div><span>NOAA soundings</span><strong>${esc(gates.noaa_native_soundings || 'Unavailable')}</strong><small>native chart values</small></div><div><span>3DHP waterbody</span><strong>${(Number(gates.usgs_3dhp_primary_waterbody_fraction) * 100).toFixed(2)}%</strong><small>primary AOI coverage</small></div><div><span>Flowline context</span><strong>${esc(gates.usgs_3dhp_domain_flowline_km || 'Unavailable')} km</strong><small>domain clipped</small></div></div></section><section class="panel panel--nested"><div class="panel-heading"><div><span class="section-label">Release gates</span><h2>What remains closed</h2></div>${badge('Research only', 'research')}</div><ul class="gate-list"><li><strong>Common vertical reference</strong><span>${gates.common_vertical_reference ? 'Qualified' : 'Not qualified'}</span></li><li><strong>Continuous local bathymetry</strong><span>${gates.continuous_local_bathymetry ? 'Qualified' : 'Not qualified'}</span></li><li><strong>Independent spatial validation</strong><span>${gates.independent_spatial_flood_validation ? 'Qualified' : 'Not qualified'} · ${esc(gates.independent_spatial_validation_leads || 0)} leads catalogued</span></li><li><strong>Dynamic model</strong><span>${gates.dynamic_model ? 'Qualified' : 'Not qualified'}</span></li></ul></section></div></section>` : ''}<p class="research-ribbon">Continuation consumer · native datum and uncertainty retained · no flood, damage, closure, pavement, forecast-skill or safety claim.</p></section>`;
}

function ledgerView() {
  const groups = eventGroups(), selected = selectedEvent(), stats = state.data.statistics?.coverage;
  const verifiedEmpty = ledgerReceiptMatches(groups, selected, stats);
  const eventRows = groups.map(event => { const max = classifyEpisode(event.maximumPeak); return `<button type="button" class="event-row${selected?.id === event.id ? ' is-selected' : ''}" data-event="${esc(event.id)}"><span class="event-year">${esc((event.name || '').slice(0, 4))}</span><span><strong>${esc(event.name)}</strong><small>${event.episodes.length} threshold episode${event.episodes.length === 1 ? '' : 's'} · category and maximum kept separate</small></span><span class="event-peak">${number(event.maximumPeak?.peak_ft_mllw, 3)} ft<br><small>${esc(max.maxSeverity)} max</small></span></button>`; }).join('');
  const catalogRows = verifiedEmpty ? '<div class="empty-state">No historical events in this catalog.</div>' : eventRows;
  const detail = selected ? panelHeading('Selected event', selected.name, badge('Fixed window', 'observed')) : panelHeading('Selected event', 'Unavailable');
  return `<section class="view-intro"><div><span class="section-label">04 / historical and scientific evidence</span><h1>Evidence Ledger</h1><p>Compare captured events while keeping category, maximum severity, gaps and provenance distinct.</p></div><div class="intro-actions"><button class="button button--quiet" type="button" data-action="open-source">Catalog provenance</button></div></section>
    <div class="ledger-summary"><div><span>Qualified observations</span><strong>${stats?.qualified_observation_count || 'Unavailable'}</strong><small>Portland 8418150 · ft MLLW</small></div><div><span>Retained event windows</span><strong>${verifiedEmpty ? '0' : groups.length || 'Unavailable'}</strong><small>${stats ? `${shortDate(stats.start_at)} — ${shortDate(stats.end_at)}` : 'Coverage unavailable'}</small></div><div><span>Interpretation</span><strong>Descriptive</strong><small>Not a trend or return-period estimate</small></div></div>
    <div class="ledger-layout"><section class="panel event-panel">${panelHeading('Event catalog', 'Select a captured window', badge('Observed evidence', 'observed'))}<div class="event-list">${catalogRows}</div></section><section class="panel ledger-detail">${detail}${selected ? `<p class="panel-lede">The event catalog records threshold episodes. The highest observed value is a separate maximum-severity summary, not a replacement for episode category.</p><div class="comparison-callout"><div><span>Episode categories</span><strong>${[...new Set(selected.episodes.map(item => item.severity))].join(' · ')}</strong><small>${selected.episodes.map(item => `${item.severity} ≥ ${number(item.threshold_ft_mllw, 1)} ft`).join(' · ')}</small></div><div><span>Highest observed value</span><strong>${number(selected.maximumPeak?.peak_ft_mllw, 3)} ft</strong><small>${esc(classifyEpisode(selected.maximumPeak).maximumSeverity)} threshold band · ${esc(date(selected.maximumPeak?.peak_at))}</small></div></div>${ledgerChart(selected)}<div class="data-table"><table><caption>${esc(selected.name)} · threshold episodes</caption><thead><tr><th>Category</th><th>Peak</th><th>Sampled duration</th><th>Window</th></tr></thead><tbody>${selected.episodes.map(item => `<tr><td>${badge(item.severity[0].toUpperCase() + item.severity.slice(1), item.severity)}<br><small>threshold category</small></td><td>${number(item.peak_ft_mllw, 3)} ft</td><td>${number(item.sampled_duration_hours, 1)} h</td><td>${esc(date(item.start_at))} → ${esc(date(item.end_at))}</td></tr>`).join('')}</tbody></table></div><p class="limitation">Missing observations terminate an episode. No gaps are filled or interpolated; documented impacts remain source-linked narratives rather than local measurements.</p>` : verifiedEmpty ? '<div class="empty-state">No historical events in this catalog.</div>' : '<div class="empty-state">Historical catalog unavailable.</div>'}</section></div>${extensionViiiCatalogPanel()}${impactEvidencePanel()}`;
}

function scienceView() {
  return `<section class="view-intro"><div><span class="section-label">05 / scientific reading</span><h1>Science</h1><p>A shared visual language for unlike evidence, with uncertainty visible at the point of use.</p></div><div class="intro-actions"><button class="button button--quiet" type="button" data-action="open-source">Open methodology</button></div></section>
    <div class="role-grid"><article class="role-card"><span class="role-line role-line--solid" aria-hidden="true"></span><div>${badge('Observed', 'observed')}<h2>What was measured</h2><p>Solid line or filled point. Station, unit, datum and timestamp stay attached to the value.</p></div></article><article class="role-card"><span class="role-line role-line--dashed" aria-hidden="true"></span><div>${badge('Official forecast', 'forecast')}<h2>What was issued</h2><p>Dashed line or open point. Issue, valid period and geographic scope are explicit.</p></div></article><article class="role-card"><span class="role-line role-line--dotted" aria-hidden="true"></span><div>${badge('Astronomical tide', 'tide')}<h2>What was predicted</h2><p>Dotted line. Tide prediction is not the same physical variable as wave height or surge.</p></div></article><article class="role-card"><span class="role-line role-line--pattern" aria-hidden="true"></span><div>${badge('Research only', 'research')}<h2>What remains gated</h2><p>Patterned neutral state. No operational model or hypothetical scenario is published here.</p></div></article></div>
    <div class="content-grid"><section class="panel">${panelHeading('Method boundary', 'Three rules that prevent false certainty') }<div class="rule-list"><div><strong>01</strong><p><b>Do not blend variables.</b> Portland water level is ft MLLW. NWS wave height is metres/feet of native grid guidance. They do not share a threshold scale.</p></div><div><strong>02</strong><p><b>Do not transfer scope.</b> Portland thresholds are gauge-specific and do not establish beach, property, road or runup conditions.</p></div><div><strong>03</strong><p><b>Do not hide missingness.</b> Stale, unavailable and malformed sources use explicit labels and remain visible in tables and map lists.</p></div></div></section><section class="panel">${panelHeading('Integration seam', 'Ready for later data assignments', badge('Contract defined', 'available'))}<p>The shell consumes source-aware adapters, not component-specific fetches. Concurrent operational, geographic and historical work can supply the same fields without rewriting the visual hierarchy.</p><div class="contract-list"><code>location.publicProfile</code><code>operational.snapshot</code><code>geographic.layers[]</code><code>historical.events[]</code></div><button type="button" class="button button--outline" data-action="open-source">View contract notes</button><a class="button button--quiet" href="research.html">Open Campaign VIII Research Lab →</a></section></div>
    <section class="panel scenario-panel">${panelHeading('Predictive intelligence', 'Research scenarios stay out of the operational view', badge('Not published', 'research'))}<div><p>No calibrated local inundation, runup, exposure or property-impact model is included in this review artifact. The empty state is deliberate until the owner-approved scientific gates are met.</p><span class="research-ribbon">Research-only scenario surface · assumptions, CRS, datum, resolution and validation required</span></div></section>
    ${extensionVVIPanel()}
    ${extensionVIIPanel()}${extensionViiiSciencePanel()}${fullBacklogSciencePanel()}${continuationSciencePanel()}`;
}

function monitorView() {
  const pref = state.localMonitor;
  const permission = state.notification.permission;
  const permissionLabel = permission.state === 'granted' ? 'Permission granted' : permission.state === 'denied' ? 'Permission blocked' : permission.state === 'unsupported' ? 'Unavailable here' : 'Not requested';
  const installLabel = state.notification.install === 'standalone' ? 'Installed standalone' : state.notification.install === 'prompt' ? 'Install available' : 'Install from Safari / browser menu';
  const history = state.notificationHistory.length
    ? state.notificationHistory.map(item => `<li><strong>${esc(item.title)}</strong><small>${esc(date(item.at))} · local review fixture</small></li>`).join('')
    : '<li><strong>No notification history</strong><small>Delivery history will appear here only after a qualified backend is connected.</small></li>';
  return `<section class="view-intro"><div><span class="section-label">06 / personal monitoring</span><h1>Monitor</h1><p>Configure an online-first notification experience for public coastal references. This development candidate never enrolls a live subscriber or sends a real alert.</p></div><div class="intro-actions">${badge('Nonproduction', 'research')}</div></section>
    <section class="panel monitor-card">${panelHeading('Install and permission', 'Use this platform as an installed web app', badge(installLabel, 'available'))}<div class="local-warning"><strong>Development boundary</strong><span>Preferences are stored in this browser only. The notification backend, VAPID keys, Worker/D1, subscriber records and delivery queue remain disconnected.</span></div><div class="monitor-status-grid"><div><span class="section-label">Install</span><strong>${esc(installLabel)}</strong><small>On iPhone: open in Safari, use Share, then Add to Home Screen. Physical Home Screen and Lock Screen behavior remain owner-assisted gates.</small><button class="button button--outline" type="button" data-action="install-help">Show install steps</button></div><div><span class="section-label">Browser permission</span><strong id="notificationPermission">${esc(permissionLabel)}</strong><small>${esc(permission.detail)}</small>${permission.state === 'not_requested' ? '<button class="button button--primary" type="button" data-action="request-notification-permission">Enable notifications</button>' : permission.state === 'denied' ? '<button class="button button--outline" type="button" data-action="permission-help">View permission help</button>' : ''}</div><div><span class="section-label">Service worker</span><strong>${esc(state.notification.serviceWorker)}</strong><small>Push receipt and click routing only; no coastal data cache is maintained.</small></div></div><div id="monitorFeedback" class="saved-note" role="status" aria-live="polite">${esc(state.notification.message)}</div></section>
    <section class="panel monitor-card">${panelHeading('Notification preferences', 'Choose what the backend may evaluate', badge('Local review', 'unknown'))}<div class="monitor-fields monitor-fields--wide"><label class="toggle-field"><input type="checkbox" data-monitor="enabled" ${pref.enabled ? 'checked' : ''}><span><strong>Enable configured preferences</strong><small>Does not enroll a device in this candidate</small></span></label><label><span>Minimum severity</span><select data-monitor="minimumSeverity"><option value="minor" ${pref.minimumSeverity === 'minor' ? 'selected' : ''}>Minor and above</option><option value="moderate" ${pref.minimumSeverity === 'moderate' ? 'selected' : ''}>Moderate and above</option><option value="major" ${pref.minimumSeverity === 'major' ? 'selected' : ''}>Major only</option></select></label><label><span>Quiet hours start</span><input type="time" data-monitor="quietStart" value="${esc(pref.quietHours.start)}"></label><label><span>Quiet hours end</span><input type="time" data-monitor="quietEnd" value="${esc(pref.quietHours.end)}"></label></div><fieldset class="preference-fieldset"><legend>Public locations</legend><div class="preference-options">${monitorLocationOptions()}</div><small class="field-note">Locations are coarse public references; no address or device location is stored.</small></fieldset><fieldset class="preference-fieldset"><legend>Qualified categories only</legend><div class="preference-options">${monitorCategoryOptions()}</div><small class="field-note">Research-only wave, flood, splashover, road and property scenarios are excluded from notifications.</small></fieldset><div class="threshold-preview"><span class="threshold-shape" aria-hidden="true"></span><div><strong>Portland 8418150 · 12.0 / 13.0 / 14.0 ft MLLW</strong><small>Gauge-specific thresholds only. They are not beach, property, road or Camp Ellis thresholds.</small></div></div><p id="monitorSaved" class="saved-note">${pref.enabled ? 'Saved locally in this review browser.' : 'Not enabled.'}</p></section>
    <section class="panel monitor-card">${panelHeading('Lifecycle rehearsal', 'Review safe test and deletion paths', badge('No delivery', 'unknown'))}<div class="monitor-actions"><button class="button button--outline" type="button" data-action="test-notification">Prepare test notification</button><button class="button button--quiet" type="button" data-action="disable-notifications">Disable locally</button><button class="button button--quiet" type="button" data-action="delete-subscription">Delete local review state</button></div><p class="field-note">The test is a deterministic fixture. It does not call a backend, display an OS notification, alter a subscriber, or send a real push.</p><ul class="notification-history">${history}</ul></section>`;
}

function refreshDataTableA11y() {
  document.querySelectorAll('.data-table').forEach(wrapper => {
    const table = wrapper.querySelector(':scope > table');
    if (!table) return;
    const caption = table.querySelector('caption')?.textContent?.trim() || 'Evidence table';
    const overflowing = wrapper.scrollWidth > wrapper.clientWidth + 1;
    let hint = wrapper.querySelector(':scope > .data-table__hint');
    if (!hint) {
      hint = document.createElement('p');
      hint.className = 'data-table__hint';
      hint.id = `data-table-hint-${document.querySelectorAll('.data-table__hint').length + 1}`;
      wrapper.append(hint);
    }
    wrapper.dataset.overflowing = overflowing ? 'true' : 'false';
    if (overflowing) {
      wrapper.setAttribute('role', 'region');
      wrapper.tabIndex = 0;
      wrapper.setAttribute('aria-label', `Horizontally scrollable table: ${caption}`);
      wrapper.setAttribute('aria-describedby', hint.id);
      hint.textContent = 'Horizontally scrollable. Focus this region and use the Left and Right Arrow keys to review all columns.';
      hint.hidden = false;
    } else {
      wrapper.removeAttribute('role');
      wrapper.removeAttribute('tabindex');
      wrapper.removeAttribute('aria-label');
      wrapper.removeAttribute('aria-describedby');
      hint.hidden = true;
    }
  });
}

function handleDataTableKeydown(event) {
  const wrapper = event.target.closest('.data-table[data-overflowing="true"]');
  if (!wrapper || event.target !== wrapper || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
  const step = Math.max(48, Math.round(wrapper.clientWidth * .72));
  const direction = event.key === 'ArrowRight' ? 1 : event.key === 'ArrowLeft' ? -1 : 0;
  if (direction) {
    event.preventDefault();
    wrapper.scrollLeft += direction * step;
  } else if (event.key === 'Home') {
    event.preventDefault();
    wrapper.scrollLeft = 0;
  } else if (event.key === 'End') {
    event.preventDefault();
    wrapper.scrollLeft = wrapper.scrollWidth;
  }
}

function renderView() {
  if (!VIEWS.has(state.view)) state.view = 'signal';
  $('#viewRoot').innerHTML = state.view === 'signal' ? signalView() : state.view === 'outlook' ? outlookView() : state.view === 'atlas' ? atlasView() : state.view === 'ledger' ? ledgerView() : state.view === 'science' ? scienceView() : monitorView();
  refreshDataTableA11y();
  wireIslandViewStreetImages();
  renderNavigation();
  if (state.view === 'atlas' && !state.mapFailed) requestAnimationFrame(initMap);
}

function wireIslandViewStreetImages() {
  if (state.view === 'atlas' && state.islandViewStreetAssetState === 'pending' && !state.islandViewStreetAssetPromises.size) verifyIslandViewStreetAssets();
}

function initMap() {
  if (!window.L || !$('#atlasMap')) return;
  if (state.map) { state.map.remove(); state.map = null; }
  const map = L.map('atlasMap', { zoomControl: true, scrollWheelZoom: false, attributionControl: true }).setView([43.4786, -70.3839], 11);
  state.map = map;
  // The review artifact is vector-first: no remote basemap or tile dependency
  // can create a false sense of geographic completeness or break offline use.
  const geo = state.data;
  if (state.layers.zone && geo.zone) L.geoJSON(geo.zone, { style: { color: '#f0ad62', weight: 1.5, fillColor: '#f0ad62', fillOpacity: .14 } }).addTo(map);
  if (state.layers.shoreline && geo.shoreline) L.geoJSON(geo.shoreline, { style: { color: '#54d6c6', weight: 3, opacity: .9 }, onEachFeature: (feature, layer) => layer.bindPopup(`<strong>${esc(feature.properties?.Beach_Name || 'Historical shoreline')}</strong><br>Survey ${esc(feature.properties?.Survey_Year || 'year unavailable')} · geometry-only proxy`) }).addTo(map);
  if (state.layers.grid && geo.wave?.coverage?.geometry) L.geoJSON({ type: 'Feature', geometry: geo.wave.coverage.geometry }, { style: { color: '#9d8cf5', weight: 2, dashArray: '5 5', fillColor: '#9d8cf5', fillOpacity: .1 } }).addTo(map);
  if (state.layers.stations) (geo.geo?.layers?.monitoring_station_references?.features || []).forEach(feature => { const [lon, lat] = feature.coordinates || []; if (!Number.isFinite(lat) || !Number.isFinite(lon)) return; L.circleMarker([lat, lon], { radius: 7, color: '#f8f4ea', fillColor: '#f8f4ea', fillOpacity: 1, weight: 2 }).bindPopup(`<strong>${esc(feature.name)}</strong><br>${esc(feature.role)}<br>Station ${esc(feature.station)}`).addTo(map); });
  const bounds = [];
  (geo.geo?.layers?.monitoring_station_references?.features || []).forEach(feature => { if (feature.coordinates) bounds.push([feature.coordinates[1], feature.coordinates[0]]); });
  if (bounds.length) map.fitBounds(bounds, { padding: [24, 24], maxZoom: 11 });
  setTimeout(() => map.invalidateSize(), 60);
}

function sourceDialogBody() {
  const failures = Object.keys(state.failures);
  const rows = [['NOAA CO-OPS · Portland 8418150', 'Observed water level', state.data.region?.retrieved_at, failures.includes('region') ? 'missing' : 'available'], ['National Weather Service · GYX/70,49', 'Official coastal-grid guidance', state.data.wave?.generated_at, failures.includes('wave') ? 'missing' : 'available'], ['MGS / NWS geographic package', 'Historical shoreline proxy and marine zone', state.data.geo?.generated_at, failures.includes('geo') ? 'missing' : 'available'], ['NOAA CO-OPS historical catalog', 'Observed threshold episodes', state.data.catalog?.generated_at, failures.includes('catalog') ? 'missing' : 'available'], ['USGS · Camp Ellis', 'Provisional source-native gage height', state.data.camp?.retrieved_at, failures.includes('camp') ? 'missing' : 'available'], ['NERACOOS ERDDAP', 'Qualified catalog and eligible UNE Spotters', state.data.operational?.retrieved_at, failures.includes('operational') ? 'missing' : 'available'], ['GIS-005 / INFRA-004 archive', 'Terrain collar, hydrography, road profiles and ENC context', 'Native CRS/datum labels retained', failures.includes('gisTerrain') ? 'missing' : 'available'], ['SCI-002 / GIS-005 roadway QC', 'Research-only terrain-centerline consumer', state.data.gisRoadQc?.handoff?.qualified_at || '2026-12-12', failures.includes('gisRoadQc') ? 'missing' : 'research_only'], ['SCI-002 / Island View Street', 'Derivative identity · research only', state.data.islandViewStreetIdentity?.source_commit || 'source ref pinned', failures.includes('islandViewStreetIdentity') ? 'missing' : 'research_only'], ['SCI-002 Extension IV', 'Pavement-supported ground check · research only', state.data.sci002ExtensionIv?.handoff?.qualified_at || '2026-12-13', failures.includes('sci002ExtensionIv') ? 'missing' : 'research_only'], ['SCI-002 Extension V', 'Modeled road scenarios · research only', state.data.sci002ExtensionV?.source_checkpoint || 'source ref pinned', failures.includes('sci002ExtensionV') ? 'missing' : 'research_only'], ['SCI-002 Extension VI', 'Dated source and infrastructure derivatives · research only', state.data.sci002ExtensionVI?.source_checkpoint || 'source ref pinned', failures.includes('sci002ExtensionVI') ? 'missing' : 'research_only'], ['SCI-002 Extension VII', 'Historical, network and terrain uncertainty derivatives · research only', state.data.sci002ExtensionVII?.source_checkpoint || 'source ref pinned', failures.includes('sci002ExtensionVII') ? 'missing' : 'research_only'], ['SCI-002 Extension VIII', 'Archive-wide events, cross-station and exposure · research only', state.data.sci002ExtensionVIII?.source_checkpoint || 'source ref pinned', failures.includes('sci002ExtensionVIII') ? 'missing' : 'research_only'], ['IMPACT-001', 'Permission-cleared historical impact evidence', `${impactRecords().length} cited records`, failures.includes('impactEvidence') ? 'missing' : 'available'], ['Forecast verification', 'Qualification status; no skill claim', state.data.forecastVerification?.display_status || 'insufficient sample', 'research_only']];
  return `<div class="source-register">${rows.map(row => sourceRow(row[0], row[1], row[2] ? `retrieved ${date(row[2])}` : 'timestamp unavailable', row[3])).join('')}</div><div class="dialog-note"><strong>Integration boundaries</strong><p>All values shown here are loaded from the existing development-only contracts. The shell does not write to production, Workers/D1, schedules, subscribers or notifications. Data adapters accept explicit states: available, stale, missing, malformed, unsupported, not_checked and research_only.</p><p>External links are available from the qualified source register and remain source-owned.</p></div>`;
}

function openDialog(id, body = '') { const dialog = document.getElementById(id); if (!dialog) return; if (body) $('#sourceDialogBody', dialog).innerHTML = body; if (typeof dialog.showModal === 'function') dialog.showModal(); else dialog.setAttribute('open', ''); }
function closeDialogs() { document.querySelectorAll('dialog[open]').forEach(dialog => dialog.close ? dialog.close() : dialog.removeAttribute('open')); }
document.addEventListener('click', event => {
  const viewButton = event.target.closest('[data-view]');
  if (viewButton) {
    event.preventDefault();
    navigateToView(viewButton.dataset.view);
    renderView();
    $('#main').focus({ preventScroll: true });
    return;
  }
  const action = event.target.closest('[data-action]')?.dataset.action;
  if (action === 'open-source') { openDialog('sourceDialog', sourceDialogBody()); return; }
  if (action === 'open-location') { const options = state.data.locationRegistry?.locations || []; $('#locationOptions').innerHTML = options.map(item => `<button type="button" class="location-option${item.id === state.selectedLocation ? ' is-selected' : ''}" data-location="${esc(item.id)}"><span><strong>${esc(item.display_name)}</strong><small>${esc(item.group || 'Public reference')} · ${item.reference?.latitude ? 'coarse coordinates available' : 'coordinates unavailable'}</small></span><span aria-hidden="true">${item.id === state.selectedLocation ? '✓' : '→'}</span></button>`).join(''); openDialog('locationDialog'); return; }
  if (action === 'close-dialog') { closeDialogs(); return; }
  if (action === 'install-help') {
    if (state.notification.install === 'prompt' && state.notification.installPrompt) state.notification.installPrompt.prompt().catch(() => {});
    state.notification.message = 'Install: use your browser menu. On iPhone Safari, choose Share → Add to Home Screen. This candidate does not prompt on initial load.';
    renderView(); return;
  }
  if (action === 'permission-help') { state.notification.message = 'Notifications are blocked by the browser or operating system. Re-enable them in site settings, then return here; no live subscription is connected in this candidate.'; renderView(); return; }
  if (action === 'request-notification-permission') {
    if (typeof Notification === 'undefined' || !('Notification' in window)) state.notification.message = 'Notifications are not supported in this browser.';
    else Notification.requestPermission().then(result => { state.notification.message = result === 'granted' ? 'Browser permission granted. Backend enrollment remains disconnected in this candidate.' : `Browser permission ${result}.`; refreshNotificationPermission(); renderView(); }).catch(() => { state.notification.message = 'Browser permission request could not be completed.'; renderView(); });
    return;
  }
  if (action === 'test-notification') { state.notificationHistory.push({ title: 'Test notification fixture', at: new Date().toISOString() }); state.notification.message = 'Test fixture prepared locally; no OS notification or backend request was made.'; persistNotificationHistory(); renderView(); return; }
  if (action === 'disable-notifications') { state.localMonitor.enabled = false; persistMonitor(); state.notification.message = 'Local preferences disabled. No subscriber was changed.'; renderView(); return; }
  if (action === 'delete-subscription') { localStorage.removeItem(PREFERENCES); localStorage.removeItem(NOTIFICATION_HISTORY); state.localMonitor = normalizeNotificationPreferences({}, allowedLocationIds()); state.notificationHistory = []; state.notification.message = 'Local review state deleted. No backend subscription was present.'; renderView(); return; }
  if (action === 'toggle-map') { state.mapFailed = !state.mapFailed; renderView(); return; }
  const locationButton = event.target.closest('[data-location]');
  if (locationButton) { state.selectedLocation = locationButton.dataset.location; closeDialogs(); renderLocationBar(); renderView(); return; }
  const eventButton = event.target.closest('[data-event]');
  if (eventButton) { state.selectedEvent = eventButton.dataset.event; renderView(); return; }
  const extensionViiiEvent = event.target.closest('[data-extension-viii-event]');
  if (extensionViiiEvent) { state.selectedExtensionViiiEvent = extensionViiiEvent.dataset.extensionViiiEvent; renderView(); return; }
  const featureButton = event.target.closest('[data-feature]');
  if (featureButton) { state.selectedFeature = featureButton.dataset.feature; renderView(); return; }
});

document.addEventListener('change', event => {
  const fullBacklogFocus = event.target.closest('[data-full-backlog-focus]');
  if (fullBacklogFocus) { state.fullBacklogFocus = fullBacklogFocus.value; renderView(); return; }
  const continuationFocus = event.target.closest('[data-continuation-focus]');
  if (continuationFocus) { state.continuationFocus = continuationFocus.value; renderView(); return; }
  const extensionWindow = event.target.closest('[data-extension-vii-window]');
  if (extensionWindow) { state.extensionViiWindow = extensionWindow.value; renderView(); return; }
  const extensionViiiSeverity = event.target.closest('[data-extension-viii-severity]');
  if (extensionViiiSeverity) { state.extensionViiiSeverity = extensionViiiSeverity.value; renderView(); return; }
  const layer = event.target.closest('[data-layer]');
  if (layer) { state.layers[layer.dataset.layer] = layer.checked; renderView(); return; }
  const monitor = event.target.closest('[data-monitor]');
  if (monitor) {
    const key = monitor.dataset.monitor;
    if (key === 'enabled') state.localMonitor.enabled = monitor.checked;
    else if (key === 'minimumSeverity') state.localMonitor.minimumSeverity = monitor.value;
    else if (key === 'quietStart') state.localMonitor.quietHours.start = monitor.value;
    else if (key === 'quietEnd') state.localMonitor.quietHours.end = monitor.value;
    persistMonitor();
    const saved = $('#monitorSaved'); if (saved) saved.textContent = state.localMonitor.enabled ? 'Saved locally in this review browser.' : 'Not enabled.';
  }
  const location = event.target.closest('[data-monitor-location]');
  if (location) { const id = location.dataset.monitorLocation; state.localMonitor.locations = location.checked ? [...new Set([...state.localMonitor.locations, id])] : state.localMonitor.locations.filter(item => item !== id); persistMonitor(); }
  const category = event.target.closest('[data-monitor-category]');
  if (category) { const id = category.dataset.monitorCategory; state.localMonitor.categories = category.checked ? [...new Set([...state.localMonitor.categories, id])] : state.localMonitor.categories.filter(item => item !== id); persistMonitor(); }
});

document.addEventListener('input', event => {
  const search = event.target.closest('[data-extension-viii-search]');
  if (search) { state.extensionViiiQuery = search.value; renderView(); const input = $('#extensionViiiSearch'); if (input) { input.focus(); input.setSelectionRange(input.value.length, input.value.length); } }
});

document.addEventListener('keydown', handleDataTableKeydown);
window.addEventListener('resize', () => requestAnimationFrame(refreshDataTableA11y));

async function authenticateIslandViewStreetAsset(assetName, generation) {
  const expected = ISLAND_VIEW_STREET_IMAGES[assetName];
  if (!expected) throw new Error(`unknown Island View Street asset: ${assetName}`);
  const response = await fetch(expected.path, { cache: 'no-store' });
  if (!response.ok) throw new Error(`${assetName} HTTP ${response.status}`);
  const bytes = new Uint8Array(await response.arrayBuffer());
  if (bytes.byteLength !== expected.bytes) throw new Error(`${assetName} byte count mismatch`);
  const sha256 = await sha256Hex(bytes);
  if (sha256 !== expected.sha256) throw new Error(`${assetName} SHA-256 mismatch`);
  if (generation !== state.islandViewStreetAssetGeneration) return null;
  if (typeof URL?.createObjectURL !== 'function') throw new Error('object URL support is unavailable');
  const objectUrl = URL.createObjectURL(new Blob([bytes], { type: 'image/png' }));
  try {
    const probe = new Image();
    probe.decoding = 'async';
    probe.src = objectUrl;
    if (typeof probe.decode === 'function') await probe.decode();
    if (probe.naturalWidth !== expected.width || probe.naturalHeight !== expected.height) throw new Error(`${assetName} decoded dimensions mismatch`);
    if (generation !== state.islandViewStreetAssetGeneration) {
      URL.revokeObjectURL(objectUrl);
      return null;
    }
    return { objectUrl, bytes: bytes.byteLength, sha256, width: probe.naturalWidth, height: probe.naturalHeight };
  } catch (error) {
    URL.revokeObjectURL(objectUrl);
    throw error;
  }
}

function verifyIslandViewStreetAssets() {
  if (state.islandViewStreetAssetState !== 'pending' || state.islandViewStreetAssetPromises.size) return;
  const generation = state.islandViewStreetAssetGeneration;
  const names = Object.keys(ISLAND_VIEW_STREET_IMAGES);
  const tasks = names.map(assetName => {
    const promise = authenticateIslandViewStreetAsset(assetName, generation).then(asset => {
      if (asset && generation === state.islandViewStreetAssetGeneration) state.islandViewStreetVerifiedAssets[assetName] = asset;
      return asset;
    });
    state.islandViewStreetAssetPromises.set(assetName, promise);
    return promise.then(asset => ({ assetName, asset }));
  });
  Promise.all(tasks).then(results => {
    if (generation !== state.islandViewStreetAssetGeneration || state.islandViewStreetAssetState !== 'pending') return;
    if (results.some(result => !result.asset)) throw new Error('stale Island View Street asset generation');
    for (const { assetName, asset } of results) state.islandViewStreetVerifiedAssets[assetName] = asset;
    state.islandViewStreetAssetState = 'verified';
    state.islandViewStreetAssetPromises = new Map();
    renderView();
  }).catch(error => {
    if (generation !== state.islandViewStreetAssetGeneration) return;
    releaseIslandViewStreetAssets({ invalidate: true });
    state.failures.islandViewStreetIdentity = error?.message || 'Island View Street image integrity verification failed';
    renderView();
  });
}

window.addEventListener('pagehide', event => { if (!event.persisted) releaseIslandViewStreetAssets(); });
window.addEventListener('pageshow', event => { if (event.persisted && state.view === 'atlas') renderView(); });

window.addEventListener('popstate', () => syncRouteFromLocation());
window.addEventListener('hashchange', () => syncRouteFromLocation());

async function boot() {
  await loadData();
  const route = routeState();
  state.view = VIEWS.has(route.view) ? route.view : 'signal';
  if (route.location && state.data.locationRegistry?.locations?.some(item => item.id === route.location)) state.selectedLocation = route.location;
  state.localMonitor = normalizeNotificationPreferences(readStoredJson(PREFERENCES, DEFAULT_NOTIFICATION_PREFERENCES), allowedLocationIds());
  state.notificationHistory = readStoredJson(NOTIFICATION_HISTORY, []).filter(item => item && item.title && item.at).slice(-10);
  state.notification.install = installMode();
  window.addEventListener('beforeinstallprompt', event => { event.preventDefault(); state.notification.install = 'prompt'; state.notification.installPrompt = event; });
  await registerNotificationWorker();
  renderLocationBar(); setPublicationStatus();
  state.selectedEvent = route.event || eventGroups().at(-1)?.id || null;
  renderView();
}

boot().catch(error => { console.error(error); $('#publicationStatus').textContent = 'Unavailable'; $('#publicationStatus').className = 'status-tag status-tag--warn'; $('#viewRoot').innerHTML = `<section class="empty-state empty-state--page"><h1>Publication unavailable</h1><p>${esc(error.message)}</p><button class="button button--primary" onclick="location.reload()">Retry source</button></section>`; });

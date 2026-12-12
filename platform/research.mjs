const $ = selector => document.querySelector(selector);
const state = { handoff: null, fixture: null, yaw: .42, pitch: .72, scale: 1, panX: 0, panY: 0, drag: null };

function esc(value) { return String(value ?? '').replace(/[&<>"']/g, char => ({ '&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#039;' }[char])); }
function fixturePoints() {
  const grid = state.fixture.grid; const rows = [];
  for (let row = 0; row < grid.rows; row += 1) for (let col = 0; col < grid.columns; col += 1) {
    const group = (row + col) % 2 ? 'Saco' : 'Camp Ellis';
    const year = (row + col) % 3 ? '2022' : '2016';
    const wave = Math.sin((col + 1) * .72) * .8 + Math.cos((row + 2) * .47) * .45;
    rows.push({ x: (col - (grid.columns - 1) / 2) * grid.spacing_m, y: (row - (grid.rows - 1) / 2) * grid.spacing_m, z: wave + (group === 'Saco' ? -.4 : .2), group, year });
  }
  return rows;
}
function filteredPoints() { const year = $('#yearFilter').value; const group = $('#groupFilter').value; return fixturePoints().filter(point => (year === 'all' || point.year === year) && (group === 'all' || point.group === group)); }
function color(z, min, max) { const t = Math.max(0, Math.min(1, (z - min) / (max - min || 1))); return `hsl(${225 - t * 190} 80% ${58 + t * 12}%)`; }
function draw() {
  const canvas = $('#pointCloudCanvas'); const ctx = canvas.getContext('2d'); const ratio = window.devicePixelRatio || 1; const width = canvas.clientWidth; const height = canvas.clientHeight;
  if (!width || !height) return; canvas.width = width * ratio; canvas.height = height * ratio; ctx.setTransform(ratio, 0, 0, ratio, 0, 0); ctx.clearRect(0, 0, width, height);
  const points = filteredPoints(); const zValues = points.map(point => point.z); const min = Math.min(...zValues, -1), max = Math.max(...zValues, 1); const exaggeration = Number($('#exaggeration').value); const projected = points.map(point => {
    const z = point.z * exaggeration * 14; const xr = point.x * Math.cos(state.yaw) - point.y * Math.sin(state.yaw); const yr = point.x * Math.sin(state.yaw) + point.y * Math.cos(state.yaw); const yp = yr * Math.cos(state.pitch) - z * Math.sin(state.pitch); const depth = yr * Math.sin(state.pitch) + z * Math.cos(state.pitch); return { point, x: xr, y: yp, depth };
  });
  const span = Math.max(...points.map(point => Math.max(Math.abs(point.x), Math.abs(point.y)))) * 2 || 1; const factor = Math.min(width, height) * .72 / span * state.scale; projected.sort((a, b) => a.depth - b.depth);
  ctx.save(); ctx.translate(width / 2 + state.panX, height / 2 + state.panY); for (const item of projected) { const x = item.x * factor, y = -item.y * factor; ctx.globalAlpha = .84; ctx.fillStyle = color(item.point.z, min, max); ctx.beginPath(); ctx.arc(x, y, 3.2 + (item.point.group === 'Camp Ellis' ? 1 : 0), 0, Math.PI * 2); ctx.fill(); } ctx.restore(); ctx.globalAlpha = 1;
  $('#pointCloudReadout').textContent = `${points.length} review-fixture points · ${min.toFixed(2)} to ${max.toFixed(2)} display units · EPSG:26919 horizontal context · no measured elevation shown`;
}
function renderMetadata() {
  const h = state.handoff; const aoi = h.aoi_lineage; $('#handoffSummary').innerHTML = `<dt>Checkpoint</dt><dd><code>${h.upstream.checkpoint_commit.slice(0, 12)}…</code></dd><dt>Source features</dt><dd>${h.acquisition_contract.total_features.toLocaleString()}</dd><dt>Primary AOI</dt><dd>${h.acquisition_contract.primary_aoi_records.toLocaleString()}</dd><dt>CRS</dt><dd>${esc(h.upstream.horizontal_crs)}</dd><dt>Production</dt><dd>Closed</dd>`;
  $('#aoiLineage').innerHTML = aoi.resident_versions.map(item => `<article><strong>${esc(item.id)}</strong><span>${Number(item.area_m2).toLocaleString()} m² · ${esc(item.meaning)}</span></article>`).join('');
  $('#gateList').innerHTML = h.release_gates.map(item => `<li>${esc(item)}</li>`).join('');
  $('#accessibleSummary').innerHTML = `<table><caption class="visually-hidden">SCI-002 source and fixture summary</caption><thead><tr><th>Field</th><th>Verified value</th><th>Interpretation</th></tr></thead><tbody><tr><th scope="row">MGS acquisition</th><td>${h.acquisition_contract.total_features.toLocaleString()} unique features</td><td>Upstream structural QC; raw records remain private.</td></tr><tr><th scope="row">AOI lineage</th><td>629,684.914 m² land / 2,446,638.902 m² land-water</td><td>Distinct geometry definitions; never equated.</td></tr><tr><th scope="row">Viewer data</th><td>Explicit review fixture</td><td>Not an observation, not a continuous surface, no interpolation.</td></tr><tr><th scope="row">Dates</th><td>Machine records remain UTC</td><td>Human-facing review dates use America/New_York when rendered.</td></tr></tbody></table>`;
}
function reset() { state.yaw = .42; state.pitch = .72; state.scale = 1; state.panX = 0; state.panY = 0; draw(); }
$('#yearFilter').addEventListener('change', draw); $('#groupFilter').addEventListener('change', draw); $('#exaggeration').addEventListener('input', () => { $('#exaggerationValue').value = `${$('#exaggeration').value}×`; $('#exaggerationValue').textContent = `${$('#exaggeration').value}×`; draw(); }); $('#resetView').addEventListener('click', reset);
const canvas = $('#pointCloudCanvas'); canvas.addEventListener('pointerdown', event => { state.drag = { x: event.clientX, y: event.clientY, shift: event.shiftKey }; canvas.setPointerCapture(event.pointerId); }); canvas.addEventListener('pointermove', event => { if (!state.drag) return; const dx = event.clientX - state.drag.x, dy = event.clientY - state.drag.y; if (state.drag.shift) { state.panX += dx; state.panY += dy; } else { state.yaw += dx * .008; state.pitch += dy * .008; } state.drag = { x: event.clientX, y: event.clientY, shift: state.drag.shift }; draw(); }); canvas.addEventListener('pointerup', () => { state.drag = null; }); canvas.addEventListener('wheel', event => { event.preventDefault(); state.scale *= event.deltaY < 0 ? 1.08 : .92; draw(); }, { passive: false }); window.addEventListener('resize', draw);
Promise.all([fetch('data/research/sci-002/sci-002-integration.json').then(response => response.json()), fetch('data/research/sci-002/sci-002-point-cloud-fixture.json').then(response => response.json())]).then(([handoff, fixture]) => { state.handoff = { ...handoff, aoi_lineage: { resident_versions: [{ id: 'phase3-land-exposure', area_m2: 629684.9141028867, meaning: 'land exposure geometry only' }, { id: 'phase3-primary-land-water', area_m2: 2446638.9018347287, meaning: 'bounded research geometry; not a flood mask' }, { id: 'phase3-computational-domain', area_m2: 113581003.39302531, meaning: 'computational envelope' }] } }; state.fixture = fixture; renderMetadata(); draw(); }).catch(error => { $('#pointCloudReadout').textContent = `Review handoff unavailable: ${error.message}`; });

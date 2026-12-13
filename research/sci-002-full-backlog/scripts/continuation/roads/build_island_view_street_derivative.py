from __future__ import annotations

import ast
import csv
import hashlib
import json
import math
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter


ROOT = Path('/tmp/sacocast-terrain/extracted/research/coastal-terrain-and-flood-modeling')
OUT = Path('/tmp/sacocast-road-derivative')
OUT.mkdir(parents=True, exist_ok=True)

ROAD = [
    [388088.541, 4813505.286],
    [388112.764, 4813500.33],
    [388123.46, 4813497.981],
    [388136.92, 4813494.942],
    [388148.692, 4813494.808],
    [388171.57, 4813492.931],
    [388200.685, 4813489.915],
]
ARCHIVE_SHA256 = '7d30e329530339e22e6190bb7375610d576a3b8dda87785f2880af7eca1f760c'
PROFILE_CSV = ROOT / 'processed/roads/road-profiles-pilot01-native-1m.csv'
ALIGNMENT_GEOJSON = ROOT / 'original/roads/maine-e911-saco-bay-roads.geojson'


def length(points):
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(points, points[1:]))


def project(point, points):
    x, y = point
    best = None
    running = 0.0
    for a, b in zip(points, points[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        seg_len = math.hypot(dx, dy)
        t = ((x - a[0]) * dx + (y - a[1]) * dy) / (seg_len * seg_len)
        t = max(0.0, min(1.0, t))
        px, py = a[0] + t * dx, a[1] + t * dy
        d = math.hypot(x - px, y - py)
        candidate = (d, running + t * seg_len, px, py)
        if best is None or candidate[0] < best[0]:
            best = candidate
        running += seg_len
    return best


def point_at(chainage, points):
    running = 0.0
    for a, b in zip(points, points[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        seg_len = math.hypot(dx, dy)
        if running <= chainage <= running + seg_len:
            t = (chainage - running) / seg_len
            return [a[0] + t * dx, a[1] + t * dy]
        running += seg_len
    return list(points[-1])


with PROFILE_CSV.open(newline='') as f:
    row = next(r for r in csv.DictReader(f) if r['objectid'] == '103539')
profile = ast.literal_eval(row['profile'])
road_length = length(ROAD)

raster_cell = [388091.5, 4813504.5]
published = [388197.71476400265, 4813490.222684416]
raster_projection = project(raster_cell, ROAD)
published_projection = project(published, ROAD)
raster_sample = point_at(profile[3]['distance_m'], ROAD)
published_sample = point_at(profile[111]['distance_m'], ROAD)

assert abs(road_length - float(row['length_m_inside_primary_aoi'])) < 1e-6
assert abs(raster_projection[1] - profile[3]['distance_m']) < 0.1
assert abs(published_projection[1] - profile[111]['distance_m']) < 1e-6
assert math.hypot(raster_sample[0] - published_sample[0], raster_sample[1] - published_sample[1]) > 100

derivative = {
    'schema_version': 1,
    'status': 'identity_resolved_derivative_selection_gate_open',
    'road': {
        'name': 'Island View Street',
        'objectid': 103539,
        'town': 'Saco',
        'crs': 'EPSG:26919',
        'vertical_reference': 'NAVD88 with project Geoid18 context; no datum conversion',
        'direction_a_start_northwest': ROAD[0],
        'direction_b_end_southeast': ROAD[-1],
        'alignment_length_m': road_length,
        'alignment_source': 'Maine E911_NG_ROADS FeatureServer object 103539',
        'alignment_source_url': 'https://services1.arcgis.com/RbMX0mRVOFNTdLzd/arcgis/rest/services/Maine_E911_Roads_Feature/FeatureServer/0/query?where=OBJECTID%3D103539%20AND%20ST_FULLNAME%3D%27Island%20View%20Street%27&outFields=OBJECTID%2CST_FULLNAME%2CTOWN&returnGeometry=true&outSR=26919&f=geojson',
        'alignment_vertex_count': len(ROAD),
    },
    'selection_method': {
        'profile_sample_rule': 'native 1 m raster value sampled at points along the E911 LineString; profile chainage measured from northwest endpoint',
        'selection_rule': 'minimum valid land-candidate centerline sample; no pavement, curb, driveway, closure or survey inference',
        'source_precedence': ['USGS 2020', 'NOAA 2022-2023'],
        'source_code_for_both_verified_locations': 2,
        'source_name_for_both_verified_locations': 'NOAA_2022_2023',
        'native_raster_resolution_m': 1,
        'archive_sha256': ARCHIVE_SHA256,
        'native_terrain_tif_sha256': 'e3b6d60dc67304510c053083a0f67dd85a5fd59676fccaabf63eb4560b9e8725',
        'native_source_code_tif_sha256': 'b3c228a4da22498a0ec40fb43e0a9cb0d8a57245c38ad725b48630cb36e42faf',
        'raw_raster_crosscheck': {
            'cell_center_388091_5_4813504_5_m_navd88': 3.53999996185303,
            'nearest_cell_388197_5_4813490_5_m_navd88': 3.71000003814697,
            'tool': 'GDAL gdallocationinfo -geoloc against native terrain GeoTIFF',
            'status': 'passed',
        },
        'archive_not_redistributed': True,
    },
    'verified_measurements': [
        {
            'id': 'native-raster-minimum',
            'elevation_m_navd88': float(profile[3]['elevation_m_navd88']),
            'elevation_ft_navd88': float(profile[3]['elevation_m_navd88']) * 3.280839895013123,
            'profile_chainage_from_northwest_m': float(profile[3]['distance_m']),
            'chainage_from_southeast_m': road_length - float(profile[3]['distance_m']),
            'profile_sample_coordinate_epsg26919': raster_sample,
            'source_raster_cell_center_epsg26919': raster_cell,
            'sample_to_cell_center_offset_m': raster_projection[0],
            'nearest_alignment_projection_chainage_m': raster_projection[1],
            'nearest_alignment_projection_epsg26919': [raster_projection[2], raster_projection[3]],
            'interpretation': 'independent native-raster centerline minimum; cell center is 0.177 m from the alignment, within the 1 m sampling geometry',
        },
        {
            'id': 'published-low-point-derivative',
            'elevation_m_navd88': float(profile[111]['elevation_m_navd88']),
            'elevation_ft_navd88': float(profile[111]['elevation_m_navd88']) * 3.280839895013123,
            'profile_chainage_from_northwest_m': float(profile[111]['distance_m']),
            'chainage_from_southeast_m': road_length - float(profile[111]['distance_m']),
            'profile_sample_coordinate_epsg26919': published_sample,
            'published_low_point_coordinate_epsg26919': published,
            'nearest_alignment_projection_chainage_m': published_projection[1],
            'nearest_alignment_projection_epsg26919': [published_projection[2], published_projection[3]],
            'sample_to_alignment_offset_m': published_projection[0],
            'interpretation': 'published low-point derivative; exact E911 centerline location near southeast endpoint',
        },
    ],
    'identity_reconciliation': {
        'published_ledger_chainage_from_its_original_unspecified_direction_m': 2.986129866523754,
        'same_point_chainage_from_northwest_m': published_projection[1],
        'same_point_chainage_from_southeast_m': road_length - published_projection[1],
        'raster_minimum_to_published_point_distance_m': math.hypot(raster_cell[0] - published[0], raster_cell[1] - published[1]),
        'elevation_difference_m': float(profile[3]['elevation_m_navd88']) - float(profile[111]['elevation_m_navd88']),
        'finding': 'the 3.54 m native-raster minimum and 3.71 m published derivative are different end-adjacent samples on the same E911 road feature; the apparent chainage conflict is a direction reversal plus distinct raster sample locations, not a duplicate Island View Street road',
        'pavement_gate': 'open',
        'why_pavement_gate_remains_open': 'the source product is bare-earth terrain and contains no classified LiDAR point cloud or pavement-specific orthophotography extraction',
    },
    'profile_summary': {
        'sample_count': len(profile),
        'valid_sample_count': int(row['valid_sample_count']),
        'minimum_m_navd88': float(row['minimum_elevation_m_navd88']),
        'maximum_m_navd88': float(row['maximum_elevation_m_navd88']),
        'mean_m_navd88': float(row['mean_elevation_m_navd88']),
        'range_m': float(row['elevation_range_m']),
    },
}

(OUT / 'island-view-street-derivative-identity.json').write_text(json.dumps(derivative, indent=2) + '\n')

with (OUT / 'island-view-street-longitudinal-profile.csv').open('w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['chainage_from_northwest_m', 'elevation_m_navd88', 'elevation_ft_navd88', 'sample_x_epsg26919', 'sample_y_epsg26919', 'sample_role'])
    for i, p in enumerate(profile):
        role = 'native_raster_minimum' if i == 3 else 'published_low_point_derivative' if i == 111 else 'profile_sample'
        xy = point_at(float(p['distance_m']), ROAD)
        w.writerow([f"{float(p['distance_m']):.9f}", f"{float(p['elevation_m_navd88']):.9f}", f"{float(p['elevation_m_navd88']) * 3.280839895013123:.9f}", f"{xy[0]:.9f}", f"{xy[1]:.9f}", role])

fig, ax = plt.subplots(figsize=(9, 6), dpi=180)
xs, ys = zip(*ROAD)
ax.plot(xs, ys, color='#1f4e79', linewidth=2.6, label='E911 alignment')
ax.scatter(*raster_sample, s=58, color='#d95f02', marker='o', zorder=4, label='3.54 m raster minimum')
ax.scatter(*raster_cell, s=52, color='#d95f02', marker='x', zorder=4, label='raster cell center')
ax.scatter(*published, s=58, color='#7b3294', marker='s', zorder=4, label='3.71 m published derivative')
ax.scatter([ROAD[0][0], ROAD[-1][0]], [ROAD[0][1], ROAD[-1][1]], color='black', s=18, zorder=3)
ax.annotate('NW endpoint\nchainage 0 m', ROAD[0], xytext=(-62, 28), textcoords='offset points', fontsize=8)
ax.annotate('SE endpoint\nchainage 113.473 m', ROAD[-1], xytext=(-118, -32), textcoords='offset points', fontsize=8)
ax.annotate('3.54 m\ncell center\n(388091.5, 4813504.5)', raster_cell, xytext=(22, 10), textcoords='offset points', fontsize=8, color='#a63603')
ax.annotate('3.71 m published\n(388197.715, 4813490.223)', published, xytext=(-148, 18), textcoords='offset points', fontsize=8, color='#542788')
ax.set_title('Island View Street: verified derivative locations\nEPSG:26919, Saco, Maine')
ax.set_xlabel('Easting (m, EPSG:26919)')
ax.set_ylabel('Northing (m, EPSG:26919)')
ax.set_aspect('equal', adjustable='box')
ax.set_xlim(min(xs) - 8, max(xs) + 8)
ax.set_ylim(min(ys) - 8, max(ys) + 8)
ax.xaxis.set_major_formatter(FuncFormatter(lambda value, _: f'{value:.0f}'))
ax.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f'{value:.0f}'))
ax.grid(alpha=0.25)
ax.legend(loc='best', fontsize=8)
fig.tight_layout()
fig.savefig(OUT / 'island-view-street-verified-locations-map.png', bbox_inches='tight')
plt.close(fig)

chain = [float(p['distance_m']) for p in profile]
elev = [float(p['elevation_m_navd88']) for p in profile]
fig, ax = plt.subplots(figsize=(10, 5), dpi=180)
ax.plot(chain, elev, color='#1f4e79', linewidth=2.0, label='native 1 m centerline profile')
ax.scatter(profile[3]['distance_m'], profile[3]['elevation_m_navd88'], color='#d95f02', s=52, zorder=4, label='native raster minimum: 3.54 m')
ax.scatter(profile[111]['distance_m'], profile[111]['elevation_m_navd88'], color='#7b3294', s=52, marker='s', zorder=4, label='published derivative: 3.71 m')
ax.axvline(profile[3]['distance_m'], color='#d95f02', alpha=0.25)
ax.axvline(profile[111]['distance_m'], color='#7b3294', alpha=0.25)
ax.annotate('3.54 m\nchainage 2.986 m from NW', (profile[3]['distance_m'], profile[3]['elevation_m_navd88']), xytext=(12, -28), textcoords='offset points', fontsize=8, color='#a63603')
ax.annotate('3.71 m\nchainage 110.487 m from NW\n2.986 m from SE', (profile[111]['distance_m'], profile[111]['elevation_m_navd88']), xytext=(-138, 14), textcoords='offset points', fontsize=8, color='#542788')
ax.set_title('Island View Street longitudinal terrain profile\nNative 1 m source-preserving samples, NAVD88')
ax.set_xlabel('Chainage from northwest endpoint (m)')
ax.set_ylabel('Elevation (m NAVD88)')
ax.grid(alpha=0.25)
ax.legend(loc='best', fontsize=8)
fig.tight_layout()
fig.savefig(OUT / 'island-view-street-longitudinal-profile.png', bbox_inches='tight')
plt.close(fig)

for p in sorted(OUT.iterdir()):
    if p.is_file():
        print(p.name, p.stat().st_size, hashlib.sha256(p.read_bytes()).hexdigest())

import csv
import json
from pathlib import Path


OUT = Path('/tmp/sacocast-road-derivative')

with (OUT / 'island-view-street-derivative-identity.json').open() as f:
    d = json.load(f)
assert d['road']['objectid'] == 103539
assert d['road']['crs'] == 'EPSG:26919'
assert abs(d['road']['alignment_length_m'] - 113.47293492850879) < 1e-6
assert d['selection_method']['archive_sha256'] == '7d30e329530339e22e6190bb7375610d576a3b8dda87785f2880af7eca1f760c'
assert d['selection_method']['raw_raster_crosscheck']['status'] == 'passed'
assert abs(d['selection_method']['raw_raster_crosscheck']['cell_center_388091_5_4813504_5_m_navd88'] - 3.53999996185303) < 1e-8
assert abs(d['selection_method']['raw_raster_crosscheck']['nearest_cell_388197_5_4813490_5_m_navd88'] - 3.71000003814697) < 1e-8
assert len(d['verified_measurements']) == 2
r, p = d['verified_measurements']
assert abs(r['elevation_m_navd88'] - 3.5399999618530273) < 1e-7
assert abs(p['elevation_m_navd88'] - 3.7100000381469727) < 1e-7
assert abs(r['profile_chainage_from_northwest_m'] - 2.986129866539705) < 1e-9
assert abs(p['chainage_from_southeast_m'] - 2.986129866539705) < 1e-9
assert r['sample_to_cell_center_offset_m'] < 0.18
assert p['sample_to_alignment_offset_m'] < 1e-9
assert d['identity_reconciliation']['raster_minimum_to_published_point_distance_m'] > 107

with (OUT / 'island-view-street-longitudinal-profile.csv').open(newline='') as f:
    rows = list(csv.DictReader(f))
assert len(rows) == 115
assert rows[3]['sample_role'] == 'native_raster_minimum'
assert rows[111]['sample_role'] == 'published_low_point_derivative'
assert Path(OUT / 'island-view-street-verified-locations-map.png').stat().st_size > 50000
assert Path(OUT / 'island-view-street-longitudinal-profile.png').stat().st_size > 50000
print('derivative identity tests passed:', len(rows), 'profile samples')

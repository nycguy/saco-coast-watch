# Data quality and profiling report

## Actual profiling

The acquired UNE CSV subset contains 14 CSV files and 3,042 rows. All timestamps parsed successfully for the profiled files, retained their UTC offsets, and had no duplicate timestamps in the acquired subset.

Observed intervals:

- Spotter wave files: 15 minutes, 96 rows per complete day.
- Ram Island weather: 5 minutes, 288 rows per complete day.
- Marsh: 3 minutes in the acquired December 10 file, 576 rows.
- BlueSonde files: approximately 15 minutes, 95 or 96 rows in the acquired day.
- Ram Island radar monthly files: approximately hourly, 1,603 rows across the five acquired monthly files.

The two Spotter wave files include variable-level QC columns. Camp Ellis December 10 had QC counts across its QC fields of 809 good, 480 not checked, 339 missing, two suspect, and two bad. Biddeford Pool December 10 had 664 good, 480 not checked, and 200 missing. The existence of a QC flag does not mean that an unflagged historical value is good.

The BlueSonde sample exposes temperature, conductivity, actual conductivity, dissolved oxygen, oxygen saturation, salinity, TDS, turbidity, coordinates, and either chlorophyll or tryptophan, depending on station. These measurements are environmental observations, not bacterial testing or a swimming-safety determination.

## USGS Camp Ellis

The complete paginated acquisition contains 932,419 features from April 21, 2016 through December 11, 2026 in the acquired API response. The median interval is six minutes. Annual maximum gaps in the acquired chunks range from 6 minutes to 126 minutes, with a larger 612-minute gap in 2024. All reported features were approved in the inspected profile, with statistic ID `00011`, parameter `00065`, and unit `ft`.

The API data use a native gage-height reference. The station site altitude being reported in NAVD88 must not be treated as the gage-height measurement datum. Preserve native values until a documented datum relationship is obtained.

## NDBC 44007

The January 2024 NCEI file includes 4,464 ten-minute meteorological records, 1,485 wave records, 47 frequency bins, and directional and non-directional spectral variables. The January 8-16 window contains 383 wave records. The file includes automated QC and release variables and global station metadata.

## Qualification rules

Raw values, timestamps, offsets, native units, QC flags, qualifiers, and source hashes are retained. Derived or corrected values must be written to a separate qualified dataset with the correction rule and source reference. Daily and monthly UNE files must not be counted as independent observations.

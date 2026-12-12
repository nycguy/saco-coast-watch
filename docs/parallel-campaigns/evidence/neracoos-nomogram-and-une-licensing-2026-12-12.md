# NERACOOS nomogram and UNE acquisition evidence

Captured 2026-12-12 for LIVE-001. This record cites the public source pages and
does not reproduce copyrighted source documents.

## UNE Spotter data terms and acquisition path

The ERDDAP metadata for `UNE_SPOT_32787C` (Camp Ellis) and
`UNE_SPOT_32905C` (Biddeford Pool) contains the same dataset-specific license
language: the data may be used and redistributed for free, but are not intended
for legal use and are provided without warranties or liability for accuracy,
completeness or usefulness. The language is retained verbatim in the durable
metadata archive. It is not generalized to other UNE research data.

Evidence:

- [Camp Ellis ERDDAP metadata](https://data.neracoos.org/erddap/metadata/iso19115/xml/UNE_SPOT_32787C_iso19115.xml)
- [Biddeford Pool ERDDAP metadata](https://data.neracoos.org/erddap/metadata/iso19115/xml/UNE_SPOT_32905C_iso19115.xml)
- [Camp Ellis table service](https://data.neracoos.org/erddap/tabledap/UNE_SPOT_32787C)
- [Biddeford Pool table service](https://data.neracoos.org/erddap/tabledap/UNE_SPOT_32905C)
- [UNE Marine Monitoring Network](https://ekelting.github.io/UNE-Marine-Monitoring-Network/)

The UNE dashboard identifies the Box share as its complete raw archive and
links it as `https://une.app.box.com/s/6gm2pq078kwrdsxzy94zenltzu4gppmy`.
The public Box page returned no extractable content in the qualification run,
so Box contents and any additional restrictions were not treated as verified.
By contrast, ERDDAP returned actual current observations for both Spotters,
supports constrained TableDAP queries and provides dataset-specific metadata,
provenance and licensing. ERDDAP is therefore the preferable zero-cost,
machine-readable operational acquisition path for these two datasets, subject
to honoring their metadata license, attribution and disclaimer. Box remains a
useful archival/research path; it is not silently replaced or assumed to have
the same redistribution terms. UNE-001 should confirm any use outside this
read-only, attribution-preserving operational acquisition.

## Coastal flooding nomogram qualification

The original authoritative publication is:

- Cannon, J. W., Bogden, P. S., Morse, R. R., Ogilvie, I. S., & Shyka, T.
  (2009), *The development of a coastal flood nomogram for southwest coastal
  Maine and the seacoast of New Hampshire*, NOAA Eastern Region Technical
  Attachment 2009-01. [NOAA repository record](https://repository.library.noaa.gov/view/noaa/6631)
  and [public-domain PDF](https://repository.library.noaa.gov/view/noaa/6631/noaa_6631_DS1.pdf).
  The repository records public-domain rights and SHA-256
  `73fb40149e49de2825157a158098675e735a9d0b60c2d89cfa517ca64a572610`.
- Bogden et al. (2008), “Forecasting storm damage on the Maine coast,” *The
  Journal of Ocean Technology*, Vol. 3 No. 3. The accessible article is marked
  “NOT FOR REPRODUCTION”; it is cited, not redistributed here.

The published method is a semi-empirical visualization: forecast Portland
Harbor water levels from ADCIRC/East Atlantic Water Level Forecast are plotted
against near-shore Wave Watch III wave heights. A red coastal-flood benchmark
uses Portland's 12.0-ft flood stage. Minor/moderate/severe categories are
described at 12.0, 12.5 and 13.0 ft, respectively, with an internal unit/text
inconsistency in the publication (12.0 ft is also printed as 3.66 m in the
category sentence and 3.77 m elsewhere). The yellow splash-over benchmark is a
best-fit relationship from NCDC Storm Data and a local archive of ten surveyed
storms from 1991–2007; the publication reports splash-over with waves as low as
5.0 ft and an associated Portland tide of 11.91 ft. It also describes wave
setup as roughly 10–15% of shoaling breaker height.

The record is not independently reproducible from the publication alone:
exact regression coefficients, machine-readable calibration rows and the
digitized yellow-line data are not supplied in the accessible text. The source
explicitly excludes freshwater-runoff outliers, says the 12-ft benchmark does
not correlate with the rocky shoreline northeast of Portland, uses local sandy
southwest Maine/New Hampshire geography, and calls for additional ADCIRC
verification. Beach-erosion shading is described as a placeholder rather than
a quantified model. Therefore LIVE-001 does not implement the nomogram,
coefficients or unsupported operational warnings. These findings are handed
to SCI-001 and FCST-001 for any future independent validation and to UNE-001
for source coordination.

The legacy [NERACOOS nomogram URL](https://p5.neracoos.org/products/nomogram/)
redirected to the 2026 temporary-offline security notice during this run. The
notice states that core ERDDAP services remain available; this is a product
availability observation, not a scientific validation of the nomogram.

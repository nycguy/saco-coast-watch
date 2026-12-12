# Data Classification and Destination Rules

## CLASS A: authoritative government source data

Government data with established reuse rights and source terms. Store originals privately in Drive until the exact source license and redistribution terms are recorded. Publish only approved compact products with attribution and source links.

## CLASS B: public research data with unresolved redistribution terms

Accessible data for which redistribution or derived-product terms are not yet resolved. Store privately. Do not commit raw files or derived copies to the public repository.

## CLASS C: derived research outputs

Scientific products generated from source data, including terrain, bathymetry, connectivity, road profiles, event catalogs, and model inputs. Store privately until methods, source rights, uncertainty, and publication status are reviewed. The Phase III portable package is CLASS C.

## CLASS D: compact approved application products

Small versioned products explicitly approved for public application use. Commit only the approved file, manifest, provenance, quality state, limitations, and checksum. Never include private Drive credentials.

## CLASS E: private or sensitive information

User-specific records, private location information, credentials, account data, and restricted research data. Store only in authorized private systems. Never commit, publish, or expose through SacoCast.

## Enforcement

The registry field `redistribution_status` must be explicit. `private_only`, `review_required`, and `approved_public` are not interchangeable. A missing value is a validation failure.


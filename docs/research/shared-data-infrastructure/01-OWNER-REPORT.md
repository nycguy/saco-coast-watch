# SacoCast Shared Data Infrastructure Owner Report

Date: 2026-12-12 UTC
Branch: `research/shared-data-infrastructure`
Status: compact private Drive transfer qualified; larger archive and UNE recovery remain limited.

## Executive result

The nine UNE Phase II packages were not recoverable as bytes from the accessible repository, ChatGPT Library, Google Drive search, or the current workspace. Their names, expected SHA-256 values, and reported contents remain preserved as handoff metadata only. No package is marked recovered or checksum-verified.

A private Google Drive repository named `SacoCast Research Data` was created without activating billing or a paid service. Codex independently retrieved the real Saco Pilot 01 Phase III portable package twice through the authenticated Google Drive connector, verified both copies byte-for-byte by SHA-256, safely extracted them, and reproduced the deterministic qualification output.

## Actual findings

- Current `main`: `bd2402c5986ec912743436f06ba32ed026f49992`.
- Current UNE branch: `63ad7ddd8e93f5fdb74df9c8be9ba615fdcef279`.
- Current terrain branch: `5980fc9b71f27ccbc3445e0ad05302d09c27b6d4`.
- Current Campaign IV branch: `4175725806493806644e5b38c4150eb18bbc7f89`.
- The nine UNE package files are absent from the repository and were not returned by exact-title Library or Drive searches.
- The phase reports claiming Library storage do not include retrievable Library file IDs for the nine packages.
- Existing local scratch copies include terrain and Phase III handoff ZIPs, including the package used for qualification. Scratch is not durable storage.

## Qualification artifact

Artifact: `research-handoff-saco-pilot-01-phase-iii-portable.zip`

- Drive file ID: `16kBUp0u7AgyLo9CyptLqqVLy3MHO6rrO`
- Private folder: `12_HANDOFF_PACKAGES`
- Size: 652,548 bytes on both independent Codex retrievals
- SHA-256 on both retrievals: `bd362bc94a23ea54f0ec58c54197f049021d10c4c8bcf07ff3c1c1a86ec12c36`
- ZIP test: passed on both retrievals
- Safe extraction: passed; 128 ZIP entries and 108 regular files
- Deterministic inspection on both retrievals: scenario summary schema 1, five static scenario records, 7,450,400 extracted bytes
- Embedded portable-package checksum review: partial by design; manifests reference omitted representative-data files and are not treated as a full archive validation

## Codex transfer qualification

The authenticated Google Drive connector supplied raw private file references to Codex. Metadata showed `shared=false` and a single owner permission for `mikewiley.nyc@gmail.com`; no sharing state changed. The workflow used metadata lookup, raw file fetch, private file-reference materialization, independent SHA-256, safe extraction, and deterministic processing.

Criterion J is now passed for this compact private artifact. The complete terrain archive and the restricted UNE packages remain outside this qualification. The materializer's documented 32 MiB per-file limit means future large transfers need a supported larger-file path or independently verified chunks.

The existing Campaign IV branch still provides compact bounded historical products, including the historical catalog, statistics, storm records, and Camp Ellis event samples. Those products are available for selective engineering work, but they do not substitute for the missing UNE packages or Package H.

## Protected scope

No production files, `main`, Campaign IV, terrain research branch, Workers, D1, subscriber records, notifications, schedules, or deployment artifacts were modified.

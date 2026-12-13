# SCI-002 Extension V

This directory contains the reproducible, research-only evidence package for
the four Extension V workstreams. It is intentionally separate from the
production application and engineering branches.

Run the focused tests from this directory:

```bash
python3 -m pytest tests/test_extension_v.py
```

The processors accept public source responses as inputs. Raw responses with
source-specific or unresolved redistribution rights are not included in the
public checkpoint. See `SCI-002-EXTENSION-V-REPORT.md` and
`results/source-manifest.json` for provenance, limitations and exact owner
dependencies.

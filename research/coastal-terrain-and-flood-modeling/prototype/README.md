# Research browser prototype

This is an isolated, non-production browser prototype backed by the actual
derived road profiles and static scenario summaries in this research package.
It deliberately does not present dynamic forecasts, property predictions,
road closures, or official warnings.

From the research package root, run:

```bash
python -m http.server 8765
```

Then open `http://127.0.0.1:8765/prototype/`. A static file URL is not
sufficient because the browser fetches the adjacent JSON products.

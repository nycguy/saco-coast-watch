# SacoCast UI/UX Pro Max prototype

This is an isolated release-candidate route.
It applies the approved UI/UX Pro Max direction without changing the production dashboard route.

Open it from a local static server at `/ui-prototype/`. The page reads the generated feeds at `../data/wind.json`, `../data/hazards.json`, and `../data/coastal-alerts.json`. NWS hourly wind and precipitation guidance, NDBC 44007 measured wave observations, and official NWS alerts remain distinct. Unavailable or stale feeds are explicitly labeled and are never presented as safe conditions.

The visual system uses the approved atmospheric glass treatment, Fira Code/Fira Sans pairing, cyan/amber status semantics, condition-specific SVG weather graphics, source-backed wind visualization, measured-wave marker, user-controlled ambient motion, `prefers-reduced-motion`, skip navigation, focus-visible controls, and source links.

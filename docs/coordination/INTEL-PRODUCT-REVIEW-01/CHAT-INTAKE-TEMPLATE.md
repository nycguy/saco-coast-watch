# Local Impact Evidence | Chat intake template

Purpose: allow Mike to report a local storm observation in ordinary chat. The assistant extracts the structured record, asks only for missing required information, joins available SacoCast captures and prepares a private evidence record.

No reporting UI is required for the initial phase.

## What Mike can send

A natural-language message is sufficient. Include as much as is known:

“Eastern Ave corner, splashover started about 1:20 PM ET when the tide was around 13.1 ft. It was intermittent wave water over the edge, no sand. I have a video.”

The assistant must not require the owner to know the schema or source IDs.

## Required intake fields

The assistant should obtain, directly or through follow-up:

1. location name;
2. exact coordinates or confirmation of an existing named point;
3. phenomenon:
   - splashover;
   - overwash;
   - roadway flooding;
   - standing water;
   - erosion/debris;
4. onset time, with Eastern time if possible;
5. whether the observation was direct or reported by someone else;
6. a concise description of what was observed.

## Strongly preferred fields

Ask for these only if they are not already available from the message:

- peak time and description;
- recovery time and description;
- photo or video availability;
- whether sand, debris or sediment moved inland;
- whether water remained on the road or land;
- whether the impact was intermittent or sustained;
- approximate spatial extent;
- whether the point remained accessible;
- any visible direction of flow or wave approach.

Do not ask the owner to repeat conditions that SacoCast can join from captured data.

## Assistant workflow

1. Parse the message into a draft private record.
2. Match the location to a named observation point.
3. Ask for only missing required fields.
4. Distinguish splashover from overwash using the observed mechanism:
   - transient water or spray crossing an edge: splashover;
   - water and/or sediment moving inland over a beach, dune or berm: overwash.
5. If the phenomenon remains unclear, ask the owner to choose the closest observed category. Do not store an unclassified public event.
6. Store exact onset, peak and recovery times when provided. Do not infer them from a general storm time.
7. Join captured Camp Ellis, Portland 8418150, NDBC 44007, NWS and camera data for the relevant time.
8. Mark each source captured, unavailable, stale, malformed or not applicable.
9. Preserve the source-native value, units, datum and timestamp.
10. Set evidence maturity to reported unless corroboration or repeated evidence supports a higher state.
11. Prepare a private review summary for Mike.
12. Do not publish raw reports or show Local Impact Evidence in the UI until real structured evidence exists and a reviewed compact product is available.

## Follow-up question order

Ask in this order, stopping as soon as the required record is complete:

1. “What exact location should I attach this to?”
2. “What did you observe: splashover, overwash, roadway flooding, standing water or erosion/debris?”
3. “When did it first begin, in Eastern Time?”
4. “Did you observe it directly, or did someone report it to you?”
5. “What exactly happened at the location?”

Then ask only the most useful missing context question.

## First-rule handling

The initial rule uses only Camp Ellis and Portland tide or water-level context, preserving both values and their native references. A single well-documented onset may create a preliminary documented precedent.

The assistant must not:

- add wind or wave modifiers to the first rule;
- convert one source into the other without qualification;
- claim the threshold is universal;
- extrapolate beyond the named location and provisional radius;
- generate a current or future impact statement when the source match is inadequate.

## Future derived output

When current or forecast conditions resemble a documented onset, the public product may use this pattern:

“[Phenomenon] may begin near [time window] at [location]. This is based on [number] documented onset observation(s) with comparable [source-native conditions]. The relationship is [maturity]. [Relevant limitation].”

The output is a conditional analogue assessment, not a guarantee.

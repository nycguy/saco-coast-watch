#!/usr/bin/env python3
"""Build the fixed-window Saco Coast Watch Coastal Briefing from durable history."""
from __future__ import annotations
import argparse, datetime as dt, json, re, urllib.request
from pathlib import Path
import history_core as hc
import capture_history as ch

PUBLISHED_HISTORY="https://nycguy.github.io/saco-coast-watch/data/coastal-history.json"

def _load_json(path):
    try: return json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception: return {}
def _fetch_json(url):
    try:
        req=urllib.request.Request(url,headers={"User-Agent":ch.UA,"Accept":"application/json"})
        with urllib.request.urlopen(req,timeout=12) as r: return json.load(r)
    except Exception: return {}
def _legacy_snapshot(r):
    ft=r.get("model_peak_ft")
    return {"snapshot_at":r.get("generated_at"),"snapshot_kind":"reconstructed_dashboard_snapshot" if r.get("source")=="reconstructed_dashboard_snapshot" else "realtime","provenance":{"forecast":r.get("source")},"water":{"forecast_peak_72h_ft":ft,"forecast_peak_72h_time":r.get("model_peak_time"),"forecast_peak_24h_ft":r.get("next24_peak_ft"),"forecast_peak_24h_time":r.get("next24_peak_time"),"threshold_margins_ft":hc.threshold_margins(ft)},"alerts":[{"event":e} for e in r.get("alerts") or []]}
def normalize_history(doc,now=None):
    now=now or ch.now_utc()
    if doc.get("schema_version")==2 and isinstance(doc.get("snapshots"),list): return doc
    snaps=[_legacy_snapshot(r) for r in doc.get("forecast_snapshots") or doc.get("history") or []]
    return {"schema_version":2,"generated_at":doc.get("generated_at") or hc.iso(now),"window_basis":"Fixed rolling windows; never based on a visitor's last app visit.","station":ch.STATION,"thresholds_ft_mllw":hc.THRESHOLDS_FT_MLLW,"retention":{"detailed_snapshots_days":30,"older_history":"daily_rollups"},"snapshots":snaps,"daily_rollups":[],"alert_events":[],"event_events":[],"local_events":[],"backfill":{"water_observed_daily_peaks":doc.get("observed_daily_peaks") or []},"provenance_notes":{}}
def load_history(path=None,now=None):
    doc=_load_json(path) if path else {}
    if not doc: doc=_fetch_json(PUBLISHED_HISTORY)
    hist=normalize_history(doc,now)
    if not hist.get("snapshots"): hist["snapshots"]=ch.seed_snapshots()
    return hist
def fmt_ft(v): return f"{v:.2f}" if v is not None else "—"
def fmt_time(v):
    t=hc.parse_iso(v)
    if not t: return "time unavailable"
    try:
        from zoneinfo import ZoneInfo
        z=t.astimezone(ZoneInfo("America/New_York")); return z.strftime("%a, %b %-d at %-I:%M %p ET")
    except Exception: return t.strftime("%a, %b %d at %I:%M %p UTC")
def _baseline_name(row):
    source=((row.get("provenance") or {}).get("forecast") or row.get("source") or "stored forecast snapshot").lower()
    if "archived gomofs" in source or "archive" in source: return "archived NOAA GoMOFS model cycle"
    if "reconstructed" in source: return "reconstructed SacoCast dashboard snapshot"
    if "live_noaa" in source or "ofs" in source: return "captured NOAA OFS model snapshot"
    return "stored forecast snapshot"
def _recent(events,key,now,hours=24):
    cutoff=now-dt.timedelta(hours=hours); out=[]
    for e in events or []:
        t=hc.parse_iso(e.get(key))
        if t and t>=cutoff: out.append(e)
    return out
def compact_history_payload(current,hist,now):
    """Build the durable history asset separately from the browser briefing."""
    snaps=hc.merge_snapshots(hist.get("snapshots") or [],[current],now,30)
    merged={**hist,"generated_at":hc.iso(now),"snapshots":snaps}
    return ch.compact_history(merged,7)


def _event_state(snapshot):
    state=(snapshot or {}).get("event_state") or (((snapshot or {}).get("hazards") or {}).get("event_state") or {})
    if state: return state
    hazards=(snapshot or {}).get("hazards") or {}; modes=hazards.get("active_modes") or []
    return {"phase":"Approaching" if modes else "Routine","show_focus":bool(modes),"primary_display":modes[0].get("label") if modes else "Routine Coastal Conditions","impact":hazards.get("severity") or {"level":"green","label":"Routine","rank":0},"recent_impact":{"level":"green","label":"Routine","rank":0},"active_hazards":modes,"official_alerts":hazards.get("alerts") or [],"recent_impacts":[],"reasons":[]}

def _event_transition_text(current,baseline):
    now_state=_event_state(current); old_state=_event_state(baseline) if baseline else {}
    if not old_state: return ""
    pieces=[]
    phase_words={"Approaching":"approaching","Ongoing":"ongoing","Improving":"improving","Recent":"recently ended","Routine":"routine conditions"}
    if old_state.get("phase")!=now_state.get("phase"):
        old_phase=phase_words.get(old_state.get("phase"),str(old_state.get("phase") or "unknown"))
        new_phase=phase_words.get(now_state.get("phase"),str(now_state.get("phase") or "unknown"))
        pieces.append(f"coastal status shifted from {old_phase} to {new_phase}")
    old_impact=(old_state.get("impact") or {}).get("label"); new_impact=(now_state.get("impact") or {}).get("label")
    if old_impact and new_impact and old_impact!=new_impact: pieces.append(f"SacoCast's local impact rating moved from {old_impact} to {new_impact}")
    return ("Compared with coastal conditions around 24 hours ago, "+"; ".join(pieces)+".") if pieces else ""

def _forecast_change_text(change):
    """Describe meaningful forecast changes without turning model noise into a risk trend."""
    if not change: return "An authentic forecast snapshot close enough to 24 hours ago is not available yet; no forecast-change value is being inferred from later observations."
    previous=float(change["previous_peak_ft"]); current=float(change["current_peak_ft"]); delta=current-previous
    shift=change.get("time_shift_minutes")
    thresholds=hc.THRESHOLDS_FT_MLLW
    levels=[(name,float(value)) for name,value in thresholds.items()]
    crossed=[(name,value) for name,value in levels if min(previous,current)<value<=max(previous,current)]
    if crossed:
        threshold_name=(max(crossed,key=lambda item:item[1])[0] if current>previous else min(crossed,key=lambda item:item[1])[0])
        movement="crossed above" if current>previous else "fell below"
        text=f"The highest NOAA-predicted water level over the next 72 hours {movement} Portland's {threshold_name.title()} Flood threshold, changing from {previous:.2f} to {current:.2f} ft MLLW."
    elif abs(delta)<0.15:
        if shift is not None and abs(shift)>=60:
            text=f"The highest NOAA-predicted water level over the next 72 hours changed little, from {previous:.2f} to {current:.2f} ft MLLW, but its timing shifted about {abs(shift)/60:.1f} hours {'later' if shift>0 else 'earlier'}."
        else:
            text=f"The highest NOAA-predicted water level over the next 72 hours is essentially unchanged from {previous:.2f} to {current:.2f} ft MLLW; the difference is under 0.15 ft."
            if shift is not None: text+=" Peak timing shifted less than one hour."
    else:
        direction="increased" if delta>0 else "decreased"
        text=f"The highest NOAA-predicted water level over the next 72 hours {direction} by {abs(delta):.2f} ft compared with the forecast captured about 24 hours ago, from {previous:.2f} to {current:.2f} ft MLLW."
        if shift is not None and abs(shift)>=60: text+=f" Peak timing shifted about {abs(shift)/60:.1f} hours {'later' if shift>0 else 'earlier'}."
        margin_delta=(change.get("threshold_margin_delta_ft") or {}).get("minor")
        if margin_delta is not None and margin_delta!=0:
            text+=f" The margin to the 12.0 ft Minor Flood threshold {'grew' if margin_delta>0 else 'shrank'} by {abs(margin_delta):.2f} ft."
    return text

def _observed_marine_changes(current,baseline):
    """Compare same-station measured values only when both were fresh at capture time."""
    if not baseline: return []
    limits={"speed_mph":8.0,"gust_mph":10.0,"wave_height_ft":1.0,"dominant_period_sec":2.0,"pressure_mb":4.0}
    labels={"speed_mph":("sustained wind","mph"),"gust_mph":("wind gust","mph"),"wave_height_ft":("offshore significant wave height","ft"),"dominant_period_sec":("dominant wave period","seconds"),"pressure_mb":("barometric pressure","mb")}
    out=[]
    for station in ("44007","WEXM1"):
        cur=(((current.get("marine") or {}).get("stations") or {}).get(station) or {})
        old=(((baseline.get("marine") or {}).get("stations") or {}).get(station) or {})
        cur_snapshot=hc.parse_iso(current.get("snapshot_at")); old_snapshot=hc.parse_iso(baseline.get("snapshot_at") or baseline.get("generated_at"))
        if not cur_snapshot or not old_snapshot: continue
        station_label="NOAA/NDBC offshore buoy 44007" if station=="44007" else "NOAA/NDBC Wells station WEXM1"
        for field,limit in limits.items():
            current_at=hc.parse_iso(cur.get("wave_observed_at") or cur.get("observed_at")) if field in ("wave_height_ft","dominant_period_sec") else hc.parse_iso(cur.get("observed_at"))
            previous_at=hc.parse_iso(old.get("wave_observed_at") or old.get("observed_at")) if field in ("wave_height_ft","dominant_period_sec") else hc.parse_iso(old.get("observed_at"))
            if not current_at or not previous_at: continue
            if not (dt.timedelta(0)<=cur_snapshot-current_at<=dt.timedelta(hours=1) and dt.timedelta(0)<=old_snapshot-previous_at<=dt.timedelta(hours=1)): continue
            try: current_value=float(cur[field]); previous_value=float(old[field])
            except (KeyError,TypeError,ValueError): continue
            if abs(current_value-previous_value)<limit: continue
            label,unit=labels[field]; direction="rose" if current_value>previous_value else "fell"
            sentence=f"The latest {label} at {station_label} was {current_value:.1f} {unit}, {direction} from {previous_value:.1f} {unit} in the compatible snapshot nearest 24 hours earlier."
            if field=="wave_height_ft": sentence+=" This offshore buoy reading is not a local surf measurement."
            out.append({"station":station,"metric":field,"current":current_value,"previous":previous_value,"current_at":hc.iso(current_at),"previous_at":hc.iso(previous_at),"text":sentence})
    return out

def _recent_event(current):
    state=_event_state(current)
    if state.get("phase")!="Recent": return {"active":False,"summary":"","items":[],"impact":state.get("recent_impact") or {}}
    items=state.get("recent_impacts") or []
    def plain_label(label):
        return {
            "Portland water-level residual":"Portland water above the predicted tide",
            "Portland observed high water":"Portland observed high water",
            "Buoy 44007 significant wave height":"offshore wave height",
            "Buoy 44007 gust":"offshore wind gust",
        }.get(label,label)
    labels=[plain_label(item.get("label")) for item in items if item.get("label")]; detail=", ".join(labels[:3]) if labels else "notable coastal observations"
    return {"active":True,"summary":"Recent coastal event: "+detail+". Current and forward-looking conditions have returned to Routine.","items":items,"impact":state.get("recent_impact") or {}}

def _event_briefing(current,baseline,now):
    hazards=current.get("hazards") or {}; state=_event_state(current); modes=state.get("active_hazards") or []; codes=[mode.get("code") for mode in modes if mode.get("code")]
    if not state.get("show_focus"): return {"active":False,"title":"Coastal Briefing","modes":modes,"severity":state.get("impact") or {},"phase":state.get("phase"),"summary":"","change_text":_event_transition_text(current,baseline),"next24_text":"","next72_text":""}
    title=(state.get("primary_display") or "Event")+" Briefing"; impact=(state.get("impact") or {}).get("label") or "Elevated"; summary=f"{state.get('primary_display') or 'Weather event'}: {impact} · {state.get('phase') or 'Active'}."
    official=[a.get("event") for a in state.get("official_alerts") or [] if a.get("event")]
    if official: summary+=" Active NWS products: "+", ".join(list(dict.fromkeys(official))[:3])+"."
    next24=[]; next72=[]; winter=hazards.get("winter") or {}; rain=hazards.get("rain") or {}; wind=hazards.get("wind") or {}; cold=hazards.get("cold") or {}; tropical=hazards.get("tropical") or {}; surf=hazards.get("surf") or {}
    if "winter" in codes:
        if winter.get("snowfall_24h_in") is not None: next24.append(f"NWS grid snowfall guidance totals {winter['snowfall_24h_in']:.1f} in in the next 24 hours")
        if winter.get("snowfall_72h_in") is not None: next72.append(f"NWS grid snowfall guidance totals {winter['snowfall_72h_in']:.1f} in in the next 72 hours")
        if winter.get("precip_transition_24h"): next24.append("precipitation type: "+winter["precip_transition_24h"])
    if "heavy_rain" in codes or "flooding" in codes:
        if rain.get("qpf_24h_in") is not None: next24.append(f"NWS grid precipitation guidance totals {rain['qpf_24h_in']:.1f} in in the next 24 hours")
        if rain.get("qpf_72h_in") is not None: next72.append(f"NWS grid precipitation guidance totals {rain['qpf_72h_in']:.1f} in in the next 72 hours")
    if "high_wind" in codes or "winter" in codes or "tropical" in codes:
        if wind.get("max_gust_24h_mph") is not None: next24.append(f"peak NWS hourly gust guidance is {wind['max_gust_24h_mph']:.0f} mph")
        elif (wind.get("gust_guidance") or {}).get("status") in ("missing", "unavailable"):
            next24.append("NWS hourly land-forecast gust guidance is unavailable in the returned periods; buoy gust observations are separate")
        if wind.get("max_gust_72h_mph") is not None: next72.append(f"peak NWS hourly gust guidance is {wind['max_gust_72h_mph']:.0f} mph")
    if "high_surf" in codes and surf.get("max_surf_height_ft") is not None: next72.append(f"NWS Coastal York Surf Zone Forecast reaches about {surf['max_surf_height_ft']:.0f} ft surf")
    if "beach_hazard" in codes and surf.get("rip_current_risk"): next24.append(f"NWS Surf Zone Forecast lists {surf['rip_current_risk']} rip-current risk")
    if "extreme_cold" in codes and cold.get("min_temp_24h_f") is not None: next24.append(f"minimum NWS hourly temperature guidance is {cold['min_temp_24h_f']:.0f}°F")
    if "tropical" in codes and tropical.get("storms"):
        storm=tropical["storms"][0]; summary+=f" NHC is tracking {storm.get('label') or storm.get('name') or 'a tropical cyclone'}"
        if storm.get("min_forecast_track_distance_mi") is not None: summary+=f", with the nearest current NHC forecast-track point about {storm['min_forecast_track_distance_mi']:.0f} miles from Saco Bay."
        else: summary+="."
    changes=[]; previous=(baseline or {}).get("hazards") or {}
    def add_delta(label,current_value,previous_value,unit,minimum=.05):
        if current_value is None or previous_value is None: return
        delta=float(current_value)-float(previous_value)
        if abs(delta)<minimum: return
        changes.append(f"{label} {'increased' if delta>0 else 'decreased'} by {abs(delta):.1f} {unit}, from {float(previous_value):.1f} to {float(current_value):.1f} {unit}")
    add_delta("NWS 72-hour snowfall guidance",winter.get("snowfall_72h_in"),(previous.get("winter") or {}).get("snowfall_72h_in"),"in"); add_delta("NWS 72-hour precipitation guidance",rain.get("qpf_72h_in"),(previous.get("rain") or {}).get("qpf_72h_in"),"in"); add_delta("Peak NWS 72-hour gust guidance",wind.get("max_gust_72h_mph"),(previous.get("wind") or {}).get("max_gust_72h_mph"),"mph",1)
    transition=_event_transition_text(current,baseline); change_text=("Compared with forecast guidance captured around 24 hours earlier, "+"; ".join(changes)+".") if changes else transition
    if changes and transition: change_text+=" "+transition
    return {"active":True,"title":title,"modes":modes,"severity":state.get("impact") or {},"phase":state.get("phase"),"summary":summary,"change_text":change_text,"next24_text":(". ".join(next24)+".") if next24 else "No additional event-specific 24-hour metric is available.","next72_text":(". ".join(next72)+".") if next72 else "No additional event-specific 72-hour metric is available."}

def _active_coastal_warning(state):
    for alert in (state or {}).get("official_alerts") or []:
        event=str(alert.get("event") or "")
        if re.search(r"coastal flood|storm surge",event,re.I) and re.search(r"warning",event,re.I):
            return alert
    return None

def _portland_warning_caveat(water,event_state):
    alert=_active_coastal_warning(event_state)
    peak=water.get("forecast_peak_24h_ft")
    if not alert or peak is None or float(peak)>=hc.THRESHOLDS_FT_MLLW["minor"]:
        return ""
    return " An active NWS coastal flood warning remains authoritative even though this Portland NOAA OFS total-water value is below the 12.0 ft gauge threshold; local waves, geometry and forecast uncertainty are not represented by that comparison."

def _max_value(rows,path):
    vals=[]
    for row in rows:
        value=row
        for key in path:
            value=(value or {}).get(key) if isinstance(value,dict) else None
        try:
            if value is not None: vals.append(float(value))
        except Exception: pass
    return round(max(vals),2) if vals else None

def _surf_canonical_by_product(rows):
    """Use the latest parse of an identical NWS Surf Zone product as canonical.

    Raw history is preserved. This only prevents superseded parser output for
    the same official product ID from contaminating retrospectives.
    """
    products={}
    for row in rows or []:
        surf=((row.get("hazards") or {}).get("surf") or {})
        product_id=surf.get("product_id")
        value=surf.get("max_surf_height_ft")
        at=hc.parse_iso(row.get("snapshot_at"))
        if not product_id or value is None or not at:
            continue
        try: value=float(value)
        except Exception: continue
        item=products.setdefault(product_id,{"latest_at":at,"value":value,"values":set()})
        item["values"].add(round(value,3))
        if at>=item["latest_at"]:
            item["latest_at"]=at; item["value"]=value
    return products

def _surf_parse_conflict(row,canonical):
    surf=((row.get("hazards") or {}).get("surf") or {})
    product_id=surf.get("product_id")
    value=surf.get("max_surf_height_ft")
    item=(canonical or {}).get(product_id)
    if not item or len(item.get("values") or [])<2 or value is None:
        return False
    try: return abs(float(value)-float(item["value"]))>0.01
    except Exception: return False

def _trusted_event_rank(row,state,canonical):
    if not _surf_parse_conflict(row,canonical):
        return int((state.get("impact") or {}).get("rank",0) or 0)
    ranks=[]
    for mode in state.get("active_hazards") or []:
        if mode.get("code") in ("high_surf","coastal_impact"):
            continue
        try: ranks.append(int(mode.get("impact_rank",0) or 0))
        except Exception: pass
    return max(ranks or [0])

def _event_history(snaps,current,now):
    rows=hc.merge_snapshots(snaps or [],[current],now,30)
    rows=[row for row in rows if (row.get("event_state") or ((row.get("hazards") or {}).get("event_state")))]
    canonical_surf=_surf_canonical_by_product(rows)
    episodes=[]; active=[]; previous_at=None; active_identity=None
    def identity_key(row):
        identity=_event_state(row).get("event_identity") or {}
        return ("storm",str(identity["storm_id"])) if identity.get("storm_id") else None
    def finish(group):
        if not group: return
        states=[_event_state(row) for row in group]
        start=hc.parse_iso(group[0].get("snapshot_at")); end=hc.parse_iso(group[-1].get("snapshot_at"))
        names=[state.get("event_identity",{}).get("label") if state.get("event_identity") else state.get("primary_display") for state in states]
        names=[name for name in names if name and name!="Routine Coastal Conditions"]
        title=max(set(names),key=names.count) if names else "Coastal Event"
        ranks=[_trusted_event_rank(row,state,canonical_surf) for row,state in zip(group,states)]
        ranks += [int((state.get("recent_impact") or {}).get("rank",0) or 0) for state in states]
        rank=max(ranks or [0]); labels=["Routine","Elevated","Significant","High Impact"]
        alerts=[]
        for row,state in zip(group,states):
            alerts.extend(a.get("event") for a in state.get("official_alerts") or [] if a.get("event"))
            alerts.extend(a.get("event") for a in row.get("alerts") or [] if a.get("event"))
        buoy_rows=[(((row.get("marine") or {}).get("stations") or {}).get("44007") or {}) for row in group]
        trusted_surf_rows=[row.get("hazards") or {} for row in group if not _surf_parse_conflict(row,canonical_surf)]
        conflicts=[row for row in group if _surf_parse_conflict(row,canonical_surf)]
        data_quality=[]
        if conflicts:
            products=sorted({((row.get("hazards") or {}).get("surf") or {}).get("product_id") for row in conflicts if ((row.get("hazards") or {}).get("surf") or {}).get("product_id")})
            data_quality.append({
                "type":"superseded_surf_parse",
                "count":len(conflicts),
                "message":("One earlier surf value was corrected after the same NWS forecast was re-read. This summary uses the corrected value." if len(conflicts)==1 else f"{len(conflicts)} earlier surf values were corrected after the same NWS forecasts were re-read. This summary uses the corrected values."),
                "product_ids":products,
            })
        coverage=round((end-start).total_seconds()/3600,1) if start and end else None
        summary={
            "title":title,
            "started_at":hc.iso(start),
            "ended_at":hc.iso(end),
            "captured_coverage_hours":coverage,
            "duration_hours":coverage,
            "coverage_basis":"This is how much of the event SacoCast captured, not how long the storm itself lasted.",
            "phase":states[-1].get("phase"),
            "highest_impact":{"rank":rank,"label":labels[min(rank,3)]},
            "max_observed_water_ft":_max_value(group,("water","observed_24h_max_ft")),
            "max_residual_ft":_max_value(group,("water","residual_24h_max_ft")),
            "max_modeled_water_ft":_max_value(group,("water","forecast_peak_72h_ft")),
            "max_wave_ft":_max_value(buoy_rows,("max_24h_wave_height_ft",)),
            "max_gust_mph":_max_value(buoy_rows,("max_24h_gust_mph",)),
            "max_surf_ft":_max_value(trusted_surf_rows,("surf","max_surf_height_ft")),
            "official_products":list(dict.fromkeys(alerts)),
            "snapshot_count":len(group),
            "data_quality":data_quality,
        }
        episodes.append(summary)
    for row in rows:
        at=hc.parse_iso(row.get("snapshot_at")); state=_event_state(row); phase=state.get("phase") or "Routine"
        nonroutine=phase!="Routine"; row_identity=identity_key(row)
        identity_changed=bool(active and active_identity and row_identity and active_identity!=row_identity)
        if active and ((previous_at and at and at-previous_at>dt.timedelta(hours=12)) or identity_changed):
            finish(active); active=[]; active_identity=None
        if nonroutine:
            active.append(row)
            if row_identity: active_identity=row_identity
        elif active: finish(active); active=[]; active_identity=None
        previous_at=at or previous_at
    finish(active)
    episodes.sort(key=lambda item:hc.parse_iso(item.get("started_at")) or dt.datetime.min.replace(tzinfo=dt.timezone.utc),reverse=True)
    return episodes[:8]


def _coastal_impact_change(current,baseline):
    if not baseline: return None
    cur=((_event_state(current).get("coastal_impact") or {})); old=((_event_state(baseline).get("coastal_impact") or {}))
    cur_impact=cur.get("impact") or {}; old_impact=old.get("impact") or {}
    if cur_impact.get("score") is None or old_impact.get("score") is None: return None
    out={"score_delta":cur_impact["score"]-old_impact["score"],"current_score":cur_impact["score"],"previous_score":old_impact["score"],"current_label":cur_impact.get("label"),"previous_label":old_impact.get("label"),"drivers":[]}
    cp=cur.get("peak_window") or {}; op=old.get("peak_window") or {}
    for key,label,unit in (("modeled_total_ft","NOAA forecast water level","ft"),("surf_context_ft","NWS surf forecast","ft"),("onshore_component_mph","wind pushing toward shore","mph")):
        cv=cp.get(key); ov=op.get(key)
        if cv is None or ov is None: continue
        delta=float(cv)-float(ov)
        if abs(delta)<0.1: continue
        out["drivers"].append({"label":label,"delta":round(delta,2),"unit":unit,"current":cv,"previous":ov})
    return out

def _briefing_priorities(water,change,event_state,now):
    """Short source-backed watch list; never upgrades tide-only data to a flood forecast."""
    items=[]
    if change:
        delta=float(change.get("peak_delta_ft") or 0)
        margin_delta=(change.get("threshold_margin_delta_ft") or {}).get("minor")
        if abs(delta)>=0.15 or (margin_delta is not None and abs(float(margin_delta))>=0.15):
            direction="rose" if delta>0 else "fell" if delta<0 else "was nearly unchanged"
            text=f"The forecast peak {direction} by {abs(delta):.2f} ft compared with about 24 hours ago."
            if margin_delta is not None and abs(float(margin_delta))>=0.15:
                text+=f" The distance to the 12.0 ft Minor Flood threshold {'increased' if margin_delta>0 else 'decreased'} by {abs(float(margin_delta)):.2f} ft."
            previous=change.get("previous_peak_ft"); current=change.get("current_peak_ft")
            crossed=False
            if previous is not None and current is not None:
                crossed=any(min(float(previous),float(current))<level<=max(float(previous),float(current)) for level in hc.THRESHOLDS_FT_MLLW.values())
            priority=4 if crossed or abs(delta)>=0.5 or (margin_delta is not None and abs(float(margin_delta))>=0.5) else 2
            items.append({"kind":"forecast_change","title":"Forecast change","text":text,"priority":priority})
    impact=(event_state or {}).get("coastal_impact") or {}
    windows=[]
    for window in impact.get("windows") or []:
        at=hc.parse_iso(window.get("high_tide_at"))
        if not at or at<now or at>now+dt.timedelta(hours=72): continue
        score=((window.get("impact") or {}).get("score"))
        windows.append((float(score or 0),at,window))
    if windows:
        _score,at,window=max(windows,key=lambda item:(item[0],-item[1].timestamp()))
        impact_label=((window.get("impact") or {}).get("label") or "")
        level=window.get("modeled_total_ft")
        if level is None:
            tide=window.get("astronomical_ft")
            level_text=(f" The astronomical tide prediction is {float(tide):.2f} ft MLLW; it does not include storm surge." if tide is not None else " A compatible water-level estimate is unavailable.")
        impact=(window.get("impact") or {}); rank=int(impact.get("rank") or 0)
        consequential=rank>0 or (impact_label and impact_label.lower()!="routine")
        label=("Higher-impact high-water window"+(f" · {impact_label}" if impact_label else "") if consequential else "Next high tide")
        if level is not None:
            margin=12.0-float(level)
            level_text=f"NOAA total-water guidance is {float(level):.2f} ft MLLW, {abs(margin):.2f} ft {'below' if margin>=0 else 'above'} Portland's Minor Flood threshold."
        else:
            level_text=level_text.strip()
        items.append({"kind":"high_water","title":label,"text":f"Around {fmt_time(hc.iso(at))}, {level_text}","at":hc.iso(at),"priority":3 if consequential else 1})
    elif water.get("forecast_peak_72h_ft") is not None:
        at=hc.parse_iso(water.get("forecast_peak_72h_time"))
        if at and now<=at<=now+dt.timedelta(hours=72):
            peak=float(water["forecast_peak_72h_ft"]); margin=12.0-peak
            items.append({"kind":"high_water","title":"Upcoming NOAA water-level peak","text":f"NOAA total-water guidance peaks near {fmt_time(hc.iso(at))} at {peak:.2f} ft MLLW, {abs(margin):.2f} ft {'below' if margin>=0 else 'above'} the 12.0 ft Minor Flood threshold.","at":hc.iso(at),"priority":3 if peak>=hc.THRESHOLDS_FT_MLLW["minor"]-0.5 else 1})
    # Rank actual threshold crossings and notable forecast changes ahead of a routine tide.
    items.sort(key=lambda item:(item.get("priority",0),item.get("kind")=="high_water"),reverse=True)
    return items[:2]

def _forecast_evolution(snaps,current,now):
    rows=hc.merge_snapshots(snaps or [],[current],now,30)
    points=[]
    seen=set()
    for hours,label,tolerance in ((24,"24h ago",3.1),(12,"12h ago",2.1),(6,"6h ago",1.6)):
        row=hc.choose_baseline(rows,now-dt.timedelta(hours=hours),tolerance,compatible_with=current)
        if not row: continue
        at=row.get("snapshot_at") or row.get("generated_at")
        if not at or at in seen: continue
        seen.add(at); w=row.get("water") or {}; ft=w.get("forecast_peak_72h_ft")
        if ft is None: continue
        points.append({"label":label,"target_hours_ago":hours,"snapshot_at":at,"peak_ft":ft,"peak_time":w.get("forecast_peak_72h_time"),"minor_margin_ft":hc.threshold_margins(ft).get("minor"),"source":_baseline_name(row)})
    w=current.get("water") or {}; ft=w.get("forecast_peak_72h_ft")
    if ft is not None:
        points.append({"label":"Now","target_hours_ago":0,"snapshot_at":current.get("snapshot_at"),"peak_ft":ft,"peak_time":w.get("forecast_peak_72h_time"),"minor_margin_ft":hc.threshold_margins(ft).get("minor"),"source":_baseline_name(current)})
    points.sort(key=lambda x:x.get("target_hours_ago",0),reverse=True)
    return {"items":points,"basis":"Captured forecast snapshots nearest 24, 12 and 6 hours ago plus the current snapshot. Retrieval time is not NOAA model issuance time."}

def _impact_timeline(current,alert_changes,local24,now):
    events=[]; w=current.get("water") or {}
    def add(at,kind,title,source,source_type,url=None,anecdotal=False):
        if not hc.parse_iso(at): return
        events.append({"at":at,"type":kind,"title":title,"source":source,"source_type":source_type,"url":url,"anecdotal":anecdotal})
    if w.get("observed_24h_max_ft") is not None:
        add(w.get("observed_24h_max_time"),"water","Portland observed water level reached %.2f ft MLLW"%w["observed_24h_max_ft"],"NOAA CO-OPS station 8418150","official_observation")
    if w.get("residual_24h_max_ft") is not None:
        add(w.get("residual_24h_max_time"),"residual","Portland water ran %+.2f ft above the predicted tide"%w["residual_24h_max_ft"],"NOAA CO-OPS observation compared with the astronomical tide prediction","derived_official_data")
    buoy=(((current.get("marine") or {}).get("stations") or {}).get("44007") or {})
    if buoy.get("max_24h_wave_height_ft") is not None:
        add(buoy.get("max_24h_wave_at"),"waves","Buoy 44007 significant wave height reached %.1f ft"%buoy["max_24h_wave_height_ft"],"NOAA/NDBC buoy 44007","official_observation")
    if buoy.get("max_24h_gust_mph") is not None and buoy["max_24h_gust_mph"]>=20:
        add(buoy.get("max_24h_gust_at"),"wind","Buoy 44007 gust reached %.1f mph"%buoy["max_24h_gust_mph"],"NOAA/NDBC buoy 44007","official_observation")
    for e in alert_changes or []:
        event=e.get("event") or "Coastal alert"; change=e.get("change_type") or "changed"
        add(e.get("at"),"alert",f"{event} {change}",e.get("source") or "National Weather Service","official_alert")
    for e in local24 or []:
        add(e.get("published_at"),"community" if e.get("anecdotal") else "report",e.get("headline") or e.get("summary") or "Coastal report",e.get("source") or "Public report",e.get("source_type") or ("community" if e.get("anecdotal") else "news"),e.get("url"),bool(e.get("anecdotal")))
    cutoff=now-dt.timedelta(hours=24)
    events=[e for e in events if (hc.parse_iso(e.get("at")) or now)>=cutoff]
    events.sort(key=lambda e:hc.parse_iso(e["at"]))
    return events[-24:]

def build_payload(current,hist,now=None):
    now=now or hc.parse_iso(current.get("snapshot_at")) or ch.now_utc()
    stored=hist.get("snapshots") or []
    snaps=hc.merge_snapshots(stored,[current],now,30)
    baseline=hc.choose_baseline(snaps,now-dt.timedelta(hours=24),3.1,compatible_with=current)
    baseline48=hc.choose_baseline(snaps,now-dt.timedelta(hours=48),3.1,compatible_with=current)
    change=hc.compare_forecast(current,baseline); change48=hc.compare_forecast(current,baseline48)
    wind_change=hc.compare_wind(current,baseline)
    w=current.get("water") or {}; peak24=w.get("forecast_peak_24h_ft"); peak72=w.get("forecast_peak_72h_ft")

    obs=w.get("observed_24h_max_ft"); obs_t=w.get("observed_24h_max_time")
    if obs is not None:
        gap=hc.THRESHOLDS_FT_MLLW["minor"]-float(obs)
        past=f"Over the past 24 hours, the Portland gauge reached {fmt_ft(obs)} ft MLLW around {fmt_time(obs_t)}, {abs(gap):.2f} ft {'below' if gap>=0 else 'above'} the 12.0 ft Minor Flood threshold."
    else:
        past="Past-24-hour Portland gauge observations are temporarily unavailable."
    station_bits=[]
    for sid,s in (((current.get("marine") or {}).get("stations") or {}).items()):
        if not s or s.get("error"): continue
        if s.get("max_24h_gust_mph") is not None: station_bits.append(f"{sid} gusted to {s['max_24h_gust_mph']:.1f} mph")
        elif s.get("max_24h_speed_mph") is not None: station_bits.append(f"{sid} reached {s['max_24h_speed_mph']:.1f} mph sustained")
    if station_bits: past+=" Marine observations: "+"; ".join(station_bits)+"."
    if w.get("residual_24h_max_ft") is not None:
        past+=f" Portland water reached {w['residual_24h_max_ft']:+.2f} ft above the predicted astronomical tide around {fmt_time(w.get('residual_24h_max_time'))}."
    marine_changes=_observed_marine_changes(current,baseline)
    if marine_changes: past+=" "+" ".join(item["text"] for item in marine_changes)

    latest_stored=max((s for s in stored if hc.parse_iso(s.get("snapshot_at"))),key=lambda s:hc.parse_iso(s["snapshot_at"]),default=None)
    live_alert_changes=hc.diff_alerts((latest_stored or {}).get("alerts") or [],current.get("alerts") or [],now) if latest_stored else []
    alert_changes=hc.merge_events(_recent(hist.get("alert_events"),"at",now,24),live_alert_changes,100)
    local24=ch.qualifying_local_reports(_recent(hist.get("local_events"),"published_at",now,24),now,max_days=1)
    evolution=_forecast_evolution(snaps,current,now)
    timeline=_impact_timeline(current,alert_changes,local24,now)
    event_state=_event_state(current); event_briefing=_event_briefing(current,baseline,now); recent_event=_recent_event(current); event_transitions=_recent(hist.get("event_events"),"at",now,72)
    priorities=_briefing_priorities(w,change,event_state,now)
    event_history=_event_history(stored,current,now); coastal_impact_change=_coastal_impact_change(current,baseline)
    if recent_event.get("active") and event_history: recent_event["retrospective"]=event_history[0]

    if alert_changes:
        labels=[f"{e.get('event') or 'Alert'} {e.get('change_type','changed')}" for e in alert_changes[-4:]]
        past+=" NWS alert changes: "+"; ".join(labels)+"."
    if local24:
        first=local24[-1]; qualifier="A public community report" if first.get("anecdotal") else "Local reporting"
        past+=f" {qualifier} noted: {first.get('headline') or first.get('summary')}."
    if recent_event.get("active"): past+=" "+recent_event.get("summary","")

    past_dashboard=[]
    if obs is not None:
        gap=hc.THRESHOLDS_FT_MLLW["minor"]-float(obs)
        past_dashboard.append(f"Portland gauge peak: {fmt_ft(obs)} ft MLLW ({abs(gap):.2f} ft {'below' if gap>=0 else 'above'} Minor Flood).")
    if w.get("residual_24h_max_ft") is not None:
        past_dashboard.append(f"Water ran as much as {float(w['residual_24h_max_ft']):+.2f} ft above predicted tide.")
    if station_bits:
        past_dashboard.append("Marine: "+station_bits[0]+".")
    if not past_dashboard: past_dashboard.append("Portland gauge observations are temporarily unavailable.")
    past_dashboard_text=" ".join(past_dashboard)

    forecast_dashboard_text=_forecast_change_text(change)
    forecast_change=forecast_dashboard_text
    transition_text=_event_transition_text(current,baseline)
    if event_briefing.get("change_text"): forecast_change+=" "+event_briefing["change_text"]
    elif transition_text: forecast_change+=" "+transition_text
    if coastal_impact_change:
        ci=coastal_impact_change; delta=ci["score_delta"]
        if delta:
            forecast_change+=f" The SacoCast compound coastal-impact score {'increased' if delta>0 else 'decreased'} by {abs(delta)} points, from {ci['previous_score']} to {ci['current_score']}."
            if ci.get("drivers"):
                parts=[]
                for driver in ci["drivers"][:3]: parts.append(f"{driver['label']} {'rose' if driver['delta']>0 else 'fell'} by {abs(driver['delta']):.1f} {driver['unit']}")
                forecast_change+=" Drivers: "+", ".join(parts)+"."

    warning_caveat=_portland_warning_caveat(w,event_state)
    if peak24 is not None:
        m=hc.THRESHOLDS_FT_MLLW["minor"]-float(peak24)
        next24=f"The highest NOAA OFS total-water guidance for the next 24 hours is {fmt_ft(peak24)} ft MLLW around {fmt_time(w.get('forecast_peak_24h_time'))}, {abs(m):.2f} ft {'below' if m>=0 else 'above'} Portland's Minor Flood threshold."
        next24_dashboard=f"NOAA water-level guidance peaks near {fmt_ft(peak24)} ft MLLW around {fmt_time(w.get('forecast_peak_24h_time'))}, {abs(m):.2f} ft {'below' if m>=0 else 'above'} Minor Flood."
    else:
        next24="NOAA total-water guidance for the next 24 hours is temporarily unavailable."
        next24_dashboard=next24
    if peak72 is not None:
        m=hc.THRESHOLDS_FT_MLLW["minor"]-float(peak72)
        next72=f"The highest NOAA OFS total-water guidance for the next 72 hours is {fmt_ft(peak72)} ft MLLW around {fmt_time(w.get('forecast_peak_72h_time'))}, {abs(m):.2f} ft {'below' if m>=0 else 'above'} Portland's Minor Flood threshold."
        if w.get("astronomical_tide_at_peak_ft") is not None:
            next72+=f" The astronomical tide at that time is {w['astronomical_tide_at_peak_ft']:.2f} ft MLLW, so NOAA's water forecast is {w.get('model_uplift_ft',0):+.2f} ft above the tide prediction."
    else:
        next72="NOAA total-water guidance for the next 72 hours is temporarily unavailable."
    fc=current.get("forecast_conditions") or {}
    if fc.get("next24_max_sustained_wind_mph") is not None:
        next24+=f" NWS hourly guidance reaches about {fc['next24_max_sustained_wind_mph']:.0f} mph sustained wind in this period."
        next24_dashboard+=f" NWS wind peaks near {fc['next24_max_sustained_wind_mph']:.0f} mph."
    if fc.get("next72_max_precip_probability_pct") is not None: next72+=f" Maximum hourly precipitation probability in the 72-hour guidance is {fc['next72_max_precip_probability_pct']:.0f}%."
    if event_briefing.get("active"):
        next24+=" "+event_briefing.get("next24_text","")
        next72+=" "+event_briefing.get("next72_text","")
    if warning_caveat:
        next24+=warning_caveat
        next72+=warning_caveat

    local_items=[]
    candidates=ch.qualifying_local_reports(hist.get("local_events"),now)
    for e in candidates:
        local_items.append({"type":"reddit" if e.get("source")=="Reddit" else "news","source":e.get("source"),"title":e.get("headline") or e.get("summary"),"url":e.get("url"),"published_at":e.get("published_at"),"location":e.get("location"),"event_category":e.get("event_category"),"anecdotal":e.get("anecdotal",False)})
        if len(local_items)>=12: break
    community=sum(1 for e in local_items if e.get("anecdotal")); officialish=len(local_items)-community
    if local_items:
        local_summary=f"{len(local_items)} weather/coastal public report{'s' if len(local_items)!=1 else ''} retained in the past 7 days ({officialish} news/other public, {community} community)."
    else:
        local_summary="No weather-related local reports were retained in the recent coastal scan."
    local_health=(hist.get("source_health") or {}).get("feeds") or []
    failed=[item for item in local_health if item.get("status") in ("unavailable","malformed")]
    labels={"unavailable":"temporarily unavailable","malformed":"could not be read"}
    if failed:
        local_summary+=" Source check: "+"; ".join(f"{item.get('name','Feed')} {labels.get(item.get('status'),'status unknown')}" for item in failed[:2])+". An empty scan is not proof that no local impacts occurred."
    elif not local_health:
        local_summary+=" Feed availability was not recorded for this historical capture; an empty scan is not proof that no local impacts occurred."
    local_summary+=" Community reports are labeled anecdotal. Public Facebook coverage is not assumed comprehensive because indexing and access are inconsistent."

    backfill=hist.get("backfill") or {}; daily=backfill.get("water_observed_daily_peaks") or []
    return {
        "schema_version":2,"generated_at":hc.iso(now),"window_basis":"Fixed rolling windows; never based on a visitor's last app visit.",
        "past_24h":{"text":past,"dashboard_text":past_dashboard_text,"observed_peak_ft":obs,"observed_peak_time":obs_t,"strongest_marine":station_bits,"marine_changes":marine_changes,"alert_changes":alert_changes,"local_impacts":local24},
        "forecast_change_24h":{"text":forecast_change,"dashboard_text":forecast_dashboard_text,"comparison":change,"wind_comparison":wind_change},
        "forecast_change_48h":{"comparison":change48},
        "forecast_evolution":evolution,
        "event_state":event_state,
        "priorities":priorities,
        "event_briefing":event_briefing,
        "recent_event":recent_event,
        "event_transitions":event_transitions,
        "event_history":event_history,
        "coastal_impact_change_24h":coastal_impact_change,
        "impact_timeline":timeline,
        "impact_timeline_next24":((current.get("hazards") or {}).get("hourly") or []),
        "observed_daily_peaks":daily,
        "next_24h":{"text":next24,"dashboard_text":next24_dashboard,"peak_ft":peak24,"peak_time":w.get("forecast_peak_24h_time")},
        "next_72h":{"text":next72,"peak_ft":peak72,"peak_time":w.get("forecast_peak_72h_time")},
        "local_pulse":{"summary":local_summary,"dashboard_summary":(f"{len(local_items)} weather/coastal public reports found; community posts are anecdotal." if local_items else "No weather-related local reports were retained in the recent scan.")+((" A source feed is temporarily unavailable." if failed else "")),"updated_at":hist.get("generated_at"),"items":local_items,"sources":local_health,"errors":[{"name":item.get("name"),"status":item.get("status")} for item in failed],"facebook_note":"Public Facebook posts are included only when verifiable; coverage is not assumed comprehensive."},
        "alerts":current.get("alerts") or [],
        "current_snapshot":current,
        "sources":{"noaa":"NOAA CO-OPS Portland 8418150 observations, predictions and OFS guidance","nws":"National Weather Service alerts, hourly forecast, forecast grid, marine alerts and Coastal York Surf Zone Forecast","nhc":"National Hurricane Center CurrentStorms and GIS products","ndbc":"NDBC 44007 and WEXM1 observations","news":"Weather/coastal public news RSS/search retained with source metadata","reddit":"Public Reddit search; treated as anecdotal community reporting","facebook":"Not treated as comprehensive when public indexing/access is unavailable."}
    }

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--output",default="data/coastal-briefing.json"); ap.add_argument("--history-output",default="data/coastal-history.json"); ap.add_argument("--history-input"); args=ap.parse_args()
    now=ch.now_utc(); hist=load_history(args.history_input,now); current=ch.current_snapshot(now); data=build_payload(current,hist,now); compact=compact_history_payload(current,hist,now)
    out=Path(args.output); out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    hout=Path(args.history_output); hout.parent.mkdir(parents=True,exist_ok=True); hout.write_text(json.dumps(compact,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(f"Wrote {out} and {hout}: {data['generated_at']} / {len(compact.get('snapshots',[]))} recent snapshots")
if __name__=="__main__": main()

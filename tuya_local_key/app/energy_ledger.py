"""Per-device energy ledger: hourly kWh, rolled up to day / week / month.

Only measured data is used, and every device says how it was measured:

* ``meter``  - the device's own cumulative energy counter (Tuya energy
  breakers: forward_energy_total on DP 1, 0.01 kWh steps; the owner confirmed
  the scale against the Smart Life app). The change between two readings is
  the energy used. A counter that goes backwards (reset) or jumps
  implausibly is not counted.
* ``power``  - measured power samples (Tuya meter plugs: cur_power on DP 19
  in 0.1 W steps; Haier ACs: their own electrical report) multiplied by the
  time until the next sample. A gap longer than ``MAX_GAP_SECONDS`` is not
  bridged, so missing data is never invented.

Hours are local time. Hours are kept for ``KEEP_HOUR_DAYS`` days and days
for ``KEEP_DAYS`` days. Nothing here talks to a device; the caller passes in
readings it already took.
"""

from __future__ import annotations

import datetime as _dt
import json
import re
import os
import threading
from pathlib import Path

LEDGER_NAME = "local-energy.json"
MAX_GAP_SECONDS = 300          # do not bridge longer gaps between samples
MAX_METER_STEP_KWH = 20.0      # a larger jump between two reads is not trusted
MAX_POWER_W = 20_000
KEEP_HOUR_DAYS = 62
KEEP_DAYS = 400
# Breakers that measure the whole house. Loads behind them (Geyser, motor,
# ACs, Water Tank) are listed per device but never added to the house total
# again. Owner's wiring (2026-12-06): First Floor + Ground Floor breakers.
MAINS_PATTERN = re.compile(r"first floor|ground floor", re.I)

_lock = threading.Lock()
_state: dict | None = None
_path: Path | None = None


def configure(base_dir) -> None:
    """Point the ledger at the app's data folder and load it."""
    global _path, _state
    with _lock:
        _path = Path(base_dir) / LEDGER_NAME
        _state = _load(_path)


def _empty() -> dict:
    return {"hours": {}, "days": {}, "last": {}, "devices": {}, "totals": {}}


def _load(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return _empty()
    if not isinstance(data, dict):
        return _empty()
    base = _empty()
    for key in base:
        if isinstance(data.get(key), dict):
            base[key] = data[key]
    return base


def _save() -> None:
    if _path is None or _state is None:
        return
    tmp = _path.with_suffix(".tmp")
    try:
        tmp.write_text(json.dumps(_state, separators=(",", ":")), encoding="utf-8")
        os.replace(tmp, _path)
    except OSError:
        pass


def _hour_key(ts: float) -> str:
    return _dt.datetime.fromtimestamp(ts).strftime("%Y-%m-%dT%H")


def _day_key(ts: float) -> str:
    return _dt.datetime.fromtimestamp(ts).strftime("%Y-%m-%d")


def _add(device_id: str, kwh: float, ts: float) -> None:
    if kwh <= 0:
        return
    hours = _state["hours"].setdefault(_hour_key(ts), {})
    hours[device_id] = round(hours.get(device_id, 0.0) + kwh, 6)
    days = _state["days"].setdefault(_day_key(ts), {})
    days[device_id] = round(days.get(device_id, 0.0) + kwh, 6)
    # Lifetime counter for "total increasing" consumers (HA Energy); never pruned.
    _state["totals"][device_id] = round(_state["totals"].get(device_id, 0.0) + kwh, 6)


def _add_span(device_id: str, kwh: float, start: float, end: float) -> None:
    """Spread `kwh` used between `start` and `end` over the hours it covers.

    A counter difference across a gap (e.g. the phone slept for 3 hours) is
    shared out in proportion to time, so neither the hourly nor the daily
    figures pile up on the hour of the late reading.
    """
    if kwh <= 0:
        return
    if not (end > start):
        _add(device_id, kwh, end)
        return
    span = end - start
    cursor = start
    while cursor < end:
        hour_start = _dt.datetime.fromtimestamp(cursor).replace(minute=0, second=0, microsecond=0)
        next_hour = (hour_start + _dt.timedelta(hours=1)).timestamp()
        piece_end = min(next_hour, end)
        _add(device_id, kwh * (piece_end - cursor) / span, cursor)
        cursor = piece_end


def meter_kwh(dps: dict) -> float | None:
    """Cumulative kWh from a Tuya energy breaker reading, or None."""
    value = dps.get("1")
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    if not any(dp in dps for dp in ("13", "14", "15")):
        return None
    return value / 100.0


def power_w(dps: dict) -> float | None:
    """Measured watts from a Tuya meter plug reading (cur_power), or None."""
    if not ("18" in dps and "19" in dps) and not ("19" in dps and "20" in dps):
        return None
    value = dps.get("19")
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return value / 10.0


def record(device_id: str, name: str, *, now: float,
           meter: float | None = None, watts: float | None = None) -> None:
    """Fold one measured reading into the ledger (thread-safe)."""
    if _state is None:
        return
    with _lock:
        device_id = str(device_id)
        last = _state["last"].get(device_id) or {}
        _state["devices"][device_id] = {
            "name": str(name or device_id),
            "method": "meter" if meter is not None else "power",
        }
        if meter is not None:
            previous = last.get("meter")
            previous_at = last.get("at")
            if isinstance(previous, (int, float)):
                step = meter - previous
                if 0 < step <= MAX_METER_STEP_KWH:
                    start = previous_at if isinstance(previous_at, (int, float)) else now
                    _add_span(device_id, step, start, now)
            _state["last"][device_id] = {"meter": meter, "at": now}
        elif watts is not None and 0 <= watts <= MAX_POWER_W:
            previous_at = last.get("at")
            previous_w = last.get("watts")
            if isinstance(previous_at, (int, float)) and isinstance(previous_w, (int, float)):
                gap = now - previous_at
                if 0 < gap <= MAX_GAP_SECONDS:
                    # Trapezoid between two measured samples.
                    _add_span(device_id, (previous_w + watts) / 2 * gap / 3_600_000,
                              previous_at, now)
            _state["last"][device_id] = {"watts": watts, "at": now}
        _prune(now)
        _save()


def _prune(now: float) -> None:
    oldest_hour = _hour_key(now - KEEP_HOUR_DAYS * 86400)
    oldest_day = _day_key(now - KEEP_DAYS * 86400)
    for key in [k for k in _state["hours"] if k < oldest_hour]:
        del _state["hours"][key]
    for key in [k for k in _state["days"] if k < oldest_day]:
        del _state["days"][key]


def summary(now: float) -> dict:
    """Per device: this hour, today, this week (Mon-), this month, plus series."""
    if _state is None:
        return {"devices": [], "hours": [], "days": []}
    today = _dt.datetime.fromtimestamp(now)
    hour_key = today.strftime("%Y-%m-%dT%H")
    day_key = today.strftime("%Y-%m-%d")
    week_start = (today - _dt.timedelta(days=today.weekday())).strftime("%Y-%m-%d")
    month_prefix = today.strftime("%Y-%m")
    with _lock:
        hours = {k: dict(v) for k, v in _state["hours"].items()}
        days = {k: dict(v) for k, v in _state["days"].items()}
        devices = {k: dict(v) for k, v in _state["devices"].items()}
        last = {k: dict(v) for k, v in _state["last"].items()}
        lifetime = dict(_state["totals"])

    def total(buckets: dict, keys) -> dict:
        out: dict[str, float] = {}
        for key in keys:
            for device_id, kwh in buckets.get(key, {}).items():
                out[device_id] = out.get(device_id, 0.0) + kwh
        return out

    this_hour = total(hours, [hour_key])
    this_day = total(days, [day_key])
    this_week = total(days, [k for k in days if week_start <= k <= day_key])
    this_month = total(days, [k for k in days if k.startswith(month_prefix)])
    rows = []
    for device_id, meta in sorted(devices.items(), key=lambda item: item[1].get("name", "")):
        is_main = meta.get("method") == "meter" and bool(MAINS_PATTERN.search(meta.get("name") or ""))
        rows.append({
            "main": is_main,
            "id": device_id,
            "name": meta.get("name") or device_id,
            "method": meta.get("method") or "power",
            "hour_kwh": round(this_hour.get(device_id, 0.0), 4),
            "today_kwh": round(this_day.get(device_id, 0.0), 4),
            "week_kwh": round(this_week.get(device_id, 0.0), 4),
            "month_kwh": round(this_month.get(device_id, 0.0), 4),
            "meter_kwh": last.get(device_id, {}).get("meter"),
            # Meter devices: the device's own counter. Others: units counted here.
            "total_kwh": (last.get(device_id, {}).get("meter")
                          if meta.get("method") == "meter"
                          else round(lifetime.get(device_id, 0.0), 4)),
            "last_at": last.get(device_id, {}).get("at"),
        })
    main_ids = {r["id"] for r in rows if r["main"]}

    def house(bucket: dict) -> float:
        return round(sum(v for k, v in bucket.items() if k in main_ids), 4)

    last_24 = []
    for offset in range(23, -1, -1):
        key = (today - _dt.timedelta(hours=offset)).strftime("%Y-%m-%dT%H")
        last_24.append({"hour": key, "kwh": house(hours.get(key, {}))})
    last_30 = []
    for offset in range(29, -1, -1):
        key = (today - _dt.timedelta(days=offset)).strftime("%Y-%m-%d")
        last_30.append({"day": key, "kwh": house(days.get(key, {}))})
    mains = [r for r in rows if r["main"]]
    # Whole-house total = the main breakers only; with no mains, nothing is summed.
    total_rows = mains
    since = min(days) if days else None
    return {
        "at": now,
        "hour": hour_key, "day": day_key, "week_start": week_start, "month": month_prefix,
        "since": since,
        "mains": [r["name"] for r in mains],
        "totals": {
            "hour_kwh": round(sum(r["hour_kwh"] for r in total_rows), 4),
            "today_kwh": round(sum(r["today_kwh"] for r in total_rows), 4),
            "week_kwh": round(sum(r["week_kwh"] for r in total_rows), 4),
            "month_kwh": round(sum(r["month_kwh"] for r in total_rows), 4),
        },
        "devices": rows,
        "hours": last_24,
        "days": last_30,
    }

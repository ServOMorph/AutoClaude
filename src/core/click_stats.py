"""TODO: description du module."""

import json
import threading
import time
from datetime import datetime, timezone, timedelta, date
from pathlib import Path
from collections import defaultdict

from src.core.logger import get_logger

_STATS_DIR = Path.home() / ".autoclaude"
# Le fichier Claude garde son nom historique : l'existant reste lisible sans migration.
_STATS_FILENAMES = {
    "claude": "click_stats.json",
    "opencode": "click_stats_opencode.json",
}
DEFAULT_SOURCE = "claude"

_lock = threading.Lock()

_FLUSH_EVERY = 20       # flush toutes les 20 clics
_FLUSH_INTERVAL = 60.0  # flush toutes les 60 secondes au plus tard
_EVENTS_MAX_DAYS = 365  # on ne conserve que les 365 derniers jours d'événements


class _State:
    """Buffer mémoire d'une source, pour éviter un write disque à chaque clic."""

    def __init__(self):
        self.events: list[str] = []
        self.total_on_disk: int | None = None
        self.last_flush = time.monotonic()


_states: dict[str, _State] = {source: _State() for source in _STATS_FILENAMES}


def _stats_file(source: str) -> Path:
    return _STATS_DIR / _STATS_FILENAMES[source]


def _empty() -> dict:
    return {"total": 0, "events": [], "daily_totals": {}}


def _load_raw(source: str) -> dict:
    path = _stats_file(source)
    if not path.exists():
        return _empty()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        data.setdefault("daily_totals", {})
        return data
    except (json.JSONDecodeError, OSError):
        return _empty()


def _prune_events(events: list[str]) -> list[str]:
    """Supprime les événements de plus de _EVENTS_MAX_DAYS jours."""
    cutoff = datetime.now(timezone.utc) - timedelta(days=_EVENTS_MAX_DAYS)
    pruned = []
    for ts in events:
        try:
            if datetime.fromisoformat(ts).astimezone(timezone.utc) >= cutoff:
                pruned.append(ts)
        except ValueError:
            pass
    return pruned


def _write_raw(source: str, data: dict) -> None:
    _STATS_DIR.mkdir(parents=True, exist_ok=True)
    path = _stats_file(source)
    tmp = path.with_suffix(".tmp")
    try:
        tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        tmp.replace(path)
    except OSError as exc:
        get_logger().error("Erreur écriture click_stats : %s", exc)
        try:
            tmp.unlink(missing_ok=True)
        except OSError:
            pass


def _flush_locked(source: str) -> None:
    """Flush le buffer vers le disque. Doit être appelé sous _lock."""
    state = _states[source]
    count = len(state.events)
    if count == 0:
        return
    data = _load_raw(source)
    data["total"] = data.get("total", 0) + count
    data["events"] = _prune_events(data.get("events", []) + state.events)

    # Mise à jour daily_totals — jamais purgé, source pour l'historique multi-année
    today_key = date.today().isoformat()
    daily = data.get("daily_totals", {})
    daily[today_key] = daily.get(today_key, 0) + count
    data["daily_totals"] = daily

    _write_raw(source, data)
    state.total_on_disk = data["total"]
    state.events = []
    state.last_flush = time.monotonic()


def increment(source: str = DEFAULT_SOURCE) -> None:
    """Enregistre un clic pour la source donnée."""
    with _lock:
        state = _states[source]
        state.events.append(datetime.now().astimezone().isoformat())
        if (len(state.events) >= _FLUSH_EVERY
                or (time.monotonic() - state.last_flush) >= _FLUSH_INTERVAL):
            _flush_locked(source)


def flush_buffer() -> None:
    """Flush explicite de toutes les sources — à appeler à l'arrêt du service."""
    with _lock:
        for source in _states:
            _flush_locked(source)


def get_total(source: str = DEFAULT_SOURCE) -> int:
    """Nombre total de clics de la source."""
    with _lock:
        state = _states[source]
        if state.total_on_disk is None:
            state.total_on_disk = _load_raw(source).get("total", 0)
        return state.total_on_disk + len(state.events)


def reset(source: str = DEFAULT_SOURCE) -> None:
    """Remet à zéro les statistiques de la source."""
    with _lock:
        state = _states[source]
        state.events = []
        state.total_on_disk = 0
        _write_raw(source, _empty())


def get_events(source: str = DEFAULT_SOURCE) -> list[str]:
    """Horodatages des clics (disque + buffer)."""
    with _lock:
        return _load_raw(source).get("events", []) + list(_states[source].events)


def get_daily_totals(source: str = DEFAULT_SOURCE) -> dict[str, int]:
    """Retourne le dict daily_totals depuis disque, avec le buffer du jour en cours inclus."""
    with _lock:
        daily = dict(_load_raw(source).get("daily_totals", {}))
        pending = len(_states[source].events)
        if pending:
            today_key = date.today().isoformat()
            daily[today_key] = daily.get(today_key, 0) + pending
        return daily


def aggregate_windowed(window: str, source: str = DEFAULT_SOURCE) -> tuple[list[tuple[str, int]], dict]:
    """
    Agrège les clics sur une fenêtre temporelle précise.

    Fenêtres disponibles :
      "today"   — aujourd'hui heure par heure (source : events bruts)
      "7d"      — 7 derniers jours jour par jour (source : events bruts)
      "30d"     — 30 derniers jours jour par jour (source : events bruts)
      "12m"     — 12 derniers mois mois par mois (source : daily_totals)
      "all"     — toutes les années (source : daily_totals)

    Retourne (data, stats) où :
      data  = [(label, count), ...] trié chronologiquement
      stats = {"total": int, "avg_per_active_day": float, "record": int, "active_days": int}
    """
    now = datetime.now().astimezone()
    today = now.date()

    if window in ("today", "7d", "30d"):
        events = get_events(source)
        counts: dict[str, int] = defaultdict(int)
        day_counts: dict[str, int] = defaultdict(int)

        if window == "today":
            cutoff = now.replace(hour=0, minute=0, second=0, microsecond=0)
            for ts in events:
                try:
                    dt = datetime.fromisoformat(ts).astimezone()
                    if dt >= cutoff:
                        key = dt.strftime("%Hh")
                        counts[key] += 1
                except ValueError:
                    pass
            # Garantir toutes les heures 00h–heure actuelle dans l'ordre
            all_keys = [f"{h:02d}h" for h in range(now.hour + 1)]
            data = [(k, counts.get(k, 0)) for k in all_keys]
            day_counts["today"] = sum(v for v in counts.values())

        else:
            n_days = 7 if window == "7d" else 30
            cutoff_date = today - timedelta(days=n_days - 1)
            for ts in events:
                try:
                    dt = datetime.fromisoformat(ts).astimezone()
                    d = dt.date()
                    if d >= cutoff_date:
                        key = dt.strftime("%d/%m")
                        counts[key] += 1
                        day_counts[d.isoformat()] += 1
                except ValueError:
                    pass
            # Garantir tous les jours dans l'ordre
            all_keys = [
                (cutoff_date + timedelta(days=i)).strftime("%d/%m")
                for i in range(n_days)
            ]
            data = [(k, counts.get(k, 0)) for k in all_keys]

    else:
        daily = get_daily_totals(source)
        counts = defaultdict(int)
        day_counts: dict[str, int] = defaultdict(int)

        if window == "12m":
            # 12 derniers mois (mois glissant)
            months = []
            for i in range(11, -1, -1):
                if today.month - i > 0:
                    m = today.replace(month=today.month - i, day=1)
                else:
                    m = today.replace(year=today.year - 1, month=today.month - i + 12, day=1)
                months.append(m)

            for day_str, cnt in daily.items():
                try:
                    d = date.fromisoformat(day_str)
                    key = d.strftime("%b %Y")
                    counts[key] += cnt
                    day_counts[day_str] += cnt
                except ValueError:
                    pass

            all_keys = [m.strftime("%b %Y") for m in months]
            data = [(k, counts.get(k, 0)) for k in all_keys]

        else:  # "all"
            for day_str, cnt in daily.items():
                try:
                    d = date.fromisoformat(day_str)
                    key = str(d.year)
                    counts[key] += cnt
                    day_counts[day_str] += cnt
                except ValueError:
                    pass
            data = sorted(counts.items())

    # Calcul des stats
    total = sum(v for _, v in data)
    active_days = sum(1 for v in day_counts.values() if v > 0) if day_counts else sum(1 for _, v in data if v > 0)
    record = max((v for _, v in data), default=0)
    avg = round(total / active_days, 1) if active_days > 0 else 0.0

    stats = {
        "total": total,
        "avg_per_active_day": avg,
        "record": record,
        "active_days": active_days,
    }
    return data, stats


def aggregate(period: str, source: str = DEFAULT_SOURCE) -> list[tuple[str, int]]:
    """Compatibilité — préférer aggregate_windowed()."""
    events = get_events(source)
    counts: dict[str, int] = defaultdict(int)

    for ts in events:
        try:
            dt = datetime.fromisoformat(ts).astimezone()
        except ValueError:
            continue
        if period == "hour":
            key = dt.strftime("%H:00")
        elif period == "day":
            key = dt.strftime("%d/%m")
        elif period == "week":
            key = f"S{dt.isocalendar().week:02d}"
        elif period == "month":
            key = dt.strftime("%b %Y")
        elif period == "year":
            key = dt.strftime("%Y")
        else:
            key = dt.strftime("%d/%m")
        counts[key] += 1

    return sorted(counts.items())

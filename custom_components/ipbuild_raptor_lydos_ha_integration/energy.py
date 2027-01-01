"""Elaborazione dei consumi. Nessuna dipendenza da Home Assistant."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

# tipi di consumo, in ordine di preferenza: elettrico ACS, resistenza, totale ACS
TYPES = (21, 9, 2)
DAY, WEEK, MONTH, YEAR = 1, 2, 3, 4


def buckets(sequences: list, period: int) -> list | None:
    # pompa di calore (ibridi e Nuos): compressore (8) + resistenza (9)
    found = {s.get("k"): s["v"] for s in sequences if s.get("p") == period and s.get("v")}
    if 8 in found:
        other = found.get(9) or [0] * len(found[8])
        return [(a or 0) + (b or 0) for a, b in zip(found[8], other)]
    for kind in TYPES:
        for seq in sequences:
            if seq.get("k") == kind and seq.get("p") == period and seq.get("v"):
                return seq["v"]
    return None


def total(sequences: list, period: int) -> float | None:
    values = buckets(sequences, period)
    if values is None:
        return None
    return round(sum(float(v) for v in values if v is not None), 3)


def bucket_hours(sequences: list, model_type: tuple) -> int:
    """Alcuni modelli (es. Lydos 21) usano intervalli di 2 ore per il consumo totale ACS."""
    kind = next((k for k in TYPES for s in sequences
                 if s.get("k") == k and s.get("p") == DAY and s.get("v")), None)
    return 2 if kind == 2 and model_type in ((3, 21), (5, 25), (6, 4)) else 1


def new_energy(sequences: list, model_type: tuple, last: datetime | None,
               now: datetime) -> tuple[float, datetime | None]:
    """kWh degli intervalli non ancora contati e inizio dell'ultimo contato.

    L'intervallo più recente viene saltato: il cloud può ancora aggiornarlo.
    """
    values = buckets(sequences, DAY)
    if values is None or len(values) != 24:
        return 0.0, last
    hours = bucket_hours(sequences, model_type)
    step = timedelta(hours=hours)
    hour = now.astimezone(timezone.utc).replace(minute=0, second=0, microsecond=0)
    # intervalli di 2 ore allineati sulle ore UTC dispari
    start = hour - timedelta(hours=(hour.hour - 1) % hours)
    newest = start - (2 * step if hours == 2 else step)  # inizio di values[-2]
    if last is None:  # prima lettura: si parte da zero, senza importare lo storico
        return 0.0, newest
    added = 0.0
    for age, value in enumerate(reversed(values[:-1])):
        if newest - age * step > last and value is not None:
            added += float(value)
    return round(added, 3), max(last, newest)

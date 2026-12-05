import calendar
import datetime
from zoneinfo import ZoneInfo

UTC = datetime.timezone.utc


def next_runs(schedule, after, count):
    zone = ZoneInfo(schedule["zone"])
    hour, minute = map(int, schedule["time"].split(":"))
    start = datetime.datetime.strptime(after, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC)
    day = start.astimezone(zone).date() - datetime.timedelta(days=1)
    runs = []
    while len(runs) < count:
        if matches(schedule["days"], day):
            run = instant(datetime.datetime(day.year, day.month, day.day, hour, minute), zone)
            if run > start:
                runs.append(run.strftime("%Y-%m-%dT%H:%M:%SZ"))
        day += datetime.timedelta(days=1)
    return runs


def instant(wall, zone):
    first = wall.replace(tzinfo=zone, fold=0).astimezone(UTC)
    if first.astimezone(zone).replace(tzinfo=None) == wall:
        return first
    later = wall.replace(tzinfo=zone, fold=1).astimezone(UTC)
    low, high = min(first, later), max(first, later)
    while high - low > datetime.timedelta(seconds=1):
        middle = low + (high - low) / 2
        if middle.astimezone(zone).replace(tzinfo=None) >= wall:
            high = middle
        else:
            low = middle
    return high.replace(second=0, microsecond=0) if high.second == 0 else high


def matches(days, day):
    if days == "daily":
        return True
    if days == "weekdays":
        return day.weekday() < 5
    if days.startswith("monthly:"):
        wanted = int(days.split(":")[1])
        last = calendar.monthrange(day.year, day.month)[1]
        return day.day == min(wanted, last)
    raise ValueError(f"unknown days: {days}")

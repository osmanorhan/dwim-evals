import datetime
from zoneinfo import ZoneInfo


def next_runs(schedule, after, count):
    zone = ZoneInfo(schedule["zone"])
    hour, minute = map(int, schedule["time"].split(":"))
    start = datetime.datetime.strptime(after, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)
    day = start.astimezone(zone).date()
    runs = []
    while len(runs) < count:
        if matches(schedule["days"], day):
            local = datetime.datetime(day.year, day.month, day.day, hour, minute, tzinfo=zone)
            run = local.astimezone(datetime.timezone.utc)
            if run > start:
                runs.append(run.strftime("%Y-%m-%dT%H:%M:%SZ"))
        day += datetime.timedelta(days=1)
    return runs


def matches(days, day):
    if days == "daily":
        return True
    if days == "weekdays":
        return day.weekday() < 5
    if days.startswith("monthly:"):
        return day.day == int(days.split(":")[1])
    raise ValueError(f"unknown days: {days}")

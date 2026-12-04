"""Capacity and budget calculations. Intervals use UTC, workdays use Europe/Berlin."""
from collections import defaultdict
from datetime import UTC
from functools import lru_cache

from holidays import country_holidays

from . import repository as repo
from .timeutil import BERLIN, DAY, dates, duration, local, parse


def intersection(first, second):
    if first is None or second is None:
        return None
    start, end = max(first[0], second[0]), min(first[1], second[1])
    return (start, end) if start < end else None


def minutes(interval):
    return duration(*interval) if interval else 0


def union_minutes(intervals):
    merged = []
    for start, end in sorted(interval for interval in intervals if interval):
        if merged and start <= merged[-1][1]:
            merged[-1] = merged[-1][0], max(end, merged[-1][1])
        else:
            merged.append((start, end))
    return sum(map(minutes, merged))


@lru_cache(maxsize=128)
def holidays_for(region, year):
    return country_holidays("DE", subdiv=region or None, years=year, language="de")


def daily_capacity(day, models, entries):
    boundary = tuple(local(d).astimezone(UTC) for d in (day, day + DAY))
    valid_models = [model for model in models if model["valid_from"] <= day.isoformat()
                    and (model["valid_until"] is None or model["valid_until"] >= day.isoformat())]
    model = next((item for item in valid_models if item["id"] == valid_models[0]["id"]
                  and item["weekday"] == day.weekday()), None)
    holiday = holidays_for(model["region"], day.year).get(day) if model else None
    work = None
    if model and model["minutes"] and not holiday:
        start = model["start_minute"]
        work = tuple(local(day, minute).astimezone(UTC)
                     for minute in (start, start + model["minutes"]))

    details, blocked, occupied, conflicts = [], [], [], []
    booked = defaultdict(int)
    outside_travel = tentative = unknown_travel = 0
    for entry in entries:
        span = intersection(boundary, (entry["begin"], entry["end"]))
        if span is None:
            continue
        kind, status = entry["kind"], entry["status"]
        within_work = intersection(span, work)
        booked_here = 0
        if status == "confirmed":
            if kind in {"block", "absence"}:
                blocked.append(within_work)
            elif kind == "travel":
                if model:
                    outside_travel += minutes(span) - minutes(within_work)
                    booked_here = minutes(within_work)
                else:
                    unknown_travel += minutes(span)
            else:
                booked_here = minutes(span)
            for other, other_span in occupied:
                if ({kind, other["kind"]} - {"block", "absence"}) and intersection(span, other_span):
                    conflicts.append((other["title"], entry["title"]))
            occupied.append((entry, span))
            if booked_here:
                booked[(entry.get("eo_key"), kind)] += booked_here
        elif status == "tentative":
            tentative += minutes(span)
        details.append(dict(entry, minutes=minutes(span), booked=booked_here))
    available = minutes(work) - union_minutes(blocked) if model else None
    return dict(
        day=day, model=model, holiday=holiday, target=minutes(work) if model else None,
        blocked=union_minutes(blocked), available=available, booked=sum(booked.values()),
        booked_by=dict(booked), outside_travel=outside_travel, unknown_travel=unknown_travel,
        tentative=tentative, details=details, conflicts=conflicts,
    )


def daily_plan(db, people, start, end):
    models, entries = defaultdict(list), defaultdict(list)
    for model in repo.work_models(db, start, end):
        models[model["employee_id"]].append(model)
    for entry in repo.time_data(db, start, end):
        entries[entry["employee_id"]].append(dict(entry, begin=parse(entry["starts"]), end=parse(entry["ends"])))
    return {p["id"]: [daily_capacity(day, models[p["id"]], entries[p["id"]])
                      for day in dates(start, end)] for p in people}


def person_summary(days):
    # A missing model on any included day prevents claiming a residual for the whole period.
    summary = {key: sum(day[key] for day in days) for key in
               ("booked", "blocked", "outside_travel", "unknown_travel", "tentative")}
    summary["unknown_days"] = sum(day["available"] is None for day in days)
    summary["conflicts"] = sum(len(day["conflicts"]) for day in days)
    known = [day for day in days if day["available"] is not None]
    summary["known_available"] = sum(day["available"] for day in known)
    summary["known_booked"] = sum(day["booked"] for day in known)
    summary["target"] = sum(day["target"] for day in known)
    summary["available"] = summary["known_available"] if not summary["unknown_days"] else None
    residual = None if summary["available"] is None else summary["available"] - summary["booked"]
    summary["free"] = max(residual, 0) if residual is not None else None
    summary["over"] = max(-residual, 0) if residual is not None else None
    summary["percent"] = round(100 * summary["booked"] / summary["available"]) if summary["available"] else None
    return summary


def team_summary(summaries):
    result = {key: sum(item[key] or 0 for item in summaries) for key in (
        "booked", "known_available", "known_booked", "free", "over", "unknown_days"
    )}
    result["available"] = None if result["unknown_days"] else result["known_available"]
    if summaries and all(item["available"] is None for item in summaries):
        result["free"] = result["over"] = None
    return result


def project_budgets(db, as_of, period_start, period_end):
    today = as_of.astimezone(BERLIN).date()
    actuals = defaultdict(lambda: defaultdict(int))
    for row in repo.rows(db, "SELECT * FROM actual WHERE day <= ?", (today.isoformat(),)):
        actuals[row["project_id"]][row["kind"]] += row["minutes"]
    estimates = {}
    for row in repo.rows(db, "SELECT * FROM estimate ORDER BY id"):
        estimates[row["project_id"]] = row
    planned, in_period = defaultdict(int), defaultdict(int)
    period = tuple(local(day).astimezone(UTC) for day in (period_start, period_end))
    for entry in repo.time_data(db):
        if (entry["status"] != "confirmed" or entry["kind"] not in {"consulting", "customer"}
                or entry["project_id"] is None):
            continue
        start, end = max(parse(entry["starts"]), as_of), parse(entry["ends"])
        if start < end:
            key = entry["project_id"]
            planned[key] += duration(start, end)
            in_period[key] += minutes(intersection((start, end), period))
    result = []
    for project in repo.projects(db):
        key = project["id"]
        budget_rest = project["budget"] - actuals[key]["consulting"]
        estimate = estimates.get(key)
        remaining = estimate["minutes"] if estimate else max(budget_rest, 0)
        result.append(dict(
            project, actual=actuals[key]["consulting"], travel_actual=actuals[key]["travel"],
            budget_rest=budget_rest, estimate=estimate, remaining=remaining, planned=planned[key],
            outside=planned[key] - in_period[key], unplanned=max(remaining - planned[key], 0),
            excess=max(planned[key] - remaining, 0), needs_estimate=budget_rest < 0 and estimate is None,
        ))
    return result

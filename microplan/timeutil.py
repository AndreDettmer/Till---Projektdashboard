from datetime import UTC, date, datetime, time, timedelta
from decimal import Decimal, InvalidOperation
from zoneinfo import ZoneInfo

BERLIN = ZoneInfo("Europe/Berlin")
DAY = timedelta(days=1)


def now():
    return datetime.now(UTC).replace(second=0, microsecond=0)


def today():
    return now().astimezone(BERLIN).date()


def local(day, minute=0):
    return datetime.combine(day, time(), BERLIN) + timedelta(minutes=minute)


def stamp(moment):
    if moment.utcoffset() is None:
        raise ValueError("Ein Zeitstempel braucht eine Zeitzone.")
    return moment.astimezone(UTC).isoformat(timespec="seconds")


def parse(moment):
    result = datetime.fromisoformat(moment)
    if result.utcoffset() is None:
        raise ValueError("Ein Zeitstempel braucht eine Zeitzone.")
    return result.astimezone(UTC)


def from_form(value):
    if not isinstance(value, str):
        raise ValueError("Bitte ein gültiges Datum mit Uhrzeit angeben.")
    pattern = "%d.%m.%Y %H:%M" if "." in value else "%Y-%m-%dT%H:%M"
    try:
        naive = datetime.strptime(value.strip(), pattern)
    except ValueError:
        raise ValueError("Bitte Beginn und Ende als TT.MM.JJJJ HH:MM eingeben.") from None
    choices = {naive.replace(tzinfo=BERLIN, fold=fold).astimezone(UTC) for fold in (0, 1)}
    valid = [option for option in choices if option.astimezone(BERLIN).replace(tzinfo=None) == naive]
    if len(valid) != 1:
        raise ValueError("Diese Ortszeit ist wegen der Zeitumstellung nicht eindeutig.")
    return valid[0]


def duration(start, end):
    return int((end - start).total_seconds() // 60)


def dates(start, end):
    return (start + i * DAY for i in range((end - start).days))


def day_string(value):
    if not value:
        return "—"
    if isinstance(value, str):
        value = date.fromisoformat(value)
    return value.strftime("%d.%m.%Y")


def moment_string(value, fmt="%d.%m.%Y %H:%M"):
    return parse(value).astimezone(BERLIN).strftime(fmt)


def hours(value):
    if value is None:
        return "—"
    return f"{value / 60:.2f}".rstrip("0").rstrip(".").replace(".", ",") + " h"


def hour_form(minutes):
    whole, remainder = divmod(minutes, 60)
    if remainder == 0:
        return str(whole)
    if remainder % 3 == 0:
        return f"{minutes / 60:.2f}".rstrip("0").replace(".", ",")
    return f"{whole}:{remainder:02d}"


def hour_input(value):
    try:
        value = value.strip()
        if ":" in value:
            whole, remainder = value.split(":", 1)
            if not whole.isdecimal() or len(remainder) != 2 or not remainder.isdecimal() or int(remainder) >= 60:
                raise ValueError
            total = Decimal(whole) * 60 + Decimal(remainder)
        else:
            total = Decimal(value.replace(",", ".")) * 60
        if not total.is_finite() or not 0 <= total <= 600_000 or total != total.to_integral_value():
            raise ValueError
        return int(total)
    except (AttributeError, InvalidOperation, ValueError):
        raise ValueError("Bitte nichtnegative Stunden mit ganzen Minuten eingeben, etwa 7,5 oder 7:31.") from None

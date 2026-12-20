
from datetime import date, datetime
from statistics import median


def _is_eligible(row):
    """Exclude TEST and Billing complaints."""
    category = str(
        row.get("COMP_TYPE", row.get("complaint_type", ""))
    ).strip().upper()

    return category != "TEST" and not category.startswith("BILLING")


def _get_datetime(value):
    """Convert a date or datetime value into a datetime."""
    if value is None:
        return None

    if isinstance(value, datetime):
        return value

    if isinstance(value, date):
        return datetime.combine(value, datetime.min.time())

    if isinstance(value, str):
        return datetime.fromisoformat(value)

    raise TypeError(f"Unsupported date value: {value!r}")


def _get_resolution_hours(row):
    """Calculate elapsed hours using actual resolution only."""
    value = row.get("resolution_hours")

    if value is not None:
        return float(value)

    registration = _get_datetime(
        row.get("registration_datetime")
    )
    resolution = _get_datetime(
        row.get("resolution_datetime")
    )

    if registration is None or resolution is None:
        return None

    return (resolution - registration).total_seconds() / 3600


def _closed_rows(rows):
    """Return eligible closed complaints with valid durations."""
    result = []

    for row in rows:
        if not _is_eligible(row):
            continue

        status = str(row.get("status", "")).strip().upper()

        if status not in {"CLOSED", "RESOLVED"}:
            continue

        hours = _get_resolution_hours(row)

        if hours is not None and hours >= 0:
            result.append((row, hours))

    return result


def calculate_volume(rows):
    """Count eligible complaint records."""
    return sum(1 for row in rows if _is_eligible(row))


def calculate_median_time_to_close(rows):
    """Calculate median elapsed resolution hours."""
    durations = [hours for _, hours in _closed_rows(rows)]
    return median(durations) if durations else None


def calculate_p90_time_to_close(rows):
    """Calculate P90 elapsed resolution hours using linear interpolation."""
    durations = sorted(
        hours for _, hours in _closed_rows(rows)
    )

    if not durations:
        return None

    if len(durations) == 1:
        return durations[0]

    position = 0.90 * (len(durations) - 1)
    lower_index = int(position)
    upper_index = min(lower_index + 1, len(durations) - 1)
    fraction = position - lower_index

    return (
        durations[lower_index]
        + fraction * (durations[upper_index] - durations[lower_index])
    )


def calculate_open_backlog(rows, as_of_date):
    """
    Count eligible complaints without a confirmed resolution
    on or before the reporting cutoff.

    Does not use administrative closing_datetime.
    """
    cutoff = _get_datetime(as_of_date)

    if cutoff is None:
        raise ValueError("as_of_date is required")

    backlog = 0

    for row in rows:
        if not _is_eligible(row):
            continue

        registration = _get_datetime(
            row.get("registration_datetime")
        )

        if registration is None or registration > cutoff:
            continue

        resolution = _get_datetime(
            row.get("resolution_datetime")
        )

        if resolution is None or resolution > cutoff:
            backlog += 1

    return backlog


def calculate_share_closed_within_allowed_time(rows):
    """
    Calculate within-target percentage only for confirmed 24X7
    categories. WORKING targets require an approved work calendar.

    Returns None if no valid 24X7 records are available.
    """
    eligible_for_target = []

    for row, hours in _closed_rows(rows):
        clock = str(row.get("sla_clock", "")).strip().upper()

        if clock != "24X7":
            continue

        allowed = row.get("time_allowed_hours")

        if allowed is None:
            continue

        eligible_for_target.append(
            (hours, float(allowed))
        )

    if not eligible_for_target:
        return None

    within_target = sum(
        1 for hours, allowed in eligible_for_target
        if hours <= allowed
    )

    return within_target / len(eligible_for_target) * 100

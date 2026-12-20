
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
    """Get elapsed hours using the available closure timestamp."""
    value = row.get("resolution_hours")

    if value is not None:
        return float(value)

    registration = _get_datetime(row.get("registration_datetime"))
    closure = _get_datetime(
        row.get("resolution_datetime") or row.get("closing_datetime")
    )

    if registration is None or closure is None:
        return None

    return (closure - registration).total_seconds() / 3600


def _closed_rows(rows):
    """Return eligible closed complaints with a valid duration."""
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
    """
    Count eligible complaint records.

    TEST and Billing complaints are excluded.
    Duplicate/canonical complaint handling remains subject
    to client approval.
    """
    return sum(1 for row in rows if _is_eligible(row))


def calculate_median_time_to_close(rows):
    """
    Calculate the median elapsed hours for eligible closed complaints.

    Uses resolution_hours when available; otherwise calculates
    elapsed time from registration to RESOLVED_DT or CLOSE_DT.
    """
    durations = [hours for _, hours in _closed_rows(rows)]

    return median(durations) if durations else None


def calculate_p90_time_to_close(rows):
    """
    Calculate the 90th percentile of elapsed closing hours.

    Uses linear interpolation between sorted observations.
    """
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
    Count eligible complaints registered on or before the cutoff
    without a closure timestamp on or before that cutoff.

    The reporting cutoff and closure definition are provisional
    until confirmed by the client.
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

        closure = _get_datetime(
            row.get("resolution_datetime") or row.get("closing_datetime")
        )

        if closure is None or closure > cutoff:
            backlog += 1

    return backlog


def calculate_share_closed_within_allowed_time(rows):
    """
    Calculate the percentage of eligible closed complaints whose
    elapsed resolution hours are within their allowed time.

    Returns a percentage from 0 to 100. Working-hours and 24x7
    target calculations remain subject to client approval.
    """
    closed = _closed_rows(rows)

    eligible_for_target = []

    for row, hours in closed:
        allowed = row.get("time_allowed_hours")

        if allowed is not None:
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

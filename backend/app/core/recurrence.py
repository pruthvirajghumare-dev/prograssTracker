from calendar import monthrange
from datetime import date, datetime


def _is_calendar_date(value):
    return isinstance(value, date) and not isinstance(value, datetime)


def _validate_rule(
    recurrence_type,
    interval_value,
    selected_days,
    start_date,
    after_date=None,
    end_date=None,
):
    allowed = {"daily", "weekly", "monthly", "custom"}

    if not isinstance(recurrence_type, str) or recurrence_type not in allowed:
        raise ValueError("Unsupported recurrence type.")

    if not isinstance(interval_value, int) or isinstance(interval_value, bool):
        raise ValueError("interval_value must be an integer.")

    if not 1 <= interval_value <= 365:
        raise ValueError("interval_value must be between 1 and 365.")

    if not _is_calendar_date(start_date):
        raise ValueError("start_date must be a calendar date.")

    if after_date is not None and not _is_calendar_date(after_date):
        raise ValueError("after_date must be a calendar date.")

    if end_date is not None and not _is_calendar_date(end_date):
        raise ValueError("end_date must be a calendar date.")

    if end_date is not None and end_date < start_date:
        raise ValueError("end_date must be on or after start_date.")

    if recurrence_type == "weekly":
        if not isinstance(selected_days, (list, tuple)) or not selected_days:
            raise ValueError("Weekly recurrence requires selected_days.")

        if any(
            not isinstance(day, int) or isinstance(day, bool)
            or day < 0 or day > 6
            for day in selected_days
        ):
            raise ValueError("Weekdays must be integers from 0 to 6.")

        if len(selected_days) != len(set(selected_days)):
            raise ValueError("selected_days cannot contain duplicates.")

    elif selected_days is not None:
        raise ValueError(
            "selected_days is only allowed for weekly recurrence."
        )


def _add_months_clamped(anchor, months):
    month_index = anchor.year * 12 + anchor.month - 1 + months
    year, zero_based_month = divmod(month_index, 12)
    month = zero_based_month + 1

    if year < 1 or year > 9999:
        return None

    day = min(anchor.day, monthrange(year, month)[1])
    return date(year, month, day)


def calculate_next_occurrence_date(
    recurrence_type,
    interval_value,
    selected_days,
    start_date,
    after_date=None,
    end_date=None,
):
    """
    Return the next calendar occurrence.

    With after_date=None, include start_date.
    Otherwise return an occurrence strictly after after_date.
    Weekly weekdays use Monday=0 through Sunday=6.
    Monthly dates remain anchored to the original day and
    clamp to the last day of shorter months.
    """

    _validate_rule(
        recurrence_type,
        interval_value,
        selected_days,
        start_date,
        after_date,
        end_date,
    )

    if after_date is not None and after_date < start_date:
        after_date = None

    if recurrence_type in {"daily", "custom"}:
        if after_date is None:
            candidate = start_date
        else:
            elapsed = (after_date - start_date).days
            step = elapsed // interval_value + 1
            ordinal = start_date.toordinal() + step * interval_value

            if ordinal > date.max.toordinal():
                return None

            candidate = date.fromordinal(ordinal)

    elif recurrence_type == "weekly":
        anchor_week = start_date.toordinal() - start_date.weekday()
        candidates = []

        for weekday in selected_days:
            first_ordinal = anchor_week + weekday

            if first_ordinal < start_date.toordinal():
                first_ordinal += interval_value * 7

            if after_date is not None:
                threshold = after_date.toordinal() + 1
                if first_ordinal < threshold:
                    weeks_needed = (
                        (threshold - first_ordinal)
                        + (interval_value * 7 - 1)
                    ) // (interval_value * 7)

                    first_ordinal += weeks_needed * interval_value * 7

            if first_ordinal <= date.max.toordinal():
                candidates.append(date.fromordinal(first_ordinal))

        if not candidates:
            return None

        candidate = min(candidates)

    else:
        if after_date is None:
            candidate = start_date
        else:
            months_elapsed = (
                (after_date.year - start_date.year) * 12
                + after_date.month - start_date.month
            )

            step = max(0, months_elapsed // interval_value)
            candidate = _add_months_clamped(
                start_date, step * interval_value
            )

            if candidate is None:
                return None

            if candidate <= after_date:
                candidate = _add_months_clamped(
                    start_date, (step + 1) * interval_value
                )

                if candidate is None:
                    return None

    if end_date is not None and candidate > end_date:
        return None

    return candidate

---
title: How to Prevent Double Bookings in Django with select_for_update() on the Parent
  Row
diataxis: How-to Guide
domain: programming
topic: python
source: DEV.to Tech News
source_url: https://dev.to/pranayakd/how-i-prevented-double-bookings-in-a-django-car-rental-platform-using-selectforupdate-2ifd
date: 2026-12-19
keywords:
- knowledge-base
- python
- programming
- how-to
---
# How to Prevent Double Bookings in Django with `select_for_update()` on the Parent Row

A plain "check availability, then insert" guard fails under concurrent requests: two users booking the same car for overlapping dates in the same millisecond both see `exists() == False` and both inserts commit. The pattern that fixes it in Django + PostgreSQL: **lock the parent resource row** (the `Car`), not the child rows (the bookings) — because the conflicting booking rows *may not exist yet* and therefore cannot be locked. See the companion diagram [django-select-for-update-double-booking.excalidraw](django-select-for-update-double-booking.svg).

## The broken pattern

```python
# Unsafe under concurrent requests — TOCTOU race between exists() and create()
overlap = Booking.objects.filter(
    car=car,
    status="confirmed",
    start_time__lt=end_time,
    end_time__gt=start_time,
).exists()

if not overlap:
    Booking.objects.create(car=car, start_time=start_time, end_time=end_time)
```

Request A and Request B both run `.exists()`, both get `False`, both `.create()`. Two confirmed drivers, one car.

## The fix: row-level lock on the parent inside `transaction.atomic()`

```python
from django.core.exceptions import ValidationError
from django.db import transaction

def create_booking_safely(*, user, car_id, start_time, end_time):
    if end_time <= start_time:
        raise ValidationError("Drop-off time must be after pick-up time.")

    with transaction.atomic():
        # Serialize concurrent attempts targeting this exact vehicle
        car = Car.objects.select_for_update().get(pk=car_id)

        conflict = Booking.objects.filter(
            car=car,
            status__in=["confirmed", "active"],
            start_time__lt=end_time,
            end_time__gt=start_time,
        ).exists()

        if conflict:
            raise ValidationError("This vehicle is already booked for the selected window.")

        return Booking.objects.create(
            user=user, car=car, start_time=start_time, end_time=end_time,
            status="pending",
        )
```

Why this works well:

- `SELECT ... FOR UPDATE` on the `Car` row makes every concurrent checkout **for that specific car** queue behind PostgreSQL's row lock; bookings for *other* cars continue in parallel with zero contention.
- The lock is released automatically at `commit`/`rollback` because the query and the insert share one `transaction.atomic()` block.
- `select_for_update()` must run inside a transaction — Django raises otherwise.

## The overlap formula (half-open intervals)

Two intervals `[start_time, end_time)` and `[a, b)` overlap **iff**:

```
existing.start_time < new.end_time  AND  existing.end_time > new.start_time
```

This is exactly the Django filter `start_time__lt=end_time, end_time__gt=start_time`. Touching trips (A ends 10:00, B starts 10:00) are allowed with no false conflict. The author covered this with 275 unit tests spanning overlapping / touching / non-overlapping windows.

## Alternatives and layering

| Mechanism | When it fits |
|---|---|
| `select_for_update()` on parent row | Default for booking/inventory flows in Django + PostgreSQL |
| `select_for_update(nowait=True)` / `skip_locked=True` | Fail fast instead of waiting; `skip_locked` for work-queue style claiming of rows |
| `EXCLUDE USING gist` constraint (`btree_gist`) | Database-enforced belt-and-braces that survives application bugs: `ALTER TABLE bookings ADD CONSTRAINT no_overlap EXCLUDE USING gist (car_id WITH =, tsrange(start_time, end_time) WITH &&);` |
| Redis / advisory locks | Cross-process coordination when the rows to lock do not exist yet, or multi-store flows |

The application-level lock and the `EXCLUDE` constraint are complementary: the lock serialises the check, the constraint makes the invariant unbreakable even if a code path forgets the lock.

## Related notes

- Python-Domain-Modeling/howto-pessimistic-locking-select-for-update-sqlalchemy.md — the same pessimistic-locking idea in SQLAlchemy, locking the aggregate root
- [../databases/example-postgres-advisory-lock-booking-capacity.md](../../../examples/programming/databases/example-postgres-advisory-lock-booking-capacity.md) — advisory locks for capacity counters

## References

- [How I Prevented Double Bookings in a Django Car Rental Platform Using select_for_update() — DEV.to (Pranaya Kumar Dash)](https://dev.to/pranayakd/how-i-prevented-double-bookings-in-a-django-car-rental-platform-using-selectforupdate-2ifd)
- [Django docs: QuerySet.select_for_update()](https://docs.djangoproject.com/en/stable/ref/models/querysets/#select-for-update)
- [PostgreSQL docs: EXCLUDE constraints and range operators](https://www.postgresql.org/docs/current/sql-createtable.html#SQL-CREATETABLE-EXCLUDE)
- [Rentora source code (reference implementation)](https://github.com/PranayaKD/Rentora)

---
title: Python Logging Tutorial — Replacing print() with the logging Module
diataxis: How-to Guide
domain: programming
topic: python
source: DEV.to Tech News
source_url: https://dev.to/sameerqaisar17/python-logging-how-to-stop-using-print-for-debugging-54b6
date: 2026-12-15
keywords:
- knowledge-base
- python
- programming
- how-to
---
# Python Logging Tutorial — Replacing print() with the logging Module

A beginner-oriented walkthrough of moving from `print()`-based debugging to Python's standard-library `logging` module. The core idea: **`print()` is for output; `logging` is for diagnostics** — they are different tools, and mixing them makes output hard to parse.

## Why print() breaks down as a debug tool

```python
def divide(a, b):
    print("Starting divide")
    print(f"a = {a}, b = {b}")
    result = a / b
    print(f"Result: {result}")
    return result
```

Problems with this approach:

- You have to delete the statements later — or leave messy output in production.
- No timestamps, no severity levels, no file output.
- You can't turn it off without editing code.
- Every debug session becomes a cleanup job.

## The replacement: logging basics

```python
import logging

logging.basicConfig(level=logging.INFO)

def divide(a, b):
    logging.info("Starting divide")
    logging.debug(f"a = {a}, b = {b}")
    result = a / b
    logging.info(f"Result: {result}")
    return result
```

Output at `level=INFO`:

```
INFO:root:Starting divide
INFO:root:Result: 5.0
```

Notice the **debug line did not print** — messages below the configured level are hidden by default. Set the level once and all messages below it disappear without touching call sites.

## The five log levels

| Level | When to use |
| --- | --- |
| `DEBUG` | Detailed info for diagnosing a problem |
| `INFO` | Confirmation that things are working |
| `WARNING` | Something unexpected, but not breaking |
| `ERROR` | Something failed |
| `CRITICAL` | The program cannot continue |

## Logging to a file

```python
import logging

logging.basicConfig(
    filename="app.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logging.info("App started")
logging.warning("Low disk space")
logging.error("Could not connect to database")
```

Resulting `app.log`:

```
2026-10-10 14:32:01,234 - INFO - App started
2026-10-10 14:32:01,235 - WARNING - Low disk space
2026-10-10 14:32:01,236 - ERROR - Could not connect to database
```

Now you have timestamps, levels, and a permanent record.

## The most useful combination: try/except + logging.exception()

```python
import logging

logging.basicConfig(level=logging.INFO)

try:
    result = 10 / 0
except ZeroDivisionError:
    logging.exception("Division failed")
```

`logging.exception()` automatically includes the **full traceback** — no more losing the error context. (Call it only inside an `except` block; outside one it logs a "No exception" placeholder.)

## Common beginner mistakes

1. **Forgetting to set the level.** Without `level=logging.INFO`, only warnings and above show up (the default root level is WARNING).
2. **Using print() and logging together.** Pick one — mixing them makes output hard to parse.
3. **Logging sensitive data.** Log levels don't protect secrets; never log credentials, tokens, or PII at any level.

## Beyond basicConfig: named loggers per module

`basicConfig` is fine for scripts; for multi-module apps the standard-library [Logging Cookbook](https://docs.python.org/3/howto/logging-cookbook.html) pattern is **named loggers**: `logging.getLogger("spam_application")` returns the *same* logger object across modules in the process, so a parent logger configured in one module (with its handlers and formatters) receives messages from child loggers in others. Give each handler its own level so a file can keep DEBUG while the console only shows ERROR:

```python
import logging

logger = logging.getLogger("spam_application")
logger.setLevel(logging.DEBUG)

fh = logging.FileHandler("spam.log")
fh.setLevel(logging.DEBUG)

ch = logging.StreamHandler()
ch.setLevel(logging.ERROR)

formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
fh.setFormatter(formatter)
ch.setFormatter(formatter)
logger.addHandler(fh)
logger.addHandler(ch)
```

In library code, log with a module-scoped logger (`logging.getLogger(__name__)`) and let the *application* configure handlers — never call `basicConfig()` from inside a library. Libraries should attach only a `NullHandler` to their top-level logger; they must never call `basicConfig()` *or* `dictConfig()` themselves.

## Production: dictConfig instead of basicConfig

`basicConfig` is a script-level convenience; the production idiom is a single **`logging.config.dictConfig()`** call at application startup. One declarative dict configures version, disable_existing_loggers, formatters, handlers (class + level + formatter), and the per-logger tree — no import side effects, no handler-attachment races, and it's easy to load from a file or environment:

```python
import logging.config

LOGGING_CONFIG = {
    "version": 1,
    "disable_existing_loggers": False,   # keep third-party lib loggers alive
    "formatters": {
        "standard": {"format": "%(asctime)s [%(levelname)s] %(name)s: %(message)s"},
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "level": "INFO",
            "formatter": "standard",
            "stream": "ext://sys.stderr",
        },
        "file": {
            "class": "logging.handlers.RotatingFileHandler",
            "level": "DEBUG",
            "formatter": "standard",
            "filename": "app.log",
            "maxBytes": 10_000_000,
            "backupCount": 5,
        },
    },
    "loggers": {
        "": {"handlers": ["console"], "level": "WARNING"},          # root
        "myapp": {"handlers": ["console", "file"], "level": "DEBUG",
                  "propagate": False},
    },
}

logging.config.dictConfig(LOGGING_CONFIG)
```

Production checklist beyond this tutorial's scope:

- **Use `RotatingFileHandler`/`TimedRotatingFileHandler`** — a plain `filename=` in `basicConfig` never rotates and will fill the disk.
- **Use lazy percent-style args** — `logger.info("user %s logged in", user_id)`, not an f-string: the formatting is skipped entirely when the level is disabled.
- **Pass exceptions correctly** — `logger.exception(...)` inside `except`, or `logger.error(..., exc_info=True)` anywhere.
- **Structured/JSON logging** for anything aggregated (ELK/Loki): either a JSON formatter on the stdlib, or [structlog](https://www.structlog.org/) binding correlation IDs via `contextvars` (a 2026-standard pattern for request tracing in FastAPI/Django middleware).
- **`disable_existing_loggers: False`** unless you fully own the logger tree, otherwise third-party library logging silently vanishes.

## Key takeaways

- `logging.basicConfig()` sets the format, level, and destination in one call.
- Log levels let you control verbosity without changing code.
- `logging.exception()` captures tracebacks automatically inside handlers.
- Log to a file for anything you want to keep; log to console during development.
- Named loggers + per-handler levels scale `logging` to multi-module apps without touching call sites.

## References

- [Python Logging: How to Stop Using print() for Debugging (DEV.to)](https://dev.to/sameerqaisar17/python-logging-how-to-stop-using-print-for-debugging-54b6)
- [Python logging module documentation](https://docs.python.org/3/library/logging.html)
- [Logging Cookbook (official recipes: named loggers, handlers, formatters)](https://docs.python.org/3/howto/logging-cookbook.html)
- [logging.config — Logging configuration (official dictConfig reference)](https://docs.python.org/3.14/library/logging.config.html)
- [logging.handlers — RotatingFileHandler / TimedRotatingFileHandler](https://docs.python.org/3/library/logging.handlers.html)
- [structlog (structured logging with contextvars correlation IDs)](https://www.structlog.org/)

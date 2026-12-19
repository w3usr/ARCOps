"""One JSON object per log line (TR-33), so the journal can be searched by field. A log call adds
its own fields with `extra={"fields": {...}}`; they sit beside the time, level, logger and message."""

import json
import logging
from datetime import UTC, datetime


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        line = {
            "ts": datetime.fromtimestamp(record.created, UTC).isoformat(timespec="milliseconds"),
            "level": record.levelname,
            "logger": record.name,
            "msg": record.getMessage(),
        }
        line.update(getattr(record, "fields", {}))
        if record.exc_info:
            line["exc"] = self.formatException(record.exc_info)
        return json.dumps(line, default=str)


class RouteNotPath(logging.Filter):
    """Django's request logger names the path ("Internal Server Error: /join/<token>/"), and a path
    can carry a live token. This puts the route the request matched in its place, as the request
    line (apps.ops.middleware) names it; an unmatched path keeps its first segment only."""

    def filter(self, record: logging.LogRecord) -> bool:
        request = getattr(record, "request", None)
        if request is not None and isinstance(record.args, tuple):
            match = getattr(request, "resolver_match", None)
            head, _, rest = request.path.lstrip("/").partition("/")
            route = f"/{match.route}" if match else (f"/{head}/…" if rest else f"/{head}")
            path = request.path.encode("unicode_escape").decode("ascii")  # as django.utils.log
            record.args = tuple(route if a == path else a for a in record.args)
        return True

"""What follows a change to a request once it is committed: the notices it
causes (`notices.py`) and the scorecard weeks it touched (`feeds.py`). A
failure here is logged and never undoes the change."""

from __future__ import annotations

import logging

log = logging.getLogger(__name__)


def changed(request_id, *, weeks=(), told=None) -> None:
    from .models import LoggedRequest

    req = LoggedRequest.all_objects.select_related("company", "type", "tenant").filter(
        pk=request_id).first()
    if req is None:
        return
    for name, run in (("notices", _notices), ("scorecard", _scorecard)):
        try:
            run(req, weeks=weeks, told=told)
        except Exception:                               # noqa: BLE001
            log.exception("requests: %s after a change to %s not done", name, request_id)


def _notices(req, *, weeks, told):
    from . import notices

    if told == "logged":
        notices.logged(req)
    elif told and told.startswith("reassigned:"):
        notices.reassigned(req, told.split(":", 1)[1])


def _scorecard(req, *, weeks, told):
    """The weeks the change touched, reread at once (`feeds.reread`)."""
    from . import feeds

    if weeks:
        feeds.reread(req.company, req.type_id, days=weeks)

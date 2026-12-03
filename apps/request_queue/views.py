"""Requests (docs/p18_requests.md). Everyone outside `access.py`'s table, and
everyone for a company with requests off, gets a 404.

GET   /api/requests/companies                      companies whose requests I see
GET   /api/requests/companies/<id>                 the queue (?view=open|due_today|
                                                    past_due|confirmed|withdrawn|all, ?q=)
POST  /api/requests/companies/<id>                 log a request
GET   /api/requests/companies/<id>/form            what the log form needs
GET   /api/requests/companies/<id>/preview         ?type=&arrived=: the due day, and late
GET   /api/requests/companies/<id>/settings        the settings; PUT to change them
GET   /api/requests/<id>                           a request's page
POST  /api/requests/<id>/step                      {step, line}
POST  /api/requests/<id>/confirm
POST  /api/requests/<id>/reassign                  {assignee}
POST  /api/requests/<id>/edit                      {changes, reason}
POST  /api/requests/<id>/correct                   {field, value, reason}
POST  /api/requests/<id>/withdraw                  {reason}
"""

from __future__ import annotations

from django.http import Http404
from django.utils import timezone
from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from . import access, payloads, services
from .models import RequestType


class Base(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def handle_exception(self, exc):
        if isinstance(exc, services.Refused):
            return Response({"detail": str(exc)}, status=exc.status)
        return super().handle_exception(exc)


class CompaniesView(Base):
    def get(self, request):
        rows = [{"id": str(c.pk), "name": c.name}
                for c in access.companies_for(getattr(request, "membership", None))
                .order_by("name")]
        return Response({"companies": rows})


class QueueView(Base):
    def get(self, request, company_id):
        company, who = access.company_or_404(request, company_id)
        view = request.query_params.get("view") or "open"
        if view not in payloads.VIEWS:
            view = "open"
        q = (request.query_params.get("q") or "").strip()[:100]
        return Response(payloads.queue(company, who, view=view, q=q, now=timezone.now()))

    def post(self, request, company_id):
        company, who = access.company_or_404(request, company_id)
        d = request.data
        req = services.log(company, who, request.user, type_id=d.get("type"),
                           arrived_on=d.get("arrived_on"), arrived_by=d.get("arrived_by"),
                           words=d.get("words"), values=d.get("values"),
                           follows_id=d.get("follows"))
        return Response(payloads.request_page(req, who, now=timezone.now()), status=201)


class FormView(Base):
    def get(self, request, company_id):
        company, who = access.company_or_404(request, company_id)
        if not who.logs:
            raise services.Refused("Only people at the company who aren't Viewers log "
                                   "requests.", 403)
        return Response(payloads.form(company, now=timezone.now()))


class PreviewView(Base):
    def get(self, request, company_id):
        company, who = access.company_or_404(request, company_id)
        type_id = request.query_params.get("type")
        type_ = RequestType.all_objects.filter(pk=type_id, company=company,
                                               archived_at__isnull=True).first() \
            if access._uuid(type_id) else None
        if type_ is None:
            raise Http404
        arrived = services._day(request.query_params.get("arrived"), "The day it arrived")
        return Response(services.preview(company, type_, arrived))


class SettingsView(Base):
    def get(self, request, company_id):
        company, who = access.company_or_404(request, company_id)
        if not who.settles:
            raise Http404
        return Response(payloads.settings(company))

    def put(self, request, company_id):
        company, who = access.company_or_404(request, company_id)
        if not who.settles:
            raise Http404
        d = request.data
        services.save_settings(company, who, request.user, type_id=d.get("type"),
                               deadline_days=d.get("deadline_days"),
                               assignee_id=d.get("assignee"), time_zone=d.get("time_zone"),
                               weekdays=d.get("weekdays"), closed=d.get("closed"))
        return Response(payloads.settings(company))


class RequestView(Base):
    def get(self, request, request_id):
        req, who = access.request_or_404(request, request_id)
        return Response(payloads.request_page(req, who, now=timezone.now()))


class ActionView(Base):
    """POST /api/requests/<id>/<action>."""

    def post(self, request, request_id, action):
        req, who = access.request_or_404(request, request_id)
        d = request.data
        user = request.user
        if action == "step":
            req = services.record_step(req, who, user, step=d.get("step"), line=d.get("line"))
        elif action == "confirm":
            req = services.confirm(req, who, user)
        elif action == "reassign":
            req = services.reassign(req, who, user, assignee_id=d.get("assignee"))
        elif action == "edit":
            req = services.edit(req, who, user, changes=d.get("changes"),
                                reason=d.get("reason"))
        elif action == "correct":
            req = services.correct(req, who, user, field=d.get("field"), value=d.get("value"),
                                   reason=d.get("reason"))
        elif action == "withdraw":
            req = services.withdraw(req, who, user, reason=d.get("reason"))
        else:
            raise Http404
        req.refresh_from_db()
        return Response(payloads.request_page(req, who, now=timezone.now()))

"""Shared by the P18 Requests tests: a company with Requests on (the preset
calendar and the owner rate type), its people, and calls to the API on a
pinned clock. Nothing here reads the real date."""

from __future__ import annotations

import json
from datetime import date

import pytest
from django.test import Client, TestCase

from apps.agreements.models import StaffAccess
from apps.request_queue import presets
from apps.request_queue.models import BusinessCalendar, ClosedDay, RequestType
from apps.tenancy.demo.clock import at, moment

from .conftest import _member
from .factories import ClientTeamMemberFactory

#: Wednesday, February 3, 2027, 10:00 in Denver.
NOW = moment(date(2027, 2, 3), 10)
VALUES = {"homeowner": "Pat Owner", "unit": "Silver Star 204", "number_means": "Net to the owner"}


# ------------------------------------------------------------ the company

def switch_on(company, assignee_user, *, deadline=2):
    """Requests on for `company`: the preset calendar and the owner rate type."""
    company.requests_enabled = True
    company.save(update_fields=["requests_enabled"])
    first = presets.FIRST_CALENDAR
    BusinessCalendar.all_objects.create(tenant_id=company.tenant_id, company=company,
                                        time_zone=first["time_zone"],
                                        weekdays=list(first["weekdays"]))
    for day, name in first["closed"]:
        ClosedDay.all_objects.create(tenant_id=company.tenant_id, company=company, day=day,
                                     name=name)
    preset = presets.TYPES["owner_rate_change"]
    return RequestType.all_objects.create(
        tenant_id=company.tenant_id, company=company, key="owner_rate_change",
        name=preset["name"], deadline_days=deadline, assignee=assignee_user,
        words_label=preset["words_label"], fields=preset["fields"])


def person(tenant, company, level="member", *, ticked=False, role="ECC"):
    m = _member(tenant, role, company=company)
    if role == "ECC":
        ClientTeamMemberFactory(tenant=tenant, membership=m, level=level)
    if ticked:
        StaffAccess.all_objects.create(tenant=tenant, company=company, user=m.user,
                                       requests_manage=True)
    return m


@pytest.fixture
def skyrun(fcc):
    return fcc.client_company


@pytest.fixture
def matt(seeded_tenant, skyrun):
    return person(seeded_tenant, skyrun)


@pytest.fixture
def rate(skyrun, matt):
    return switch_on(skyrun, matt.user)


@pytest.fixture
def manager(seeded_tenant, skyrun):
    return person(seeded_tenant, skyrun, ticked=True)


@pytest.fixture
def manager2(seeded_tenant, skyrun):
    return person(seeded_tenant, skyrun, ticked=True)


@pytest.fixture
def member(seeded_tenant, skyrun):
    return person(seeded_tenant, skyrun)


@pytest.fixture
def viewer(seeded_tenant, skyrun):
    return person(seeded_tenant, skyrun, level="viewer")


# ------------------------------------------------------------ calling the API

def call(who, method, url, body=None, *, when=NOW):
    """One request as `who`, signed in at `when`, on the clock pinned there.
    What a change does once committed (its notices, the scorecard) runs at
    the end, as it does after a real request."""
    with at(when), TestCase.captureOnCommitCallbacks(execute=True):
        client = Client()
        client.force_login(who.user)
        kwargs = {"content_type": "application/json"}
        if body is not None:
            kwargs["data"] = json.dumps(body)
        return getattr(client, method)(url, **kwargs)


def log(who, company, rate_type, *, arrived="2027-02-01", values=None, words="Please set "
        "$289 a night for July 1-7, net to me.", follows=None, when=NOW):
    body = {"type": str(rate_type.pk), "arrived_on": arrived, "arrived_by": "email",
            "words": words, "values": VALUES if values is None else values}
    if follows:
        body["follows"] = str(follows)
    return call(who, "post", f"/api/requests/companies/{company.pk}", body, when=when)


def logged(who, company, rate_type, **kwargs) -> dict:
    r = log(who, company, rate_type, **kwargs)
    assert r.status_code == 201, r.content
    return r.json()


def act(who, req_id, action, body=None, *, when=NOW):
    return call(who, "post", f"/api/requests/{req_id}/{action}", body or {}, when=when)


def detail(r) -> str:
    return r.json().get("detail", "")

"""Who may see and do what with a company's requests (docs/p18_requests.md,
"People").

| Who | Can |
|---|---|
| Anyone at the company who isn't only a Viewer | log a request; see the whole queue |
| The assignee | the above; record Implemented or Declined, and Confirmed |
| Managers (the "Requests: manage" tick) | the above, on any request; reassign; edit, withdraw and correct times with a reason |
| Client owner | everything managers can; the settings |
| Viewer | see the queue |
| Practice owner | see everything; the settings; correct times with a reason |
| Associate assigned to the company | see everything, read only |
| Assistant, unassigned associate, anyone else | nothing: every route is a 404 |

Bryan's rule sits over all of it, whatever the role or ticks: nobody corrects
a time on, edits or withdraws a request that is or ever was assigned to them,
and nobody corrects a step they recorded themselves (`rule_refusal`).

While someone acts as another person nothing here changes anything; viewing
works (as owner agreements and intake's send).
"""

from __future__ import annotations

import uuid

from django.http import Http404

from apps.tenancy.models import ClientAssignment, Membership, Role

ASSIGNED = "This request is or was assigned to you, so someone else must make this change."
RECORDED = "You recorded this step, so someone else must correct it."


def is_on(company) -> bool:
    return bool(company is not None and company.is_client_company
                and company.deleted_at is None and company.requests_enabled)


def _uuid(value) -> bool:
    try:
        uuid.UUID(str(value))
        return True
    except (TypeError, ValueError):
        return False


def _assigned(user_id, company) -> bool:
    return ClientAssignment.all_objects.filter(
        tenant_id=company.tenant_id, user_id=user_id, company=company,
        removed_at__isnull=True).exists()


class Access:
    """One person's standing on one company's requests, read once a request."""

    def __init__(self, membership, company):
        self.membership = membership
        self.company = company
        self.user_id = membership.user_id if membership else None
        role = membership.role if membership else None
        live = bool(membership and membership.revoked_at is None
                    and company is not None and membership.tenant_id == company.tenant_id)
        self.practice_owner = live and role == Role.FF
        self.associate = live and role == Role.CF and _assigned(membership.user_id, company)
        self.client = live and role in (Role.FCC, Role.ECC) \
            and membership.client_company_id == company.pk
        self.client_owner = self.client and role == Role.FCC
        self.only_looks = False
        self.ticked = False
        if self.client and not self.client_owner:
            from apps.agreements.models import StaffAccess
            from apps.work.permissions import ClientScope

            self.only_looks = ClientScope(membership).only_looks
            self.ticked = StaffAccess.all_objects.filter(
                company=company, user_id=membership.user_id, requests_manage=True).exists()

    # --- what it adds up to ---------------------------------------------------

    @property
    def sees(self) -> bool:
        return is_on(self.company) and (self.practice_owner or self.associate or self.client)

    @property
    def logs(self) -> bool:
        return self.sees and self.client and not self.only_looks

    @property
    def manages(self) -> bool:
        """Managers and the client owner. A Viewer ticked for it is still a
        Viewer: they change nothing."""
        return self.sees and (self.client_owner or (self.ticked and self.logs))

    @property
    def settles(self) -> bool:
        """The settings: the type's deadline and assignee, and the calendar."""
        return self.sees and (self.practice_owner or self.client_owner)

    @property
    def corrects(self) -> bool:
        """Correcting times (within Bryan's rule): managers, the client owner
        and the practice owner."""
        return self.manages or (self.sees and self.practice_owner)

    def records_steps_on(self, req) -> bool:
        return req.withdrawn_at is None and (
            self.manages or (self.logs and req.assignee_id is not None
                             and req.assignee_id == self.user_id))


def ever_assigned(req) -> set:
    """Everyone the request is or ever was assigned to, from its history."""
    from .models import RequestEvent

    ids = {str(req.assignee_id)} if req.assignee_id else set()
    for new in RequestEvent.all_objects.filter(
            request=req, kind__in=[RequestEvent.Kind.LOGGED, RequestEvent.Kind.REASSIGNED],
            field="assignee").values_list("new", flat=True):
        if new:
            ids.add(str(new))
    return ids


def rule_refusal(req, user_id, *, step: str | None = None) -> str:
    """Bryan's rule: "" if it doesn't stop this person, else why it does.
    `step` is "step" or "confirmed" when correcting that step's time."""
    if user_id is None:
        return ASSIGNED
    if str(user_id) in ever_assigned(req):
        return ASSIGNED
    if step == "step" and req.step_by_id == user_id:
        return RECORDED
    if step == "confirmed" and req.confirmed_by_id == user_id:
        return RECORDED
    return ""


# --- companies and routes -----------------------------------------------------

def companies_for(membership):
    """The companies whose requests this person sees (switched on)."""
    from apps.crm.models import Company

    if membership is None or membership.revoked_at is not None:
        return Company.objects.none()
    qs = Company.all_objects.filter(tenant_id=membership.tenant_id, deleted_at__isnull=True,
                                    is_client_company=True, requests_enabled=True)
    if membership.role == Role.FF:
        return qs
    if membership.role == Role.CF:
        assigned = ClientAssignment.all_objects.filter(
            tenant_id=membership.tenant_id, user_id=membership.user_id,
            removed_at__isnull=True).values_list("company_id", flat=True)
        return qs.filter(pk__in=assigned)
    if membership.role in (Role.FCC, Role.ECC):
        return qs.filter(pk=membership.client_company_id)
    return qs.none()


def has_requests(membership) -> bool:
    return companies_for(membership).exists()


def company_or_404(request, company_id):
    """(company, access) if this person sees the company's requests; 404
    otherwise, as if nothing were there."""
    membership = getattr(request, "membership", None)
    if membership is None or not _uuid(company_id):
        raise Http404
    company = companies_for(membership).filter(pk=company_id).first()
    if company is None:
        raise Http404
    access = Access(membership, company)
    if not access.sees:
        raise Http404
    return company, access


def request_or_404(request, request_id):
    """(the request, access), or 404."""
    from .models import LoggedRequest

    membership = getattr(request, "membership", None)
    if membership is None or not _uuid(request_id):
        raise Http404
    req = (LoggedRequest.all_objects.select_related("company", "type")
           .filter(pk=request_id, tenant_id=membership.tenant_id).first())
    if req is None:
        raise Http404
    access = Access(membership, req.company)
    if not access.sees:
        raise Http404
    return req, access


def users_who_may_be_assigned(company) -> list:
    """Active users of the company who aren't only Viewers: who a request or
    the type may be assigned to. Never a practice user."""
    from django.contrib.auth import get_user_model

    from apps.work.permissions import ClientScope

    people = []
    for m in (Membership.all_objects.select_related("user")
              .filter(tenant_id=company.tenant_id, client_company=company,
                      role__in=[Role.FCC, Role.ECC], revoked_at__isnull=True,
                      user__is_active=True)):
        if m.role == Role.FCC or not ClientScope(m).only_looks:
            people.append(m.user)
    return sorted(people, key=lambda u: ((u.full_name or "").lower(), u.email.lower())) \
        if people else list(get_user_model().objects.none())


def may_be_assigned(company, user_id) -> bool:
    return any(str(u.pk) == str(user_id) for u in users_who_may_be_assigned(company))


def told(company) -> set:
    """Who hears "due today" and "passed" besides the assignee: managers (the
    tick, not only Viewers) and the client owner."""
    from apps.agreements.models import StaffAccess

    ids = set()
    for m in Membership.all_objects.filter(tenant_id=company.tenant_id, client_company=company,
                                           role__in=[Role.FCC, Role.ECC],
                                           revoked_at__isnull=True, user__is_active=True):
        if m.role == Role.FCC:
            ids.add(m.user_id)
    ticked = set(StaffAccess.all_objects.filter(company=company, requests_manage=True)
                 .values_list("user_id", flat=True))
    for u in users_who_may_be_assigned(company):
        if u.pk in ticked:
            ids.add(u.pk)
    return ids

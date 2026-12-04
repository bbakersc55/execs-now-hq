"""Switch Requests on or off for one client company (docs/p18_requests.md,
"The command").

    python manage.py request_queue <company-id>                  says whether it's on
    python manage.py request_queue <company-id> on --type owner_rate_change \\
            --assignee <email> --page Reservations
    python manage.py request_queue <company-id> off

Requests are Bryan's practice's alone, for SkyRun Park City: not a feature
offered to other clients or practices. So there is no switch in the app; it
is switched here, by Bryan, in the Railway shell. The company's id is the
last part of its page's address (/companies/<id>).

On needs a client company, an assignee who is an active user of the company
and more than a Viewer, and a page of that name on the company's scorecard.
The first time it makes the calendar, the type (from `presets.TYPES`) and the
two scorecard KPIs, with the assignee as their owner. Run again it changes
nothing that exists: it finds the KPIs by their feed, never by name or page,
so a renamed, moved or archived one is never made again. Off hides
everything again and keeps every request. Both are recorded in the audit log.
"""

from __future__ import annotations

import uuid

from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Switch Requests on or off for one client company."

    def add_arguments(self, parser):
        parser.add_argument("company_id")
        parser.add_argument("state", nargs="?", choices=["on", "off"])
        parser.add_argument("--type", dest="type_key", default="")
        parser.add_argument("--assignee", default="")
        parser.add_argument("--page", default="")

    def handle(self, *args, company_id, state, type_key, assignee, page, **options):
        from apps.crm.models import Company
        from apps.tenancy.context import tenant_context
        from apps.tenancy.models import AuditEvent

        from ... import setup

        try:
            pk = uuid.UUID(str(company_id))
        except ValueError:
            raise CommandError(f"{company_id!r} isn't a company id.") from None
        company = (Company.all_objects.select_related("tenant")
                   .filter(pk=pk, deleted_at__isnull=True).first())
        if company is None:
            raise CommandError("No company has that id.")
        where = f"{company.name} (practice: {company.tenant.name})"
        if state is None:
            self.stdout.write(f"Requests are {'on' if company.requests_enabled else 'off'} "
                              f"for {where}.")
            for line in setup.describe(company):
                self.stdout.write(f"  {line}")
            return
        if not company.is_client_company:
            raise CommandError(f"{where} isn't a client company.")
        if state == "off":
            if not company.requests_enabled:
                self.stdout.write(f"Requests were already off for {where}. Nothing changed.")
                return
            with tenant_context(company.tenant_id):
                company.requests_enabled = False
                company.save(update_fields=["requests_enabled"])
                AuditEvent.all_objects.create(
                    tenant_id=company.tenant_id, actor=None, verb="requests.switched",
                    target_type="company", target_id=company.pk,
                    payload={"enabled": False, "by": "manage.py request_queue"})
            self.stdout.write(f"Requests are now off for {where}. Every request is kept.")
            return
        with tenant_context(company.tenant_id):
            try:
                made = setup.switch_on(company, type_key=type_key, assignee_email=assignee,
                                       page_name=page)
            except setup.SetupRefused as exc:
                raise CommandError(str(exc)) from None
        for line in made:
            self.stdout.write(f"  {line}")
        self.stdout.write(f"Requests are now on for {where}.")

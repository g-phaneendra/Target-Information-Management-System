import calendar
import logging

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.mail import EmailMessage

from .models import Achievement
from .pdf import build_achievement_ack_pdf

logger = logging.getLogger(__name__)


def send_achievement_ack_email(achievement_id):
    """Runs in the Django Q worker process, not the request/response cycle.
    Generates the ack PDF, saves it on the row, and emails the submitter + admin."""

    achievement = Achievement.objects.select_related("entity", "submitted_by").get(id=achievement_id)

    pdf_bytes = build_achievement_ack_pdf(achievement)
    filename = f"{achievement.ack_number}.pdf"
    achievement.ack_pdf.save(filename, ContentFile(pdf_bytes), save=True)

    month_name = calendar.month_name[achievement.month]
    recipients = [achievement.submitted_by.email]
    if settings.ADMIN_NOTIFICATION_EMAIL:
        recipients.append(settings.ADMIN_NOTIFICATION_EMAIL)

    message = EmailMessage(
        subject=f"TIMS acknowledgement: {achievement.entity.name} achievement, {month_name} {achievement.year}",
        body=(
            f"An achievement report for {achievement.entity.name}, {month_name} {achievement.year}, "
            f"has been submitted by {achievement.submitted_by.name}.\n\n"
            f"Acknowledgement number: {achievement.ack_number}\n"
            f"The generated acknowledgement is attached."
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=recipients,
    )
    message.attach(filename, pdf_bytes, "application/pdf")
    message.send(fail_silently=False)
    logger.info("Sent achievement ack email for %s", achievement.ack_number)


def send_duplicate_alert_email(matched_achievement_id, attempted_by_email, entity_name, month, year):
    """Notifies the admin whenever the DB's unique_together constraint blocks
    a resubmission attempt (layer 2/3 of the duplicate guard)."""

    if not settings.ADMIN_NOTIFICATION_EMAIL:
        return

    month_name = calendar.month_name[month]
    body = (
        f"A duplicate achievement submission was blocked.\n\n"
        f"Entity: {entity_name}\nMonth: {month_name} {year}\n"
        f"Attempted by: {attempted_by_email}\n"
    )
    if matched_achievement_id:
        body += f"Matches existing achievement: {matched_achievement_id}\n"

    message = EmailMessage(
        subject=f"TIMS duplicate submission alert: {entity_name}, {month_name} {year}",
        body=body,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[settings.ADMIN_NOTIFICATION_EMAIL],
    )
    message.send(fail_silently=False)
    logger.info("Sent duplicate alert email for %s %s/%s", entity_name, month, year)

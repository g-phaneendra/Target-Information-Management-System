import os

from django.conf import settings
from rest_framework.exceptions import ValidationError


def validate_evidence_file(uploaded_file):
    ext = os.path.splitext(uploaded_file.name)[1].lower()
    if ext not in settings.ALLOWED_EVIDENCE_EXTENSIONS:
        raise ValidationError(
            f"'{uploaded_file.name}' has an unsupported file type. "
            f"Allowed: {', '.join(settings.ALLOWED_EVIDENCE_EXTENSIONS)}."
        )
    max_bytes = settings.MAX_EVIDENCE_FILE_MB * 1024 * 1024
    if uploaded_file.size > max_bytes:
        raise ValidationError(
            f"'{uploaded_file.name}' is larger than {settings.MAX_EVIDENCE_FILE_MB} MB."
        )

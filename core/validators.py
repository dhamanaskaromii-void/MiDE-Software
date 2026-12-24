import re

from django.core.exceptions import ValidationError


def validate_indian_mobile(value):
    """Validate and normalize an Indian mobile number to 10 digits."""
    if value is None:
        raise ValidationError("Mobile number is required.")

    phone = str(value).strip()
    # Permit common human formatting, but reject all other characters.
    phone = re.sub(r"[\s\-()]", "", phone)

    if phone.startswith("+91"):
        phone = phone[3:]
    elif phone.startswith("91") and len(phone) == 12:
        phone = phone[2:]

    if not re.fullmatch(r"[6-9][0-9]{9}", phone):
        raise ValidationError(
            "Enter a valid 10-digit Indian mobile number "
            "starting with 6, 7, 8 or 9."
        )

    return phone


def validate_optional_email(value):
    """Normalize an optional email; EmailField validates its format."""
    if not value:
        return ""
    return value.strip().lower()

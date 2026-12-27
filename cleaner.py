# Copyright © 2026 Ellen Red. All rights reserved.


from decimal import Decimal, InvalidOperation

MAX_BTC = Decimal("21000000")

def is_btc_amount_valid(amount_str: str) -> tuple[bool, str]:
    s = amount_str.strip()

    if not s:
        return False, "The field cannot be empty. Please enter a tBTC amount. Correct format: 0.12345678"

    if s.startswith("-"):
        return False, "Negative values are not allowed. Please enter a positive number. Correct format: 0.12345678"

    if "." in s:
        parts = s.split(".")
        if len(parts) > 2:
            return False, "Invalid format: More than one decimal point. Correct format: 0.12345678"
        integer_part, fractional_part = parts
    else:
        integer_part = s
        fractional_part = ""

    if not integer_part:
        return False, "The integer part is required. Correct format: 0.12345678"

    if not integer_part.isdigit():
        return False, "The integer part must contain only digits. Correct format: 0.12345678"

    if fractional_part:
        if not fractional_part.isdigit():
            return False, "The fractional part must contain only digits. Correct format: 0.12345678"
        if len(fractional_part) > 8:
            return False, (
                "Too many decimal places. Correct format: 0.12345678"
            )

    try:
        value = Decimal(s)

        if value > MAX_BTC:
            return False, (
                f"Value exceeds the maximum limit of {MAX_BTC:,.0f} tBTC."
                f"You entered: {value} tBTC."
            )
        return True, "Valid."
    

    except InvalidOperation:
        return False, (
            "Invalid number format. Correct format: 0.12345678")


def is_op_return_message_valid(
    message: str,
    max_bytes: int = 80
) -> tuple[bool, str, str | None]:
    
    if not isinstance(message, str):
        return False, "Allowed characters: letters (a-z, A-Z), digits (0-9), punctuation marks, including period, open and close quotation marks, apostrophe , : ; ! ? - (). The maximum length is 80 characters (for the English language; for other languages, it may be shorter).", None

    cleaned = message.strip()

    if not cleaned:
        return True, "Empty message is allowed.", "6a00"

    allowed_punct = " .,:;!?-()'\""
    for ch in cleaned:
        if not (ch.isalpha() or ch.isdigit() or ch in allowed_punct):
            return False, "Allowed characters: letters (a-z, A-Z), digits (0-9), punctuation marks, including period, open and close quotation marks, apostrophe , : ; ! ? - (). The maximum length is 80 characters (for the English language; for other languages, it may be shorter).", None

    raw = cleaned.encode("utf-8")
    if len(raw) > max_bytes:
        return False, "Allowed characters: letters (a-z, A-Z), digits (0-9), punctuation marks, including period, open and close quotation marks, apostrophe , : ; ! ? - (). The maximum length is 80 characters (for the English language; for other languages, it may be shorter).", None

    length_hex = f"{len(raw):02x}"
    script_hex = f"6a{length_hex}{raw.hex()}"

    return True, "Valid.", script_hex


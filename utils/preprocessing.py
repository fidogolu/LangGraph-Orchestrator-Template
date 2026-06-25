# utils/preprocessing.py
"""Generic text preprocessing utilities."""

import re


def collapse_spaced_letters(text: str) -> str:
    """
    Collapses spaced-out uppercase letters into a single string.

    Useful for PII detection — converts spaced patterns like
    'C H R I S' into 'CHRIS' for better scanner detection.

    Args:
        text: Input string containing potentially spaced-out uppercase letters.

    Returns:
        str: Modified string with spaced-out letters collapsed.

    Example:
        >>> collapse_spaced_letters("C H R I S T O P H E")
        'CHRISTOPHE'
    """
    return re.sub(
        r"\b([A-Z])(?:\s+([A-Z]))+\b",
        lambda m: re.sub(r"\s+", "", m.group(0)),
        text,
    )


def normalize_whitespace(text: str) -> str:
    """
    Normalize all whitespace sequences to single spaces and strip.

    Args:
        text: Input string with potentially irregular whitespace.

    Returns:
        str: String with normalized whitespace.
    """
    return re.sub(r"\s+", " ", text).strip()


def truncate_text(text: str, max_length: int = 1000) -> str:
    """
    Truncate text to a maximum length, appending ellipsis if truncated.

    Args:
        text: Input string to truncate.
        max_length: Maximum allowed length (default: 1000).

    Returns:
        str: Truncated string with ellipsis if needed.
    """
    if len(text) <= max_length:
        return text
    return text[: max_length - 3] + "..."

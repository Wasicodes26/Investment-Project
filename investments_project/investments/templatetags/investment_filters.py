from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from django import template

register = template.Library()

TWO_PLACES = Decimal("0.01")


def _to_decimal(value):

    try:
        number = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        return Decimal("0")

    if not number.is_finite():
        return Decimal("0")

    return number.quantize(TWO_PLACES, rounding=ROUND_HALF_UP)


@register.filter
def accounting(value):
    """
    Accounting Number Format

        1234567.5   ->  1,234,567.50
        -1500       ->  (1,500.00)
        0           ->  -
    """

    number = _to_decimal(value)

    if number == 0:
        return "-"

    if number < 0:
        return f"({abs(number):,.2f})"

    return f"{number:,.2f}"


# Kept so any other template that still uses |human_number keeps working.
register.filter("human_number", accounting)


@register.filter
def human_percent(value):
    """
    Percentage with two decimals (the % sign is added in the template).
    """

    number = _to_decimal(value)

    if number == 0:
        number = Decimal("0.00")

    return f"{number:,.2f}"
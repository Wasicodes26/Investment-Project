from decimal import Decimal, ROUND_HALF_UP

from django.db import models


TWO_PLACES = Decimal("0.01")


def _to_decimal(value):
    if value in (None, ""):
        return Decimal("0")
    return Decimal(str(value))


class Investment(models.Model):

    ACTUAL = "actual"
    FORECAST = "forecast"

    DATA_MODE_CHOICES = [
        (ACTUAL, "Actual"),
        (FORECAST, "Forecast"),
    ]

    # (amount field, percentage field) pairs.
    # ACTUAL   -> the amount is entered, the percentage is calculated.
    # FORECAST -> the percentage is entered, the amount is calculated.
    EXPENSE_FIELDS = (
        ("operating_expenses", "operating_expenses_percentage"),
        ("taxes", "tax_percentage"),
        ("other_expenses", "other_expenses_percentage"),
    )

    # PROJECT DETAILS
    project_name = models.CharField(max_length=200)

    data_mode = models.CharField(
        max_length=10,
        choices=DATA_MODE_CHOICES,
        default=ACTUAL,
        help_text=(
            "Actual: enter amounts. "
            "Forecast: enter percentages of Sales Revenue."
        )
    )

    project_tenure = models.PositiveIntegerField(
        help_text="Project duration in months"
    )

    hardware_investment = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        help_text="Total hardware investment of the project"
    )

    # PROJECT REVENUE & COSTS
    product_purchase_cost = models.DecimalField(
        verbose_name="Cost of Goods",
        max_digits=12,
        decimal_places=2,
        default=0
    )

    sales_revenue = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    operating_expenses = models.DecimalField(
        verbose_name="Operating Expenses (Amount)",
        max_digits=12,
        decimal_places=2,
        default=0
    )

    operating_expenses_percentage = models.DecimalField(
        verbose_name="Operating Expense Percentage",
        max_digits=12,
        decimal_places=2,
        default=0,
        help_text="Percentage of Sales Revenue"
    )

    taxes = models.DecimalField(
        verbose_name="Tax Amount",
        max_digits=12,
        decimal_places=2,
        default=0
    )

    tax_percentage = models.DecimalField(
        verbose_name="Tax Percentage",
        max_digits=12,
        decimal_places=2,
        default=0,
        help_text="Percentage of Sales Revenue"
    )

    other_expenses = models.DecimalField(
        verbose_name="Other Expenses (Amount)",
        max_digits=12,
        decimal_places=2,
        default=0
    )

    other_expenses_percentage = models.DecimalField(
        verbose_name="Other Expenses Percentage",
        max_digits=12,
        decimal_places=2,
        default=0,
        help_text="Percentage of Sales Revenue"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def sync_derived_fields(self):
        """
        Keeps the stored amount / percentage pairs consistent.

        Actual   : percentage = amount / Sales Revenue x 100
        Forecast : amount     = Sales Revenue x percentage / 100
        """

        revenue = _to_decimal(self.sales_revenue)

        for amount_field, percentage_field in self.EXPENSE_FIELDS:

            if self.data_mode == self.FORECAST:

                percentage = _to_decimal(
                    getattr(self, percentage_field)
                )

                amount = revenue * percentage / Decimal("100")

                setattr(
                    self,
                    amount_field,
                    amount.quantize(TWO_PLACES, rounding=ROUND_HALF_UP)
                )

            else:

                amount = _to_decimal(
                    getattr(self, amount_field)
                )

                if revenue == 0:
                    percentage = Decimal("0")
                else:
                    percentage = amount / revenue * Decimal("100")

                setattr(
                    self,
                    percentage_field,
                    percentage.quantize(TWO_PLACES, rounding=ROUND_HALF_UP)
                )

    def save(self, *args, **kwargs):
        self.sync_derived_fields()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.project_name


class Investor(models.Model):

    investment = models.ForeignKey(
        Investment,
        on_delete=models.CASCADE,
        related_name="investors"
    )

    investor_name = models.CharField(max_length=200)

    cash_investment = models.DecimalField(
        verbose_name="Investment",
        max_digits=12,
        decimal_places=2,
        default=0
    )

    # Each investor now picks their own settlement period.
    settlement_period = models.PositiveIntegerField(
        default=6,
        help_text="This investor's settlement period in months"
    )

    settlement_same_as_tenure = models.BooleanField(
        default=False,
        help_text="Use the project tenure as this investor's settlement period"
    )

    is_excluded = models.BooleanField(
        verbose_name="Exclude",
        default=False,
        help_text="Exclude this investor from the totals and results"
    )

    def __str__(self):
        return self.investor_name
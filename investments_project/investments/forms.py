from decimal import Decimal

from django import forms
from django.forms import inlineformset_factory

from .models import Investment, Investor


class AccountingDecimalField(forms.DecimalField):
    """
    Decimal field that accepts numbers written in accounting format,
    for example:  1,250,000.50   or   (1,250.00)
    """

    def to_python(self, value):

        if isinstance(value, str):

            value = value.strip()

            negative = value.startswith("(") and value.endswith(")")

            value = (
                value
                .replace(",", "")
                .replace(" ", "")
                .strip("()")
            )

            if negative and value:
                value = "-" + value

        return super().to_python(value)


def money_widget():
    return forms.TextInput(
        attrs={
            "class": "money-input",
            "inputmode": "decimal",
            "autocomplete": "off",
            "pattern": r"[0-9,]*\.?[0-9]*",
            "title": "Enter a positive amount, e.g. 1,250,000.00",
        }
    )


def percentage_widget():
    return forms.NumberInput(
        attrs={
            "class": "percentage-input",
            "step": "0.01",
            "min": 0
        }
    )


# Fields that may be left empty (treated as 0) because one of each
# amount / percentage pair is calculated automatically.
OPTIONAL_DECIMAL_FIELDS = [
    "operating_expenses",
    "operating_expenses_percentage",
    "taxes",
    "tax_percentage",
    "other_expenses",
    "other_expenses_percentage",
]


class InvestmentForm(forms.ModelForm):

    class Meta:
        model = Investment

        fields = [
            "project_name",
            "data_mode",
            "project_tenure",
            "hardware_investment",
            "sales_revenue",
            "product_purchase_cost",
            "operating_expenses",
            "operating_expenses_percentage",
            "taxes",
            "tax_percentage",
            "other_expenses",
            "other_expenses_percentage",
        ]

        labels = {
            "product_purchase_cost": "Cost of Goods",
            "operating_expenses": "Operating Expenses",
            "operating_expenses_percentage": "Operating Expense Percentage",
            "taxes": "Tax Amount",
            "tax_percentage": "Tax Percentage",
            "other_expenses": "Other Expenses",
            "other_expenses_percentage": "Other Expenses Percentage",
        }

        field_classes = {
            "hardware_investment": AccountingDecimalField,
            "sales_revenue": AccountingDecimalField,
            "product_purchase_cost": AccountingDecimalField,
            "operating_expenses": AccountingDecimalField,
            "taxes": AccountingDecimalField,
            "other_expenses": AccountingDecimalField,
        }

        widgets = {
            "project_name": forms.TextInput(),

            "data_mode": forms.RadioSelect(),

            "project_tenure": forms.NumberInput(
                attrs={
                    "min": 1
                }
            ),

            "hardware_investment": money_widget(),
            "sales_revenue": money_widget(),
            "product_purchase_cost": money_widget(),
            "operating_expenses": money_widget(),
            "taxes": money_widget(),
            "other_expenses": money_widget(),

            "operating_expenses_percentage": percentage_widget(),
            "tax_percentage": percentage_widget(),
            "other_expenses_percentage": percentage_widget(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for name in OPTIONAL_DECIMAL_FIELDS:
            self.fields[name].required = False

    def clean(self):
        cleaned_data = super().clean()

        # Empty optional numbers are treated as 0
        for name in OPTIONAL_DECIMAL_FIELDS:
            if name not in self.errors and cleaned_data.get(name) is None:
                cleaned_data[name] = Decimal("0")

        return cleaned_data


class InvestorForm(forms.ModelForm):

    class Meta:
        model = Investor

        fields = [
            "investor_name",
            "cash_investment",
            "settlement_period",
            "settlement_same_as_tenure",
            "is_excluded",
        ]

        labels = {
            "cash_investment": "Investment",
        }

        field_classes = {
            "cash_investment": AccountingDecimalField,
        }

        widgets = {
            "investor_name": forms.TextInput(),

            "cash_investment": money_widget(),

            "settlement_period": forms.NumberInput(
                attrs={
                    "min": 1
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["settlement_period"].required = False

    def clean(self):
        cleaned_data = super().clean()

        if (
            cleaned_data.get("settlement_period") is None
            and "settlement_period" not in self.errors
        ):
            cleaned_data["settlement_period"] = 6

        return cleaned_data


InvestorFormSet = inlineformset_factory(
    Investment,
    Investor,
    form=InvestorForm,
    extra=1,
    can_delete=True
)
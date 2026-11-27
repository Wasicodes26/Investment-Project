from django.contrib import admin

from .models import Investment, Investor


class InvestorInline(admin.TabularInline):

    model = Investor
    extra = 1


@admin.register(Investment)
class InvestmentAdmin(admin.ModelAdmin):

    list_display = (
        "project_name",
        "data_mode",
        "project_tenure",
        "hardware_investment",
        "sales_revenue",
        "created_at",
    )

    inlines = [
        InvestorInline
    ]


@admin.register(Investor)
class InvestorAdmin(admin.ModelAdmin):

    list_display = (
        "investor_name",
        "investment",
        "cash_investment",
        "settlement_period",
        "settlement_same_as_tenure",
        "is_excluded",
    )
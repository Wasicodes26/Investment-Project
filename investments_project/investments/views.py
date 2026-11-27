from decimal import Decimal

from django.shortcuts import render, redirect

from .models import Investment
from .forms import InvestmentForm, InvestorFormSet
from .services import InvestmentCalculator


def _build_investor_results(investment, calculator):

    investor_results = []

    for investor in investment.investors.all():

        if investor.is_excluded:

            # Excluded investors are shown, but take no part in the
            # totals or the profit split.
            investor_results.append({
                "investor": investor,
                "is_excluded": True,
                "hardware_investment": Decimal("0"),
                "total_investment": investor.cash_investment,
                "investment_percentage": Decimal("0"),
                "profit": Decimal("0"),
                "profit_per_settlement": Decimal("0"),
                "settlement": investor.cash_investment,
            })

            continue

        investor_results.append({

            "investor": investor,
            "is_excluded": False,

            "hardware_investment":
                calculator.calculate_investor_hardware(investor),

            "total_investment":
                calculator.calculate_investor_total(investor),

            "investment_percentage":
                calculator.calculate_investment_percentage(investor),

            "profit":
                calculator.calculate_investor_profit(investor),

            "profit_per_settlement":
                calculator.calculate_profit_per_settlement(investor),

            "settlement":
                calculator.calculate_settlement(investor),
        })

    return investor_results


def dashboard(request):

    investment = Investment.objects.last()

    if not investment:
        return redirect("investment_form")

    if request.method == "POST":

        form = InvestmentForm(
            request.POST,
            instance=investment
        )

        formset = InvestorFormSet(
            request.POST,
            instance=investment
        )

        if form.is_valid() and formset.is_valid():

            form.save()
            formset.save()

            return redirect("dashboard")

    else:

        form = InvestmentForm(
            instance=investment
        )

        formset = InvestorFormSet(
            instance=investment
        )

    calculator = InvestmentCalculator(investment)

    context = {

        "investment": investment,
        "form": form,
        "formset": formset,

        # Project results
        "total_cash": calculator.calculate_total_cash(),
        "total_hardware": calculator.calculate_total_hardware(),
        "total_investment": calculator.calculate_total_investment(),
        "total_investors": calculator.calculate_total_investors(),

        "gross_profit": calculator.calculate_gross_profit(),

        # Revenue-based expenses (amount calculated from
        # percentage in Forecast mode)
        "operating_expenses_amount":
            calculator.calculate_operating_expenses(),

        "taxes_amount":
            calculator.calculate_tax_amount(),

        "other_expenses_amount":
            calculator.calculate_other_expenses(),

        "total_costs": calculator.calculate_total_costs(),
        "net_profit": calculator.calculate_net_profit(),
        "project_roi": calculator.calculate_project_roi(),
        "annualized_roi": calculator.calculate_annualized_roi(),

        # Investor results
        "investor_results": _build_investor_results(investment, calculator),
    }

    return render(
        request,
        "investments/dashboard.html",
        context
    )


def investment_form(request):

    if request.method == "POST":

        form = InvestmentForm(request.POST)

        if form.is_valid():

            investment = form.save()

            formset = InvestorFormSet(
                request.POST,
                instance=investment
            )

            if formset.is_valid():

                formset.save()

                return redirect("dashboard")

    else:

        form = InvestmentForm()

        formset = InvestorFormSet()

    return render(
        request,
        "investments/investment_form.html",
        {
            "form": form,
            "formset": formset,
        }
    )
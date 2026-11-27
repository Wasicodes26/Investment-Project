from decimal import Decimal


class InvestmentCalculator:

    def __init__(self, investment):
        self.investment = investment

    @staticmethod
    def _d(value):
        if value in (None, ""):
            return Decimal("0")
        return Decimal(str(value))

    def _included_investors(self):
        """
        Investors that participate in the totals and profit sharing.
        An investor with "Exclude" ticked is left out.
        """
        return self.investment.investors.filter(is_excluded=False)

    # =========================================================
    # REVENUE-BASED EXPENSES (ACTUAL / FORECAST)
    # =========================================================

    def _resolve_expense(self, amount_field, percentage_field):
        """
        Returns (amount, percentage of Sales Revenue).

        ACTUAL   : the amount was entered.
                   Percentage = Amount / Sales Revenue x 100

        FORECAST : the percentage was entered.
                   Amount = Sales Revenue x Percentage / 100
        """

        revenue = self._d(self.investment.sales_revenue)

        if self.investment.data_mode == self.investment.FORECAST:

            percentage = self._d(
                getattr(self.investment, percentage_field)
            )

            amount = revenue * percentage / Decimal("100")

        else:

            amount = self._d(
                getattr(self.investment, amount_field)
            )

            if revenue == 0:
                percentage = Decimal("0")
            else:
                percentage = amount / revenue * Decimal("100")

        return amount, percentage

    def calculate_operating_expenses(self):
        return self._resolve_expense(
            "operating_expenses",
            "operating_expenses_percentage"
        )[0]

    def calculate_operating_expenses_percentage(self):
        return self._resolve_expense(
            "operating_expenses",
            "operating_expenses_percentage"
        )[1]

    def calculate_other_expenses(self):
        return self._resolve_expense(
            "other_expenses",
            "other_expenses_percentage"
        )[0]

    def calculate_other_expenses_percentage(self):
        return self._resolve_expense(
            "other_expenses",
            "other_expenses_percentage"
        )[1]

    def calculate_tax_amount(self):
        """
        Tax is a percentage of SALES REVENUE.

        Example:
            Sales Revenue = 1,000,000
            Tax           = 20%
            Tax Amount    = 1,000,000 x 20 / 100 = 200,000
        """
        return self._resolve_expense(
            "taxes",
            "tax_percentage"
        )[0]

    def calculate_tax_percentage(self):
        return self._resolve_expense(
            "taxes",
            "tax_percentage"
        )[1]

    # =========================================================
    # INVESTOR CALCULATIONS
    # =========================================================
    # Excluded investors (is_excluded=True) are left out of every
    # total below, so hardware and profit are shared only among
    # the investors that remain included.

    def calculate_total_cash(self):
        return sum(
            (
                self._d(investor.cash_investment)
                for investor in self._included_investors()
            ),
            Decimal("0")
        )

    def calculate_total_hardware(self):
        """
        Hardware investment is entered once, at project level.
        """
        return self._d(self.investment.hardware_investment)

    def calculate_total_investment(self):
        """
        Total Investment = Total Cash (included investors) + Hardware
        """
        return (
            self.calculate_total_cash()
            + self.calculate_total_hardware()
        )

    def calculate_total_investors(self):
        return self.investment.investors.count()

    def calculate_investor_cash_share(self, investor):
        """
        Investor's share of the included cash pool (0 - 1).
        Only meaningful for an investor that is not excluded.
        """
        total_cash = self.calculate_total_cash()

        if total_cash == 0:
            return Decimal("0")

        return self._d(investor.cash_investment) / total_cash

    def calculate_investor_hardware(self, investor):
        """
        Hardware is funded by the included investors' cash pool, so
        each investor carries a share of it equal to their share of
        the cash.
        """
        return (
            self.calculate_total_hardware()
            * self.calculate_investor_cash_share(investor)
        )

    def calculate_investor_total(self, investor):
        """
        Total investor investment:
        Cash Investment + Share of Hardware Investment
        """
        return (
            self._d(investor.cash_investment)
            + self.calculate_investor_hardware(investor)
        )

    # =========================================================
    # PROJECT FINANCIAL CALCULATIONS
    # =========================================================

    def calculate_gross_profit(self):
        """
        Gross Profit = Sales Revenue - Cost of Goods
        """
        return (
            self._d(self.investment.sales_revenue)
            - self._d(self.investment.product_purchase_cost)
        )

    def calculate_profit_before_tax(self):
        """
        Profit Before Tax =
        Sales Revenue - Cost of Goods - Operating Expenses - Other Expenses
        """
        return (
            self._d(self.investment.sales_revenue)
            - self._d(self.investment.product_purchase_cost)
            - self.calculate_operating_expenses()
            - self.calculate_other_expenses()
        )

    def calculate_total_costs(self):
        """
        Total Costs =
        Cost of Goods + Operating Expenses + Other Expenses + Tax
        """
        return (
            self._d(self.investment.product_purchase_cost)
            + self.calculate_operating_expenses()
            + self.calculate_other_expenses()
            + self.calculate_tax_amount()
        )

    def calculate_net_profit(self):
        """
        Net Profit = Profit Before Tax - Tax Amount
                   = Sales Revenue - Total Costs
        """
        return (
            self.calculate_profit_before_tax()
            - self.calculate_tax_amount()
        )

    # =========================================================
    # PROJECT ROI
    # =========================================================

    def calculate_project_roi(self):
        """
        Project ROI = (Net Profit / Total Investment) x 100
        """
        total_investment = self.calculate_total_investment()

        if total_investment == 0:
            return Decimal("0")

        return (
            self.calculate_net_profit() / total_investment
        ) * Decimal("100")

    # =========================================================
    # INVESTOR RESULTS
    # =========================================================

    def calculate_investment_percentage(self, investor):
        """
        Investor Investment % =
        (Investor Total Investment / Total Project Investment) x 100
        """
        total_investment = self.calculate_total_investment()

        if total_investment == 0:
            return Decimal("0")

        investor_total = self.calculate_investor_total(investor)

        return (
            investor_total / total_investment
        ) * Decimal("100")

    def calculate_investor_profit(self, investor):
        """
        Investor Profit is distributed according to the investor's
        investment percentage.
        """
        total_investment = self.calculate_total_investment()

        if total_investment == 0:
            return Decimal("0")

        investor_total = self.calculate_investor_total(investor)

        return (
            self.calculate_net_profit() * investor_total
        ) / total_investment

    def calculate_investor_roi(self, investor):
        """
        Investor ROI = (Investor Profit / Investor Investment) x 100

        Kept for potential future / admin use even though the
        dashboard no longer displays it.
        """
        investor_total = self.calculate_investor_total(investor)

        if investor_total == 0:
            return Decimal("0")

        investor_profit = self.calculate_investor_profit(investor)

        return (
            investor_profit / investor_total
        ) * Decimal("100")

    def calculate_investor_annualized_roi(self, investor):
        """
        Annualized Investor ROI = Investor ROI x 12 / Project Tenure

        Kept for potential future / admin use even though the
        dashboard no longer displays it.
        """
        project_tenure = self.investment.project_tenure

        if not project_tenure:
            return Decimal("0")

        investor_roi = self.calculate_investor_roi(investor)

        return (
            investor_roi * Decimal("12")
        ) / Decimal(project_tenure)

    # =========================================================
    # PER-INVESTOR SETTLEMENT PERIOD
    # =========================================================

    def calculate_investor_settlement_period(self, investor):
        """
        Each investor now has their own settlement period.

        - "Same as project tenure" -> project tenure
        - Otherwise the investor's own period, never longer than
          the project tenure.
        """
        project_tenure = self.investment.project_tenure or 0

        if investor.settlement_same_as_tenure:
            return Decimal(project_tenure)

        settlement_period = investor.settlement_period or 0

        return Decimal(min(settlement_period, project_tenure))

    def calculate_profit_per_settlement(self, investor):
        """
        Profit per Settlement =
        Investor Profit x Investor Settlement Period / Project Tenure
        """
        project_tenure = self.investment.project_tenure

        if not project_tenure:
            return Decimal("0")

        return (
            self.calculate_investor_profit(investor)
            * self.calculate_investor_settlement_period(investor)
            / Decimal(project_tenure)
        )

    # =========================================================
    # INVESTOR SETTLEMENT (principal + profit)
    # =========================================================

    def calculate_settlement(self, investor):
        """
        Settlement = Original Investment + Investor Profit
        """
        investor_total = self.calculate_investor_total(investor)
        investor_profit = self.calculate_investor_profit(investor)

        return investor_total + investor_profit

    # =========================================================
    # PROJECT ANNUALIZED ROI
    # =========================================================

    def calculate_annualized_roi(self):
        """
        Annualized Project ROI = Project ROI x 12 / Project Tenure
        """
        project_tenure = self.investment.project_tenure

        if not project_tenure:
            return Decimal("0")

        return (
            self.calculate_project_roi() * Decimal("12")
        ) / Decimal(project_tenure)
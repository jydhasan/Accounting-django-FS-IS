from django.db import models


class Account(models.Model):
    ASSET = "ASSET"
    LIABILITY = "LIABILITY"
    EQUITY = "EQUITY"
    INCOME = "INCOME"
    EXPENSE = "EXPENSE"

    ACCOUNT_TYPE_CHOICES = [
        (ASSET, "Asset"),
        (LIABILITY, "Liability"),
        (EQUITY, "Equity"),
        (INCOME, "Income"),
        (EXPENSE, "Expense"),
    ]

    # Which side increases the balance for each account type
    DEBIT_NATURE_TYPES = {ASSET, EXPENSE}
    CREDIT_NATURE_TYPES = {LIABILITY, EQUITY, INCOME}

    code = models.CharField(max_length=20, unique=True, help_text="e.g. 1000, 1010, 2000")
    name = models.CharField(max_length=255)
    account_type = models.CharField(max_length=20, choices=ACCOUNT_TYPE_CHOICES)
    parent = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="children",
        help_text="Optional parent account for grouping (e.g. sub-ledger under a control account)",
    )
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["code"]

    def __str__(self):
        return f"{self.code} - {self.name}"

    @property
    def normal_balance(self):
        """Returns 'DEBIT' or 'CREDIT' depending on the account type's natural balance side."""
        return "DEBIT" if self.account_type in self.DEBIT_NATURE_TYPES else "CREDIT"

    def get_balance(self, as_of=None, start=None, end=None):
        """
        Computes the balance for this account from posted journal entry lines.
        Balance is expressed as a signed amount in the account's normal balance direction
        (i.e. positive means a normal balance, matching how it would appear on a report).

        - as_of: include all lines with entry date <= as_of (for Balance Sheet accounts)
        - start/end: include only lines with entry date between start and end, inclusive
          (for Income Statement accounts, over a period)
        """
        from django.db.models import Sum

        lines = self.journal_lines.all()
        if as_of is not None:
            lines = lines.filter(entry__date__lte=as_of)
        if start is not None:
            lines = lines.filter(entry__date__gte=start)
        if end is not None:
            lines = lines.filter(entry__date__lte=end)

        totals = lines.aggregate(total_debit=Sum("debit"), total_credit=Sum("credit"))
        total_debit = totals["total_debit"] or 0
        total_credit = totals["total_credit"] or 0

        if self.normal_balance == "DEBIT":
            return total_debit - total_credit
        return total_credit - total_debit

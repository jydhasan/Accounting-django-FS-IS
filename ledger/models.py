from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import models


class JournalEntry(models.Model):
    date = models.DateField()
    reference = models.CharField(max_length=50, blank=True, help_text="Voucher / reference number")
    narration = models.CharField(max_length=255, help_text="Short description of the transaction")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-date", "-id"]
        verbose_name_plural = "Journal Entries"

    def __str__(self):
        return f"[{self.date}] {self.narration} ({self.reference or 'no ref'})"

    def total_debit(self):
        return sum((line.debit for line in self.lines.all()), Decimal("0.00"))

    def total_credit(self):
        return sum((line.credit for line in self.lines.all()), Decimal("0.00"))

    def is_balanced(self):
        return self.total_debit() == self.total_credit()


class JournalEntryLine(models.Model):
    entry = models.ForeignKey(JournalEntry, related_name="lines", on_delete=models.CASCADE)
    account = models.ForeignKey(
        "coa.Account", related_name="journal_lines", on_delete=models.PROTECT
    )
    debit = models.DecimalField(max_digits=15, decimal_places=2, default=Decimal("0.00"), blank=True)
    credit = models.DecimalField(max_digits=15, decimal_places=2, default=Decimal("0.00"), blank=True)
    description = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.account} - Dr {self.debit} / Cr {self.credit}"

    def clean(self):
        if self.debit and self.credit:
            raise ValidationError("A single line cannot have both a debit and a credit amount.")
        if not self.debit and not self.credit:
            raise ValidationError("A line must have either a debit or a credit amount.")

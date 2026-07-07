from django import forms
from django.forms import BaseInlineFormSet, inlineformset_factory

from .models import JournalEntry, JournalEntryLine


class JournalEntryForm(forms.ModelForm):
    class Meta:
        model = JournalEntry
        fields = ["date", "reference", "narration"]
        widgets = {
            "date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "reference": forms.TextInput(attrs={"class": "form-control", "placeholder": "Voucher no. (optional)"}),
            "narration": forms.TextInput(attrs={"class": "form-control", "placeholder": "Transaction description"}),
        }


class JournalEntryLineForm(forms.ModelForm):
    class Meta:
        model = JournalEntryLine
        fields = ["account", "debit", "credit", "description"]
        widgets = {
            "account": forms.Select(attrs={"class": "form-select"}),
            "debit": forms.NumberInput(attrs={"class": "form-control", "step": "0.01", "min": "0"}),
            "credit": forms.NumberInput(attrs={"class": "form-control", "step": "0.01", "min": "0"}),
            "description": forms.TextInput(attrs={"class": "form-control", "placeholder": "optional"}),
        }

    def clean_debit(self):
        return self.cleaned_data.get("debit") or 0

    def clean_credit(self):
        return self.cleaned_data.get("credit") or 0


class BaseJournalEntryLineFormSet(BaseInlineFormSet):
    def clean(self):
        super().clean()
        if any(self.errors):
            return

        total_debit = 0
        total_credit = 0
        valid_line_count = 0

        for form in self.forms:
            if not hasattr(form, "cleaned_data") or not form.cleaned_data:
                continue
            if form.cleaned_data.get("DELETE"):
                continue

            debit = form.cleaned_data.get("debit") or 0
            credit = form.cleaned_data.get("credit") or 0
            account = form.cleaned_data.get("account")

            if not account:
                continue

            if debit and credit:
                form.add_error(None, "A line cannot have both a debit and a credit amount.")
                continue
            if not debit and not credit:
                form.add_error(None, "Enter either a debit or a credit amount.")
                continue

            total_debit += debit
            total_credit += credit
            valid_line_count += 1

        if valid_line_count < 2:
            raise forms.ValidationError("A journal entry needs at least two lines (double entry).")

        if total_debit != total_credit:
            raise forms.ValidationError(
                f"Total debit ({total_debit}) must equal total credit ({total_credit}). "
                "The entry is not balanced."
            )


JournalEntryLineFormSet = inlineformset_factory(
    JournalEntry,
    JournalEntryLine,
    form=JournalEntryLineForm,
    formset=BaseJournalEntryLineFormSet,
    extra=2,
    min_num=2,
    validate_min=True,
    can_delete=True,
)

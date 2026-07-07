from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render

from .forms import JournalEntryForm, JournalEntryLineFormSet
from .models import JournalEntry


def entry_list(request):
    entries = JournalEntry.objects.prefetch_related("lines__account").all()
    return render(request, "ledger/entry_list.html", {"entries": entries})


def entry_create(request):
    if request.method == "POST":
        form = JournalEntryForm(request.POST)
        # Bind formset to an unsaved instance first so we can validate before touching the DB
        formset = JournalEntryLineFormSet(request.POST, instance=form.instance)
        if form.is_valid() and formset.is_valid():
            with transaction.atomic():
                entry = form.save()
                formset.instance = entry
                formset.save()
            messages.success(request, "Journal entry saved.")
            return redirect("ledger:entry_detail", pk=entry.pk)
    else:
        form = JournalEntryForm()
        formset = JournalEntryLineFormSet(instance=form.instance)

    return render(
        request,
        "ledger/entry_form.html",
        {"form": form, "formset": formset, "title": "New Transaction Entry"},
    )


def entry_edit(request, pk):
    entry = get_object_or_404(JournalEntry, pk=pk)
    if request.method == "POST":
        form = JournalEntryForm(request.POST, instance=entry)
        formset = JournalEntryLineFormSet(request.POST, instance=entry)
        if form.is_valid() and formset.is_valid():
            with transaction.atomic():
                form.save()
                formset.save()
            messages.success(request, "Journal entry updated.")
            return redirect("ledger:entry_detail", pk=entry.pk)
    else:
        form = JournalEntryForm(instance=entry)
        formset = JournalEntryLineFormSet(instance=entry)

    return render(
        request,
        "ledger/entry_form.html",
        {"form": form, "formset": formset, "title": f"Edit Entry #{entry.pk}"},
    )


def entry_detail(request, pk):
    entry = get_object_or_404(JournalEntry, pk=pk)
    return render(request, "ledger/entry_detail.html", {"entry": entry})


def entry_delete(request, pk):
    entry = get_object_or_404(JournalEntry, pk=pk)
    if request.method == "POST":
        entry.delete()
        messages.success(request, "Journal entry deleted.")
        return redirect("ledger:entry_list")
    return render(request, "ledger/entry_confirm_delete.html", {"entry": entry})

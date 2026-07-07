from django.shortcuts import render

from coa.models import Account
from ledger.models import JournalEntry


def home(request):
    context = {
        "account_count": Account.objects.count(),
        "entry_count": JournalEntry.objects.count(),
        "recent_entries": JournalEntry.objects.prefetch_related("lines")[:5],
    }
    return render(request, "core/home.html", context)

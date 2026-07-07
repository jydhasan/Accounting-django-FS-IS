from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from .forms import AccountForm
from .models import Account


def account_list(request):
    accounts = Account.objects.all().order_by("code")
    account_type = request.GET.get("type")
    if account_type:
        accounts = accounts.filter(account_type=account_type)

    accounts_with_balance = [
        {"account": acc, "balance": acc.get_balance()} for acc in accounts
    ]

    context = {
        "accounts_with_balance": accounts_with_balance,
        "account_types": Account.ACCOUNT_TYPE_CHOICES,
        "selected_type": account_type or "",
    }
    return render(request, "coa/account_list.html", context)


def account_create(request):
    if request.method == "POST":
        form = AccountForm(request.POST)
        if form.is_valid():
            account = form.save()
            messages.success(request, f"Account '{account}' created.")
            return redirect("coa:account_list")
    else:
        form = AccountForm()
    return render(request, "coa/account_form.html", {"form": form, "title": "New Account"})


def account_edit(request, pk):
    account = get_object_or_404(Account, pk=pk)
    if request.method == "POST":
        form = AccountForm(request.POST, instance=account)
        if form.is_valid():
            form.save()
            messages.success(request, f"Account '{account}' updated.")
            return redirect("coa:account_list")
    else:
        form = AccountForm(instance=account)
    return render(request, "coa/account_form.html", {"form": form, "title": f"Edit Account: {account}"})


def account_detail(request, pk):
    account = get_object_or_404(Account, pk=pk)
    lines = account.journal_lines.select_related("entry").order_by("-entry__date", "-entry__id")
    context = {
        "account": account,
        "lines": lines,
        "balance": account.get_balance(),
    }
    return render(request, "coa/account_detail.html", context)

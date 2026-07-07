import datetime

from django.shortcuts import render

from coa.models import Account


def _parse_date(value, default):
    if not value:
        return default
    try:
        return datetime.date.fromisoformat(value)
    except ValueError:
        return default


def balance_sheet(request):
    today = datetime.date.today()
    as_of = _parse_date(request.GET.get("as_of"), today)

    assets = Account.objects.filter(account_type=Account.ASSET, is_active=True)
    liabilities = Account.objects.filter(account_type=Account.LIABILITY, is_active=True)
    equity = Account.objects.filter(account_type=Account.EQUITY, is_active=True)

    # Net income earned up to the as_of date is not yet "closed" into an equity account,
    # so we roll it into equity for the report to keep Assets = Liabilities + Equity.
    income_total = sum(
        (acc.get_balance(as_of=as_of) for acc in Account.objects.filter(account_type=Account.INCOME)),
        0,
    )
    expense_total = sum(
        (acc.get_balance(as_of=as_of) for acc in Account.objects.filter(account_type=Account.EXPENSE)),
        0,
    )
    current_period_net_income = income_total - expense_total

    asset_rows = [{"account": a, "balance": a.get_balance(as_of=as_of)} for a in assets]
    liability_rows = [{"account": a, "balance": a.get_balance(as_of=as_of)} for a in liabilities]
    equity_rows = [{"account": a, "balance": a.get_balance(as_of=as_of)} for a in equity]

    total_assets = sum((row["balance"] for row in asset_rows), 0)
    total_liabilities = sum((row["balance"] for row in liability_rows), 0)
    total_equity_accounts = sum((row["balance"] for row in equity_rows), 0)
    total_equity = total_equity_accounts + current_period_net_income

    context = {
        "as_of": as_of,
        "asset_rows": asset_rows,
        "liability_rows": liability_rows,
        "equity_rows": equity_rows,
        "current_period_net_income": current_period_net_income,
        "total_assets": total_assets,
        "total_liabilities": total_liabilities,
        "total_equity": total_equity,
        "total_liabilities_and_equity": total_liabilities + total_equity,
        "is_balanced": total_assets == (total_liabilities + total_equity),
    }
    return render(request, "reports/balance_sheet.html", context)


def income_statement(request):
    today = datetime.date.today()
    default_start = today.replace(day=1)
    start = _parse_date(request.GET.get("start"), default_start)
    end = _parse_date(request.GET.get("end"), today)

    income_accounts = Account.objects.filter(account_type=Account.INCOME, is_active=True)
    expense_accounts = Account.objects.filter(account_type=Account.EXPENSE, is_active=True)

    income_rows = [
        {"account": a, "balance": a.get_balance(start=start, end=end)} for a in income_accounts
    ]
    expense_rows = [
        {"account": a, "balance": a.get_balance(start=start, end=end)} for a in expense_accounts
    ]

    total_income = sum((row["balance"] for row in income_rows), 0)
    total_expense = sum((row["balance"] for row in expense_rows), 0)
    net_income = total_income - total_expense

    context = {
        "start": start,
        "end": end,
        "income_rows": income_rows,
        "expense_rows": expense_rows,
        "total_income": total_income,
        "total_expense": total_expense,
        "net_income": net_income,
    }
    return render(request, "reports/income_statement.html", context)

from django.urls import path

from . import views

app_name = "reports"

urlpatterns = [
    path("balance-sheet/", views.balance_sheet, name="balance_sheet"),
    path("income-statement/", views.income_statement, name="income_statement"),
]

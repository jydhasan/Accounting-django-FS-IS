# Accounting App (Django)

একটা basic double-entry accounting web app — Chart of Accounts এবং Transaction (Journal) Entry নিয়ে। কোনো login/authentication নাই — সরাসরি ব্যবহার করা যাবে। পরে এর উপর Balance Sheet ও Income Statement (Profit & Loss) যোগ করা হবে।

## Apps

- **coa** — Chart of Accounts (Account code, name, type: Asset/Liability/Equity/Income/Expense, parent, balance)
- **ledger** — Journal Entry (date, reference, narration) + multiple debit/credit lines (double entry, must balance)
- **reports** — Balance Sheet (as of a date) and Income Statement / Profit & Loss (for a date range)
- **core** — Dashboard/home page

## চালানোর নিয়ম (Windows)

```bash
# 1. Virtual environment বানান (একবার)
python -m venv venv
venv\Scripts\activate

# 2. Dependencies install করুন
pip install -r requirements.txt

# 3. Database তৈরি করুন
python manage.py migrate

# 4. (ঐচ্ছিক) Admin panel এর জন্য superuser বানাতে চাইলে
python manage.py createsuperuser

# 5. Server চালু করুন
python manage.py runserver
```

তারপর ব্রাউজারে যান: **http://127.0.0.1:8000/**

## মূল Page গুলো

| URL | কাজ |
|---|---|
| `/` | Dashboard |
| `/accounts/` | Chart of Accounts list |
| `/accounts/new/` | নতুন Account তৈরি |
| `/accounts/<id>/` | নির্দিষ্ট account এর ledger/history |
| `/transactions/` | সব Journal Entry এর list |
| `/transactions/new/` | নতুন Transaction Entry (double-entry lines সহ) |
| `/reports/balance-sheet/` | Balance Sheet — `?as_of=YYYY-MM-DD` দিয়ে যেকোনো তারিখ পর্যন্ত দেখা যায় |
| `/reports/income-statement/` | Income Statement — `?start=YYYY-MM-DD&end=YYYY-MM-DD` দিয়ে date range সিলেক্ট করা যায় |
| `/admin/` | Django admin (চাইলে superuser দিয়ে account/entry manage করা যায়) |

## যেভাবে ব্যবহার করবেন

1. প্রথমে **Chart of Accounts** এ গিয়ে দরকারি account গুলো বানান — যেমন:
   - `1000` Cash in Hand — Asset
   - `1010` Bank Account — Asset
   - `2000` Accounts Payable — Liability
   - `3000` Owner's Capital — Equity
   - `4000` Sales Revenue — Income
   - `5000` Office Expense — Expense
2. **Transactions → New Transaction** এ গিয়ে date, reference, narration দিয়ে প্রতিটা লাইনে account বাছাই করে debit বা credit amount বসান।
3. সিস্টেম নিজে থেকে total debit = total credit চেক করবে — না মিললে save হবে না (double-entry validation)।
4. যেকোনো account এর detail page এ গেলে তার transaction history আর running balance দেখা যাবে।

## Balance Sheet ও Income Statement কীভাবে কাজ করে

- **Balance Sheet**: একটা নির্দিষ্ট তারিখ (`as_of`) পর্যন্ত সব Asset, Liability, Equity account এর balance দেখায়। ওই তারিখ পর্যন্ত অর্জিত net income (Income − Expense) কে "Current period net income" হিসেবে Equity তে যোগ করা হয়, যাতে Assets = Liabilities + Equity মিলে যায় (নিচে একটা "Balanced" ব্যাজ দিয়ে চেক করা যায়)।
- **Income Statement**: একটা date range (`start` থেকে `end`) এর মধ্যে posted হওয়া সব Income ও Expense account এর মোট বের করে, Net Income (Income − Expense) দেখায়।
- দুটো রিপোর্টই সরাসরি `Account.get_balance(as_of=..., start=..., end=...)` মেথড ব্যবহার করে হিসাব করে — নতুন কোনো ডেটা মডেল লাগেনি।

## এরপর যা যোগ করা যেতে পারে

- Trial Balance
- PDF/Excel export
- Multiple accounting periods ও year-end closing (net income কে সত্যিকারের একটা Retained Earnings account এ "close" করা)
- Date range এর বাইরে opening balance ক্যারি ফরওয়ার্ড করা

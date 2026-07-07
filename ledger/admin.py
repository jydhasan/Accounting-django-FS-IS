from django.contrib import admin

from .models import JournalEntry, JournalEntryLine


class JournalEntryLineInline(admin.TabularInline):
    model = JournalEntryLine
    extra = 2


@admin.register(JournalEntry)
class JournalEntryAdmin(admin.ModelAdmin):
    list_display = ("date", "reference", "narration", "total_debit", "total_credit", "is_balanced")
    list_filter = ("date",)
    search_fields = ("reference", "narration")
    inlines = [JournalEntryLineInline]

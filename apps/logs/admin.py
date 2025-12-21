from django.contrib import admin
from .models import LogEntry

@admin.register(LogEntry)
class LogEntryAdmin(admin.ModelAdmin):
    list_display = ("timestamp", "level", "logger_name", "message_preview", "pathname")
    list_filter = ("level", "timestamp")
    search_fields = ("message", "exception")
    readonly_fields = ("timestamp",)
    ordering = ("-timestamp",)
    date_hierarchy = "timestamp"

    def message_preview(self, obj):
        return obj.message[:100] + "..." if len(obj.message) > 100 else obj.message

    message_preview.short_description = "Message"
# backend/api/admin.py
from django.contrib import admin
from .models import (
    Announcement,
    CalendarEvent,
    AnnouncementAttachment,
    CalendarEventAttachment,
    FileCategory,
    TaskTemplate,
)


class AnnouncementAttachmentInline(admin.TabularInline):
    model = AnnouncementAttachment
    extra = 1


class CalendarEventAttachmentInline(admin.TabularInline):
    model = CalendarEventAttachment
    extra = 1


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "created_at", "is_pinned")
    inlines = [AnnouncementAttachmentInline]


@admin.register(CalendarEvent)
class CalendarEventAdmin(admin.ModelAdmin):
    list_display = ("title", "start_time", "end_time", "created_by")
    inlines = [CalendarEventAttachmentInline]
    filter_horizontal = ("participants",)


@admin.register(FileCategory)
class FileCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "description")


@admin.register(TaskTemplate)
class TaskTemplateAdmin(admin.ModelAdmin):
    """
    Admin View for Task Templates.
    """

    list_display = ("name", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name", "subject_template", "body_template")

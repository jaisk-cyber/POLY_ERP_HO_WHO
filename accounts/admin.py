# from django.contrib import admin

# from .models import UserProfile


# @admin.register(UserProfile)
# class UserProfileAdmin(admin.ModelAdmin):

#     list_display = (
#         "user",
#         "role",
#         "location",
#         "phone",
#         "is_active",
#     )

#     list_filter = (
#         "role",
#         "location",
#         "is_active",
#     )

#     search_fields = (
#         "user__username",
#         "user__first_name",
#         "user__last_name",
#         "phone",
#     )
















from django.contrib import admin

from .models import UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):

    list_display = (
        "user",
        "role",
        "designation",
        "location",
        "phone",
        "is_active",
    )

    list_filter = (
        "role",
        "location",
        "is_active",
    )

    search_fields = (
        "user__username",
        "user__first_name",
        "user__last_name",
        "designation",
        "phone",
    )

    fieldsets = (
        ("Account", {
            "fields": ("user", "is_active"),
        }),
        ("Role & Location", {
            "fields": ("role", "designation", "location", "phone"),
        }),
        ("Audit", {
            "classes": ("collapse",),
            "fields": ("created_at", "updated_at"),
        }),
    )

    readonly_fields = ("created_at", "updated_at")

from django.contrib import admin
from .models import MemberProfile

@admin.register(MemberProfile)
class MemberProfileAdmin(admin.ModelAdmin):
    list_display = (
        'user',
        'domain',
        'designation',
        'is_active'
    )

    search_fields = ('user__username', 'domain')
    list_filter = ('domain', 'is_active')


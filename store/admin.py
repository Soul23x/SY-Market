from django.contrib import admin
from .models import Store,StoreConfig, StoreApprovalStatus


@admin.action(description='Approve selected stores')
def approve_stores(modeladmin, request, queryset):
    n = queryset.update(approval_status = StoreApprovalStatus.APPROVED, rejection_reason = '')
    modeladmin.message_user(request, f'{n} store(s) approved')


@admin.register(Store)
class StoreAdmin(admin.ModelAdmin):
    list_display = ['name', 'subdomain', 'owner', 'approval_status', 'is_active', 'is_featured', 'created_at']
    list_filter = ['approval_status', 'is_active', 'is_featured']
    search_fields = ['name', 'subdomain']
    actions = [approve_stores]

admin.site.register(StoreConfig)
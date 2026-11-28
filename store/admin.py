from django.contrib import admin
from .models import Store,StoreConfig, StoreApprovalStatus
from django.core.mail import send_mail
from django.contrib import messages
from django.conf import settings


@admin.action(description='Approve selected stores')
def approve_stores(modeladmin, request, queryset):
    n = queryset.update(approval_status = StoreApprovalStatus.APPROVED, rejection_reason = '')
    modeladmin.message_user(request, f'{n} store(s) approved')


@admin.action(description='Reject selected stores')
def reject_stores(modeladmin, request, queryset):
    rejected = 0
    for store in queryset:
        if not store.rejection_reason.strip() :
            modeladmin.message_user(request, f'"{store.name}" has no rejection reason', level=messages.ERROR)
            continue
        store.approval_status = StoreApprovalStatus.REJECTED
        store.save()
        
        send_mail('Store Rejection', f'Your store application was rejected, rejection reason: {store.rejection_reason}', settings.DEFAULT_FROM_EMAIL, [store.owner.user.email])

        rejected += 1

    modeladmin.message_user(request, f'{rejected} store(s) rejected')


@admin.register(Store)
class StoreAdmin(admin.ModelAdmin):
    list_display = ['name', 'subdomain', 'owner', 'approval_status', 'is_active', 'is_featured', 'created_at']
    list_filter = ['approval_status', 'is_active', 'is_featured']
    search_fields = ['name', 'subdomain']
    actions = [approve_stores,reject_stores]

admin.site.register(StoreConfig)
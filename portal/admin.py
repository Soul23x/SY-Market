from django.contrib import admin, messages
from .models import Plan,Subscription,SubscriptionPayment,SubscriptionPaymentStatus,SubscriptionStatus
from store.models import StoreApprovalStatus
from datetime import timedelta
from django.db import transaction
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings



@admin.action(description='Approve selected payments')
def approve_payments(modeladmin, request, queryset):
    approved = 0
    for payment in queryset.select_related('subscription__store'):
        if payment.status != SubscriptionPaymentStatus.PENDING:
            modeladmin.message_user(request,f'{payment.subscription.store.name} payment already handled',level= messages.ERROR)
            continue
        with transaction.atomic():
            now = timezone.now()
            subscription = payment.subscription
            payment.status = SubscriptionPaymentStatus.APPROVED
            payment.reviewed_at = now
            payment.reviewed_by = request.user
            payment.save()
            base = now
            if subscription.expires_at is not None and subscription.expires_at > now:
                base = subscription.expires_at
            subscription.expires_at = base + timedelta(days=30)
            subscription.status = SubscriptionStatus.ACTIVE
            if subscription.started_at is None:
                subscription.started_at = now
            subscription.save()

            store = subscription.store
            store.approval_status = StoreApprovalStatus.APPROVED
            store.rejection_reason = ''
            store.save()
        approved += 1
    modeladmin.message_user(request, f'{approved} payment(s) approved')



@admin.action(description='Reject selected payments')
def reject_payments(modeladmin, request, queryset):
    rejected = 0
    for payment in queryset.select_related('subscription__store__owner__user'):
        if payment.status != SubscriptionPaymentStatus.PENDING:
            modeladmin.message_user(request, f'{payment.subscription.store.name} payment already handled', level=messages.ERROR)
            continue
        if not payment.rejection_reason.strip():
            modeladmin.message_user(request, f'{payment.subscription.store.name} payment has no rejection reason', level=messages.ERROR)
            continue
        payment.status = SubscriptionPaymentStatus.REJECTED
        payment.reviewed_at = timezone.now()
        payment.reviewed_by = request.user
        payment.save()
        send_mail('Payment Rejected', f'Your payment was rejected. Reason: {payment.rejection_reason}', settings.DEFAULT_FROM_EMAIL, [payment.subscription.store.owner.user.email])
        rejected += 1
    modeladmin.message_user(request, f'{rejected} payment(s) rejected')
        


# Register your models here.
admin.site.register(Plan)

admin.site.register(Subscription)

@admin.register(SubscriptionPayment)
class SubscriptionPaymentAdmin(admin.ModelAdmin):
    list_display = ['transaction_id', 'subscription', 'amount', 'method', 'sender_phone', 'status', 'created_at']
    list_filter = ['status', 'method']
    search_fields = ['transaction_id', 'sender_phone']
    actions = [approve_payments,reject_payments]
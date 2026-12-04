from django.shortcuts import render, redirect, get_object_or_404
from catalog.views import home as store_home
from store.models import Store, StoreApprovalStatus
from .models import SubscriptionStatus, Plan, Subscription, SubscriptionPaymentStatus
from django.db.models import Q
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.db import transaction
from accounts.models import StoreOwner
from store.models import StoreConfig, Colors, Theme, Font
from .forms import StoreCreateForm, SubscriptionPaymentForm
from django.contrib import messages
from django.conf import settings
from django.views.decorators.http import require_POST




# don't we need platform a logo and a banner ?
def landing(request):
    
    if request.store is not None:
        return store_home(request)

    live_stores = Store.objects.filter(
        is_active=True,
        approval_status=StoreApprovalStatus.APPROVED,
        subscription__status=SubscriptionStatus.ACTIVE
        ).filter(
            Q(subscription__expires_at__isnull=True) | Q(subscription__expires_at__gt=timezone.now()) 
        )
    
    featured_stores = live_stores.select_related('config').order_by('-created_at')[:10]

    return render(request,'portal/landing.html',{'featured_stores':featured_stores})


@login_required
def plans(request):

    plans = Plan.objects.filter(is_active=True).order_by('price')

    return render(request,'portal/plans.html',{'plans':plans})


@login_required
def create_store(request, plan_id):

    plan = get_object_or_404(Plan,id=plan_id, is_active=True)

    if hasattr(request.user, 'store_owner'):
        return redirect('store_pending')

    if request.user.employments.exists():
        messages.error(request, 'Employees cannot own a store')
        return redirect('my_employments')

    if request.method == 'POST':
        form = StoreCreateForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                owner = StoreOwner.objects.create(user=request.user)
                store = form.save(commit=False)
                store.owner=owner
                store.save()
                StoreConfig.objects.create(store=store, color_pattern=Colors.YELLOW, theme=Theme.LIGHT, font=Font.TAHOMA)
                if plan.price == 0:
                    status, started_at = SubscriptionStatus.ACTIVE, timezone.now()
                else:
                    status, started_at = SubscriptionStatus.PENDING, None
                Subscription.objects.create(store=store, plan=plan, status=status, started_at=started_at)
            if plan.price == 0:
                return redirect('store_pending')    
            return redirect('payment_submit')
    else:
        form = StoreCreateForm()
    return render(request, 'portal/create-store.html', {'form':form, 'plan':plan})



@login_required
def store_pending(request):

    if not hasattr(request.user,'store_owner'):
        return redirect('plans')

    store = request.user.store_owner.store
    subscription = store.subscription

    has_pending_payment = subscription.payments.filter(
        status=SubscriptionPaymentStatus.PENDING
    ).exists()

    context = {
        'store':store,
        'subscription':subscription,
        'has_pending_payment':has_pending_payment,
        'payments': subscription.payments.order_by('-created_at')
    }

    return render(request,'portal/store-pending.html', context)


@login_required
def payment_submit(request):

    if not hasattr(request.user,'store_owner'):
        return redirect('plans')

    store = request.user.store_owner.store
    subscription = store.subscription

    if subscription.payments.filter(status=SubscriptionPaymentStatus.PENDING).exists():
        return redirect('store_pending')
    if subscription.plan.price == 0:
        return redirect('store_pending')

    if request.method == 'POST':
        form = SubscriptionPaymentForm(request.POST)
        if form.is_valid():
            payment = form.save(commit=False)
            payment.subscription = subscription
            payment.amount = subscription.plan.price
            payment.save()
            messages.success(request, 'Payment submitted, waiting for review')
            return redirect('store_pending')
    else:
        form = SubscriptionPaymentForm()
    return render(request, 'portal/payment-submit.html',{'form':form, 'subscription':subscription, 'shamcash_account': settings.SHAMCASH_ACCOUNT, 'syriatelcash_account':settings.SYRIATELCASH_ACCOUNT})


@login_required
def my_employments(request):

    employments = request.user.employments.select_related('store').order_by('-joined_at')

    return render(request, 'portal/my-employments.html', {'employments':employments})


@login_required
@require_POST
def leave_store(request, employment_id):
    employment = get_object_or_404(request.user.employments, id=employment_id)
    store_name = employment.store.name
    employment.delete()
    messages.success(request, f'You left "{store_name}"')
    return redirect('my_employments')
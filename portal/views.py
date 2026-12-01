from django.shortcuts import render
from catalog.views import home as store_home
from store.models import Store, StoreApprovalStatus
from .models import SubscriptionStatus, Plan
from django.db.models import Q
from django.utils import timezone
from django.contrib.auth.decorators import login_required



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
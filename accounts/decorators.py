from django.core.exceptions import PermissionDenied
from accounts.models import Employee
from django.shortcuts import render, redirect
from django.urls import reverse
from accounts.utils import platform_base_url
from django.http import Http404

def require_permission(permission_type):
    def decorator(view):
        def wrapper(request,*args,**kwargs):
            if request.store is None:
                raise Http404
            is_owner = request.store is not None and request.store.owner.user == request.user
            employment = Employee.objects.filter(user=request.user,store=request.store,is_active=True).first()
            if not (is_owner or (employment is not None and employment.has_permission(permission_type))):
                raise PermissionDenied('Access Not Permitted')
            if not request.store.is_paid_up:
                if is_owner:
                    return redirect(platform_base_url() + reverse('store_pending'))
                return render(request, 'store/store-unavailable.html', status=503)
            return view(request,*args,**kwargs)
        return wrapper
    return decorator



def owner_required(view):
    def wrapper(request,*args,**kwargs):
        if request.store is None:
            raise Http404
        if not (hasattr(request.user,'store_owner') and request.user.store_owner.store == request.store):
            raise PermissionDenied('Access Not Permitted')
        if not request.store.is_paid_up:
            return redirect(platform_base_url() + reverse('store_pending'))
        return view(request,*args,**kwargs)
    return wrapper


def require_employee(view):
    def wrapper(request,*args,**kwargs):
        if request.store is None:
            raise Http404
        is_owner = hasattr(request.user,'store_owner') and request.user.store_owner.store == request.store
        is_employee = Employee.objects.filter(user=request.user,store=request.store,is_active=True).exists()
        if not (is_owner or is_employee):
            raise PermissionDenied('Access Not Permitted')
        if not request.store.is_paid_up:
            if is_owner:
                return redirect(platform_base_url() + reverse('store_pending'))
            if is_employee:
                return render(request, 'store/store-unavailable.html', status=503)
        return view(request,*args,**kwargs)
    return wrapper
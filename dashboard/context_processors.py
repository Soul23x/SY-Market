from accounts.models import PermissionType, Employee
from .views import has_permission
from django.core.exceptions import ObjectDoesNotExist

# important for sending permissions to dashboard navbar template

def expiry_warning_days(user, store):
    if store is None or not is_store_owner(user, store):
        return None
    try:
        subscription = store.subscription
    except ObjectDoesNotExist:
        return None
    days = subscription.days_left
    if days is not None and days <= 3:
        return days
    else:
        return None

def dashboard_permissions(request):
    if not hasattr(request, 'user') or not request.user.is_authenticated:
        return {
            'can_access_store_ui': False,
            'can_access_products': False,
            'can_access_orders': False,
            'can_access_shipments': False,
            'can_access_payments': False,
            'is_store_owner': False,
            'is_store_employee': False,
            'can_customize_store': False,
            'expiry_warning_days': None,
        }
    else:
        return {
            'can_customize_store': request.store is not None and request.store.can_customize,
            'can_access_store_ui': has_permission(request.user, PermissionType.MANAGE_STORE_UI, request.store),
            'can_access_products': has_permission(request.user, PermissionType.MANAGE_PRODUCTS, request.store),
            'can_access_orders': has_permission(request.user, PermissionType.MANAGE_ORDERS, request.store),
            'can_access_shipments': has_permission(request.user, PermissionType.MANAGE_SHIPMENTS, request.store),
            'can_access_payments': has_permission(request.user, PermissionType.MANAGE_PAYMENTS, request.store),
            'is_store_owner': is_store_owner(request.user,request.store),
            'is_store_employee': is_store_employee(request.user,request.store),
            'expiry_warning_days': expiry_warning_days(request.user, request.store),
        }

def is_store_owner(user,store):
    return store is not None and store.owner.user == user

def is_store_employee(user,store):
    if store is None:
        return False
    return Employee.objects.filter(user=user,store=store,is_active=True).exists()
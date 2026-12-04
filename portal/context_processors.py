from django.core.exceptions import ObjectDoesNotExist


def user_store(request):
    empty = {'user_store': None, 'user_store_is_live': False, 'user_employments': []}
    if request.store is not None or not request.user.is_authenticated:
        return empty

    employments = request.user.employments.select_related('store')

    try:
        store = request.user.store_owner.store
    except ObjectDoesNotExist:
        return {**empty, 'user_employments': employments}
    
    return {'user_store': store, 'user_store_is_live': store.is_live, 'user_employments': employments}

from django.core.exceptions import ObjectDoesNotExist

def user_store(request):
    if request.store is not None or not request.user.is_authenticated:
        return {'user_store': None, 'user_store_is_live': False}
    try:
        store = request.user.store_owner.store
    except ObjectDoesNotExist:
        return {'user_store': None, 'user_store_is_live': False}
    return {'user_store': store, 'user_store_is_live': store.is_live}
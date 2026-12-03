from django.core.exceptions import ObjectDoesNotExist

def user_store(request):
    if request.store is not None or not request.user.is_authenticated:
        return {'user_store':None}
    try:
        return {'user_store':request.user.store_owner.store}
    except ObjectDoesNotExist:
        return {'user_store':None}
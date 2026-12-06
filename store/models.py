from django.db import models
from django.core.validators import RegexValidator
from django.core.exceptions import ValidationError, ObjectDoesNotExist
from django.conf import settings
from portal.models import SubscriptionStatus


RESERVED_SUBDOMAINS = ['www', 'admin', 'api', 'app', 'static', 'media']

def reserved_subdomain_validator(value):
    if value in RESERVED_SUBDOMAINS:
        raise ValidationError('This subdomain is reserved.')

subdomain_format_validator = RegexValidator(
    regex=r'^[a-z0-9]([a-z0-9-]*[a-z0-9])?$',
    message='Use lowercase letters, digits and hyphens only.',
)

class StoreApprovalStatus(models.TextChoices):
    PENDING = "PENDING", "Pending"
    APPROVED = "APPROVED", "Approved"
    REJECTED = "REJECTED", "Rejected"



class Store(models.Model):

    owner = models.OneToOneField('accounts.StoreOwner',on_delete=models.PROTECT,related_name='store')

    name = models.CharField(max_length=30)

    subdomain = models.CharField(max_length=50,unique=True,validators=[reserved_subdomain_validator,subdomain_format_validator])

    created_at = models.DateTimeField(auto_now_add=True)

    is_active = models.BooleanField(default=True)

    description = models.TextField(blank=True,null=True)
    
    contact_phone = models.CharField(max_length=15,blank=True,null=True)
    
    contact_email = models.EmailField(blank=True,null=True)

    approval_status = models.CharField(max_length=30,choices=StoreApprovalStatus.choices,default=StoreApprovalStatus.PENDING)

    is_featured = models.BooleanField(default=False)

    rejection_reason = models.TextField(blank=True,default='')

    @property
    def is_paid_up(self):
        try: 
            subscription = self.subscription
        except ObjectDoesNotExist:
            return False 
        return (self.approval_status == StoreApprovalStatus.APPROVED and subscription.status == SubscriptionStatus.ACTIVE and not subscription.is_expired)

    @property
    def is_live(self):
        return self.is_active and self.is_paid_up

    @property
    def can_customize(self):
        try:
            subscription = self.subscription
        except ObjectDoesNotExist:
            return False
        return subscription.plan.allows_custom_theme

    def get_url(self):
        url = f'{settings.PLATFORM_SCHEME}://{self.subdomain}.{settings.PLATFORM_DOMAIN}'
        if settings.PLATFORM_PORT:
            url += f':{settings.PLATFORM_PORT}'
        return url

    def product_limit_reached(self):
        from catalog.models import Product
        plan = self.subscription.plan
        if plan.max_products is None:
            return False
        return Product.objects.filter(category__store = self).count() >= plan.max_products

    def employee_limit_reached(self):
        plan = self.subscription.plan
        if plan.max_employees is None:
            return False
        return self.employees.count() >= plan.max_employees

    def __str__(self):
        return self.name



class Colors(models.TextChoices):

    RED = "RED","Red"

    YELLOW = "YELLOW","Yellow"

    ORANGE = "ORANGE","Orange"

    BLUE = "BLUE","Blue"

    TEAL = "TEAL","Teal"

    PURPLE = "PURPLE","Purple"

    PINK = "PINK","Pink"

    GREEN = "GREEN","Green"

    LIME = "LIME","Lime"



class Theme(models.TextChoices):

    DARK = "DARK","Dark"

    LIGHT = "LIGHT","Light"


class Font(models.TextChoices):

    ARIAL = "ARIAL","Arial"

    TAHOMA = "TAHOMA","Tahoma"

    HELVETICA = "HELVETICA","Helvetica"



class StoreConfig(models.Model):

    store = models.OneToOneField(Store,on_delete=models.CASCADE,related_name='config') 

    color_pattern = models.CharField(max_length=15,choices=Colors.choices)

    theme = models.CharField(max_length=30,choices=Theme.choices)

    font = models.CharField(max_length=30,choices=Font.choices)

    logo = models.ImageField(upload_to='store_logos',blank=True,null=True)

    banner = models.ImageField(upload_to='store_banners',blank=True,null=True)

    def __str__(self):
        return f'Config for {self.store.name}'
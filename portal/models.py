from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone
from django.db.models import UniqueConstraint, Q



class Plan(models.Model):

    name = models.CharField(max_length=30,unique=True)

    price = models.DecimalField(max_digits=11,decimal_places=2,validators=[MinValueValidator(0)])

    max_products = models.IntegerField(null=True,blank=True)

    max_employees = models.IntegerField(null=True,blank=True)

    allows_custom_theme = models.BooleanField(default=False)

    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class SubscriptionStatus(models.TextChoices):
    PENDING = "PENDING", "Pending"
    ACTIVE = "ACTIVE", "Active"


class Subscription(models.Model):

    store = models.OneToOneField('store.Store',on_delete=models.CASCADE,related_name='subscription')

    plan = models.ForeignKey(Plan,on_delete=models.PROTECT,related_name='subscriptions')

    status = models.CharField(max_length=30,choices=SubscriptionStatus.choices,default=SubscriptionStatus.PENDING)

    started_at = models.DateTimeField(null=True,blank=True)

    expires_at = models.DateTimeField(null=True,blank=True)

    @property
    def is_expired(self):
        if self.expires_at is None:
            return False
        if self.expires_at < timezone.now():
            return True
        return False

    @property
    def days_left(self):
        if self.expires_at is None or self.is_expired:
            return None
        else:
            return (self.expires_at -timezone.now()).days

    @property
    def can_renew(self):
        if self.plan.price == 0 or self.status != SubscriptionStatus.ACTIVE:
            return False
        if self.is_expired or ((self.days_left is not None) and self.days_left <= 3):
            return True 
        return False

    def __str__(self):
        return f'{self.store.name} - {self.plan.name}'



class SubscriptionPaymentMethod(models.TextChoices):
    SHAMCASH = "SHAMCASH", "Sham Cash"
    SYRIATELCASH = "SYRIATELCASH", "Syriatel Cash"


class SubscriptionPaymentStatus(models.TextChoices):
    PENDING = "PENDING", "Pending"
    APPROVED = "APPROVED", "Approved"
    REJECTED = "REJECTED", "Rejected"


class SubscriptionPayment(models.Model):

    subscription = models.ForeignKey('portal.Subscription',on_delete=models.CASCADE,related_name='payments')

    amount = models.DecimalField(max_digits=11,decimal_places=2,validators=[MinValueValidator(0)])

    method = models.CharField(max_length=30,choices=SubscriptionPaymentMethod.choices)

    transaction_id = models.CharField(max_length=50,unique=True)

    sender_phone = models.CharField(max_length=15)

    status = models.CharField(max_length=30,choices=SubscriptionPaymentStatus.choices,default=SubscriptionPaymentStatus.PENDING)

    created_at = models.DateTimeField(auto_now_add=True)

    reviewed_at = models.DateTimeField(null=True,blank=True)

    reviewed_by = models.ForeignKey('accounts.User',on_delete=models.SET_NULL,null=True,blank=True,related_name='reviewed_subscription_payments')

    rejection_reason = models.TextField(blank=True, default='')

    class Meta:
        constraints = [UniqueConstraint(fields=['subscription'],condition=Q(status=SubscriptionPaymentStatus.PENDING),name='one_pending_payment_per_subscription')]

    def __str__(self):
        return f'{self.transaction_id} ({self.status})'
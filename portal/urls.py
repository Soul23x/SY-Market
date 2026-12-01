from django.urls import path
from . import views

urlpatterns = [

    path("",views.landing,name="landing"),

    path("plans/",views.plans,name="plans"),

    path('create-store/<int:plan_id>/', views.create_store, name='create_store'),
    
]

from django.urls import path
from . import views

urlpatterns = [

    path("",views.landing,name="landing"),

    path("plans/",views.plans,name="plans")
    
]

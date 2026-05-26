from django.urls import path
from . import views

urlpatterns = [
    path('create/', views.create_paid_election, name='create-paid-election'),

    path('paid/<uuid:pk>/', views.paid_election_detail, name='paid-election'),

    path('position/<uuid:position_id>/add/', views.add_candidate, name='add-candidate'),

    path('vote/<uuid:candidate_id>/', views.initialize_payment, name='initialize-payment'),

    path('verify/', views.verify_payment, name='verify-payment'),

    path('results/<uuid:pk>/', views.election_results, name='election-results'),
]
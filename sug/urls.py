from django.urls import path
from . import views

urlpatterns = [
    path('', views.votingPage, name="voting-page"),
    path('results/', views.results, name="results"),
    path('voting/', views.vote, name="voting"),
    path('vpVoting/', views.vpVote, name="vp-voting"),
    path('secgen/', views.secgen, name="secgen"),
    path('astsecgen/', views.astsecgen, name="astsecgen"),
    path('finsec/', views.finsec, name="finsec"),
    path('social/', views.social, name="social"),
    path('treasurer/', views.treasurer, name="treasurer"),
    path('welfare/', views.welfare, name="welfare"),
    path('pro/', views.pro, name="pro"),
    path('provost/', views.provost, name="provost"),
    path('presidentVoting/', views.presidentVote, name="president-voting"),
]
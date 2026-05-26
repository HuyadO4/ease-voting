from django.urls import path
from . import views 

urlpatterns = [
    path('singleElection/<uuid:pk>/', views.singleElection, name="singleElection"),
    path('singleElection/<uuid:pk>/edit/', views.editElection, name="editElection"),
    path('singleElection/<uuid:pk>/status/<str:status>/', views.updateElectionStatus, name="updateElectionStatus"),
    path('polls/<str:pk>/', views.polls, name="polls"),
    path('singlePoll/<str:pk>/', views.singlePoll, name="singlePoll"),
    path('addChoose/<str:pk>/', views.addChoose, name="addChoose"),
    path('add-voter/<str:pk>/', views.addVoter, name="add-voter"),
    path('realAdmin/<str:pk>/', views.realAdmin, name="realAdmin"),
    path('electionAdmin/<str:pk>/', views.electionAdmin, name="electionAdmin"),
    path('election/', views.election, name="election"),
    path('electionItem/', views.electionItem, name="electionItem"),
    path('make/', views.make, name="make"),
    path('import-data/<str:pk>/', views.import_data, name="import-data"),
    path('import-email/<str:pk>/', views.import_email, name="import-email"),
    path('results/<str:pk>/', views.electionResults, name="election-results-accredited"),
    path('results/<str:pk>/export/', views.exportResults, name="export-results-accredited"),
    path('audit-logs/<str:pk>/', views.auditLogs, name="audit-logs"),
    path('vote-success/<uuid:election_id>/', views.voteSuccess, name='vote_success'),
    path('test-email/', views.test_email, name='test_email'),
    path('verify-code/<uuid:election_id>/', views.verify_code, name='verify_code'),


]

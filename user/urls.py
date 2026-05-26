from django.urls import path
from . import views

urlpatterns = [
    
    #path('createUser/', views.createUser, name="createUser"),
    path('userProfile/<str:pk>/', views.userProfile, name="userProfile"),
    path('adminProfile/<str:pk>/', views.adminProfile, name="adminProfile"),
    path('login/', views.loginUser, name="login"),
    path('', views.index, name="index"),
    path('subadmin/', views.subadmin, name="subadmin"),
    path('logout/', views.logoutUser, name="logout"),
    path('account/', views.userAccount, name="account"),
    path('register/', views.registerUser, name="register"),
    path('pollforms/', views.pollforms, name="pollforms"),
    path('select/', views.select, name="select"),
    path('edit-account/', views.editAccount, name="edit-account"),
    path('receipt/', views.receipt, name="receipt"),
    path('accredate/', views.accredate, name="accredate"),
    path('admin-edit/<str:pk>/', views.adminEdit, name="admin_edit"),
]
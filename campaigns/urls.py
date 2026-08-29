from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('accounts/login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('accounts/logout/', auth_views.LogoutView.as_view(), name='logout'),

    path('', views.campaign_list, name='campaign_list'),
    path('campaign/new/', views.campaign_create, name='campaign_create'),
    path('campaign/<int:pk>/', views.campaign_detail, name='campaign_detail'),
    path('campaign/<int:pk>/edit/', views.campaign_update, name='campaign_update'),
    path('campaign/<int:pk>/delete/', views.campaign_delete, name='campaign_delete'),

    path('analytics/', views.analytics_view, name='analytics'),

    path('posts/', views.posts_list, name='posts'),
    path('posts/new/', views.post_create, name='post_create'),
    path('posts/<int:pk>/edit/', views.post_update, name='post_update'),
    path('posts/<int:pk>/delete/', views.post_delete, name='post_delete'),

    path('messages/', views.messages_view, name='messages'),
    path('reports/', views.reports_view, name='reports'),
    path('reports/export/', views.reports_csv, name='reports_csv'),
    path('settings/', views.settings_view, name='settings'),
]
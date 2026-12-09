from django.urls import path

from . import views


urlpatterns = [
    path('', views.frontend_home, name='home'),
    path('login.html', views.login_view, name='login'),
    path('register.html', views.register_view, name='register'),
    path('profile.html', views.profile_view, name='profile'),
    path('profile/password/', views.change_password_view, name='change_password'),
    path('logout/', views.logout_view, name='logout'),
    path('<str:page_name>.html', views.frontend_page, name='frontend_page'),
]

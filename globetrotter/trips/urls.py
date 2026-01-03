from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('create-trip/', views.create_trip, name='create_trip'),
    path('my-trips/', views.my_trips, name='my_trips'),
    path('trip/<int:trip_id>/', views.trip_detail, name='trip_detail'),
    path('trip/<int:trip_id>/builder/', views.itinerary_builder, name='itinerary_builder'),
    path('trip/<int:trip_id>/budget/', views.trip_budget, name='trip_budget'),
    path('public/<uuid:public_id>/', views.public_trip, name='public_trip'),
    path('trip/<int:trip_id>/delete/', views.delete_trip, name='delete_trip'),
    path('stop/<int:stop_id>/delete/', views.delete_stop, name='delete_stop'),
    path('activity/<int:activity_id>/delete/', views.delete_activity, name='delete_activity'),
]
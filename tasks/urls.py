from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('lists/create/', views.create_list, name='create_list'),
    path('lists/<int:list_id>/', views.list_detail, name='list_detail'),
    path('lists/<int:list_id>/rename/', views.rename_list, name='rename_list'),
    path('lists/<int:list_id>/delete/', views.delete_list, name='delete_list'),
    path('lists/<int:list_id>/items/add/', views.add_item, name='add_item'),
    path('items/<int:item_id>/toggle/', views.toggle_item, name='toggle_item'),
    path('items/<int:item_id>/edit/', views.edit_item, name='edit_item'),
    path('items/<int:item_id>/delete/', views.delete_item, name='delete_item'),
    path('lists/<int:list_id>/clear-completed/', views.clear_completed, name='clear_completed'),

]

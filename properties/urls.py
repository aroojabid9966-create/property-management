from django.urls import path
from .views import create_property, property_list, property_detail, property_update, property_delete, property_image, property_feature, feature_list, update_feature, delete_feature,delete_image,update_image 
urlpatterns = [
    path('image/<int:id>/update/', update_image, name='update_image'),
    path('image/<int:id>/delete/', delete_image, name='delete_image'),
    path('feature/<int:id>/delete/', delete_feature, name='delete_feature'),
    path('feature/<int:id>/update/', update_feature, name='update_feature'),
    path('<int:id>/feature/', feature_list, name='feature_list'),
    path('<int:id>/feature/', property_feature, name='property_feature'),
    path('<int:id>/upload-image/', property_image, name='property_image'),
    path('<int:id>/delete/', property_delete, name='property_delete'),
    path('<int:id>/update/', property_update, name='property_update'),
    path('<int:id>/', property_detail, name='property_detail'),
    path('', property_list, name='property_List'),
    path('createproperty/', create_property, name='create_property'),
]

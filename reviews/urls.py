from django.urls import path
from .views import give_review, update_review, del_review, get_review

urlpatterns = [
    path("agent/<int:id>/get/", get_review, name="get_review"),
    path("<int:id>/delete/", del_review, name="del_review"),
    path("<int:id>/", update_review, name="update_review"),
    path("agent/<int:id>/", give_review, name="give_review"),
]
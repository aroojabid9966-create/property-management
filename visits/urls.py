from django.urls import path
from .views import create_visit_request,  update_request, my_visit_requests, received_visit_requests, cancel_visit_request

urlpatterns = [
    path("<int:id>/cancel/", cancel_visit_request, name="cancel_visit_request"),
    path("received/", received_visit_requests, name="received_visit_request"),
    path("my-visits/", my_visit_requests, name="my_visit_request"),
    path("<int:id>/status/", update_request, name="update_request"),
    path("property/<int:id>/", create_visit_request, name="create_visit_request"),
       
    
]
from django.db import models
from django.conf import settings
class VisitRequest(models.Model):
    status=(('pending','Pending'),
            ('reviewed','Reviewed'),
            ('accepted', 'Accepted'),
            ('rejected', 'Rejected'),
            ('cancelled','Cancelled'),
            ('completed','Completed'),

             )
    customer=models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,related_name='visit_request')
    agent = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="received_visit_request", null=True, blank=True)
    property=models.ForeignKey('properties.Properties', on_delete=models.CASCADE,related_name='visit_request')
    prefered_date=models.DateField()
    contact_num=models.CharField(max_length=20)
    message=models.TextField(blank=True,null=True)
    request_status=models.CharField(max_length=50,choices=status,default= 'pending')
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)
    def __str__(self):
        return f"{self.customer}:{self.property}:{self.request_status}"
    



from django.db import models
from django.conf import settings
class Properties(models.Model):
    PROPERTY_TYPES=(('residential','RESIDENTIAL'),
                    ('commercial','COMMERCIAL'),
                    ('industrial','INDUSTRIAL'),
                    ('agricultural','AGRICULTURAL'),)
    STATUS_CHOICE=(('sale','FOR SALE'),
                   ('rent','FOR RENT'),)
    agent=models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,related_name='properties')
    title=models.CharField(max_length=50)
    slug=models.SlugField(unique=True)
    description=models.TextField()
    price=models.DecimalField(max_digits=12, decimal_places=2)
    property_type=models.CharField(max_length=20,choices=PROPERTY_TYPES)
    status=models.CharField(max_length=20,choices=STATUS_CHOICE)
    created_at=models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return self.title
class PropertyFeature(models.Model):
    property=models.ForeignKey(Properties, on_delete=models.CASCADE,related_name='features')
    key = models.CharField(max_length=100)
    value = models.CharField(max_length=255)
    def __str__(self):
        return f"{self.key}:{self.value}"
class Propertyimage(models.Model):
    property=models.ForeignKey(Properties,on_delete=models.CASCADE,related_name='images')
    image=models.ImageField(upload_to='properties/') 
    is_prime= models.BooleanField(default=False)
    def __str__(self):
        return f"image for {self.property.title}"
    
    


    



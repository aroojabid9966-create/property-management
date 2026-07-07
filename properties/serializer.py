from rest_framework import serializers
from .models import Properties, PropertyFeature, Propertyimage
class PropertiesListSerializer(serializers.ModelSerializer):
    prime_image=serializers.SerializerMethodField()
    class Meta:
        model=Properties
        fields=[
            "id", "title", "price", "status", "prime_image",
        ]
    def get_prime_image(self, obj):
        prime = obj.images.filter(is_prime=True).first()
        if prime:
            return prime.image.url
        return None
        

class FeatureSerializer(serializers.ModelSerializer):
    class Meta:
        model=PropertyFeature
        fields="__all__"
        read_only_fields=["property"]
class ImagesSerializer(serializers.ModelSerializer):
    class Meta:
        model=Propertyimage
        fields="__all__"
        read_only_fields=["property"]
class PropertyDetailSerializer(serializers.ModelSerializer):

    images = ImagesSerializer(
        many=True,
        read_only=True
    )

    features = FeatureSerializer(
        many=True,
        read_only=True
    )

    class Meta:
        model = Properties
        fields = "__all__"
        read_only_fields = ["agent"]
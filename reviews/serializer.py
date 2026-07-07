from rest_framework import serializers
from .models import Review
class ReviewsSerializer(serializers.ModelSerializer):
    class Meta:
        model=Review
        fields="__all__"
        read_only_fields=[
            "reviewer",
            "agent",
            "created_at",
            "updated_at",
        ]
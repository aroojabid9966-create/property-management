from rest_framework import serializers
from django.db.models import Avg
from reviews.models import Review
from .models import User, Agentprofile
from properties.models import Properties
class UserSerializer(serializers.ModelSerializer):
    class Meta:
         model=User
         fields=[
            "id",
            "email",
            "username",
            "is_agent",
            "first_name",
            "last_name",
        ]
         read_only_fields=["id","email","is_agent"]
class RegisterSerializer(serializers.ModelSerializer):
    confirm_password=serializers.CharField(write_only=True)
    class Meta:
        model=User
        fields=[
            "email",
            "username",
            "password",
            "confirm_password",
        ]
        extra_kwargs={
            "password":{"write_only":True}
        }
    def validate(self, data):
        if data["password"] != data["confirm_password"]:
            raise serializers.ValidationError(
                "password do not match"
            )
        return data
    def create(self, validated_data):
        validated_data.pop("confirm_password")
        user=User(
            email=validated_data["email"],
            username=validated_data["username"]

        )
        user.set_password(validated_data["password"])
        user.save()
        return user
class AgentSerializer(serializers.ModelSerializer):
    
    class Meta:
        model=Agentprofile
        fields=[
            "id",
            "user",
            "phone",
            "address",
            "city",
            "profile_image",
            "bio",
        ]
        read_only_fields=[
            "id","user",
        ]
class PublicAgentSerializer(serializers.ModelSerializer):
    profile=AgentSerializer(
        source="agentprofile",
        read_only=True
    )
    total_properties=serializers.SerializerMethodField()
    avg_rating=serializers.SerializerMethodField()
    total_reviews=serializers.SerializerMethodField()
    class Meta:
        model=User
        fields=[
            "id",
            "username",
            "is_agent",
            "profile",
            "total_properties",
            "avg_rating",
            "total_reviews",

        ]
    def get_total_properties(self, obj):
        return Properties.objects.filter(
            agent=obj

        ).count()
    def get_avg_rating(self, obj):
        reviews=Review.objects.filter(
            agent=obj
        )
        average=reviews.aggregate(Avg("rating"))
        return average["rating__avg"]or 0
        
    def get_total_reviews(self, obj):
        reviews=Review.objects.filter(
            agent=obj
        )
        return reviews.count()
        


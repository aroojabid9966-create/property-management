from rest_framework import serializers
from .models import VisitRequest
class VisitRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model=VisitRequest
        fields="__all__"
        read_only_fields=[
            "customer",
            "agent",
            "property",
            "request_status",
            "created_at",
            "updated_at",
        ]
class CustomerVisitRequestSerializer(serializers.ModelSerializer):
    property_title=serializers.CharField(
        source="property.title",
        read_only=True
    )
    agent_name=serializers.CharField(
        source="agent.username",
        read_only=True
    )
    class Meta:
        model=VisitRequest
        fields = [
            "id",
            "property_title",
            "agent_name",
            "prefered_date",
            "contact_num",
            "message",
            "request_status",
            "created_at",
        ]
class AgentReceivedRequestSerializer(serializers.ModelSerializer):

    customer_name = serializers.CharField(
        source="customer.username",
        read_only=True
    )

    property_title = serializers.CharField(
        source="property.title",
        read_only=True
    )

    class Meta:
        model = VisitRequest
        fields = [
            "id",
            "customer_name",
            "property_title",
            "prefered_date",
            "contact_num",
            "message",
            "request_status",
            "created_at",
        ]
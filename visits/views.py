from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from .serializer import AgentReceivedRequestSerializer

from properties.models import Properties
from .models import VisitRequest
from .serializer import VisitRequestSerializer, CustomerVisitRequestSerializer
from datetime import date
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def create_visit_request(request, id):
    try:
        property_obj=Properties.objects.get(id=id)
    except Properties.DoesNotExist:
        return Response(
            {"detail":"property does not exist"},
            status=status.HTTP_404_NOT_FOUND
        )
    if property_obj.agent == request.user:
        return Response(
            {"detail":"you can not send request for your own property"},
            status=status.HTTP_403_FORBIDDEN
        )
    serializer=VisitRequestSerializer(data=request.data)
    if serializer.is_valid():
        prefered_date =serializer.validated_data["prefered_date"]
        if prefered_date<date.today():
            return Response(
                {"detail":"past date not allowed"},
                status=status.HTTP_403_FORBIDDEN
            )
        if VisitRequest.objects.filter(
            customer=request.user,
            property=property_obj,
            request_status="pending"
        ).exists():
            return Response(
                {"detail":"you already have a pending request for this property"},
                status=status.HTTP_400_BAD_REQUEST
            )
        serializer.save(
            customer=request.user,
            property=property_obj,
            agent=property_obj.agent
        )
        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )
    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )


@api_view(["PATCH"])
@permission_classes([IsAuthenticated])
def update_request(request, id):
    try:
        visit_request=VisitRequest.objects.get(id=id)
    except VisitRequest.DoesNotExist:
        return Response(
            {"detail":"request does not exist"},
            status=status.HTTP_404_NOT_FOUND
        )
    if visit_request.agent != request.user:
        return Response(
            {"detail":"you are not allowed to update this request"},
            status=status.HTTP_403_FORBIDDEN
        )
    new_status=request.data.get("request_status")
    allowed_status=[
        "reviewed",
        "accepted",
        "rejected",
        "completed",
    ]
    if new_status not in allowed_status:
        return Response(
            {"detail":"this not in allowed status"},
            status=status.HTTP_400_BAD_REQUEST
        )
    allowed_transitions={
        "pending":["reviewed"],
         "reviewed":["accepted", "rejected"],
         "accepted":["completed"],
         "rejected":[],
         "completed":[],
    }
    current_status= visit_request.request_status
    if new_status not in allowed_transitions[current_status]:
        return Response(
            {"detail":f"you can not move from'{current_status}' status to '{new_status} status'"},
            status=status.HTTP_400_BAD_REQUEST
        )
    visit_request.request_status=new_status
    visit_request.save()
    serializer=VisitRequestSerializer(visit_request)
    return Response(
        serializer.data,
        status=status.HTTP_200_OK
    )
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def my_visit_requests(request):

    visits = VisitRequest.objects.filter(
        customer=request.user
    ).order_by("-created_at")

    serializer = CustomerVisitRequestSerializer(
        visits,
        many=True
    )

    return Response(
        serializer.data,
        status=status.HTTP_200_OK
    )

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def received_visit_requests(request):

    visits = VisitRequest.objects.filter(
        agent=request.user
    ).order_by("-created_at")

    serializer = AgentReceivedRequestSerializer(
        visits,
        many=True
    )

    return Response(
        serializer.data,
        status=status.HTTP_200_OK
    )
@api_view(["PATCH"])
@permission_classes([IsAuthenticated])
def cancel_visit_request(request, id):

    try:
        visit_request = VisitRequest.objects.get(id=id)
    except VisitRequest.DoesNotExist:
        return Response(
            {"detail": "Visit request does not exist."},
            status=status.HTTP_404_NOT_FOUND
        )

    
    if visit_request.customer != request.user:
        return Response(
            {"detail": "You are not allowed to cancel this request."},
            status=status.HTTP_403_FORBIDDEN
        )

    
    if visit_request.request_status != "pending":
        return Response(
            {"detail": "Only pending requests can be cancelled."},
            status=status.HTTP_400_BAD_REQUEST
        )

    visit_request.request_status = "cancelled"
    visit_request.save()

    serializer = VisitRequestSerializer(visit_request)

    return Response(
        serializer.data,
        status=status.HTTP_200_OK
    )
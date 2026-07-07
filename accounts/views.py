from rest_framework.decorators import api_view,permission_classes
from django.db.models import Count
from properties.models import Properties
from visits.models import VisitRequest
from rest_framework.response import Response
from rest_framework import status
from .serializer import RegisterSerializer
from rest_framework.permissions import IsAuthenticated
from rest_framework.pagination import PageNumberPagination
from .serializer import UserSerializer
from .models import Agentprofile
from .serializer import AgentSerializer
from django.shortcuts import get_object_or_404
from .models import User
from .serializer import PublicAgentSerializer
@api_view(["POST"])
def register(request):
    serializer=RegisterSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(
            {"message":"User registered sucessfully"},
            status=status.HTTP_201_CREATED
        )
    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )
@api_view(["GET","PATCH"])
@permission_classes([IsAuthenticated])
def profile(request):
    if request.method == "GET":
        serializer = UserSerializer(request.user)
        return Response(serializer.data)
    elif request.method == "PATCH":
        serializer=UserSerializer(
            request.user, data = request.data, partial=True
        )
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors)
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def Agentfile(request):

    if not request.user.is_agent:
        return Response(
            {"error":"only agent can creat profiles"},
            status=status.HTTP_403_FORBIDDEN
        )
    if Agentprofile.objects.filter(user=request.user).exists():
        return Response(
            {"error":"agent profile already exists"},
            status=status.HTTP_400_BAD_REQUEST
        )
    serializer=AgentSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(user=request.user)
        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )
    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )
@api_view(["GET","PATCH"])
@permission_classes([IsAuthenticated])
def Agentupdate(request):
    try:
        profile=Agentprofile.objects.get(
            user=request.user
        )
    except Agentprofile.DoesNotExist:
        return Response(
            {"error":"agent profile does not exist"},
            status=status.HTTP_404_NOT_FOUND
        )
    if request.method == "GET":
        serializer=AgentSerializer(profile)
        return Response(
            serializer.data
        )
    elif request.method == "PATCH":
        serializer = AgentSerializer(
            profile, data=request.data, partial=True
        )
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )
@api_view(["GET"])
def agent_list(request):
    agents=Agentprofile.objects.all()
    city=request.query_params.get("city")
    if city:
        agents=agents.filter(city__icontains=city)
    paginator=PageNumberPagination()
    paginator.page_size=2
    page_result=paginator.paginate_queryset(
        agents,
        request
    )

    serializer=AgentSerializer(page_result, many=True)
    return paginator.get_paginated_response(serializer.data)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def agent_dashboard(request):

    # Property Statistics
    total_properties = Properties.objects.filter(
        agent=request.user
    ).count()

    sale_properties = Properties.objects.filter(
        agent=request.user,
        status="sale"
    ).count()

    rent_properties = Properties.objects.filter(
        agent=request.user,
        status="rent"
    ).count()

    # Visit Request Statistics
    total_visit_requests = VisitRequest.objects.filter(
        agent=request.user
    ).count()

    pending_requests = VisitRequest.objects.filter(
        agent=request.user,
        request_status="pending"
    ).count()

    reviewed_requests = VisitRequest.objects.filter(
        agent=request.user,
        request_status="reviewed"
    ).count()

    accepted_requests = VisitRequest.objects.filter(
        agent=request.user,
        request_status="accepted"
    ).count()

    rejected_requests = VisitRequest.objects.filter(
        agent=request.user,
        request_status="rejected"
    ).count()

    completed_requests = VisitRequest.objects.filter(
        agent=request.user,
        request_status="completed"
    ).count()

    return Response(
        {
            "total_properties": total_properties,
            "sale_properties": sale_properties,
            "rent_properties": rent_properties,

            "total_visit_requests": total_visit_requests,
            "pending_requests": pending_requests,
            "reviewed_requests": reviewed_requests,
            "accepted_requests": accepted_requests,
            "rejected_requests": rejected_requests,
            "completed_requests": completed_requests,
        }
    )
@api_view(["GET"])
def public_agent_profile(request, id):

    agent = get_object_or_404(
        User,
        id=id,
        is_agent=True
    )

    serializer = PublicAgentSerializer(agent)

    return Response(serializer.data)
@api_view(["GET"])
def public_agent_profile(request, id):

    agent = get_object_or_404(
        User,
        id=id,
        is_agent=True
    )

    serializer = PublicAgentSerializer(agent)

    return Response(serializer.data)



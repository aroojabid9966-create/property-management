from django.shortcuts import get_object_or_404

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from accounts.models import User
from .models import Review
from .serializer import ReviewsSerializer
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def give_review(request,id):
    try:
        receiver_agent=get_object_or_404(
            User,
            id=id
        )
    except User.DoesNotExist:
        return Response(
            {"detail":"agent does not exist"},
            status=status.HTTP_404_NOT_FOUND
        )
    if not receiver_agent.is_agent:
        return Response(
            {"detail":"you can give review only agents"},
            status=status.HTTP_403_FORBIDDEN
        )
    if request.user==receiver_agent:
        return Response(
            {"deatil":"you can not give review yourself"},
            status=status.HTTP_400_BAD_REQUEST

        )
    if Review.objects.filter(
        reviewer=request.user,
        agent=receiver_agent
    ).exists():
        return Response(
            {"detail":"you have already reviewed this agent"},
            status=status.HTTP_400_BAD_REQUEST
        )
    serializer=ReviewsSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(
            reviewer=request.user,
            agent=receiver_agent
        )
        return Response(
            {"message":"review submitted sucessfully"},
            status=status.HTTP_201_CREATED
        )
    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )
@api_view(["PATCH"])
@permission_classes([IsAuthenticated])
def update_review(request, id):
    try:
        review=Review.objects.get(id=id)
    except Review.DoesNotExist:
        return Response(
            {"detail":"review not found"},
            status=status.HTTP_404_NOT_FOUND
        )
    if review.reviewer != request.user:
        return Response(
            {"detail":"you can not update this review"},
            status=status.HTTP_403_FORBIDDEN
        )
    serializer=ReviewsSerializer(
        review,
        data=request.data,
        partial=True
    )
    if serializer.is_valid():
        serializer.save()
        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )
    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )
@api_view(["DELETE"])
@permission_classes([IsAuthenticated])
def del_review(request, id):
    try:
        review=Review.objects.get(id=id)
    except Review.DoesNotExist:
        return Response(
            {"detail":"review not found"},
            status=status.HTTP_404_NOT_FOUND
        )
    if review.reviewer != request.user:
        return Response(
            {"detail":"you can not delete this review"},
            status=status.HTTP_403_FORBIDDEN
        )
    review.delete()
    return Response(
        {"message":"review deleted successfully"},
        status=status.HTTP_200_OK
    )
@api_view(["GET"])
def get_review(request,id):
    agent=get_object_or_404(
        User,
        id=id
    )
    if not agent.is_agent:
        return Response(
            {"detail":"User is not agent"},
            status=status.HTTP_400_BAD_REQUEST
        )
    reviews=Review.objects.filter(
        agent=agent
    )
    serializer=ReviewsSerializer(
        reviews,
        many=True
    )
    return Response(
        serializer.data,
        status=status.HTTP_200_OK
    )

    
                                 

    

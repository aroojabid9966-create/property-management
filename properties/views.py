from rest_framework.decorators import api_view, permission_classes
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from .serializer import PropertiesListSerializer, PropertyDetailSerializer, ImagesSerializer, FeatureSerializer
from .models import Properties, Propertyimage, PropertyFeature
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def create_property(request):
    serializer=PropertyDetailSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(agent=request.user)
        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )
    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )

@api_view(["GET"])
def property_list(request):
    status= request.query_params.get("status")
    property_type=request.query_params.get("property_type")
    min_price=request.query_params.get("min_price")
    max_price=request.query_params.get("max_price")
    search=request.query_params.get("search")
    ordering=request.query_params.get("ordering")
    properties=Properties.objects.all()
    if status:
        properties=properties.filter(status=status)
    if property_type:
        properties=properties.filter(property_type=property_type)
    if  min_price:
        properties=properties.filter(price__gte=min_price)
    if max_price:
        properties=properties.filter(price__lte=max_price)
    if search:
        properties=properties.filter(title__icontains=search)
    if ordering:
        properties=properties.order_by(ordering)
    else:
        properties=properties.order_by("-created_at")
    
    paginator=PageNumberPagination()
    paginator.page_size=5
    paginated_result=paginator.paginate_queryset(
        properties, request
    )
    serializer=PropertiesListSerializer(paginated_result, many=True)
    return paginator.get_paginated_response(
        serializer.data
        
    )
@api_view(["GET"])
def property_detail(request, id):
    try:
        property=Properties.objects.get(id=id)
    except Properties.DoesNotExist:
        return Response(
            {"error":"property does not exist"},
            status=status.HTTP_404_NOT_FOUND
        )
    serializer=PropertyDetailSerializer(property)
    return Response(
        serializer.data,
        status=status.HTTP_200_OK
    )
@api_view(["PATCH"])
@permission_classes([IsAuthenticated])
def property_update(request, id):

    try:
        property=Properties.objects.get(id=id)
    except Properties.DoesNotExist:
        return Response(
            {"error":"property does not exist"},
            status=status.HTTP_404_NOT_FOUND
        )
    if property.agent!=request.user:
        return Response(
            {"error":"you are not allowed to update this property"},
            status=status.HTTP_403_FORBIDDEN
        )
    serializer=PropertyDetailSerializer(property, data=request.data, partial=True)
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
def property_delete(request, id):
    try:
        property=Properties.objects.get(id=id)
    except Properties.DoesNotExist:
        return Response(
            {"error":"property does not exist"},
            status=status.HTTP_404_NOT_FOUND
        )
    if property.agent != request.user:
        return Response(
            {"error":"you can not delete this property"},
            status=status.HTTP_403_FORBIDDEN
        )
    property.delete()
    return Response(
        {"message":"property deleted successfully"},
        status=status.HTTP_200_OK
    )
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def property_image(request, id):
    try:
        property=Properties.objects.get(id=id)
    except Properties.DoesNotExist:
        return Response(
            {"error":"This property  does not exist"},
            status=status.HTTP_404_NOT_FOUND
        )
    if property.agent != request.user:
        return Response(
            {"error":"You can not upload image at this property"},
            status=status.HTTP_403_FORBIDDEN
        )
    serializer=ImagesSerializer(data=request.data)
    if serializer.is_valid():
        is_prime = serializer.validated_data.get("is_prime", False)

        if is_prime:


            Propertyimage.objects.filter(
            property=property,
            is_prime=True
            ).update(is_prime=False)

        serializer.save(property=property)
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
def update_image(request, id):
    try:
        image_obj=Propertyimage.objects.get(id=id)
    except Propertyimage.DoesNotExist:
        return Response(
            {"detail":"image not found"},
            status=status.HTTP_404_NOT_FOUND
        )
    if image_obj.property.agent != request.user:
        return Response(
            {"detail":"you can not update this image"},
            status=status.HTTP_403_FORBIDDEN
        )
    serializer=ImagesSerializer(image_obj, data=request.data, partial=True)
    if serializer.is_valid():
        is_prime=serializer.validated_data.get("is_prime",False)
        if is_prime:
            Propertyimage.objects.filter(
                property=image_obj.property,
                is_prime=True
            ).exclude(id=image_obj.id).update(
                is_prime=False
            )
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
def delete_image(request, id):
    try:
        image_obj=Propertyimage.objects.get(id=id)
    except Propertyimage.DoesNotExist:
        return Response(
            {"detail":"image not found"},
            status=status.HTTP_404_NOT_FOUND
        )
    if image_obj.property.agent != request.user:
        return Response(
            {"detail":"you can not delete this image"},
            status=status.HTTP_403_FORBIDDEN
        )
    image_obj.delete()
    return Response(
        {"message":"image deleted sucessfully"},
        status=status.HTTP_200_OK
    )
    
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def property_feature(request, id):
    try:
        property_obj=Properties.objects.get(id=id)
    except Properties.DoesNotExist:
        return Response(
            {"error":"prperty not found"},
            status=status.HTTP_404_NOT_FOUND
        )
    if property_obj.agent != request.user:
        return Response(
            {"error":"you can naot add feature to this propert"},
            status=status.HTTP_403_FORBIDDEN
        )
    key = request.data.get("key")
    if PropertyFeature.objects.filter(
        property=property_obj,
        key__iexact=key
    ).exists():
        return Response(
            {"error":f"'{key}' already exists for this property"},
            status=status.HTTP_400_BAD_REQUEST
        )
    serializer=FeatureSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(property=property_obj)
        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )
    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )
@api_view(["GET"])
def feature_list(request, id):
    try:
        property_obj=Properties.objects.get(id=id)
    except Properties.DoesNotExist:
        return Response(
            {"error":"property does not exist"},
            status=status.HTTP_404_NOT_FOUND
        )
    features=PropertyFeature.objects.filter(
        property=property_obj
    )
    serializer=FeatureSerializer(
        features,
        many=True
    )
    return Response(
        serializer.data,
        status=status.HTTP_200_OK
    )
@api_view(["PATCH"])
@permission_classes([IsAuthenticated])
def update_feature(request, id):
    try:
        feature_obj=PropertyFeature.objects.get(id=id)
    except PropertyFeature.DoesNotExist:
        return Response(
            {"detail":"feature not found"},
            status=status.HTTP_404_NOT_FOUND
        )
    if feature_obj.property.agent != request.user:
        return Response(
            {"detail":"you are not allowed for updating"},
            status=status.HTTP_403_FORBIDDEN
        )
    key=request.data.get("key")
    if key:
        if PropertyFeature.objects.filter(
            property=feature_obj.property,
            key__iexact=key
        ).exclude(id=feature_obj.id).exists():
            return Response(
                {"detail":f"'{key}' already exists."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
    serializer=FeatureSerializer(
        feature_obj,
        data=request.data,
        partial=True
    )
    if serializer.is_valid():
        print("Request Data:", request.data)

        serializer.save()
        feature_obj.refresh_from_db()


        print("After Save:")
        print(feature_obj.key)
        print(feature_obj.value)

        return Response(
            {"serializer": serializer.data,
             "fresh":FeatureSerializer(feature_obj).data},
            status=status.HTTP_200_OK
        )
    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )
@api_view(["DELETE"])
@permission_classes([IsAuthenticated])
def delete_feature(request, id):
    try:
        feature_obj=PropertyFeature.objects.get(id=id)
    except PropertyFeature.DoesNotExist:
        return Response(
            {"detail":"feature not fount"},
            status=status.HTTP_404_NOT_FOUND
        )
    if feature_obj.property.agent != request.user:
        return Response(
            {"detail":"you can not delete this feature"},
            status=status.HTTP_403_FORBIDDEN
        )
    feature_obj.delete()
    return Response(
        {"message":"feature deleted successfully"},
        status=status.HTTP_200_OK
    )
        



from django.db.models import Count, F
from django.db.models.deletion import ProtectedError
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import mixins, status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from station import serializers
from station.filters import JourneyFilter
from station.models import (
    Station,
    Route,
    TrainType,
    Train,
    Crew,
    Journey,
    Order,
)
from station.permissions import IsAdminOrReadOnly


class ProtectedDestroyMixin:
    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response(
                {
                    "detail": (
                        "This resource is linked to journeys or sold tickets "
                        "and cannot be deleted."
                    )
                },
                status=status.HTTP_409_CONFLICT,
            )


class StationViewSet(ProtectedDestroyMixin, viewsets.ModelViewSet):
    queryset = Station.objects.all()
    serializer_class = serializers.StationSerializer
    permission_classes = (IsAdminOrReadOnly,)


class RouteViewSet(ProtectedDestroyMixin, viewsets.ModelViewSet):
    queryset = Route.objects.select_related("source", "destination")
    permission_classes = (IsAdminOrReadOnly,)

    def get_serializer_class(self):
        return (
            serializers.RouteListSerializer
            if self.action in ("list", "retrieve")
            else serializers.RouteSerializer
        )


class TrainTypeViewSet(ProtectedDestroyMixin, viewsets.ModelViewSet):
    queryset = TrainType.objects.all()
    serializer_class = serializers.TrainTypeSerializer
    permission_classes = (IsAdminOrReadOnly,)


class TrainViewSet(ProtectedDestroyMixin, viewsets.ModelViewSet):
    queryset = Train.objects.select_related("train_type")
    permission_classes = (IsAdminOrReadOnly,)

    def get_serializer_class(self):
        return (
            serializers.TrainListSerializer
            if self.action in ("list", "retrieve")
            else serializers.TrainSerializer
        )


class CrewViewSet(ProtectedDestroyMixin, viewsets.ModelViewSet):
    queryset = Crew.objects.all()
    serializer_class = serializers.CrewSerializer
    permission_classes = (IsAdminOrReadOnly,)


class JourneyViewSet(ProtectedDestroyMixin, viewsets.ModelViewSet):
    permission_classes = (IsAdminOrReadOnly,)
    filter_backends = (DjangoFilterBackend,)
    filterset_class = JourneyFilter

    def get_queryset(self):
        queryset = Journey.objects.select_related(
            "route__source", "route__destination", "train"
        )
        if self.action == "list":
            queryset = queryset.annotate(
                tickets_available=F("train__cargo_num")
                * F("train__places_in_cargo")
                - Count("tickets")
            ).order_by("id")
        if self.action == "retrieve":
            queryset = queryset.prefetch_related("tickets", "crew")
        return queryset

    def get_serializer_class(self):
        if self.action == "list":
            return serializers.JourneyListSerializer
        if self.action == "retrieve":
            return serializers.JourneyDetailSerializer
        return serializers.JourneySerializer


class OrderViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    serializer_class = serializers.OrderSerializer
    permission_classes = (IsAuthenticated,)

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).prefetch_related(
            "tickets"
        )

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

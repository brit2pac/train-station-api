from django.db.models import Count, F
from rest_framework import mixins, viewsets
from rest_framework.permissions import IsAuthenticated

from station.models import Station, Route, TrainType, Train, Crew, Journey, Order
from station.permissions import IsAdminOrReadOnly
from station import serializers as s


class StationViewSet(viewsets.ModelViewSet):
    queryset = Station.objects.all()
    serializer_class = s.StationSerializer
    permission_classes = (IsAdminOrReadOnly,)


class RouteViewSet(viewsets.ModelViewSet):
    queryset = Route.objects.select_related("source", "destination")
    permission_classes = (IsAdminOrReadOnly,)

    def get_serializer_class(self):
        return s.RouteListSerializer if self.action in ("list", "retrieve") else s.RouteSerializer


class TrainTypeViewSet(viewsets.ModelViewSet):
    queryset = TrainType.objects.all()
    serializer_class = s.TrainTypeSerializer
    permission_classes = (IsAdminOrReadOnly,)


class TrainViewSet(viewsets.ModelViewSet):
    queryset = Train.objects.select_related("train_type")
    permission_classes = (IsAdminOrReadOnly,)

    def get_serializer_class(self):
        return s.TrainListSerializer if self.action in ("list", "retrieve") else s.TrainSerializer


class CrewViewSet(viewsets.ModelViewSet):
    queryset = Crew.objects.all()
    serializer_class = s.CrewSerializer
    permission_classes = (IsAdminOrReadOnly,)


class JourneyViewSet(viewsets.ModelViewSet):
    permission_classes = (IsAdminOrReadOnly,)

    def get_queryset(self):
        qs = Journey.objects.select_related("route__source", "route__destination", "train")
        if self.action == "list":
            qs = qs.annotate(
                tickets_available=F("train__cargo_num") * F("train__places_in_cargo")
                - Count("tickets")
            )
            source = self.request.query_params.get("source")
            destination = self.request.query_params.get("destination")
            date = self.request.query_params.get("date")  # YYYY-MM-DD
            if source:
                qs = qs.filter(route__source__name__icontains=source)
            if destination:
                qs = qs.filter(route__destination__name__icontains=destination)
            if date:
                qs = qs.filter(departure_time__date=date)
        if self.action == "retrieve":
            qs = qs.prefetch_related("tickets", "crew")
        return qs

    def get_serializer_class(self):
        if self.action == "list":
            return s.JourneyListSerializer
        if self.action == "retrieve":
            return s.JourneyDetailSerializer
        return s.JourneySerializer


class OrderViewSet(
    mixins.CreateModelMixin, mixins.ListModelMixin, mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    serializer_class = s.OrderSerializer
    permission_classes = (IsAuthenticated,)

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).prefetch_related("tickets")

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

from django.db import transaction
from rest_framework import serializers
from station.models import Station, Route, TrainType, Train, Crew, Journey, Order, Ticket


class StationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Station
        fields = ("id", "name", "latitude", "longitude")


class RouteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Route
        fields = ("id", "source", "destination", "distance")


class RouteListSerializer(RouteSerializer):
    source = serializers.CharField(source="source.name", read_only=True)
    destination = serializers.CharField(source="destination.name", read_only=True)


class TrainTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = TrainType
        fields = ("id", "name")


class TrainSerializer(serializers.ModelSerializer):
    class Meta:
        model = Train
        fields = ("id", "name", "cargo_num", "places_in_cargo", "train_type", "capacity")


class TrainListSerializer(TrainSerializer):
    train_type = serializers.CharField(source="train_type.name", read_only=True)


class CrewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Crew
        fields = ("id", "first_name", "last_name", "full_name")


class JourneySerializer(serializers.ModelSerializer):
    class Meta:
        model = Journey
        fields = ("id", "route", "train", "crew", "departure_time", "arrival_time")

    def validate(self, attrs):
        if attrs["arrival_time"] <= attrs["departure_time"]:
            raise serializers.ValidationError("Arrival must be after departure.")
        return attrs


class JourneyListSerializer(serializers.ModelSerializer):
    route = serializers.StringRelatedField()
    train_name = serializers.CharField(source="train.name", read_only=True)
    tickets_available = serializers.IntegerField(read_only=True)

    class Meta:
        model = Journey
        fields = ("id", "route", "train_name", "departure_time", "arrival_time", "tickets_available")


class TicketSeatsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ticket
        fields = ("cargo", "seat")


class JourneyDetailSerializer(serializers.ModelSerializer):
    route = RouteListSerializer(read_only=True)
    train = TrainListSerializer(read_only=True)
    crew = CrewSerializer(many=True, read_only=True)
    taken_places = TicketSeatsSerializer(source="tickets", many=True, read_only=True)

    class Meta:
        model = Journey
        fields = ("id", "route", "train", "crew", "departure_time", "arrival_time", "taken_places")


class TicketSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ticket
        fields = ("id", "cargo", "seat", "journey")

    def validate(self, attrs):
        train = attrs["journey"].train
        if not 1 <= attrs["cargo"] <= train.cargo_num:
            raise serializers.ValidationError({"cargo": f"Must be in 1..{train.cargo_num}"})
        if not 1 <= attrs["seat"] <= train.places_in_cargo:
            raise serializers.ValidationError({"seat": f"Must be in 1..{train.places_in_cargo}"})
        if Ticket.objects.filter(
            journey=attrs["journey"], cargo=attrs["cargo"], seat=attrs["seat"]
        ).exists():
            raise serializers.ValidationError("This seat is already taken.")
        return attrs


class OrderSerializer(serializers.ModelSerializer):
    tickets = TicketSerializer(many=True, allow_empty=False)

    class Meta:
        model = Order
        fields = ("id", "created_at", "tickets")
    
    def validate_tickets(self, tickets):
        seats = [(t["journey"].id, t["cargo"], t["seat"]) for t in tickets]
        if len(seats) != len(set(seats)):
            raise serializers.ValidationError("Duplicate seats in one order.")
        return tickets

    def create(self, validated_data):
        with transaction.atomic():
            tickets_data = validated_data.pop("tickets")
            order = Order.objects.create(**validated_data)
            for ticket_data in tickets_data:
                Ticket.objects.create(order=order, **ticket_data)
            return order

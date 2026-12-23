from django_filters import rest_framework as filters

from station.models import Journey


class JourneyFilter(filters.FilterSet):
    source = filters.CharFilter(
        field_name="route__source__name", lookup_expr="icontains"
    )
    destination = filters.CharFilter(
        field_name="route__destination__name", lookup_expr="icontains"
    )
    date = filters.DateFilter(field_name="departure_time", lookup_expr="date")

    class Meta:
        model = Journey
        fields = ()

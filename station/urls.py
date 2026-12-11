from django.urls import path, include
from rest_framework import routers
from station import views

router = routers.DefaultRouter()
router.register("stations", views.StationViewSet)
router.register("routes", views.RouteViewSet)
router.register("train-types", views.TrainTypeViewSet)
router.register("trains", views.TrainViewSet)
router.register("crews", views.CrewViewSet)
router.register("journeys", views.JourneyViewSet, basename="journey")
router.register("orders", views.OrderViewSet, basename="order")

urlpatterns = [path("", include(router.urls))]
app_name = "station"

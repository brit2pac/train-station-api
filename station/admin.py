from django.contrib import admin
from station.models import (
    Station,
    Route,
    TrainType,
    Train,
    Crew,
    Journey,
    Order,
    Ticket,
)

for model in (Station, Route, TrainType, Train, Crew, Journey, Order, Ticket):
    admin.site.register(model)

from django.urls import path
from .views import SeatingView

urlpatterns = [
    path(
        'control/event/<str:organizer>/<str:event>/seating_custom/',
        SeatingView.as_view(),
        name='seating_custom'
    ),
]
from pretix.control.views.event import EventPermissionRequiredMixin
from django.views.generic import TemplateView
from django.shortcuts import redirect
from django.urls import reverse
from pretix.base.models import Seat
from pretix.base.services.cart import CartManager
from django_scopes import scope


class SeatingView(EventPermissionRequiredMixin, TemplateView):
    template_name = 'pretixplugins/seating_custom/seatmap.html'
    permission = 'can_view_orders'

    # -----------------------------
    # GET (show page)
    # -----------------------------
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)

        event = self.request.event
        subevent = event.subevents.first() if event.has_subevents else None
        sales_channel = event.organizer.sales_channels.get(identifier="web")

        with scope(organizer=event.organizer):
            seats = event.seats.all()

            if subevent:
                seats = seats.filter(subevent=subevent)
            else:
                seats = seats.filter(subevent__isnull=True)

            ctx["seats"] = [
                {
                    "guid": seat.seat_guid,
                    "label": str(seat),
                    "available": seat.is_available(sales_channel=sales_channel),
                }
                for seat in seats
            ]

        return ctx

    # -----------------------------
    # POST (seat → cart)
    # -----------------------------
    def post(self, request, *args, **kwargs):
        if not request.session.session_key:
            request.session.create()

        seats_raw = request.POST.get("seats", "")
        selected_guids = [s.strip() for s in seats_raw.split(",") if s.strip()]

        event = request.event
        subevent = event.subevents.first() if event.has_subevents else None
        sales_channel = event.organizer.sales_channels.get(identifier="web")

        items = []

        with scope(organizer=event.organizer):
            seats = event.seats.all()

            if subevent:
                seats = seats.filter(subevent=subevent)
            else:
                seats = seats.filter(subevent__isnull=True)

            for seat_guid in selected_guids:
                try:
                    seat = seats.get(seat_guid=seat_guid)
                except Seat.DoesNotExist:
                    continue

                # 🚨 important checks
                if not seat.product:
                    continue

                if not seat.is_available(sales_channel=sales_channel):
                    continue

                item = {
                    "item": seat.product.id,
                    "variation": None,
                    "count": 1,
                    "seat": seat.seat_guid,  # 🔥 THIS is the key
                }
                print("Seat:", seat.seat_guid)
                print("Product:", seat.product)
                print("Available:", seat.is_available())

                if subevent:
                    item["subevent"] = subevent.id

                items.append(item)

        if items:
            cm = CartManager(
                event=event,
                cart_id=request.session.session_key,
                sales_channel=sales_channel
            )
            cm.add_new_items(items)
            cm.commit()

        return redirect(
            reverse(
                "presale:event.index",
                kwargs={
                    "organizer": request.organizer.slug,
                    "event": request.event.slug,
                }
            )
        )
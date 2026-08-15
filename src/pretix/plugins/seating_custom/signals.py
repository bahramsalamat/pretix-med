from django.dispatch import receiver
from pretix.control.signals import nav_event


@receiver(nav_event)
def seating_nav(sender, request=None, **kwargs):
    return [{
        'label': 'Seating Custom',
        'url': f'/control/event/{request.event.organizer.slug}/{request.event.slug}/seating_custom/',
        'active': request.path.startswith(
            f'/control/event/{request.event.organizer.slug}/{request.event.slug}/seating_custom/'
        )
    }]
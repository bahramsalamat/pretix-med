from pretix.base.plugins import PluginConfig


class SeatingCustomConfig(PluginConfig):
    name = 'pretix.plugins.seating_custom'
    verbose_name = "Custom Seating"
    default_auto_field = 'django.db.models.BigAutoField'

    class PretixPluginMeta:
        name = "Custom Seating"
        author = "You"
        description = "My custom seating plugin"
        visible = True
        version = "1.0.0"
        category = "FEATURE"

    def ready(self):
        from . import signals  # noqa

    def get_urls(self):
        from . import urls
        return urls.urlpatterns
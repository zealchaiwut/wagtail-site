from django.db import models

from wagtail.models import Page
from wagtail.fields import RichTextField
from wagtail.admin.panels import FieldPanel, PageChooserPanel, MultiFieldPanel


class HomePage(Page):
    body = RichTextField(blank=True)

    news_updates_page = models.ForeignKey(
        'wagtailcore.Page', null=True, blank=True,
        on_delete=models.SET_NULL, related_name='+',
    )
    laws_policies_page = models.ForeignKey(
        'wagtailcore.Page', null=True, blank=True,
        on_delete=models.SET_NULL, related_name='+',
    )
    training_page = models.ForeignKey(
        'wagtailcore.Page', null=True, blank=True,
        on_delete=models.SET_NULL, related_name='+',
    )
    tools_services_page = models.ForeignKey(
        'wagtailcore.Page', null=True, blank=True,
        on_delete=models.SET_NULL, related_name='+',
    )

    content_panels = Page.content_panels + [
        FieldPanel('body'),
        MultiFieldPanel([
            PageChooserPanel('news_updates_page'),
            PageChooserPanel('laws_policies_page'),
            PageChooserPanel('training_page'),
            PageChooserPanel('tools_services_page'),
        ], heading="Quick Link Buttons"),
    ]

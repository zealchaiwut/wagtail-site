from django import forms
from django.db import models

from modelcluster.fields import ParentalKey, ParentalManyToManyField
from modelcluster.contrib.taggit import ClusterTaggableManager
from taggit.models import TaggedItemBase

from wagtail.models import Page, Orderable
from wagtail.fields import RichTextField
from wagtail.admin.panels import FieldPanel, FieldRowPanel, InlinePanel, MultiFieldPanel
from wagtail.admin.forms import WagtailAdminPageForm
from wagtail.search import index


class NewsIndexPage(Page):
    intro = RichTextField(blank=True)

    def get_context(self, request):
        context = super().get_context(request)
        tag = request.GET.get('tag')
        newspages = NewsPage.objects.child_of(self).live().order_by('-first_published_at')
        if tag:
            newspages = newspages.filter(tags__name=tag)
        context['newspages'] = newspages
        context['active_tag'] = tag
        return context

    content_panels = Page.content_panels + [
        FieldPanel('intro'),
    ]


class NewsPageTag(TaggedItemBase):
    content_object = ParentalKey(
        'NewsPage',
        related_name='tagged_items',
        on_delete=models.CASCADE,
    )


class NewsPageForm(WagtailAdminPageForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['slug'].required = False


class NewsPage(Page):
    base_form_class = NewsPageForm
    date = models.DateField("Publication date")
    title_th = models.CharField(max_length=255, blank=True, verbose_name="Title (Thai)")

    # Original / source content
    body = RichTextField(blank=True, verbose_name="Body (Original)")
    impact = RichTextField(blank=True, verbose_name="Impact (Original)")

    # Translated full body
    body_en = RichTextField(blank=True, verbose_name="Body (English)")
    body_th = RichTextField(blank=True, verbose_name="Body (Thai)")

    # Translated summaries shown on the index page
    body_en_summary = RichTextField(blank=True, verbose_name="Summary (English)")
    body_th_summary = RichTextField(blank=True, verbose_name="Summary (Thai)")

    # Translated impact
    impact_en = RichTextField(blank=True, verbose_name="Impact (English)")
    impact_th = RichTextField(blank=True, verbose_name="Impact (Thai)")

    effective_date = models.DateField("Effective date", null=True, blank=True)
    source = models.URLField(blank=True, verbose_name="Source URL")
    authors = ParentalManyToManyField('reg.Author', blank=True)
    tags = ClusterTaggableManager(through=NewsPageTag, blank=True)

    search_fields = Page.search_fields + [
        index.SearchField('body'),
        index.SearchField('body_en'),
        index.SearchField('body_th'),
        index.SearchField('impact'),
        index.FilterField('date'),
    ]

    def full_clean(self, *args, **kwargs):
        from django.utils.text import slugify
        if not self.slug:
            title_part = slugify(self.title[:5]) if self.title else 'news'
            date_part = self.date.strftime('%Y-%m-%d') if self.date else ''
            base_slug = f"{title_part}-{date_part}"
            slug = base_slug
            n = 1
            while Page.objects.filter(slug=slug).exclude(pk=self.pk or 0).exists():
                slug = f"{base_slug}-{n}"
                n += 1
            self.slug = slug
        super().full_clean(*args, **kwargs)

    def main_image(self):
        gallery_item = self.gallery_images.first()
        if gallery_item:
            return gallery_item.image
        return None

    content_panels = [
        MultiFieldPanel([
            FieldPanel('title', heading="Title (English)", help_text=""),
            FieldPanel('title_th', heading="Title (Thai)"),
        ], heading="Titles"),
        MultiFieldPanel([
            FieldPanel('date'),
            FieldPanel('effective_date'),
            FieldPanel('authors', widget=forms.CheckboxSelectMultiple),
            FieldPanel('tags'),
        ], heading="News information"),
        MultiFieldPanel([
            FieldPanel('body', heading="Original (Not visible to users)", classname="body-original-field"),
            FieldRowPanel([
                FieldPanel('body_en', heading="English"),
                FieldPanel('body_th', heading="Thai"),
            ]),
        ], heading="News body"),
        MultiFieldPanel([
            FieldRowPanel([
                FieldPanel('body_en_summary', heading="Summary (English)"),
                FieldPanel('body_th_summary', heading="Summary (Thai)"),
            ]),
        ], heading="Summarized body"),
        MultiFieldPanel([
            FieldRowPanel([
                FieldPanel('impact_en', heading="English"),
                FieldPanel('impact_th', heading="Thai"),
            ]),
        ], heading="Impact on Oversea Branch"),
        FieldPanel('source'),
        InlinePanel('gallery_images', label="Gallery images"),
        InlinePanel('attachments', label="Attachments"),
    ]


class NewsPageAttachment(Orderable):
    page = ParentalKey(NewsPage, on_delete=models.CASCADE, related_name='attachments')
    document = models.ForeignKey(
        'wagtaildocs.Document', on_delete=models.CASCADE, related_name='+',
    )
    title = models.CharField(max_length=255, blank=True, help_text="Optional label override")

    panels = [
        FieldPanel('document'),
        FieldPanel('title'),
    ]

    def display_title(self):
        return self.title or self.document.title


class NewsPageGalleryImage(Orderable):
    page = ParentalKey(NewsPage, on_delete=models.CASCADE, related_name='gallery_images')
    image = models.ForeignKey(
        'wagtailimages.Image', on_delete=models.CASCADE, related_name='+',
    )
    caption = models.CharField(blank=True, max_length=250)

    panels = [
        FieldPanel('image'),
        FieldPanel('caption'),
    ]


class NewsTagIndexPage(Page):

    def get_context(self, request):
        tag = request.GET.get('tag')
        newspages = NewsPage.objects.filter(tags__name=tag)
        context = super().get_context(request)
        context['newspages'] = newspages
        return context

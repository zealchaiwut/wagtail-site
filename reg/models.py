from django import forms
from django.db import models

from modelcluster.fields import ParentalKey, ParentalManyToManyField
from modelcluster.contrib.taggit import ClusterTaggableManager
from taggit.models import TaggedItemBase

from wagtail.models import Page, Orderable
from wagtail.fields import RichTextField
from wagtail.admin.panels import FieldPanel, FieldRowPanel, InlinePanel, MultiFieldPanel
from wagtail.admin.forms import WagtailAdminPageForm
from wagtail.snippets.models import register_snippet
from wagtail.search import index


class RegIndexPage(Page):
    intro = RichTextField(blank=True)

    def get_context(self, request):
        context = super().get_context(request)
        tag = request.GET.get('tag')
        regpages = RegPage.objects.child_of(self).live().order_by('-first_published_at')
        if tag:
            regpages = regpages.filter(tags__name=tag)
        context['regpages'] = regpages
        context['active_tag'] = tag
        return context

    content_panels = Page.content_panels + [
        FieldPanel('intro'),
    ]


class RegPageTag(TaggedItemBase):
    content_object = ParentalKey(
        'RegPage',
        related_name='tagged_items',
        on_delete=models.CASCADE,
    )


@register_snippet
class Author(models.Model):
    name = models.CharField(max_length=255)
    author_image = models.ForeignKey(
        'wagtailimages.Image', null=True, blank=True,
        on_delete=models.SET_NULL, related_name='+',
    )

    panels = [
        FieldPanel('name'),
        FieldPanel('author_image'),
    ]

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = 'Authors'


class RegPageForm(WagtailAdminPageForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['slug'].required = False


class RegPage(Page):
    base_form_class = RegPageForm
    date = models.DateField("Post date")
    title_th = models.CharField(max_length=255, blank=True, verbose_name="Title (Thai)")

    # Original / source content
    body = RichTextField(blank=True, verbose_name="Body (Original)")

    # Translated full body
    body_en = RichTextField(blank=True, verbose_name="Body (English)")
    body_th = RichTextField(blank=True, verbose_name="Body (Thai)")

    authors = ParentalManyToManyField('reg.Author', blank=True)
    tags = ClusterTaggableManager(through=RegPageTag, blank=True)

    search_fields = Page.search_fields + [
        index.SearchField('body'),
        index.SearchField('body_en'),
        index.SearchField('body_th'),
        index.FilterField('date'),
    ]

    def full_clean(self, *args, **kwargs):
        from django.utils.text import slugify
        if not self.slug:
            title_part = slugify(self.title[:5]) if self.title else 'reg'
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
            FieldPanel('authors', widget=forms.CheckboxSelectMultiple),
            FieldPanel('tags'),
        ], heading="Regulation information"),
        MultiFieldPanel([
            FieldPanel('body', heading="Original (Not visible to users)", classname="body-original-field"),
            FieldRowPanel([
                FieldPanel('body_en', heading="English"),
                FieldPanel('body_th', heading="Thai"),
            ]),
        ], heading="Regulation body"),
        InlinePanel('gallery_images', label="Gallery images"),
        InlinePanel('attachments', label="Attachments"),
    ]


class RegPageAttachment(Orderable):
    LANGUAGE_CHOICES = [
        ('en', 'EN'),
        ('th', 'TH'),
        ('', 'Both / N/A'),
    ]

    page = ParentalKey(RegPage, on_delete=models.CASCADE, related_name='attachments')
    document = models.ForeignKey(
        'wagtaildocs.Document', on_delete=models.CASCADE, related_name='+',
    )
    title = models.CharField(max_length=255, blank=True, help_text="Optional label override")
    language = models.CharField(max_length=2, blank=True, choices=LANGUAGE_CHOICES, default='', verbose_name="Language")

    panels = [
        FieldPanel('document'),
        FieldPanel('title'),
        FieldPanel('language'),
    ]

    def display_title(self):
        return self.title or self.document.title


class RegPageGalleryImage(Orderable):
    page = ParentalKey(RegPage, on_delete=models.CASCADE, related_name='gallery_images')
    image = models.ForeignKey(
        'wagtailimages.Image', on_delete=models.CASCADE, related_name='+',
    )
    caption = models.CharField(blank=True, max_length=250)

    panels = [
        FieldPanel('image'),
        FieldPanel('caption'),
    ]


class RegTagIndexPage(Page):

    def get_context(self, request):
        tag = request.GET.get('tag')
        regpages = RegPage.objects.filter(tags__name=tag)
        context = super().get_context(request)
        context['regpages'] = regpages
        return context

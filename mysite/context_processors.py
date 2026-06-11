from wagtail.models import Page


def draft_notifications(request):
    if not request.user.is_authenticated:
        return {}

    drafts = (
        Page.objects.filter(live=False)
        .exclude(depth__lte=1)
        .order_by('-latest_revision_created_at')
        .select_related('content_type')[:20]
    )
    draft_count = Page.objects.filter(live=False).exclude(depth__lte=1).count()

    return {
        'draft_pages': drafts,
        'draft_count': draft_count,
    }

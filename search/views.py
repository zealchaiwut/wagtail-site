import re
from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.template.response import TemplateResponse
from django.utils.safestring import mark_safe

from wagtail.models import Page
from news.models import NewsPage
from reg.models import RegPage


def _make_snippet(text, query, window=10):
    """Extract words around the keyword and highlight it in yellow."""
    # Strip HTML tags
    clean = re.sub(r'<[^>]+>', ' ', text)
    clean = re.sub(r'\s+', ' ', clean).strip()

    words = clean.split()
    query_lower = query.lower()

    # Find the first word that contains the query term
    idx = next(
        (i for i, w in enumerate(words) if query_lower in w.lower()),
        None
    )

    if idx is None:
        snippet_words = words[:window * 2]
        prefix, suffix = '', ' ...'
    else:
        start = max(0, idx - window)
        end = min(len(words), idx + window + 1)
        snippet_words = words[start:end]
        prefix = '... ' if start > 0 else ''
        suffix = ' ...' if end < len(words) else ''

    snippet = prefix + ' '.join(snippet_words) + suffix

    # Highlight keyword (case-insensitive)
    highlighted = re.sub(
        f'({re.escape(query)})',
        r'<mark class="bg-yellow-300 rounded px-0.5 font-medium">\1</mark>',
        snippet,
        flags=re.IGNORECASE,
    )
    return mark_safe(highlighted)


def search(request):
    search_query = request.GET.get('query', None)
    page = request.GET.get('page', 1)

    if search_query:
        search_results = Page.objects.live().search(search_query)
    else:
        search_results = Page.objects.none()

    paginator = Paginator(search_results, 10)
    try:
        search_results = paginator.page(page)
    except PageNotAnInteger:
        search_results = paginator.page(1)
    except EmptyPage:
        search_results = paginator.page(paginator.num_pages)

    # Build snippet for each result
    results_with_snippets = []
    for result in search_results:
        specific = result.specific
        text = ''
        if hasattr(specific, 'body_en') and specific.body_en:
            text = specific.body_en
        elif hasattr(specific, 'body'):
            text = specific.body or ''

        snippet = _make_snippet(text, search_query) if text and search_query else ''
        highlighted_title = re.sub(
            f'({re.escape(search_query)})',
            r'<mark class="bg-yellow-300 rounded px-0.5 font-medium">\1</mark>',
            result.title,
            flags=re.IGNORECASE,
        ) if search_query else result.title

        if isinstance(specific, NewsPage):
            page_type = 'news'
            attachments = list(specific.attachments.all()) if hasattr(specific, 'attachments') else []
        elif isinstance(specific, RegPage):
            page_type = 'reg'
            attachments = list(specific.attachments.all()) if hasattr(specific, 'attachments') else []
        else:
            page_type = 'other'
            attachments = []

        results_with_snippets.append({
            'page': result,
            'snippet': snippet,
            'highlighted_title': mark_safe(highlighted_title),
            'page_type': page_type,
            'attachments': attachments,
        })

    return TemplateResponse(
        request,
        'search/search.html',
        {
            'search_query': search_query,
            'search_results': search_results,
            'results_with_snippets': results_with_snippets,
        },
    )

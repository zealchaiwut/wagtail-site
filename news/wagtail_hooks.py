from wagtail import hooks
from django.utils.safestring import mark_safe


@hooks.register('insert_global_admin_css')
def global_admin_css():
    return mark_safe("""
<style>
/* LIVE status badge — green */
.w-status--primary,
.w-status[class*="primary"],
td .w-status:only-child:not(:empty) {
    font-size: 0.8rem !important;
    font-weight: 700 !important;
    padding: 4px 12px !important;
}
.w-status--primary {
    background: #d1fae5 !important;
    color: #065f46 !important;
    border: 1.5px solid #10b981 !important;
    border-radius: 6px !important;
}
/* DRAFT status badge — amber */
.w-status:not(.w-status--primary) {
    background: #fef3c7 !important;
    color: #92400e !important;
    border: 1.5px solid #f59e0b !important;
    border-radius: 6px !important;
    font-size: 0.8rem !important;
    font-weight: 700 !important;
    padding: 4px 12px !important;
}
</style>
""")


@hooks.register('insert_editor_css')
def editor_css():
    return mark_safe("""
<style>
/* Disabled-style "Original" body field — not shown publicly */
.body-original-field {
    background: #9ca3af !important;
    border-radius: 6px;
    padding: 10px 12px;
    opacity: 0.85;
}
/* Target the Draftail editor inner box */
.body-original-field .Draftail-Editor,
.body-original-field .Draftail-Editor__wrapper,
.body-original-field [data-draftail-editor-wrapper],
.body-original-field .public-DraftEditor-content,
.body-original-field .DraftEditor-root,
.body-original-field .DraftEditor-editorContainer,
.body-original-field .w-field__wrapper,
.body-original-field .w-field__input {
    background: #9ca3af !important;
}
/* Ghost badge style for the label */
.body-original-field label {
    display: inline-flex;
    align-items: center;
    padding: 2px 10px;
    border-radius: 9999px;
    border: 1px solid #6b7280;
    background: #e5e7eb;
    color: #374151;
    font-size: 0.75rem;
    font-weight: 500;
    font-style: normal;
    margin-bottom: 6px;
}
</style>
""")

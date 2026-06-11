from django.db import migrations


def fix_content_types(apps, schema_editor):
    ContentType = apps.get_model('contenttypes', 'ContentType')
    mappings = [
        ('blog', 'blogindexpage',        'reg', 'regindexpage'),
        ('blog', 'blogtagindexpage',     'reg', 'regtagindexpage'),
        ('blog', 'blogpage',             'reg', 'regpage'),
        ('blog', 'blogpagetag',          'reg', 'regpagetag'),
        ('blog', 'blogpagegalleryimage', 'reg', 'regpagegalleryimage'),
        ('blog', 'blogpageattachment',   'reg', 'regpageattachment'),
        ('blog', 'author',               'reg', 'author'),
    ]
    for old_app, old_model, new_app, new_model in mappings:
        ContentType.objects.filter(
            app_label=old_app, model=old_model
        ).update(app_label=new_app, model=new_model)


class Migration(migrations.Migration):

    dependencies = [
        ('reg', '0002_blogpageattachment'),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            # State: rename model classes in Django's migration state
            state_operations=[
                migrations.RenameModel('BlogIndexPage', 'RegIndexPage'),
                migrations.RenameModel('BlogTagIndexPage', 'RegTagIndexPage'),
                migrations.RenameModel('BlogPage', 'RegPage'),
                migrations.RenameModel('BlogPageTag', 'RegPageTag'),
                migrations.RenameModel('BlogPageGalleryImage', 'RegPageGalleryImage'),
                migrations.RenameModel('BlogPageAttachment', 'RegPageAttachment'),
            ],
            # Database: rename actual tables from blog_ prefix to reg_ prefix
            database_operations=[
                migrations.RunPython(fix_content_types, migrations.RunPython.noop),
                migrations.RunSQL('ALTER TABLE blog_blogindexpage RENAME TO reg_regindexpage;'),
                migrations.RunSQL('ALTER TABLE blog_blogtagindexpage RENAME TO reg_regtagindexpage;'),
                migrations.RunSQL('ALTER TABLE blog_blogpage RENAME TO reg_regpage;'),
                migrations.RunSQL('ALTER TABLE blog_blogpagetag RENAME TO reg_regpagetag;'),
                migrations.RunSQL('ALTER TABLE blog_blogpagegalleryimage RENAME TO reg_regpagegalleryimage;'),
                migrations.RunSQL('ALTER TABLE blog_blogpageattachment RENAME TO reg_regpageattachment;'),
                migrations.RunSQL('ALTER TABLE blog_author RENAME TO reg_author;'),
                migrations.RunSQL('ALTER TABLE blog_blogpage_authors RENAME TO reg_regpage_authors;'),
                migrations.RunSQL('ALTER TABLE reg_regpage_authors RENAME COLUMN blogpage_id TO regpage_id;'),
            ],
        ),
    ]

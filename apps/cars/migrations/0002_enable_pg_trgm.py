from django.db import migrations

def create_pg_trgm(apps, schema_editor):
    if schema_editor.connection.vendor != "postgresql":
        return

    schema_editor.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm;")

def drop_pg_trgm(apps, schema_editor):
    if schema_editor.connection.vendor != "postgresql":
        return

    schema_editor.execute("DROP EXTENSION IF EXISTS pg_trgm;")

class Migration(migrations.Migration):

    dependencies = [
        ('cars', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(create_pg_trgm, drop_pg_trgm),
    ]

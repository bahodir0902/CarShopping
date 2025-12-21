from django.db import migrations

class Migration(migrations.Migration):
    dependencies = [
        ('cars', '0001_initial')
    ]

    operations = [
        migrations.RunSQL(
            "CREATE EXTENSION IF NOT EXISTS pg_trgm;",
            "DROP EXTENSION IF EXISTS pg_trgm;"
        )
    ]

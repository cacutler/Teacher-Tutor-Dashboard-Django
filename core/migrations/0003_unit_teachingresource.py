import uuid

import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("core", "0002_tutoringappointment_scheduled_for")]

    operations = [
        migrations.CreateModel(
            name="Unit",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("title", models.CharField(max_length=255)),
                ("description", models.TextField(blank=True)),
                ("order", models.PositiveIntegerField(default=1, help_text="Display order within the course.")),
                ("course", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="units", to="core.course")),
            ],
            options={"ordering": ("order", "title")},
        ),
        migrations.CreateModel(
            name="TeachingResource",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("title", models.CharField(max_length=255)),
                ("description", models.TextField(blank=True)),
                ("url", models.URLField(blank=True, help_text="Optional link to a reading, video, or other resource.", max_length=2000)),
                ("unit", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="resources", to="core.unit")),
            ],
        ),
    ]

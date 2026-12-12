from django.db import migrations, models
import django.db.models.deletion


def create_default_tables(apps, schema_editor):
    Table = apps.get_model("restaurant", "Table")
    for number, seats in [(1, 2), (2, 2), (3, 4), (4, 4), (5, 4), (6, 6), (7, 6), (8, 2), (9, 2), (10, 4)]:
        Table.objects.using(schema_editor.connection.alias).get_or_create(
            number=number, defaults={"seats": seats, "is_active": True}
        )


class Migration(migrations.Migration):
    dependencies = [("restaurant", "0003_unique_booking_date_slot")]

    operations = [
        migrations.CreateModel(
            name="Table",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("number", models.PositiveSmallIntegerField(unique=True)),
                ("seats", models.PositiveSmallIntegerField(default=2)),
                ("is_active", models.BooleanField(default=True)),
            ],
            options={"ordering": ["number"]},
        ),
        migrations.RunPython(create_default_tables, migrations.RunPython.noop),
        migrations.AddField(
            model_name="booking",
            name="table",
            field=models.ForeignKey(default=1, on_delete=django.db.models.deletion.PROTECT, related_name="bookings", to="restaurant.table"),
        ),
        migrations.RemoveConstraint(
            model_name="booking",
            name="unique_booking_date_slot",
        ),
        migrations.AddConstraint(
            model_name="booking",
            constraint=models.UniqueConstraint(
                fields=("reservation_date", "reservation_slot", "table"),
                name="unique_booking_table_date_slot",
            ),
        ),
    ]

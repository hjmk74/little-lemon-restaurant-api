from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("restaurant", "0004_tables_and_table_bookings"),
    ]

    operations = [
        migrations.AddField(
            model_name="booking",
            name="party_size",
            field=models.PositiveSmallIntegerField(default=2),
        ),
    ]

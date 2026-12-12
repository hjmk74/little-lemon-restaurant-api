from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("restaurant", "0002_restore_menuitem_table"),
    ]

    operations = [
        migrations.AddConstraint(
            model_name="booking",
            constraint=models.UniqueConstraint(
                fields=("reservation_date", "reservation_slot"),
                name="unique_booking_date_slot",
            ),
        ),
    ]

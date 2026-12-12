from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ("restaurant", "0005_booking_party_size"),
    ]

    operations = [
        migrations.AlterModelOptions(
            name="booking",
            options={"ordering": ["reservation_date", "reservation_slot", "table__number"]},
        ),
    ]

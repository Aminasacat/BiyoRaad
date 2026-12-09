from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0002_profile_region'),
    ]

    operations = [
        migrations.AlterField(
            model_name='profile',
            name='region',
            field=models.CharField(choices=[('26 June', '26 June'), ('Ahmed Dhagax', 'Ahmed Dhagax'), ('Gacan Libaax', 'Gacan Libaax'), ('Ibraahin Koodbuur', 'Ibraahin Koodbuur'), ('31 May', '31 May'), ('Macalin Haaruun', 'Macalin Haaruun'), ('Mohamed Mooge', 'Mohamed Mooge'), ('Mohamoud Haybe', 'Mohamoud Haybe')], default='26 June', max_length=100),
        ),
    ]

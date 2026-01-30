from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('api', '0002_project_geometry'),
    ]

    operations = [
        migrations.AddField(
            model_name='analysis',
            name='analysis_type',
            field=models.CharField(default='comprehensive', max_length=50),
        ),
        migrations.AddField(
            model_name='analysis',
            name='chlorophyll_index',
            field=models.FloatField(default=0.0),
        ),
        migrations.AddField(
            model_name='analysis',
            name='crop_greenness',
            field=models.FloatField(default=0.0),
        ),
        migrations.AddField(
            model_name='analysis',
            name='end_date',
            field=models.DateField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='analysis',
            name='ground_temperature',
            field=models.FloatField(default=0.0),
        ),
        migrations.AddField(
            model_name='analysis',
            name='plant_water_moisture',
            field=models.FloatField(default=0.0),
        ),
        migrations.AddField(
            model_name='analysis',
            name='rainfall',
            field=models.FloatField(default=0.0),
        ),
        migrations.AddField(
            model_name='analysis',
            name='soil_moisture_index',
            field=models.FloatField(default=0.0),
        ),
        migrations.AddField(
            model_name='analysis',
            name='start_date',
            field=models.DateField(blank=True, null=True),
        ),
        migrations.CreateModel(
            name='AfforestationDetection',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('detection_date', models.DateTimeField(auto_now_add=True)),
                ('period_1_start', models.DateField()),
                ('period_1_end', models.DateField()),
                ('period_2_start', models.DateField()),
                ('period_2_end', models.DateField()),
                ('afforestation_detected', models.BooleanField(default=False)),
                ('ndvi_change', models.FloatField(default=0.0)),
                ('percentage_afforested', models.FloatField(default=0.0)),
                ('analysis_data', models.JSONField(blank=True, default=dict)),
                ('project', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='afforestation_detections', to='api.project')),
            ],
            options={
                'ordering': ['-detection_date'],
            },
        ),
    ]

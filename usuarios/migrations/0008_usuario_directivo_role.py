from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('usuarios', '0007_alter_usuario_role'),
    ]

    operations = [
        migrations.AlterField(
            model_name='usuario',
            name='role',
            field=models.CharField(
                choices=[
                    ('administrador', 'Administrador'),
                    ('cocina', 'Cocina'),
                    ('mesera', 'Mesera'),
                    ('cajera', 'Cajera'),
                    ('almacen', 'Almacén'),
                    ('directivo', 'Directivo'),
                ],
                default='administrador',
                max_length=20,
            ),
        ),
    ]

from decimal import Decimal
import uuid

from django.db import models
from carta.models import Categoria, Plato
from django.conf import settings


class CategoriaInventario(models.Model):
    TIPO_CHOICES = [
        ('cocina', 'Cocina'),
        ('restaurante', 'Restaurante'),
    ]

    tipo = models.CharField(max_length=12, choices=TIPO_CHOICES)
    nombre = models.CharField(max_length=100)
    orden = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['orden', 'nombre']
        constraints = [
            models.UniqueConstraint(fields=['tipo', 'nombre'], name='uniq_categoria_inventario_tipo_nombre'),
        ]
        verbose_name = 'Categoría de inventario'
        verbose_name_plural = 'Categorías de inventario'

    def __str__(self):
        return self.nombre


class Insumo(models.Model):
    """Un producto/ingrediente de inventario (harina, pollo, refresco embotellado, etc)."""
    TIPO_INVENTARIO_CHOICES = CategoriaInventario.TIPO_CHOICES
    UNIDAD_CHOICES = [
        ('unidad', 'Unidad'),
        ('kg', 'Kilogramo'),
        ('g', 'Gramo'),
        ('l', 'Litro'),
        ('ml', 'Mililitro'),
    ]
    nombre = models.CharField(max_length=150, unique=True)
    tipo_inventario = models.CharField(
        max_length=12,
        choices=TIPO_INVENTARIO_CHOICES,
        null=True,
        blank=True,
    )
    categoria_inventario = models.ForeignKey(
        CategoriaInventario,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='insumos',
    )
    categoria = models.ForeignKey(Categoria, on_delete=models.SET_NULL, null=True, blank=True, related_name='insumos')
    unidad = models.CharField(max_length=10, choices=UNIDAD_CHOICES, default='unidad')
    stock_almacen = models.DecimalField(max_digits=11, decimal_places=3, default=Decimal('0'))
    stock_actual = models.DecimalField(max_digits=11, decimal_places=3, default=Decimal('0'))
    stock_minimo = models.DecimalField(max_digits=11, decimal_places=3, default=Decimal('0'))
    stock_maximo = models.DecimalField(max_digits=12, decimal_places=3, default=Decimal('0'))
    costo = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal('0'))
    precio = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal('0'))
    disponible = models.BooleanField(default=True)
    activo = models.BooleanField(default=True)
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['nombre']
        verbose_name = 'Insumo'
        verbose_name_plural = 'Insumos'

    def __str__(self):
        return self.nombre

    @property
    def stock_bajo(self):
        return self.stock_actual <= self.stock_minimo


class MovimientoInventario(models.Model):
    TIPO_CHOICES = [
        ('entrada', 'Entrada'),
        ('salida', 'Salida'),
        ('merma', 'Merma por rotura'),
        ('ajuste', 'Corrección administrativa'),
    ]
    UBICACION_CHOICES = [
        ('almacen', 'Almacén central'),
        ('local', 'Inventario local'),
    ]

    insumo = models.ForeignKey(
        Insumo,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='movimientos',
    )
    tipo_inventario = models.CharField(
        max_length=12,
        choices=CategoriaInventario.TIPO_CHOICES,
        null=True,
        blank=True,
    )
    producto_nombre = models.CharField(max_length=150)
    categoria_nombre = models.CharField(max_length=150, blank=True, default='Sin categoría')
    tipo = models.CharField(max_length=10, choices=TIPO_CHOICES)
    ubicacion = models.CharField(max_length=10, choices=UBICACION_CHOICES, default='local')
    transferencia_id = models.UUIDField(null=True, blank=True, db_index=True)
    solicitud_id = models.UUIDField(null=True, blank=True, unique=True)
    cantidad = models.DecimalField(max_digits=11, decimal_places=3)
    stock_anterior = models.DecimalField(max_digits=11, decimal_places=3)
    stock_posterior = models.DecimalField(max_digits=11, decimal_places=3)
    unidad = models.CharField(max_length=10, blank=True, default='unidad')
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='movimientos_inventario',
    )
    motivo = models.CharField(max_length=200, blank=True, default='')
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-creado_en']
        verbose_name = 'Movimiento de inventario'
        verbose_name_plural = 'Movimientos de inventario'

    def __str__(self):
        return f'{self.get_tipo_display()} de {self.producto_nombre} ({self.cantidad})'

    @property
    def responsable_nombre(self):
        if self.usuario is None:
            return 'Sistema'
        return self.usuario.get_full_name() or self.usuario.username


class Guarnicion(models.Model):
    nombre = models.CharField(max_length=120, unique=True)
    descripcion = models.TextField(blank=True)
    activa = models.BooleanField(default=True)
    orden = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['orden', 'nombre']
        verbose_name = 'Guarnición incluida'
        verbose_name_plural = 'Guarniciones incluidas'

    def __str__(self):
        return self.nombre


class GuarnicionRecetaItem(models.Model):
    guarnicion = models.ForeignKey(Guarnicion, on_delete=models.CASCADE, related_name='receta')
    insumo = models.ForeignKey(Insumo, on_delete=models.CASCADE, related_name='usado_en_guarniciones')
    cantidad = models.DecimalField(max_digits=8, decimal_places=3, default=Decimal('1'))

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['guarnicion', 'insumo'], name='uniq_insumo_guarnicion'),
        ]
        verbose_name = 'Ingrediente de guarnición'
        verbose_name_plural = 'Ingredientes de guarnición'

    def __str__(self):
        return f'{self.guarnicion} — {self.cantidad} {self.insumo.unidad} de {self.insumo.nombre}'


class RecetaItem(models.Model):
    """Cuánto de un insumo consume una unidad de un plato (para descontar inventario)."""
    plato = models.ForeignKey(Plato, on_delete=models.CASCADE, related_name='receta')
    insumo = models.ForeignKey(Insumo, on_delete=models.CASCADE, related_name='usado_en')
    cantidad = models.DecimalField(max_digits=8, decimal_places=3, default=Decimal('1'))

    class Meta:
        unique_together = ('plato', 'insumo')
        verbose_name = 'Ingrediente de receta'
        verbose_name_plural = 'Ingredientes de receta'

    def __str__(self):
        return f'{self.plato} — {self.cantidad} {self.insumo.unidad} de {self.insumo.nombre}'


class TasaCambio(models.Model):
    """Tasa de cambio vigente: cuántos CUP equivalen a 1 USD. Se guarda histórico."""
    valor = models.DecimalField(max_digits=8, decimal_places=2)
    actualizada_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-actualizada_en']
        verbose_name = 'Tasa de cambio'
        verbose_name_plural = 'Tasas de cambio'

    def __str__(self):
        return f'1 USD = {self.valor} CUP ({self.actualizada_en:%d/%m/%Y %H:%M})'

    @classmethod
    def actual(cls):
        obj = cls.objects.first()
        return obj.valor if obj else None

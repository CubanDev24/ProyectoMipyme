from decimal import Decimal, InvalidOperation
from uuid import uuid4

from django.db import transaction
from .models import GuarnicionRecetaItem, Insumo, MovimientoInventario, RecetaItem


def receta_tiene_insumo_sin_stock(receta):
    return any(insumo.stock_actual <= 0 for insumo, _ in receta)


def plato_tiene_insumo_sin_stock(plato):
    return plato.receta.filter(insumo__stock_actual__lte=0).exists()


def _registrar_movimiento(
    insumo,
    tipo,
    cantidad,
    stock_anterior,
    stock_posterior,
    usuario=None,
    motivo='',
    ubicacion='local',
    transferencia_id=None,
    solicitud_id=None,
):
    MovimientoInventario.objects.create(
        insumo=insumo,
        tipo_inventario=insumo.tipo_inventario,
        producto_nombre=insumo.nombre,
        categoria_nombre=(
            insumo.categoria_inventario.nombre if insumo.categoria_inventario
            else insumo.categoria.nombre if insumo.categoria
            else 'Sin categoría'
        ),
        tipo=tipo,
        ubicacion=ubicacion,
        transferencia_id=transferencia_id,
        solicitud_id=solicitud_id,
        cantidad=cantidad,
        stock_anterior=stock_anterior,
        stock_posterior=stock_posterior,
        unidad=insumo.unidad,
        usuario=usuario if getattr(usuario, 'is_authenticated', False) else None,
        motivo=motivo,
    )


def _validar_cantidad_movimiento(cantidad):
    if not isinstance(cantidad, Decimal) or not cantidad.is_finite() or cantidad <= 0:
        raise ValueError('La cantidad debe ser un número positivo.')
    if cantidad >= Decimal('100000000'):
        raise ValueError('La cantidad debe tener hasta tres decimales y no superar el límite permitido.')
    try:
        tiene_tres_decimales = cantidad == cantidad.quantize(Decimal('0.001'))
    except InvalidOperation as error:
        raise ValueError('La cantidad debe tener hasta tres decimales.') from error
    if not tiene_tres_decimales:
        raise ValueError('La cantidad debe tener hasta tres decimales.')


def _solicitud_ya_procesada(insumo, solicitud_id):
    if solicitud_id is None:
        return False
    movimiento = MovimientoInventario.objects.filter(solicitud_id=solicitud_id).first()
    if movimiento is None:
        return False
    if movimiento.insumo_id != insumo.pk:
        raise ValueError('Este formulario ya se utilizó para otro producto. Recarga la página.')
    return True


@transaction.atomic
def registrar_entrada_almacen(
    insumo_id,
    cantidad,
    usuario=None,
    motivo='',
    solicitud_id=None,
):
    _validar_cantidad_movimiento(cantidad)
    insumo = Insumo.objects.select_for_update().filter(pk=insumo_id, activo=True).first()
    if insumo is None:
        raise ValueError('El producto no está activo o ya no existe.')
    if insumo.tipo_inventario not in ('cocina', 'restaurante'):
        raise ValueError('El producto debe clasificarse en Cocina o Restaurante antes de recibirlo.')
    if _solicitud_ya_procesada(insumo, solicitud_id):
        return insumo, False

    stock_anterior = insumo.stock_almacen
    stock_posterior = stock_anterior + cantidad
    if stock_posterior >= Decimal('100000000'):
        raise ValueError('La cantidad supera el límite de existencia permitido.')

    insumo.stock_almacen = stock_posterior
    insumo.save(update_fields=['stock_almacen', 'actualizado_en'])
    _registrar_movimiento(
        insumo,
        'entrada',
        cantidad,
        stock_anterior,
        stock_posterior,
        usuario=usuario,
        motivo=motivo or 'Recepción en almacén',
        ubicacion='almacen',
        solicitud_id=solicitud_id,
    )
    return insumo, True


@transaction.atomic
def traspasar_desde_almacen(
    insumo_id,
    cantidad,
    usuario=None,
    motivo='',
    solicitud_id=None,
):
    _validar_cantidad_movimiento(cantidad)
    insumo = Insumo.objects.select_for_update().filter(pk=insumo_id, activo=True).first()
    if insumo is None:
        raise ValueError('El producto no está activo o ya no existe.')
    if insumo.tipo_inventario not in ('cocina', 'restaurante'):
        raise ValueError('El producto no tiene un inventario local asignado.')
    if _solicitud_ya_procesada(insumo, solicitud_id):
        return insumo, False
    if cantidad > insumo.stock_almacen:
        raise ValueError(
            f'No hay existencia suficiente en Almacén. Disponible: {insumo.stock_almacen} {insumo.unidad}.'
        )

    stock_almacen_anterior = insumo.stock_almacen
    stock_local_anterior = insumo.stock_actual
    stock_local_posterior = stock_local_anterior + cantidad
    if stock_local_posterior >= Decimal('100000000'):
        raise ValueError('La cantidad supera el límite de existencia local permitido.')

    transferencia_id = uuid4()
    insumo.stock_almacen -= cantidad
    insumo.stock_actual = stock_local_posterior
    insumo.save(update_fields=['stock_almacen', 'stock_actual', 'actualizado_en'])
    referencia = f'Traspaso {transferencia_id}'
    motivo_movimiento = f'{referencia}: {motivo}'.strip(': ')
    _registrar_movimiento(
        insumo,
        'salida',
        cantidad,
        stock_almacen_anterior,
        insumo.stock_almacen,
        usuario=usuario,
        motivo=f'{motivo_movimiento} a {insumo.get_tipo_inventario_display()}',
        ubicacion='almacen',
        transferencia_id=transferencia_id,
        solicitud_id=solicitud_id,
    )
    _registrar_movimiento(
        insumo,
        'entrada',
        cantidad,
        stock_local_anterior,
        stock_local_posterior,
        usuario=usuario,
        motivo=f'{motivo_movimiento} desde Almacén',
        ubicacion='local',
        transferencia_id=transferencia_id,
    )
    return insumo, True


@transaction.atomic
def descontar_inventario_por_pedido(pedido, usuario=None):
    """
    Descuenta del inventario los insumos usados por cada plato del pedido,
    según la receta configurada por el administrador.

    Se ejecuta cuando la mesera marca el pedido como "servido" (lo recoge
    de cocina). Devuelve una lista de alertas (dicts) para mostrar en caja:
    - nivel 'bajo': el insumo quedó en o por debajo de su stock mínimo.
    - nivel 'critico': el insumo quedó en negativo (no había suficiente).

    Es idempotente: si el pedido ya fue descontado antes, no vuelve a tocar
    el inventario (evita doble descuento si la acción se dispara dos veces).
    """
    alertas = []
    if pedido.inventario_descontado:
        return alertas

    items = list(pedido.items.filter(cancelado=False).select_related('plato', 'guarnicion'))
    recetas_por_item = []
    insumo_ids = set()
    for item in items:
        recetas = list(RecetaItem.objects.filter(plato=item.plato).select_related('insumo'))
        recetas_completas = recetas
        if item.guarnicion_id:
            recetas_completas.extend(
                GuarnicionRecetaItem.objects.filter(
                    guarnicion_id=item.guarnicion_id,
                ).select_related('insumo')
            )
        recetas_por_item.append((item, recetas_completas))
        insumo_ids.update(receta.insumo_id for receta in recetas_completas)

    insumos_bloqueados = {
        insumo.pk: insumo
        for insumo in Insumo.objects.select_for_update().filter(
            pk__in=insumo_ids,
        ).order_by('pk')
    }

    for item, recetas_completas in recetas_por_item:
        consumos_por_insumo = {}
        for receta in recetas_completas:
            if receta.insumo_id not in consumos_por_insumo:
                insumo = insumos_bloqueados.get(receta.insumo_id)
                if insumo is None:
                    raise Insumo.DoesNotExist(
                        f'El insumo {receta.insumo_id} de la receta ya no existe.'
                    )
                consumos_por_insumo[receta.insumo_id] = [insumo, Decimal('0')]
            consumos_por_insumo[receta.insumo_id][1] += receta.cantidad * item.cantidad

        for insumo, consumo in consumos_por_insumo.values():
            stock_anterior = insumo.stock_actual
            insumo.stock_actual = stock_anterior - consumo
            insumo.save(update_fields=['stock_actual', 'actualizado_en'])
            _registrar_movimiento(
                insumo,
                'salida',
                consumo,
                stock_anterior,
                insumo.stock_actual,
                usuario=usuario,
                motivo=f'Pedido #{pedido.pk} servido',
            )

            if insumo.stock_actual < 0:
                alertas.append({
                    'insumo': insumo.nombre,
                    'nivel': 'critico',
                    'mensaje': f'{insumo.nombre}: no alcanzaba el stock (quedó en '
                               f'{insumo.stock_actual} {insumo.get_unidad_display()})',
                })
            elif insumo.stock_actual <= insumo.stock_minimo:
                alertas.append({
                    'insumo': insumo.nombre,
                    'nivel': 'bajo',
                    'mensaje': f'{insumo.nombre}: stock bajo ({insumo.stock_actual} '
                               f'{insumo.get_unidad_display()}, mínimo {insumo.stock_minimo})',
                })

    pedido.inventario_descontado = True
    pedido.save(update_fields=['inventario_descontado'])
    return alertas

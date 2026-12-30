from types import SimpleNamespace

from django.contrib.auth.decorators import login_required
from django.core.exceptions import ObjectDoesNotExist, PermissionDenied
from django.db.models import Prefetch
from django.http import Http404
from django.shortcuts import render
from django.views.decorators.clickjacking import xframe_options_exempt
from .models import Categoria, Plato
from inventario.models import Guarnicion
from .qr import generar_qr_mesa
from pedidos.models import Mesa


def index(request):
    mesas = []
    for mesa in Mesa.objects.filter(activa=True):
        mesa.qr_url, mesa.qr_data = generar_qr_mesa(request, mesa)
        mesas.append(mesa)
    return render(request, 'carta/index.html', {'mesas': mesas})


@xframe_options_exempt
def qr_mesa(request, mesa_numero):
    try:
        mesa = Mesa.objects.get(numero=mesa_numero, activa=True)
    except ObjectDoesNotExist as exc:
        raise Http404('La mesa no existe o no está activa.') from exc

    url, qr_data = generar_qr_mesa(request, mesa)
    return render(request, 'carta/qr_mesa.html', {
        'mesa': mesa,
        'qr_data': qr_data,
        'qr_url': url,
    })


def carta_cliente(request, mesa_id):
    platos_publicados = Plato.objects.filter(
        disponible=True,
        receta__isnull=False,
    ).exclude(
        receta__insumo__stock_actual__lte=0,
    ).distinct().prefetch_related(Prefetch(
        'guarniciones_incluidas',
        queryset=Guarnicion.objects.filter(
            activa=True,
            receta__isnull=False,
        ).exclude(
            receta__insumo__stock_actual__lte=0,
        ).exclude(
            receta__insumo__activo=False,
        ).distinct(),
    ))
    categorias = Categoria.objects.prefetch_related(
        Prefetch('platos', queryset=platos_publicados),
    ).all()
    categorias_con_platos = [categoria for categoria in categorias if categoria.platos.all()]
    platos_sin_categoria = list(platos_publicados.filter(categoria__isnull=True))
    guarniciones = Guarnicion.objects.filter(
        activa=True,
        receta__isnull=False,
    ).exclude(
        receta__insumo__activo=False,
    ).exclude(
        receta__insumo__stock_actual__lte=0,
    ).distinct().prefetch_related('receta__insumo')
    if platos_sin_categoria:
        categorias_con_platos.append(SimpleNamespace(
            id='sin-categoria',
            nombre='Sin categoría',
            icono='🍽️',
            platos=SimpleNamespace(all=lambda: platos_sin_categoria),
        ))
    mesa = Mesa.objects.filter(numero=mesa_id, activa=True).first()
    return render(request, 'carta/carta.html', {
        'categorias': categorias_con_platos,
        'platos_sin_categoria': platos_sin_categoria,
        'guarniciones': guarniciones,
        'mesa_id': mesa_id,
        'mesa_etiqueta': mesa.etiqueta if mesa else f'Mesa {mesa_id}',
    })


@login_required
def carta_directivo(request):
    if request.user.role != 'directivo':
        raise PermissionDenied

    platos = Plato.objects.filter(
        disponible=True,
        receta__isnull=False,
    ).exclude(
        receta__insumo__stock_actual__lte=0,
    ).distinct().select_related('categoria')
    guarniciones = Guarnicion.objects.filter(
        activa=True,
        receta__isnull=False,
    ).exclude(
        receta__insumo__activo=False,
    ).exclude(
        receta__insumo__stock_actual__lte=0,
    ).distinct()
    return render(request, 'carta/carta_directivo.html', {
        'platos': platos,
        'guarniciones': guarniciones,
    })

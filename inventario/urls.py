from django.urls import path
from . import views

app_name = 'inventario'
urlpatterns = [
    path('', views.administrador, name='administrador'),
    path('carta/cajera/', views.carta_cajera, name='carta_cajera'),
    path('almacen/', views.almacen, name='almacen'),
    path('almacen/entrada/cajera/', views.entrada_almacen_cajera, name='entrada_almacen_cajera'),
    path('wifi/configurar/', views.configurar_wifi, name='configurar_wifi'),
    path('categoria/nueva/', views.categoria_crear, name='categoria_crear'),
    path('categoria/<int:pk>/editar/', views.categoria_editar, name='categoria_editar'),
    path('categoria/<int:pk>/eliminar/', views.categoria_eliminar, name='categoria_eliminar'),
    path('inventario/<str:tipo>/categoria/nueva/', views.categoria_inventario_crear, name='categoria_inventario_crear'),
    path('inventario/<str:tipo>/categoria/<int:pk>/editar/', views.categoria_inventario_editar, name='categoria_inventario_editar'),
    path('inventario/<str:tipo>/categoria/<int:pk>/eliminar/', views.categoria_inventario_eliminar, name='categoria_inventario_eliminar'),
    path('plato/nuevo/', views.plato_crear, name='plato_crear'),
    path('plato/<int:pk>/editar/', views.plato_editar, name='plato_editar'),
    path('plato/<int:pk>/eliminar/', views.plato_eliminar, name='plato_eliminar'),
    path('guarnicion/nueva/', views.guarnicion_crear, name='guarnicion_crear'),
    path('guarnicion/<int:pk>/editar/', views.guarnicion_editar, name='guarnicion_editar'),
    path('insumo/nuevo/', views.insumo_crear, name='insumo_crear'),
    path('insumo/<int:pk>/editar/', views.insumo_editar, name='insumo_editar'),
    path('insumo/<int:pk>/eliminar/', views.insumo_eliminar, name='insumo_eliminar'),
    path('movimiento/nuevo/', views.movimiento_crear, name='movimiento_crear'),
    path('receta/<int:plato_id>/agregar/', views.receta_agregar, name='receta_agregar'),
    path('receta-item/<int:pk>/eliminar/', views.receta_item_eliminar, name='receta_item_eliminar'),
    path('tasa/', views.tasa_actualizar, name='tasa_actualizar'),
]

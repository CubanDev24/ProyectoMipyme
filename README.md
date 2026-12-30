# Las Cuquis— Sistema de carta y pedidos en tiempo real

## Instalación rápida

```powershell
pip install -r requirements.txt
python manage.py makemigrations carta pedidos inventario
python manage.py migrate
python manage.py cargar_datos_demo --dry-run
python manage.py cargar_datos_demo --confirm
python manage.py runserver
```

El comando de demostración reemplaza la carta, el inventario, los turnos,
pedidos, facturas y movimientos existentes. Conserva los usuarios, las mesas
configuradas y las tasas de cambio; reinicia el estado de las mesas y abre las
que tienen pedidos actuales. Genera tres días históricos cerrados, con seis
facturas por día, y un turno actual abierto. Revisa el alcance con `--dry-run`
antes de confirmar.

> **Importante:** `cargar_datos_demo --confirm` es solo para una base de datos
> desechable de demostración. No lo ejecutes en el servidor ni en una base con
> datos reales. Para una instalación nueva puedes omitir ambos comandos de demo.

## Actualizar el servidor conservando los datos

La configuración actual usa SQLite en `db.sqlite3`, dentro de la carpeta del
proyecto. Ese archivo y `media/` están excluidos de Git: contienen, respectivamente,
los registros de la aplicación y las imágenes subidas. Al actualizar, conserva
ambos. Si reemplazas toda la carpeta del proyecto, restaura esos archivos desde
una copia de seguridad antes de iniciar la aplicación.

1. Detén la aplicación para que SQLite no esté escribiendo y crea una copia de
   seguridad de `db.sqlite3` y `media/` **fuera** de la carpeta que vas a actualizar.
   Por ejemplo, en PowerShell, desde la carpeta del proyecto:

   ```powershell
   $backup = Join-Path (Split-Path (Get-Location) -Parent) ("respaldo-" + (Get-Date -Format "yyyyMMdd-HHmmss"))
   New-Item -ItemType Directory -Path $backup
   Copy-Item .\db.sqlite3 $backup
   Copy-Item .\media (Join-Path $backup "media") -Recurse
   ```

   En Linux:

   ```sh
   backup="../respaldo-$(date +%Y%m%d-%H%M%S)"
   mkdir -p "$backup"
   cp -a db.sqlite3 "$backup/"
   cp -a media "$backup/"
   ```

2. Copia/actualiza el código sin sustituir el `db.sqlite3`, `media/` ni la
   configuración local del servidor. Instala las dependencias nuevas si las
   hubiera y, desde la carpeta que contiene `manage.py`, ejecuta:

   ```sh
   python manage.py migrate
   python manage.py check
   ```

   En el servidor no hace falta ejecutar `makemigrations`: usa los archivos de
   migración incluidos con el código. Tampoco ejecutes `cargar_datos_demo`.
3. Inicia de nuevo la aplicación y comprueba el acceso a los datos. Conserva la
   copia de seguridad hasta confirmar que la actualización funciona.

Las migraciones de Almacén agregan `stock_almacen` con valor inicial `0` para los
insumos que ya existían; no crean copias de productos ni cambian su `stock_actual`,
platos, recetas o categorías. Las migraciones de roles añaden opciones de acceso,
sin reemplazar las cuentas existentes. Si se despliega una carpeta nueva con una
base vacía en vez de conservar/restaurar la del servidor, la aplicación parecerá
haber perdido los datos. Las imágenes guardadas requieren además conservar `media/`.

La carta de demostración incluye energizantes, cervezas, licores, cocteles y
postres. Sus existencias se gestionan en Restaurante y se descuentan mediante
las recetas de cada producto vendido; los postres preparados se controlan por
porción.

En la página de inicio (`/`) se muestra un código QR por cada mesa activa. Al
escanearlo, el teléfono abre directamente la carta asociada a esa mesa. Para
probarlo desde un teléfono conectado a la misma red Wi-Fi, inicia Django
escuchando en la red y abre la dirección usando la IP del computador:

```powershell
python manage.py runserver 0.0.0.0:8000
```

Por ejemplo: `http://192.168.1.20:8000/`. Desde allí se pueden imprimir los QR
con el botón **Imprimir QR**.

## URLs del sistema

| URL | Sección | Quién la usa |
|---|---|---|
| `/` | Inicio | Selección de rol |
| `/pedidos/mesera/` | **Mesera** | Toma pedidos por mesa, ve estados, marca servido |
| `/pedidos/cocina/` | **Cocina** | Ve pedidos en tiempo real, cambia estado y consulta el stock de Cocina (solo lectura) |
| `/pedidos/caja/` | **Caja** | Verifica inventario, cobra y cierra cuentas |
| `/mesa/<N>/` | **Cliente** | Ve carta, pide, solicita cuenta |
| `/administrador/` | **Administrador** | Mesas del turno y sus QR, inventario, recetas y tasa de cambio |
| `/reportes/` | **Administrador / Directivo** | Estadísticas generales de ventas y rendimiento |
| `/administrador/almacen/` | **Almacén / Directivo** | Operaciones de almacén para Almacén; consulta de existencias para Directivo |
| `/dashboard/` y `/turnos/historial/` | **Equipo autorizado / Directivo** | Resumen del turno y consulta de cierres |
| `/carta/directivo/` | **Directivo** | Carta publicada en modo de solo lectura |
| `/admin/` | Admin Django | Gestión de datos (opcional, mismo modelo) |

## Flujo completo

1. **Administrador** en `/administrador/` da de alta los insumos de inventario (nombre,
   unidad, stock actual y mínimo) y, por cada plato de la carta, indica qué insumos
   consume y en qué cantidad (la "receta"). Cada plato publicado requiere al menos
   un insumo activo de Cocina o Restaurante; el inventario no crea platos de carta.
   También configura la tasa de cambio
   CUP/USD vigente. En el panel de turno puede activar o desactivar cada mesa por
   separado, ver su QR y agregar mesas de salón o exteriores.
2. **Mesera** abre `/pedidos/mesera/`, selecciona mesa, agrega platos y envía a cocina
   - También puede el **cliente** desde `/mesa/<N>/`
   - **Caja o el administrador** pueden cerrar el turno desde el panel de turno.
3. **Cocina** en `/pedidos/cocina/` recibe los platos → los pasa a "En preparación" → "Listo".
   Las bebidas se preparan desde **Barra** en el panel de la mesera, donde se marcan
  como "Listo" al terminar. Cocina también muestra las unidades vendidas hoy por
  plato, junto con los insumos de su receta, la cantidad por plato y el consumo
   Mientras un pedido esté pendiente, la mesera puede solicitar su cancelación e
   indicar el motivo; Cocina o Barra deben aceptarla para que el pedido se retire.
  estimado total para las unidades vendidas, sin mostrar importes, y permite consultar los productos, existencias y
  mínimos del inventario de Cocina en una sección de solo lectura.
   Mientras un pedido esté pendiente, la mesera puede solicitar su cancelación e
   indicar el motivo; Cocina o Barra deben aceptarla para que el pedido se retire.
4. **Mesera** recoge el pedido listo → lo marca como "Servido". El servidor no permite
   servir un pedido que todavía no esté listo.
   En este momento el sistema descuenta automáticamente el inventario según la
   receta de cada plato, y si algún insumo queda en o por debajo de su stock
   mínimo (o no alcanzaba), se envía un aviso en tiempo real a **Caja**.
5. **Cliente** (o mesera) solicita la cuenta de la mesa. La solicitud agrupa todos
  los pedidos activos de esa mesa en una sola cuenta.
6. **Caja** en `/pedidos/caja/` ve la cuenta agrupada, la selecciona, revisa el total y
   elige la forma de pago:
   - **Efectivo CUP** o **Transferencia**: se cobra el total completo en esa modalidad.
   - **Mixto**: la mitad del total en efectivo CUP y la otra mitad por transferencia.
   - **USD**: se indica la tasa de cambio (precargada desde Administrador, editable)
     y el sistema calcula el monto a cobrar en dólares a partir del total en CUP.

  Al confirmar, se registra una factura de la mesa y se cierran todos sus pedidos;
  luego se
   puede imprimir opcionalmente una facturita para el cliente.

## Inventario

- El panel de administración separa las existencias en inventario de **Cocina**
  (ingredientes de recetas) e inventario de **Restaurante** (productos listos para
  vender). Cada área gestiona sus propias categorías; los productos que ya existían
  antes de la separación quedan en "Por clasificar" hasta que el administrador los
  asigne, sin alterar stock, recetas ni movimientos históricos.
- Los productos de Restaurante se vinculan a una categoría de inventario y a una
  categoría de la carta; los insumos de Cocina no se publican automáticamente en la
  carta. Entradas, salidas, mermas, stock mínimo/máximo e historial siguen disponibles
  en ambas áreas.
- App `inventario`: modelos `Insumo` (stock y área), `CategoriaInventario`,
  `RecetaItem` (consumo de insumo por
  plato) y `TasaCambio` (histórico de tasas CUP/USD, se usa la más reciente).
- Las **guarniciones incluidas** se administran aparte de la carta: cada una tiene
  receta de inventario, se asigna a platos que la ofrecen y se selecciona por cada
  línea de comanda. Cocina y factura conservan la opción elegida; su receta se
  descuenta al servir sin modificar el precio del plato ni las raciones vendidas aparte.
- El descuento de stock ocurre una sola vez por pedido (campo
  `Pedido.inventario_descontado`), disparado cuando la mesera marca el pedido
  como "Servido".
- El IPV se controla por turno con todos los productos disponibles de la carta,
  que se incorporan automáticamente y se actualizan durante el turno. Las facturas
  suman automáticamente las unidades y el importe vendido; la pantalla actualiza
  el acumulado en tiempo real. El reporte conserva cantidades vendidas, rechazadas
  y roturas, sin mostrar columnas de saldo inicial, entradas, disponible ni saldo final.
- Los avisos de inventario (`stock bajo` o `insuficiente`) se transmiten por
  WebSocket al grupo `caja` y se muestran como notificaciones + un panel de
  alertas recientes en la pantalla de Caja.
- Los historiales de movimientos, facturas y turnos, así como las listas de productos
  de inventario, se muestran paginados para facilitar la consulta de registros extensos.
- El administrador tiene una sección de **Reportes** con ventas por producto y
  categoría, recaudación y formas de pago. Los informes se pueden consultar por
  semana actual, mes actual, mes anterior, año actual o un rango de fechas
  personalizado; las facturas guardan también la categoría del plato al cobrarse.

## Facturación

- App `pedidos`, modelo `Factura`: guarda forma de pago, montos por modalidad,
  tasa de cambio usada (si aplica) y una copia (`items_snapshot`) de los platos de
  todos los pedidos de la mesa, para que la facturita se pueda reimprimir aunque
  cambien los precios de la carta más adelante.
- Los montos a cobrar siempre se calculan en el servidor a partir del total real
  del pedido (no se confía en lo que envíe el navegador), y no se puede cerrar
  dos veces la misma cuenta.
- En Caja, los pagos en efectivo CUP y USD requieren registrar el importe
  recibido; el sistema valida que cubra la cuenta, calcula el cambio y lo guarda
  en la factura para mostrarlo en el ticket impreso.
- `/pedidos/caja/factura/<id>/imprimir/` abre una facturita lista para imprimir
  (se puede abrir en una pestaña nueva desde el botón "Imprimir facturita").

## WebSockets

| Canal | Grupo |
|---|---|
| `ws/mesera/` | `mesera` |
| `ws/cocina/` | `cocina` |
| `ws/caja/` | `caja` |
| `ws/cliente/<mesa>/` | `cliente_<N>` |

## Para producción

- Sustituir `InMemoryChannelLayer` por Redis:
  ```python
  pip install channels-redis
  CHANNEL_LAYERS = {'default': {'BACKEND': 'channels_redis.core.RedisChannelLayer', 'CONFIG': {'hosts': [('127.0.0.1', 6379)]}}}
  ```
- Cambiar SQLite por PostgreSQL
- Configurar `ALLOWED_HOSTS` y `SECRET_KEY` reales

## hecho
- Correccion del error de csrf token y las sesiones de usuario.
- corregido el inventario del administrador. 
- Corregida la creacion y edicion de usuarios por el administrador.
- Se agrego la opcion para modificar las imagenes del inventario y la carta.
- Se eliminaron los datos de prueba que habia en la vista de la mesera con respecto a los pedidos.
- Se agrego la imagen del pago por transferencia
- Se corrigio el flujo para que el cliente no envie pedido a la cocina sino a la mesera.
- Se corrigio para que salgan bien los precios de todos los platos al cliente y la mesera.
- Se corrigio la funcion de llamada a la mesera 
- que salga el historial depedidos.
- Cuando el plato esta listo ya notifica a la mesera.
- La imagen de cada plato sale en la cocina.
- Se le agrego una frase a la factura.
- Se cambio el flujo y se agrego una seccion de barra a la mesera para que las bebidas pudiera manejarlas desde el mismo panel y no salieran en cocina.
- Se agrego la funcionalidad de editar categorias en el panel de administracion.
- Se agregaron las mesas ecteriores.
- Se corrigio para que las modales en la administracion no salgan por encima de otras.
- Se corrigio para que no pueda cobrar antes de que el pedido este servido.
- Se separo el inventario en Cocina y Restaurante, con categorías independientes y
  clasificación manual segura para los productos anteriores.
- La carta se genera a partir de los productos que decida el administrador del inventario.
- Ya se eliminan y editan las categorias.
- Se agrego una reestriccion para que no se pueda cerrar un turno con pedidos o tickets pendientes por cobrar.
- Se implemento el IPV por turno con todos los productos disponibles de la carta incorporados automaticamente; las unidades y el importe vendido se actualizan desde las facturas y el importe acumulado se refresca en tiempo real. Se retiraron las columnas de saldo inicial, entradas, disponible y saldo final.
- La cajera y el administrador pueden consultar el historial de turnos cerrados y sus detalles, incluidos los datos del IPV; se muestran las horas de apertura y cierre y se agrego el aviso para continuar o cerrar un turno que pasa de medianoche. El cierre de la cajera notifica al administrador.
- En las ventas del día de Cocina se muestran por plato las unidades vendidas, su imagen, los insumos de la receta, la cantidad por unidad y el consumo total estimado, sin importes.
- La mesera puede solicitar cancelar pedidos pendientes indicando el motivo; la estación de destino acepta la solicitud y el pedido se retira de sus listados.
- El motivo de cancelación se escribe en un formulario dentro del pedido, sin avisos emergentes del navegador; las solicitudes a Cocina se muestran en una alerta centrada con sonido y fuera de la cola normal.
- Cuando se solicita cancelar un pedido de Barra, la mesera recibe una notificación con el motivo; desde su panel también puede aceptar la solicitud.
- La modal de detalles de una mesa también se puede cerrar haciendo clic fuera del panel.
- El modelo pedido en la carta puede eliminarse
- Se agregaron guarniciones incluidas configurables con receta de inventario, selección obligatoria por plato y visualización en comanda, cocina e historial.
- Las tarjetas de platos en el administrador crecen para mostrar descripciones y recetas largas sin solapar su contenido ni el botón de edición.
- La cuadrícula de platos ajusta sus columnas automáticamente para dar más ancho a cada tarjeta y reducir su altura cuando hay espacio disponible.
- pedir agregos a un plato o un trago.
- Al agregar un pedido para llevar si tiene algun producto de cocina, agregar un termopad a la compra.
- mejorar las tablas de administracion con funcionalidades de excel.
- crear nuevos roles con permisos definidos para el admin

- Inventario de restaurante para cajera con posibilidad de agregar platos y modificar platos, no eliminar (solo restaurante)
- Darian Agregar mesas por defeccto para los productos que se venden sin pedir comandas (bebidas solamente)
- Agregar historial de pedidos a la cajera y que se le muestre el ipv detallado del turno
- Darian Añadir cuenta casa (platos vendidos gratis) Darian
- Agregar categorias de cantidades al ipv
- Inventario resumen para los productos vendidos

**10-11-2026 hecho por el tanke**
- La mesera puede cerrar una mesa abierta sin pedidos o con todos sus pedidos cancelados desde la pestaña **Comanda actual**; la acción no aparece si hay productos sin enviar.
- Si un cliente devuelve un plato ya servido, la mesera puede registrar unidades parciales y el motivo antes de enviar la cuenta. Las unidades rechazadas se guardan como merma, no se cobran, aparecen en el detalle del IPV y se notifican a Caja en tiempo real. Si no quedan unidades cobrables, no se genera una factura vacía ni aparece la opción de cobrar; la mesera puede cerrar la mesa directamente. Los platos rechazados tampoco aparecen en el ticket que ve o imprime el cliente.
- La eliminación de guarniciones no está implementada; en su lugar, el administrador puede activar o desactivar si están disponibles para elegir.
- El IPV incluye automáticamente todos los productos disponibles en la carta y actualiza las ventas y el importe acumulado durante el turno. Se quitaron las columnas de saldo inicial, entradas, disponible y saldo final; los rechazos se muestran en una tabla separada debajo del IPV.
- En Estadísticas de Caja, la lista de salidas y existencias se puede filtrar automáticamente por nombre de producto mientras se escribe, ignorando mayúsculas y tildes.

**29-12-2026 hecho por Deivid**
- Se agregó el rol **Almacén**, con existencias centrales, registro de recepciones y traspasos a Cocina o Restaurante, y un historial auditable de movimientos.
- Los traspasos actualizan el almacén central y el inventario de destino en una sola operación; el descuento local al servir pedidos conserva su flujo existente.
- El panel de Almacén se separó en páginas para Cocina, Restaurante e Historial, con sidebar compartido, filtros automáticos y paginación de hasta 15 filas.
- Se añadió protección contra reenvíos para evitar registrar dos veces una misma recepción o transferencia. Las pestañas abren desde el inicio de la página para mantener visible el sidebar.
- Se agregó el rol **Directivo** con acceso de solo lectura a reportes, turnos, existencias y carta publicada.
- La carta publicada del Directivo muestra imágenes en marcos uniformes sin deformarlas; las existencias reúnen Cocina y Restaurante en una sola vista con filtros por área.
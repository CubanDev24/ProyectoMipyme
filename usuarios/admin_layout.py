ADMIN_PAGE_LAYOUTS = {
    'reports': {
        'admin_active_section': 'reportes',
        'admin_page_title': 'Reportes',
        'admin_header_icon': 'fa-chart-line',
        'admin_badge_icon': 'fa-user-gear',
        'admin_badge_text': 'Administrador',
        'admin_clock_id': '',
        'admin_content_template': 'administrador/_admin_content_reports.html',
    },
    'users': {
        'admin_active_section': 'usuarios',
        'admin_page_title': 'Gestión de usuarios',
        'admin_header_icon': 'fa-users',
        'admin_badge_icon': 'fa-user-shield',
        'admin_badge_text': 'Acceso del equipo',
        'admin_clock_id': 'users-clock',
        'admin_content_template': 'administrador/_admin_content_users.html',
    },
    'history': {
        'admin_active_section': 'historial',
        'admin_page_title': 'Historial de turnos',
        'admin_header_icon': 'fa-clock-rotate-left',
        'admin_badge_icon': 'fa-box-archive',
        'admin_badge_text': 'Archivo histórico',
        'admin_clock_id': 'history-clock',
        'admin_content_template': 'administrador/_admin_content_history.html',
    },
    'turn_detail': {
        'admin_active_section': 'historial',
        'admin_page_title': 'Detalle del turno específico',
        'admin_header_icon': 'fa-clock-rotate-left',
        'admin_badge_icon': 'fa-user-shield',
        'admin_badge_text': 'Administrador',
        'admin_clock_id': 'clock-display',
        'admin_content_template': 'administrador/_admin_content_turn_detail.html',
        'admin_load_main_css': True,
    },
    'dashboard': {
        'admin_active_section': 'detalle_turno',
        'admin_page_title': 'Detalle del turno',
        'admin_header_icon': 'fa-calendar-day',
        'admin_badge_icon': 'fa-user-shield',
        'admin_badge_text': 'Administrador',
        'admin_clock_id': 'reports-clock',
        'admin_content_template': 'administrador/_admin_content_dashboard.html',
        'admin_load_main_css': True,
    },
    'wifi': {
        'admin_active_section': 'wifi',
        'admin_page_title': 'Wi-Fi y código QR',
        'admin_header_icon': 'fa-wifi',
        'admin_badge_icon': 'fa-qrcode',
        'admin_badge_text': 'Conexión del local',
        'admin_clock_id': 'reports-clock',
        'admin_content_template': 'administrador/_admin_content_wifi.html',
    },
    'carta': {
        'admin_active_section': 'carta',
        'admin_page_title': 'Carta',
        'admin_header_icon': 'fa-book-open',
        'admin_badge_icon': 'fa-eye',
        'admin_badge_text': 'Vista para clientes',
        'admin_clock_id': 'clock',
        'admin_content_template': 'administrador/_admin_content_carta.html',
    },
    'configuracion': {
        'admin_active_section': 'configuracion',
        'admin_page_title': 'Configuración del administrador',
        'admin_header_icon': 'fa-sliders',
        'admin_badge_icon': 'fa-circle-check',
        'admin_badge_text': 'Sistema activo',
        'admin_clock_id': 'clock-display',
        'admin_content_template': 'administrador/_admin_content_configuracion.html',
        'admin_load_main_css': True,
    },
    'restaurante': {
        'admin_active_section': 'restaurante',
        'admin_page_title': 'Inventario del Restaurante',
        'admin_header_icon': 'fa-store',
        'admin_badge_icon': 'fa-circle-check',
        'admin_badge_text': 'Sistema activo',
        'admin_clock_id': 'clock-display',
        'admin_content_template': 'administrador/_admin_content_cocina.html',
        'admin_load_main_css': True,
    },
    'cocina': {
        'admin_active_section': 'cocina',
        'admin_page_title': 'Inventario de Cocina',
        'admin_header_icon': 'fa-fire-burner',
        'admin_badge_icon': 'fa-circle-check',
        'admin_badge_text': 'Sistema activo',
        'admin_clock_id': 'clock-display',
        'admin_content_template': 'administrador/_admin_content_cocina.html',
        'admin_load_main_css': True,
    },
    'admin': {
        'admin_active_section': '',
        'admin_page_title': 'Panel de administrador',
        'admin_header_icon': 'fa-user-shield',
        'admin_badge_icon': 'fa-circle-check',
        'admin_badge_text': 'Sistema activo',
    },
}


def admin_page_context(page, **extra):
    layout = ADMIN_PAGE_LAYOUTS[page].copy()
    if page == 'admin':
        layout.update({
            'admin_content_template': 'administrador/_admin_content_management.html',
            'admin_clock_id': 'clock-display',
            'admin_load_main_css': True,
        })
    layout['admin_page'] = page
    layout.update(extra)
    return layout

from pathlib import Path
import math
from PIL import Image, ImageDraw, ImageFont

CANVAS_W = 1800
CANVAS_H = 1000
root = Path(__file__).resolve().parent


def load_font(size):
    for name in ("segoeui.ttf", "calibri.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


title_font = load_font(40)
subtitle_font = load_font(22)
box_font = load_font(20)
small_font = load_font(16)


palette = {
    "text": (31, 41, 55),
    "muted": (75, 85, 99),
    "arrow": (55, 65, 81),
    "source_fill": (233, 242, 255),
    "source_outline": (116, 154, 206),
    "etl_fill": (255, 242, 230),
    "etl_outline": (220, 145, 90),
    "db_fill": (232, 246, 238),
    "db_outline": (107, 179, 133),
    "svc_fill": (233, 245, 255),
    "svc_outline": (74, 144, 194),
    "front_fill": (255, 245, 230),
    "front_outline": (196, 138, 58),
    "user_fill": (243, 244, 246),
    "user_outline": (156, 163, 175),
}


def vertical_gradient(width, height, top_rgb, bottom_rgb):
    base = Image.new("RGB", (width, height), top_rgb)
    top_r, top_g, top_b = top_rgb
    bot_r, bot_g, bot_b = bottom_rgb
    draw = ImageDraw.Draw(base)
    for y in range(height):
        t = y / (height - 1)
        r = int(top_r + (bot_r - top_r) * t)
        g = int(top_g + (bot_g - top_g) * t)
        b = int(top_b + (bot_b - top_b) * t)
        draw.line([(0, y), (width, y)], fill=(r, g, b))
    return base


def create_canvas():
    img = vertical_gradient(CANVAS_W, CANVAS_H, (249, 251, 255), (238, 242, 247)).convert("RGBA")
    return img, ImageDraw.Draw(img)


def text_size(draw, text, font):
    box = draw.textbbox((0, 0), text, font=font)
    return box[2] - box[0], box[3] - box[1]


def draw_multiline_centered(draw, rect, text, font, fill, line_spacing=4):
    lines = text.split("\n")
    sizes = [text_size(draw, line, font) for line in lines]
    total_h = sum(h for _, h in sizes) + line_spacing * (len(lines) - 1)
    x1, y1, x2, y2 = rect
    y = y1 + (y2 - y1 - total_h) / 2
    for line, (w, h) in zip(lines, sizes):
        x = x1 + (x2 - x1 - w) / 2
        draw.text((x, y), line, font=font, fill=fill)
        y += h + line_spacing


def draw_box(draw, rect, text, fill, outline, font, radius=14, shadow=True):
    x1, y1, x2, y2 = rect
    if shadow:
        shadow_rect = (x1 + 4, y1 + 4, x2 + 4, y2 + 4)
        draw.rounded_rectangle(shadow_rect, radius=radius, fill=(0, 0, 0, 35))
    draw.rounded_rectangle(rect, radius=radius, fill=fill, outline=outline, width=2)
    draw_multiline_centered(draw, rect, text, font, palette["text"])


def draw_arrow(draw, x1, y1, x2, y2, color, width=3, head_len=14, head_w=8):
    draw.line((x1, y1, x2, y2), fill=color, width=width)
    angle = math.atan2(y2 - y1, x2 - x1)
    left = (
        x2 - head_len * math.cos(angle) + head_w * math.sin(angle),
        y2 - head_len * math.sin(angle) - head_w * math.cos(angle),
    )
    right = (
        x2 - head_len * math.cos(angle) - head_w * math.sin(angle),
        y2 - head_len * math.sin(angle) + head_w * math.cos(angle),
    )
    draw.polygon([(x2, y2), left, right], fill=color)


def draw_polyline_arrow(draw, points, color, width=3, head_len=14, head_w=8):
    if len(points) < 2:
        return
    for start, end in zip(points[:-1], points[1:]):
        draw.line((start[0], start[1], end[0], end[1]), fill=color, width=width)
    x1, y1 = points[-2]
    x2, y2 = points[-1]
    angle = math.atan2(y2 - y1, x2 - x1)
    left = (
        x2 - head_len * math.cos(angle) + head_w * math.sin(angle),
        y2 - head_len * math.sin(angle) - head_w * math.cos(angle),
    )
    right = (
        x2 - head_len * math.cos(angle) - head_w * math.sin(angle),
        y2 - head_len * math.sin(angle) + head_w * math.cos(angle),
    )
    draw.polygon([(x2, y2), left, right], fill=color)


def draw_title(draw, title, subtitle):
    draw.text((80, 60), title, font=title_font, fill=palette["text"])
    draw.text((80, 110), subtitle, font=subtitle_font, fill=palette["muted"])


def draw_band(draw, rect, label, fill, outline):
    draw.rounded_rectangle(rect, radius=18, fill=fill, outline=outline, width=2)
    draw.text((rect[0] + 18, rect[1] + 10), label, font=small_font, fill=palette["muted"])


def draw_round_rect(draw, rect, text, fill, outline, font, radius=12, text_fill=None):
    draw.rounded_rectangle(rect, radius=radius, fill=fill, outline=outline, width=2)
    draw_multiline_centered(draw, rect, text, font, text_fill or palette["text"])


def draw_parallelogram(draw, rect, text, fill, outline, font, skew=18, text_fill=None):
    x1, y1, x2, y2 = rect
    poly = [(x1 + skew, y1), (x2 + skew, y1), (x2, y2), (x1, y2)]
    draw.polygon(poly, fill=fill, outline=outline)
    text_rect = (x1 + skew / 2, y1, x2 + skew / 2, y2)
    draw_multiline_centered(draw, text_rect, text, font, text_fill or palette["text"])


def build_funcional(output_path):
    img, draw = create_canvas()
    draw_title(draw, "RANViewer", "Arquitectura general y flujo de datos")

    sources = [
        (80, 220, 360, 300, "SFTP\nExcel"),
        (80, 330, 360, 410, "Equipos\nde red"),
        (80, 440, 360, 520, "Alarmas\nde red"),
        (80, 550, 360, 630, "Oracle"),
        (80, 660, 360, 740, "MySQL\nHistóricos"),
    ]
    for rect in sources:
        draw_box(draw, rect[:4], rect[4], palette["source_fill"], palette["source_outline"], box_font)

    etl_rect = (520, 360, 850, 520)
    draw_box(
        draw,
        etl_rect,
        "ETL (Python)\nExtracción / Transformación / Carga\nCálculo KPI / KQI",
        palette["etl_fill"],
        palette["etl_outline"],
        box_font,
    )

    db_rect = (930, 370, 1180, 500)
    draw_box(draw, db_rect, "MySQL\nBase central", palette["db_fill"], palette["db_outline"], box_font)

    backend_rect = (1260, 300, 1550, 410)
    frontend_rect = (1260, 520, 1550, 630)
    draw_box(draw, backend_rect, "Backend API\n(Lumen)", palette["svc_fill"], palette["svc_outline"], box_font)
    draw_box(draw, frontend_rect, "Frontend\n(React)", palette["front_fill"], palette["front_outline"], box_font)

    user_rect = (1610, 420, 1750, 500)
    draw_box(draw, user_rect, "Usuario", palette["user_fill"], palette["user_outline"], box_font)

    for rect in sources:
        x1, y1, x2, y2 = rect[:4]
        draw_arrow(draw, x2, (y1 + y2) / 2, etl_rect[0], (etl_rect[1] + etl_rect[3]) / 2, palette["arrow"])

    draw_arrow(
        draw,
        etl_rect[2],
        (etl_rect[1] + etl_rect[3]) / 2,
        db_rect[0],
        (db_rect[1] + db_rect[3]) / 2,
        palette["arrow"],
    )
    draw_arrow(
        draw,
        backend_rect[0],
        (backend_rect[1] + backend_rect[3]) / 2,
        db_rect[2],
        (db_rect[1] + db_rect[3]) / 2,
        palette["arrow"],
    )
    draw_arrow(draw, frontend_rect[0] + 20, frontend_rect[1], backend_rect[0] + 20, backend_rect[3], palette["arrow"])
    draw_arrow(
        draw,
        user_rect[0],
        (user_rect[1] + user_rect[3]) / 2,
        frontend_rect[2],
        (frontend_rect[1] + frontend_rect[3]) / 2,
        palette["arrow"],
    )

    draw.text(
        (80, 900),
        "Usuario -> Frontend -> Backend -> MySQL -> ETL -> Fuentes externas",
        font=small_font,
        fill=palette["muted"],
    )

    img.convert("RGB").save(output_path, dpi=(300, 300))
    return output_path


def build_tecnico(output_path):
    img, draw = create_canvas()
    draw_title(draw, "RANViewer", "Arquitectura técnica por capas")

    band1 = (60, 190, 1740, 660)
    band2 = (60, 680, 1740, 800)
    band3 = (60, 820, 1740, 960)
    draw_band(draw, band1, "Capa de ingesta y procesamiento (ETL)", (255, 255, 255, 140), (215, 223, 233, 220))
    draw_band(draw, band2, "Capa de servicios (Backend API)", (255, 255, 255, 140), (215, 223, 233, 220))
    draw_band(draw, band3, "Capa de presentación (Frontend)", (255, 255, 255, 140), (215, 223, 233, 220))

    sources = [
        (100, 235, 360, 305, "SFTP\nExcel"),
        (100, 315, 360, 375, "Equipos\nde red"),
        (100, 395, 360, 455, "Alarmas\nde red"),
        (100, 475, 360, 535, "MySQL\nHistóricos"),
        (100, 555, 360, 615, "Oracle"),
    ]
    for rect in sources:
        draw_box(draw, rect[:4], rect[4], palette["source_fill"], palette["source_outline"], box_font)

    etl_rect = (500, 300, 900, 500)
    draw_box(
        draw,
        etl_rect,
        "ETL (Python)\nExtracción / Transformación / Carga",
        palette["etl_fill"],
        palette["etl_outline"],
        box_font,
    )

    db_rect = (1000, 320, 1260, 450)
    draw_box(draw, db_rect, "MySQL\nBase central", palette["db_fill"], palette["db_outline"], box_font)

    backend_rect = (1000, 710, 1260, 780)
    draw_box(draw, backend_rect, "Backend API\n(Lumen)", palette["svc_fill"], palette["svc_outline"], box_font)

    frontend_rect = (1000, 840, 1260, 910)
    draw_box(draw, frontend_rect, "Frontend\n(React)", palette["front_fill"], palette["front_outline"], box_font)

    user_rect = (1320, 850, 1490, 900)
    draw_box(draw, user_rect, "Usuario", palette["user_fill"], palette["user_outline"], box_font)

    for rect in sources:
        x1, y1, x2, y2 = rect[:4]
        draw_arrow(draw, x2, (y1 + y2) / 2, etl_rect[0], (etl_rect[1] + etl_rect[3]) / 2, palette["arrow"])

    draw_arrow(
        draw,
        etl_rect[2],
        (etl_rect[1] + etl_rect[3]) / 2,
        db_rect[0],
        (db_rect[1] + db_rect[3]) / 2,
        palette["arrow"],
    )
    db_center_x = (db_rect[0] + db_rect[2]) / 2
    backend_center_x = (backend_rect[0] + backend_rect[2]) / 2
    draw_arrow(draw, backend_center_x, backend_rect[1], db_center_x, db_rect[3], palette["arrow"])

    oracle_rect = sources[4][:4]
    oracle_mid_y = (oracle_rect[1] + oracle_rect[3]) / 2
    backend_mid_y = (backend_rect[1] + backend_rect[3]) / 2
    elbow_x = oracle_rect[2] + 60
    draw_polyline_arrow(
        draw,
        [
            (backend_rect[0], backend_mid_y),
            (elbow_x, backend_mid_y),
            (elbow_x, oracle_mid_y),
            (oracle_rect[2], oracle_mid_y),
        ],
        palette["arrow"],
    )

    draw_arrow(draw, backend_center_x, frontend_rect[1], backend_center_x, backend_rect[3], palette["arrow"])
    draw_arrow(
        draw,
        user_rect[0],
        (user_rect[1] + user_rect[3]) / 2,
        frontend_rect[2],
        (frontend_rect[1] + frontend_rect[3]) / 2,
        palette["arrow"],
    )

    img.convert("RGB").save(output_path, dpi=(300, 300))
    return output_path


def build_pdf_replica(output_pdf_path, output_png_path=None):
    pdf_w = 1400
    # Modificado el tamaño del canvas dinámicamente
    img = Image.new("RGB", (pdf_w, 2900), "white")
    draw = ImageDraw.Draw(img)

    blue_fill = (200, 220, 248)
    blue_outline = (106, 134, 180)
    green_fill = (186, 236, 194)
    green_outline = (90, 165, 110)
    group_outline = (150, 150, 150)
    line_color = (70, 70, 70)

    portal_font = load_font(14)
    module_font = load_font(13)
    module_small_font = load_font(11)
    module_tiny_font = load_font(10)
    small_pdf_font = load_font(12)
    server_font = load_font(13)

    def center_x(rect):
        return (rect[0] + rect[2]) / 2

    def center_y(rect):
        return (rect[1] + rect[3]) / 2

    # Top portals
    left_portal = (220, 40, 520, 120)
    right_portal = (880, 40, 1180, 120)
    draw_round_rect(draw, left_portal, "Portal RAN Viewer (19 modulos)", blue_fill, blue_outline, portal_font)
    draw_round_rect(draw, right_portal, "Portal Gestion Stock (18 modulos)", blue_fill, blue_outline, portal_font)

    # Group containers
    left_group = (60, 180, 820, 1230)
    right_group = (880, 180, 1320, 1230)
    draw.rectangle(left_group, outline=group_outline, width=2)
    draw.rectangle(right_group, outline=group_outline, width=2)

    # Arrows from portal to groups (straight vertical)
    left_portal_center = center_x(left_portal)
    right_portal_center = center_x(right_portal)
    draw_arrow(draw, left_portal_center, left_portal[3], left_portal_center, left_group[1], line_color, width=2, head_len=10, head_w=6)
    draw_arrow(draw, right_portal_center, right_portal[3], right_portal_center, right_group[1], line_color, width=2, head_len=10, head_w=6)

    # Left group modules (text-only, no icons)
    left_labels = [
        "Dashboard\ndashboard/index.jsx",
        "Login\nlogin/",
        "Admin\nAdmin/index.jsx",
        "Configuracion Usuarios\nConfiguracionUsuarios/index.jsx",
        "Interferencias RTWP\nRTWPAnalysisPage.jsx\nRTWPHeatMap.jsx",
        "Intermitencias IPRAN\nIntermitenciasIpran/index.jsx",
        "Medios de Transmision\nMediosTransmision/index.jsx",
        "Monitoreo Comandos Red\nMonitoreoComandosRed/index.jsx",
        "Monitoreo RNCs\nMonitoreoRncs/index.jsx",
        "Monitoreo Utilizacion Red\nMonitoreoUtilizacionRed/index.jsx",
        "Equipos de Red\nEquiposRed/index.jsx",
        "Plataforma Argos\nPlataformaArgos/index.jsx",
        "Presupuesto\nPresupuesto/index.jsx",
        "Carga de Archivos\nCargaArchivos/index.jsx",
        "Simulador Sitios Caidos\nSimuladorSitiosCaidos/index.jsx",
        "OPT\nMantenedorOpt.jsx\nSeguimiento.jsx\nTraficoCero.jsx",
        "Antenas\nantenas/index.jsx",
        "BTS\nbts/index.jsx",
        "Workspace\nworkspace/index.jsx",
    ]

    left_cols = 3
    left_rows = math.ceil(len(left_labels) / left_cols)
    left_skew = 16
    left_gap_x = 20
    left_gap_y = 12
    grid_left = left_group[0] + 50
    grid_right = left_group[2] - 40 - left_skew
    grid_top = left_group[1] + 120
    grid_bottom = left_group[3] - 80
    cell_w = (grid_right - grid_left - left_gap_x * (left_cols - 1)) / left_cols
    cell_h = (grid_bottom - grid_top - left_gap_y * (left_rows - 1)) / left_rows

    for idx, label in enumerate(left_labels):
        row = idx // left_cols
        col = idx % left_cols
        x1 = grid_left + col * (cell_w + left_gap_x)
        y1 = grid_top + row * (cell_h + left_gap_y)
        rect = (int(x1), int(y1), int(x1 + cell_w), int(y1 + cell_h))
        draw_parallelogram(draw, rect, label, blue_fill, blue_outline, module_small_font, skew=left_skew)

    # Right group modules (text-only, no icons)
    right_labels = [
        "Login\nlogin/Login.jsx\nlogin/validationSchema.js",
        "Dashboard\ndashboard/index.jsx",
        "Solicitudes Retiro\nsolicitudes_retiro/index.jsx",
        "Solicitudes Traslado\nsolicitudes_traslado/index.jsx",
        "Mi Bandeja\nbandeja/index.jsx",
        "Inventario\ninventario/index.jsx",
        "Validaciones\nvalidaciones/index.jsx",
        # "Resumen\nresumen/index.jsx\nresumen/detalles-solicitud.jsx",
        # "Resumen (cont.)\nresumen/popup-retiro.jsx\nresumen/tabla-materiales.jsx",
        # "Resumen (cont.)\nresumen/styled-components.jsx\nresumen/validationSchema.js",
        "RMA\nrma/index.jsx",
        # "Card (Detalle Ticket)\ncard/index.jsx\ncard/filterBar/filterBar.jsx",
        # "Card (Detalle Ticket)\ncard/filterBar/validationSchema.js",
        "Admin - Panel\nadmin/index.jsx",
        "Admin - Usuarios\nadmin/usuarios.jsx",
        "Admin - Mantenedores\nadmin/mantenedores.jsx",
        "Admin - Sitios\nadmin/sitios.jsx",
        "Admin - Bodegas\nadmin/bodegas.jsx",
        "Admin - Materiales\nadmin/materiales.jsx",
        "Admin - Inventario\nadmin/inventario.jsx",
        "Admin - Movimientos\nadmin/movimientos.jsx",
        "Admin - Control Stock\nadmin/controlStock.jsx",
        "Admin - Carga Masiva\nadmin/cargaMasiva.jsx",
    ]

    right_cols = 2
    right_rows = math.ceil(len(right_labels) / right_cols)
    right_skew = 14
    right_gap_x = 18
    right_gap_y = 10
    right_grid_left = right_group[0] + 40
    right_grid_right = right_group[2] - 30 - right_skew
    right_grid_top = right_group[1] + 90
    right_grid_bottom = right_group[3] - 60
    right_cell_w = (right_grid_right - right_grid_left - right_gap_x * (right_cols - 1)) / right_cols
    right_cell_h = (right_grid_bottom - right_grid_top - right_gap_y * (right_rows - 1)) / right_rows

    for idx, label in enumerate(right_labels):
        row = idx // right_cols
        col = idx % right_cols
        x1 = right_grid_left + col * (right_cell_w + right_gap_x)
        y1 = right_grid_top + row * (right_cell_h + right_gap_y)
        rect = (int(x1), int(y1), int(x1 + right_cell_w), int(y1 + right_cell_h))
        draw_parallelogram(draw, rect, label, blue_fill, blue_outline, module_tiny_font, skew=right_skew)

    # Layout vertical centrado para los grupos de servidores
    app_group = (250, 1300, 1150, 1780)
    db_group = (350, 1850, 1050, 2200)
    bottom_group = (250, 2380, 1150, 2800)
    pdf_h = 2900

    draw.rectangle(app_group, outline=group_outline, width=2)
    draw.rectangle(db_group, outline=group_outline, width=2)
    draw.rectangle(bottom_group, outline=group_outline, width=2)

    # App Server (Top)
    app_server = (500, 1320, 900, 1395)
    draw_round_rect(draw, app_server, "Servidor Aplicación\n172.16.55.9", green_fill, green_outline, server_font)

    app_modules = [
        ((280, 1460, 460, 1540), "Backend Lumen"),
        ((610, 1460, 790, 1540), "Debian 6.1"),
        ((940, 1460, 1120, 1540), "Backend\nGestión Bodegas"),
    ]
    for rect, label in app_modules:
        draw_parallelogram(draw, rect, label, green_fill, green_outline, module_font, skew=16)
        draw_arrow(draw, center_x(app_server), app_server[3], center_x(rect), rect[1], line_color, width=2, head_len=10, head_w=6)

    app_modules_row2 = [
        ((280, 1600, 460, 1680), "Frontend React"),
        ((940, 1600, 1120, 1680), "Frontend\nGestión Bodegas"),
    ]
    for rect, label in app_modules_row2:
        draw_parallelogram(draw, rect, label, green_fill, green_outline, module_font, skew=16)
        draw_arrow(draw, center_x(app_server), app_server[3], center_x(rect), rect[1], line_color, width=2, head_len=10, head_w=6)

    # DB Server (Middle)
    db_server = (500, 1870, 900, 1945)
    draw_round_rect(draw, db_server, "Servidor Base de Datos\n172.16.55.8", green_fill, green_outline, server_font)

    db_modules = [
        ((450, 2030, 650, 2110), "MySQL 8.x"),
        ((750, 2030, 950, 2110), "Ubuntu 24.04.3\nLTS"),
    ]
    for rect, label in db_modules:
        draw_parallelogram(draw, rect, label, green_fill, green_outline, module_font, skew=16)
        draw_arrow(draw, center_x(db_server), db_server[3], center_x(rect), rect[1], line_color, width=2, head_len=10, head_w=6)

    # Conexiones principales entre CAJAS GRANDES (GRUPOS EXTERNOS)
    
    # Python Server (Bottom)
    future_server = (500, 2450, 900, 2600)
    future_text = "Servidor Procesos Python\nETL (Python)\n172.16.55.7"
    draw_round_rect(draw, future_server, future_text, green_fill, green_outline, small_pdf_font)

    future_modules = [
        ((600, 2650, 800, 2730), "Debian 6.1"),
    ]
    for rect, label in future_modules:
        draw_parallelogram(draw, rect, label, green_fill, green_outline, small_pdf_font, skew=16)
        draw_arrow(draw, center_x(future_server), future_server[3], center_x(rect), rect[1], line_color, width=2, head_len=10, head_w=6)

    # Portal RAN Viewer (left_group) a Grupo Aplicación
    draw_arrow(draw, center_x(left_group), left_group[3], center_x(left_group), app_group[1], line_color, width=2, head_len=10, head_w=6)

    # Portal Gestion Stock (right_group) a Grupo Aplicación
    draw_arrow(draw, center_x(right_group), right_group[3], center_x(right_group), app_group[1], line_color, width=2, head_len=10, head_w=6)

    # Grupo Aplicación a Grupo Base de Datos
    draw_arrow(draw, center_x(app_group), app_group[3], center_x(db_group), db_group[1], line_color, width=2, head_len=10, head_w=6)

    # Grupo Procesos Python (bottom_group) a Grupo Base de Datos
    draw_arrow(draw, center_x(bottom_group), bottom_group[1], center_x(db_group), db_group[3], line_color, width=2, head_len=10, head_w=6)

    if output_png_path:
        img.save(output_png_path, dpi=(300, 300))
    img.save(output_pdf_path, "PDF", resolution=300)

    return output_pdf_path, output_png_path


def build_etl(output_path):
    W, H = 1800, 1250
    img = vertical_gradient(W, H, (249, 251, 255), (235, 240, 248)).convert("RGBA")
    draw = ImageDraw.Draw(img)
    draw_title(draw, "RANViewer \u2013 Flujo ETL", "Procesamiento y carga de datos")

    limp_fill, limp_out = (230, 240, 255), (100, 130, 200)
    tran_fill, tran_out = (245, 232, 255), (150, 100, 210)
    calc_fill, calc_out = (255, 248, 220), (200, 160, 60)
    vali_fill, vali_out = (255, 235, 235), (200, 80, 80)
    log_fill,  log_out  = (240, 235, 255), (140, 100, 200)
    arr = palette["arrow"]

    sftp_r   = (600, 150, 760, 225)
    oracle_r = (820, 150, 980, 225)
    mysql_r  = (1040, 150, 1200, 225)
    draw_box(draw, sftp_r,   "SFTP (Excel)",       palette["source_fill"], palette["source_outline"], box_font)
    draw_box(draw, oracle_r, "Oracle (Remedy)",    palette["source_fill"], palette["source_outline"], box_font)
    draw_box(draw, mysql_r,  "MySQL (Hist\u00f3ricos)",  palette["source_fill"], palette["source_outline"], box_font)

    CX, x1, x2 = 900, 730, 1070
    extr_r = (x1, 295, x2, 430)
    limp_r = (x1, 465, x2, 570)
    tran_r = (x1, 605, x2, 698)
    vali_r = (x1, 733, x2, 823)
    carg_r = (x1, 858, x2, 953)

    draw_box(draw, extr_r,
             "Extracci\u00f3n de datos\n- Lectura Excel (pandas)\n- Conexi\u00f3n SFTP (paramiko)\n- Query Oracle\n- Query MySQL",
             palette["etl_fill"], palette["etl_outline"], small_font)
    draw_box(draw, limp_r,
             "Limpieza de datos\n- NaN \u2192 None\n- Formato fechas\n- Eliminaci\u00f3n duplicados\n- Validaci\u00f3n campos",
             limp_fill, limp_out, small_font)
    draw_box(draw, tran_r,
             "Transformaci\u00f3n\n- Normalizaci\u00f3n datos\n- Estructuraci\u00f3n\n- Mapeo de campos\n-C\u00e1lculo de indicadores\n",
             tran_fill, tran_out, small_font)
    # draw_box(draw, calc_r,
    #          "C\u00e1lculo de indicadores\n-Dependen del proceso\n",
    #          calc_fill, calc_out, small_font)
    draw_box(draw, vali_r,
             "Validaci\u00f3n\n- Integridad de datos\n- Reglas de negocio\n- Datos completos",
             vali_fill, vali_out, small_font)
    draw_box(draw, carg_r,
             "Carga a MySQL\n- Insert\n- Update\n- Manejo de transacciones",
             palette["db_fill"], palette["db_outline"], small_font)

    y_conv = 265
    draw_polyline_arrow(draw, [(680, sftp_r[3]),   (680,  y_conv), (CX - 50, y_conv), (CX - 50, extr_r[1])], arr)
    draw_arrow(draw, CX, oracle_r[3], CX, extr_r[1], arr)
    draw_polyline_arrow(draw, [(1120, mysql_r[3]), (1120, y_conv), (CX + 50, y_conv), (CX + 50, extr_r[1])], arr)

    for a, b in [(extr_r, limp_r), (limp_r, tran_r), (tran_r, vali_r), (vali_r, carg_r)]:
        draw_arrow(draw, CX, a[3], CX, b[1], arr)

    log_r = (1145, 330, 1430, 565)
    draw_box(draw, log_r, "Logs\n- Errores\n- Ejecuci\u00f3n\n- Tiempos", log_fill, log_out, small_font)
    log_mid_y  = (log_r[1] + log_r[3]) / 2
    extr_mid_y = (extr_r[1] + extr_r[3]) / 2

    draw_polyline_arrow(draw,
        [(extr_r[2], extr_mid_y), (log_r[0] - 22, extr_mid_y), (log_r[0] - 22, log_mid_y), (log_r[0], log_mid_y)],
        log_out, width=2, head_len=11, head_w=7)

    carg_mid_y = (carg_r[1] + carg_r[3]) / 2
    right_x = log_r[2] + 30
    draw_polyline_arrow(draw,
        [(carg_r[2], carg_mid_y), (right_x, carg_mid_y), (right_x, log_mid_y), (log_r[2], log_mid_y)],
        log_out, width=2, head_len=11, head_w=7)

    img.convert("RGB").save(output_path, dpi=(300, 300))
    return output_path



output_funcional = root / "diagrama_funcional_ranviewer.png"
output_tecnico = root / "diagrama_tecnico_ranviewer.png"
output_etl = root / "diagrama_etl_ranviewer.png"
output_pdf_replica = root / "diagrama_conexiones_ranviewer_replicado.pdf"
output_pdf_preview = root / "diagrama_conexiones_ranviewer_replicado.png"

paths = [
    build_funcional(output_funcional),
    build_tecnico(output_tecnico),
    build_etl(output_etl),
]

pdf_path, pdf_png = build_pdf_replica(output_pdf_replica, output_pdf_preview)
paths.append(pdf_path)
if pdf_png:
    paths.append(pdf_png)

for path in paths:
    print(path)
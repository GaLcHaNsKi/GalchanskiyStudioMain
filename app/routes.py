from pathlib import Path

from flask import Blueprint, Response, abort, current_app, render_template, send_file, url_for
from xml.etree.ElementTree import Element, SubElement, tostring

bp = Blueprint('main', __name__)
CANONICAL_ORIGIN = 'https://galchanskiy-studio.com'
PROJECTS = (
    {'name': 'Musical Top Bar', 'description': 'Волны и эквалайзер на верхней панели GNOME в ритме музыки и системных звуков.', 'icon': 'layers', 'theme': 'musical-top-bar'},
    {'name': 'Library', 'description': 'Каталог книг и учёт выдачи и возврата в домашней или небольшой библиотеке.', 'icon': 'book', 'theme': 'library'},
    {'name': 'Guitar Tuner', 'description': 'Гитарный тюнер для Android: настройка гитары и баса через микрофон без интернета.', 'icon': 'guitar', 'theme': 'tuner'},
    {'name': 'Печатная касса', 'description': 'Калькулятор стоимости 3D-печати для Android: пластик, время принтера и ручная работа.', 'icon': 'layers', 'theme': 'print-ledger'},
)
FEATURES = (
    'Поддержка шестиструнной гитары', 'Поддержка четырёхструнной бас-гитары',
    'Автоматическое определение струны', 'Стрелочный индикатор отклонения',
    'Работа без интернета', 'Отсутствие рекламы',
)


def apk_path():
    return Path(current_app.config['GUITAR_TUNER_APK_PATH'])


@bp.get('/')
def index():
    return render_template('index.html', projects=PROJECTS)


@bp.get('/sitemap.xml')
def sitemap():
    root = Element('urlset', xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
    for endpoint in ('main.index', 'main.guitar_tuner', 'main.print_ledger', 'main.musical_top_bar'):
        entry = SubElement(root, 'url')
        SubElement(entry, 'loc').text = CANONICAL_ORIGIN + url_for(endpoint, _external=False)
    return Response(tostring(root, encoding='utf-8', xml_declaration=True), mimetype='application/xml')


@bp.get('/robots.txt')
def robots():
    return Response(f'Sitemap: {CANONICAL_ORIGIN}/sitemap.xml\n', mimetype='text/plain')


@bp.get('/projects/guitar-tuner')
def guitar_tuner():
    path = apk_path()
    try:
        size = path.stat().st_size if path.is_file() else None
    except OSError:
        size = None
    return render_template('guitar_tuner.html', features=FEATURES, apk_size=size)


@bp.get('/downloads/guitar-tuner.apk')
def download_apk():
    # Only this configured server path is used; the request supplies no file path.
    try:
        return send_file(apk_path(), mimetype='application/vnd.android.package-archive',
                         as_attachment=True, download_name='guitar-tuner.apk',
                         conditional=True, max_age=0)
    except (FileNotFoundError, IsADirectoryError, PermissionError):
        abort(404)


@bp.get('/health')
def health():
    return {'status': 'ok'}


@bp.get('/projects/print-ledger')
def print_ledger():
    path = Path(current_app.config['PRINT_LEDGER_APK_PATH'])
    try:
        size = path.stat().st_size if path.is_file() else None
    except OSError:
        size = None
    return render_template('print_ledger.html', apk_size=size)


@bp.get('/downloads/print-ledger.apk')
def download_print_ledger():
    try:
        return send_file(Path(current_app.config['PRINT_LEDGER_APK_PATH']),
                         mimetype='application/vnd.android.package-archive',
                         as_attachment=True, download_name='print-ledger-1.0.0.apk',
                         conditional=True, max_age=0)
    except (FileNotFoundError, IsADirectoryError, PermissionError):
        abort(404)


@bp.get('/projects/musical-top-bar')
def musical_top_bar():
    path = Path(current_app.config['MUSICAL_TOP_BAR_V6_ZIP_PATH'])
    try:
        size = path.stat().st_size if path.is_file() else None
    except OSError:
        size = None
    return render_template('musical_top_bar.html', zip_size=size)


@bp.get('/downloads/musical-top-bar-4.shell-extension.zip')
def download_musical_top_bar():
    try:
        return send_file(Path(current_app.config['MUSICAL_TOP_BAR_ZIP_PATH']),
                         mimetype='application/zip', as_attachment=True,
                         download_name='musical-top-bar-4.shell-extension.zip',
                         conditional=True, max_age=0)
    except (FileNotFoundError, IsADirectoryError, PermissionError):
        abort(404)


@bp.get('/downloads/musical-top-bar-6.shell-extension.zip')
def download_musical_top_bar_v6():
    try:
        return send_file(Path(current_app.config['MUSICAL_TOP_BAR_V6_ZIP_PATH']),
                         mimetype='application/zip', as_attachment=True,
                         download_name='musical-top-bar-6.shell-extension.zip',
                         conditional=True, max_age=0)
    except (FileNotFoundError, IsADirectoryError, PermissionError):
        abort(404)


@bp.app_errorhandler(404)
def not_found(error):
    return render_template('404.html'), 404

from pathlib import Path
from html.parser import HTMLParser

from app import create_app


class Images(HTMLParser):
    def __init__(self):
        super().__init__()
        self.sources = []

    def handle_starttag(self, tag, attrs):
        if tag == 'img':
            self.sources.append(dict(attrs)['src'])


def test_musical_page_metadata_and_assets():
    client = create_app({'TESTING': True}).test_client()
    assert '/projects/musical-top-bar' in client.get('/').get_data(as_text=True)
    response = client.get('/projects/musical-top-bar')
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert '<title>Музыкальный топбар для GNOME — Musical Top Bar</title>' in html
    assert 'rel="canonical" href="https://galchanskiy-studio.com/projects/musical-top-bar"' in html
    assert 'name="description"' in html
    assert 'https://github.com/GaLcHaNsKi/MusicalTopBar' in html
    assert 'extensions.gnome.org/extension/' not in html
    parser = Images()
    parser.feed(html)
    assert len(parser.sources) == 2
    for src in parser.sources:
        assert client.get(src).status_code == 200


def test_musical_download_and_missing_archive(tmp_path):
    path = tmp_path / 'release.zip'
    client = create_app({'TESTING': True, 'MUSICAL_TOP_BAR_V6_ZIP_PATH': path}).test_client()
    url = '/downloads/musical-top-bar-6.shell-extension.zip'
    assert client.get(url).status_code == 404
    assert f'href="{url}"' not in client.get('/projects/musical-top-bar').get_data(as_text=True)
    content = b'PK' + bytes(range(256))
    path.write_bytes(content)
    assert f'href="{url}"' in client.get('/projects/musical-top-bar').get_data(as_text=True)
    response = client.get(url + '?path=/etc/passwd')
    assert response.data == content
    assert response.mimetype == 'application/zip'
    assert response.headers['Content-Disposition'] == 'attachment; filename=musical-top-bar-6.shell-extension.zip'
    partial = client.get(url, headers={'Range': 'bytes=0-9'})
    assert partial.status_code == 206
    assert partial.data == content[:10]
    assert client.head(url).content_length == len(content)


def test_old_v4_download_stays_available():
    client = create_app({'TESTING': True}).test_client()
    response = client.get('/downloads/musical-top-bar-4.shell-extension.zip')
    assert response.status_code == 200
    assert response.mimetype == 'application/zip'

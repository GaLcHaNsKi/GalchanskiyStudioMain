from xml.etree.ElementTree import fromstring

from app import create_app


def test_sitemap_contains_only_canonical_public_pages():
    client = create_app({'TESTING': True}).test_client()
    response = client.get('/sitemap.xml', base_url='http://untrusted.example')
    assert response.status_code == 200
    assert response.mimetype == 'application/xml'
    root = fromstring(response.data)
    namespace = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
    urls = [entry.text for entry in root.findall(f'{namespace}url/{namespace}loc')]
    assert urls == [
        'https://galchanskiy-studio.com/',
        'https://galchanskiy-studio.com/projects/guitar-tuner',
        'https://galchanskiy-studio.com/projects/print-ledger',
        'https://galchanskiy-studio.com/projects/musical-top-bar',
    ]
    for url in urls:
        assert client.get(url).status_code == 200


def test_robots_advertises_canonical_sitemap():
    client = create_app({'TESTING': True}).test_client()
    response = client.get('/robots.txt')
    assert response.status_code == 200
    assert response.mimetype == 'text/plain'
    assert response.get_data(as_text=True) == 'Sitemap: https://galchanskiy-studio.com/sitemap.xml\n'

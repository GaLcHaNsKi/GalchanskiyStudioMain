from pathlib import Path

import pytest

from app import create_app


@pytest.fixture
def client(tmp_path):
    app = create_app({'TESTING': True, 'PRINT_LEDGER_APK_PATH': tmp_path / 'print.apk'})
    return app.test_client()


def test_print_ledger_page_and_missing_download(client):
    assert '/projects/print-ledger' in client.get('/').get_data(as_text=True)
    response = client.get('/projects/print-ledger')
    assert response.status_code == 200
    assert 'Печатная касса' in response.get_data(as_text=True)
    assert 'Скоро будет доступно' in response.get_data(as_text=True)
    assert client.get('/downloads/print-ledger.apk').status_code == 404


def test_print_ledger_download(client):
    data = b'PK' + bytes(range(256))
    Path(client.application.config['PRINT_LEDGER_APK_PATH']).write_bytes(data)
    assert 'href="/downloads/print-ledger.apk"' in client.get('/projects/print-ledger').get_data(as_text=True)
    response = client.get('/downloads/print-ledger.apk?path=/etc/passwd')
    assert response.data == data
    assert response.mimetype == 'application/vnd.android.package-archive'
    assert response.headers['Content-Disposition'] == 'attachment; filename=print-ledger-1.0.0.apk'
    partial = client.get('/downloads/print-ledger.apk', headers={'Range': 'bytes=0-9'})
    assert partial.status_code == 206
    assert partial.data == data[:10]
    assert client.head('/downloads/print-ledger.apk').content_length == len(data)

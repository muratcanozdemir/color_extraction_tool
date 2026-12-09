import pytest
from fastapi.testclient import TestClient

from color_extraction_tool import api, worker
from color_extraction_tool.storage import Storage, get_storage


class MemoryStorage(Storage):
    def __init__(self):
        self.objects = {}

    def get(self, key):
        return self.objects.get(key)

    def put(self, key, data, content_type):
        self.objects[key] = (data, content_type)


@pytest.fixture
def queued(monkeypatch):
    """Tasks the API enqueued, to be run by the test in place of a worker."""
    tasks = []
    monkeypatch.setattr(api.process_image, "delay", lambda *args: tasks.append(args))
    return tasks


@pytest.fixture
def client(monkeypatch, queued):
    storage = MemoryStorage()
    monkeypatch.setattr(worker, "get_storage", lambda: storage)
    api.app.dependency_overrides[get_storage] = lambda: storage
    yield TestClient(api.app)
    api.app.dependency_overrides.clear()


def upload(client, data, **kwargs):
    return client.post("/extract", files={"file": ("x", data)}, data={"n_colors": "2"}, **kwargs)


def test_upload_process_and_view(client, queued, two_color_png):
    response = upload(client, two_color_png)
    assert response.status_code == 202
    body = response.json()
    assert client.get(body["result_url"]).json() == {"status": "pending"}

    worker.process_image(*queued.pop())

    result = client.get(body["result_url"]).json()
    assert [c["hex"] for c in result["colors"]] == ["#FF0000", "#0000FF"]
    assert "#FF0000" in client.get(body["page_url"]).text
    asset = client.get(f"/assets/{body['image_id']}")
    assert asset.content == two_color_png
    assert asset.headers["content-type"] == "image/png"

    upload(client, two_color_png)
    assert queued == []  # served from the stored result


def test_browser_is_redirected_to_the_result_page(client, two_color_png):
    response = upload(
        client, two_color_png, headers={"accept": "text/html"}, follow_redirects=False
    )
    assert response.status_code == 303
    assert response.headers["location"].startswith("/results/")


def test_broken_image_is_reported_as_failed(client, queued):
    body = upload(client, b"\x89PNG\r\n\x1a\nbroken").json()
    worker.process_image(*queued.pop())
    assert client.get(body["result_url"]).json()["status"] == "failed"


def test_rejects_other_files(client, queued):
    assert upload(client, b"<svg onload=alert(1)>").status_code == 415
    assert queued == []


def test_rejects_large_uploads(client, two_color_png):
    api.app.dependency_overrides[api.get_max_upload_bytes] = lambda: 10
    assert upload(client, two_color_png).status_code == 413


@pytest.mark.parametrize("path", ["/assets/{}", "/api/results/{}/3", "/results/{}/3"])
def test_unknown_image_is_404(client, path):
    assert client.get(path.format("0" * 64)).status_code == 404

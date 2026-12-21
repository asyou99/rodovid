"""Sheets of one column, and the pages of a Commons file (without the network)."""
import io
import json
import urllib.error

import pytest

import commons_pages as cp
from conftest import run

Image = pytest.importorskip("PIL.Image")


@pytest.fixture()
def scans(tmp_path):
    d = tmp_path / "скани"
    d.mkdir()
    for n in (3, 4, 5, 7):
        im = Image.new("L", (400, 600), 230)
        im.paste(10 * n, (50, 100, 200, 500))
        im.save(d / f"справа-11-стор-{n:04d}.jpg")
    return d


def test_sheets_and_gaps(scans, tmp_path):
    out = tmp_path / "стрічки"
    p = run("column_strips.py", "sheets", scans, "--box", "0.1,0.2,0.5,0.8", "--out", out, "--per-sheet", "3")
    assert p.returncode == 0, p.err
    assert sorted(f.name for f in out.iterdir()) == ["стрічка-0003-0005.jpg", "стрічка-0007-0007.jpg"]
    assert "3–5, 7" in p.out and "Немає файлів для номерів: 6" in p.out
    with Image.open(out / "стрічка-0003-0005.jpg") as im:
        assert im.size[0] == 4 * 432 + 12
        assert im.getpixel((12 + 210, 12 + 34 + 200)) < 60          # inside the first strip


def test_grid_and_half(scans, tmp_path):
    p = run("column_strips.py", "grid", scans / "справа-11-стор-0003.jpg", "--out", tmp_path / "сітка.jpg", "--half", "left")
    assert p.returncode == 0
    with Image.open(tmp_path / "сітка.jpg") as im:
        assert im.size == (200, 600)


def test_bad_input_of_the_sheets(scans, tmp_path):
    for box in ("0.5,0,0.2,1", "1,2,3", "а,б,в,г", "0,0,1.2,1"):
        assert run("column_strips.py", "sheets", scans, "--box", box, "--out", tmp_path / "x").returncode == 2
    (scans / "копія-3.jpg").write_bytes((scans / "справа-11-стор-0003.jpg").read_bytes())
    p = run("column_strips.py", "sheets", scans, "--box", "0,0,1,1", "--out", tmp_path / "x")
    assert p.returncode == 2 and "Той самий номер" in p.err


def test_a_broken_scan_is_named(scans, tmp_path):
    (scans / "стор-0009.jpg").write_bytes(b"not a picture")
    p = run("column_strips.py", "sheets", scans, "--box", "0,0,1,1", "--out", tmp_path / "x")
    assert p.returncode == 1 and "стор-0009.jpg" in p.out


# ------------------------------------------------------------------ Commons
class Answer(io.BytesIO):
    def __init__(self, body, kind):
        super().__init__(body)
        self.headers = {"Content-Type": kind}


class Site:
    """Commons as the script sees it; `refuse` pages answer 429."""

    def __init__(self, pages=10, refuse=()):
        self.pages, self.refuse, self.asked, self.waits = pages, set(refuse), [], []

    def open(self, request, timeout=None):
        url = request.full_url
        self.asked.append(url)
        assert url.startswith("https://commons.wikimedia.org/w/")
        if "/api.php" in url:
            info = {"pagecount": self.pages, "size": 5_000_000, "mime": "application/pdf",
                    "descriptionurl": "https://commons.wikimedia.org/wiki/File:X.pdf",
                    "extmetadata": {"LicenseShortName": {"value": "Public domain"}, "Credit": {"value": "<b>ДАПО</b>"}}}
            return Answer(json.dumps({"query": {"pages": [{"title": "File:X.pdf", "imageinfo": [info]}]}}).encode(),
                          "application/json")
        page = int(url.rsplit("p=", 1)[1])
        if page in self.refuse:
            raise urllib.error.HTTPError(url, 429, "Too Many Requests", {"Retry-After": "7"}, None)
        return Answer(b"picture %d" % page, "image/jpeg")


@pytest.fixture()
def site(monkeypatch):
    s = Site()
    monkeypatch.setattr(cp, "OPENER", s)
    monkeypatch.setattr(cp.time, "sleep", s.waits.append)
    return s


def test_pages_are_saved_once(site, tmp_path, capsys):
    out = tmp_path / "скани"
    assert cp.main(["get", "File:X.pdf", "--pages", "2-4", "--out", str(out)]) == 0
    assert sorted(f.name for f in out.iterdir()) == ["джерело.txt", "стор-0002.jpg", "стор-0003.jpg", "стор-0004.jpg"]
    note = (out / "джерело.txt").read_text(encoding="utf-8")
    assert note.startswith("X.pdf\n") and "Public domain" in note and "ДАПО" in note
    assert len(site.asked) == 4 and site.waits == [2.0, 2.0]
    assert cp.main(["get", "X.pdf", "--pages", "3-5", "--out", str(out)]) == 0
    assert len(site.asked) == 6                     # the description again and page 5 only
    assert "уже були: 2" in capsys.readouterr().out


def test_a_refusal_waits_and_then_stops(site, tmp_path, capsys):
    site.refuse = {4}
    assert cp.main(["get", "X.pdf", "--pages", "3-6", "--out", str(tmp_path / "с")]) == 1
    assert "Зупинено на сторінці 4" in capsys.readouterr().err
    assert [w for w in site.waits if w >= 7] == [7, 10]
    assert sum("p=4" in u for u in site.asked) == cp.TRIES and not any("p=5" in u for u in site.asked)


def test_limits_of_one_run(site, tmp_path):
    site.pages = 500
    for pages in ("0-3", "490-501", "5-2", "x", "1-61"):
        with pytest.raises(SystemExit):
            cp.main(["get", "X.pdf", "--pages", pages, "--out", str(tmp_path / "с")])


def test_another_file_does_not_mix_in(site, tmp_path):
    out = tmp_path / "с"
    out.mkdir()
    (out / "джерело.txt").write_text("Інша справа.pdf\n", encoding="utf-8")
    with pytest.raises(SystemExit):
        cp.main(["get", "X.pdf", "--pages", "1", "--out", str(out)])
    assert not (out / "стор-0001.jpg").exists()


def test_only_wikimedia_addresses():
    assert cp.file_name("https://commons.wikimedia.org/wiki/File:%D0%94_1.pdf") == "Д 1.pdf"
    for bad in ("https://example.org/wiki/File:X.pdf", "a|b.pdf", ""):
        with pytest.raises(SystemExit):
            cp.file_name(bad)
    h = cp.SameSite()
    req = cp.urllib.request.Request("https://commons.wikimedia.org/w/thumb.php")
    assert h.redirect_request(req, None, 302, "", {}, "https://thumb.wikimedia.org/x.jpg")
    for bad in ("https://example.org/x.jpg", "http://thumb.wikimedia.org/x.jpg", "https://evilwikimedia.org/x"):
        with pytest.raises(urllib.error.HTTPError):
            h.redirect_request(req, None, 302, "", {}, bad)

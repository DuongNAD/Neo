import pytest

from neo_timeline import webcheck


def page(raw):
    """Trang như `page_text` trả về, không cần mạng."""
    return webcheck.plain(webcheck.re.sub(r"<[^>]+>", " ", raw))


@pytest.mark.parametrize(
    ("raw", "quote"),
    [
        ("<p>Giá vé người lớn: <b>60.000đ</b>.</p>", "Giá vé người lớn: 60.000đ."),
        ("<p>Giá vé (<i>người lớn</i>) là 60.000đ</p>", "Giá vé (người lớn) là 60.000đ"),
        ("<td>Người lớn</td><td>60.000đ/vé</td>", "Người lớn 60.000đ/vé"),
    ],
)
def test_a_real_quote_is_not_refused_because_of_tags_inside_it(raw, quote):
    assert webcheck.quoted(quote, page(raw))


def test_a_made_up_or_too_short_quote_is_still_refused_and_the_place_is_right():
    text = page("<p>Mở cửa cả tuần. Giá vé: <b>60.000đ</b>.</p>")
    assert not webcheck.quoted("Giá vé: 80.000đ.", text) and not webcheck.quoted("60.000đ", text) and not webcheck.quoted("Giá vé: 60.000đ.", None)
    assert text[webcheck.locate("Giá vé: 60.000đ.", text):].startswith("giá vé") and webcheck.locate("xe đạp", text) == -1


@pytest.mark.parametrize("typed", ["blog.vn", " Blog.VN ", "www.blog.vn", "https://www.blog.vn/bai-goc?x=1", "http://blog.vn:8080/a"])
def test_a_ban_typed_in_any_form_names_the_same_site(typed):
    assert webcheck.domain(typed) == "blog.vn"


@pytest.mark.parametrize("typed", ["", "blog", "https://", "blog vn", "bài viết của blog.vn"])
def test_a_ban_that_names_no_site_is_refused(typed):
    with pytest.raises(ValueError, match="không phải tên miền"):
        webcheck.domain(typed)

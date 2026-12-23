"""Generate an unstyled EPUB for physical device checks without embedded fonts."""

from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

CONTAINER = """<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
<rootfiles><rootfile full-path="book.opf" media-type="application/oebps-package+xml"/></rootfiles>
</container>"""
PACKAGE = """<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="id">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
<dc:identifier id="id">urn:uuid:1380543b-8cc6-46ba-b39f-13c7a82b05a2</dc:identifier>
<dc:title>字重試閱 · Reading specimen</dc:title><dc:language>zh-TW</dc:language>
<meta property="dcterms:modified">2026-12-22T00:00:00Z</meta></metadata>
<manifest><item id="nav" href="nav.xhtml" properties="nav" media-type="application/xhtml+xml"/>
<item id="zh" href="zh.xhtml" media-type="application/xhtml+xml"/>
<item id="en" href="en.xhtml" media-type="application/xhtml+xml"/></manifest>
<spine><itemref idref="zh"/><itemref idref="en"/></spine></package>"""
PAGE = """<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="{}">
<head><title>{}</title></head><body>{}</body></html>"""
NAV = """<nav epub:type="toc"><ol><li><a href="zh.xhtml">繁體中文</a></li>
<li><a href="en.xhtml">English</a></li></ol></nav>"""
ZH = """<p>臺灣的清晨，雨水沿著屋簷落下。巷口的書店剛開門，窗邊擺著一張木椅，椅上攤開一本書。</p>
<p>「你讀到哪裡了？」她問。<strong>我指向頁角的記號。</strong>風吹過去，薄薄的書頁翻了兩頁，落在一幅山林的插畫上。</p>
<p>灣鬱豔鸞驪麤龘癴。日曰田目，未末土士；一二三，十百千。<em>斜體試閱</em>，<strong><em>粗斜體試閱</em></strong>。</p>"""
EN = """<p>At first light, the bookshop opens onto a quiet street. A folded map marks the passage where the river meets the bay.</p>
<p>Regular AV To fi fl. <strong>Bold AV To fi fl.</strong> <em>Italic AV To fi fl.</em> <strong><em>Bold italic AV To fi fl.</em></strong></p>
<p>Office, affinity, waffle. Café, naïve, Noël, Ångström. Á ë. 0123456789. Il1 O0 rn m.</p>"""


def main():
    path = Path("reports/reading.epub")
    path.parent.mkdir(exist_ok=True)
    with ZipFile(path, "w", compression=ZIP_DEFLATED) as book:
        book.writestr("mimetype", "application/epub+zip", compress_type=ZIP_STORED)
        book.writestr("META-INF/container.xml", CONTAINER)
        book.writestr("book.opf", PACKAGE)
        for key, lang, title, body in [
            ("nav", "zh-TW", "目錄", NAV),
            ("zh", "zh-TW", "繁體中文", ZH * 5),
            ("en", "en", "English", EN * 5),
        ]:
            book.writestr(key + ".xhtml", PAGE.format(lang, title, body))
    with ZipFile(path) as book:
        assert book.testzip() is None
        for name in book.namelist()[1:]:
            ElementTree.fromstring(book.read(name))


if __name__ == "__main__":
    main()

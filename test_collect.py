import unittest
from collect import parse, canon, published
class CollectorTests(unittest.TestCase):
    def test_rss(self):
        raw=b'<rss><channel><item><title>Test</title><link>https://example.org/p?utm_source=x</link><pubDate>Sun, 29 Nov 2026 08:00:00 GMT</pubDate></item></channel></rss>'
        self.assertEqual(list(parse(raw,"https://example.org/feed")), [("Test","https://example.org/p","2026-11-29T08:00:00+00:00")])
    def test_atom(self):
        raw=b'<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>Test</title><link href="/p"/><published>2026-11-29T08:00:00Z</published></entry></feed>'
        self.assertEqual(list(parse(raw,"https://example.org/feed"))[0][1],"https://example.org/p")
    def test_dtd(self):
        with self.assertRaises(ValueError):
            list(parse(b'<!DOCTYPE x><rss/>',"https://example.org"))
    def test_date(self):
        self.assertEqual(published("bad"),"")
        self.assertEqual(canon("javascript:alert(1)"),"")
if __name__=="__main__": unittest.main()

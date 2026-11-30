"""Unit test logika murni. Jalankan: python -m unittest discover -s tests -v  (atau pytest)."""
import io
import unittest
from datetime import date, timedelta

from PIL import Image

from utils import helpers, validators

TODAY = date(2026, 12, 1)


def make_png(size=(3000, 2000)):
    buf = io.BytesIO()
    Image.new("RGB", size, (200, 30, 30)).save(buf, "PNG")
    return buf.getvalue()


class ValidatorTests(unittest.TestCase):
    def ok_listing(self, **kw):
        base = dict(title="Kipas", description="Bagus", category_id=1, condition="GOOD",
                    listing_type="SALE", sale_price=10000, rent_price=None, contact="wa 08")
        base.update(kw)
        return validators.validate_listing(**base)

    def test_valid_listing(self):
        self.assertEqual(self.ok_listing(), [])

    def test_required_fields(self):
        self.assertTrue(self.ok_listing(title="  "))
        self.assertTrue(self.ok_listing(description=""))
        self.assertTrue(self.ok_listing(category_id=None))
        self.assertTrue(self.ok_listing(contact=""))

    def test_price_rules(self):
        self.assertTrue(self.ok_listing(sale_price=-5))
        self.assertTrue(self.ok_listing(sale_price=0))
        self.assertTrue(self.ok_listing(listing_type="BOTH", sale_price=1000, rent_price=0))
        self.assertEqual(self.ok_listing(listing_type="LEND", sale_price=None), [])

    def test_invalid_type_and_condition(self):
        self.assertTrue(self.ok_listing(listing_type="GIFT"))
        self.assertTrue(self.ok_listing(condition="BROKEN"))

    def test_photo(self):
        self.assertEqual(validators.validate_photo("a.JPG", 1000), [])
        self.assertTrue(validators.validate_photo("a.gif", 1000))
        self.assertTrue(validators.validate_photo("a.png", 4 * 1024 * 1024))
        self.assertTrue(validators.validate_photo("noext", 10))

    def test_register(self):
        self.assertEqual(validators.validate_register("a@b.co", "12345678", "Ani"), [])
        self.assertTrue(validators.validate_register("bad", "12345678", "Ani"))
        self.assertTrue(validators.validate_register("a@b.co", "123", "Ani"))
        self.assertTrue(validators.validate_register("a@b.co", "12345678", " "))

    def test_request(self):
        v = validators.validate_request
        self.assertEqual(v("BUY", None, None, "wa", TODAY), [])
        self.assertTrue(v("BUY", None, None, "", TODAY))
        self.assertEqual(v("RENT", TODAY, TODAY + timedelta(days=2), "wa", TODAY), [])
        self.assertTrue(v("RENT", TODAY, TODAY - timedelta(days=1), "wa", TODAY))
        self.assertTrue(v("BORROW", TODAY - timedelta(days=1), TODAY, "wa", TODAY))
        self.assertTrue(v("BORROW", None, None, "wa", TODAY))
        self.assertTrue(v("STEAL", None, None, "wa", TODAY))


class HelperTests(unittest.TestCase):
    def test_rupiah(self):
        self.assertEqual(helpers.rupiah(1250000), "Rp1.250.000")
        self.assertEqual(helpers.rupiah(None), "Rp0")

    def test_price_label(self):
        self.assertEqual(helpers.price_label({"listing_type": "RENT", "rent_price_per_day": 3000}), "Rp3.000/hari")
        self.assertIn("Gratis", helpers.price_label({"listing_type": "LEND"}))

    def test_borrow_status(self):
        e = helpers.effective_borrow_status
        self.assertEqual(e({"due_date": "2026-12-05"}, TODAY), "ONGOING")
        self.assertEqual(e({"due_date": "2026-12-01"}, TODAY), "ONGOING")  # jatuh tempo hari ini belum terlambat
        self.assertEqual(e({"due_date": "2026-11-30"}, TODAY), "OVERDUE")
        self.assertEqual(e({"due_date": "2026-11-01", "returned_at": "2026-11-02"}, TODAY), "RETURNED")
        self.assertEqual(helpers.days_left("2026-12-04", TODAY), 3)

    def test_html_escape(self):
        self.assertNotIn("<script>", helpers.safe_html("<script>alert(1)</script>"))

    def test_process_image(self):
        out = helpers.process_image(make_png())
        img = Image.open(io.BytesIO(out))
        self.assertEqual(img.format, "JPEG")
        self.assertLessEqual(max(img.size), 1200)
        with self.assertRaises(Exception):
            helpers.process_image(b"bukan gambar")


if __name__ == "__main__":
    unittest.main()

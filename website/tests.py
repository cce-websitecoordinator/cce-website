from pathlib import Path
from unittest.mock import MagicMock, patch

from django.conf import settings
from django.test import RequestFactory, SimpleTestCase
from django.urls import reverse
from django.utils.html import escape

from website.views import (
    CEAT_BRANCHES,
    CEAT_EXTRA_MODEL_PAPERS,
    CEAT_OVERVIEWS,
    _build_ceat_tabs,
    admission_page,
)


class AdmissionCeatStaticAssetsTests(SimpleTestCase):
    def test_all_ceat_pdfs_exist_and_have_pdf_header(self):
        static_root = Path(settings.BASE_DIR) / "static"
        all_paths = [doc["pdf_path"] for doc in CEAT_OVERVIEWS]
        expected_counts = {
            "model-paper": len(CEAT_BRANCHES) + len(CEAT_EXTRA_MODEL_PAPERS),
            "syllabus": len(CEAT_BRANCHES),
        }
        for tab in _build_ceat_tabs():
            self.assertEqual(len(tab["items"]), expected_counts[tab["id"]])
            all_paths.extend(item["pdf_path"] for item in tab["items"])

        self.assertEqual(len(all_paths), 23)
        for rel_path in all_paths:
            full_path = static_root / rel_path
            self.assertTrue(full_path.is_file(), f"Missing PDF: {full_path}")
            raw = full_path.read_bytes()
            self.assertTrue(raw.startswith(b"%PDF-"), f"Invalid PDF header: {full_path}")
            self.assertGreater(len(raw), 1024, f"Unexpectedly small PDF: {full_path}")

        ceat_dir_pdfs = sorted(
            f"pdfs/ceat/{p.name}" for p in (static_root / "pdfs" / "ceat").glob("*.pdf")
        )
        self.assertEqual(ceat_dir_pdfs, sorted(all_paths))


class AdmissionPageTests(SimpleTestCase):
    def test_admission_page_renders_ceat_tabs_and_all_pdf_links(self):
        self.assertEqual(reverse("admission"), "/admission")
        request = RequestFactory().get("/admission")

        mock_qs = MagicMock()
        mock_qs.filter.return_value.first.return_value = None
        with patch("website.views.Hero_Image") as mock_hero_image:
            mock_hero_image.objects.all.return_value = mock_qs
            response = admission_page(request)

        self.assertEqual(response.status_code, 200)
        html = response.content.decode("utf-8")

        self.assertIn('id="ceat-tab-btn-model-paper"', html)
        self.assertIn('id="ceat-tab-btn-syllabus"', html)
        self.assertIn('id="ceat-tab-panel-model-paper"', html)
        self.assertIn('id="ceat-tab-panel-syllabus"', html)

        for doc in CEAT_OVERVIEWS:
            self.assertIn(f"/static/{doc['pdf_path']}", html)
            self.assertIn(doc["label"], html)

        for tab in _build_ceat_tabs():
            for item in tab["items"]:
                self.assertIn(f"/static/{item['pdf_path']}", html)
                self.assertIn(item["code"], html)
                self.assertIn(escape(item["name"]), html)

import unittest
from crawler.services.fingerprint import generate_fingerprint


class TestFingerprint(unittest.TestCase):
    def setUp(self):
        self.site_id = "siteA"
        self.project_name = "项目名称"
        self.publish_date = "2024-12-01"
        self.announcement_type = "招标公告"
        self.url_a = "https://xx.gov.cn/notice/123.html?utm=1"
        self.url_b = "https://xx.gov.cn/notice/123.html?foo=bar#frag"

    def test_same_input_same_fingerprint(self):
        f1 = generate_fingerprint(
            self.site_id,
            self.project_name,
            self.publish_date,
            self.announcement_type,
            self.url_a,
        )
        f2 = generate_fingerprint(
            self.site_id,
            self.project_name,
            self.publish_date,
            self.announcement_type,
            self.url_a,
        )
        self.assertEqual(f1, f2)

    def test_project_name_whitespace_normalization(self):
        pn1 = "项 目\t名\n称"
        pn2 = "项目名称"
        f1 = generate_fingerprint(
            self.site_id, pn1, self.publish_date, self.announcement_type, self.url_a
        )
        f2 = generate_fingerprint(
            self.site_id, pn2, self.publish_date, self.announcement_type, self.url_a
        )
        self.assertEqual(f1, f2)

    def test_url_query_does_not_affect(self):
        f1 = generate_fingerprint(
            self.site_id,
            self.project_name,
            self.publish_date,
            self.announcement_type,
            self.url_a,
        )
        f2 = generate_fingerprint(
            self.site_id,
            self.project_name,
            self.publish_date,
            self.announcement_type,
            self.url_b,
        )
        self.assertEqual(f1, f2)

    def test_empty_fields_raise_value_error(self):
        with self.assertRaises(ValueError):
            generate_fingerprint(
                "", self.project_name, self.publish_date, self.announcement_type, self.url_a
            )
        with self.assertRaises(ValueError):
            generate_fingerprint(
                self.site_id, "", self.publish_date, self.announcement_type, self.url_a
            )
        with self.assertRaises(ValueError):
            generate_fingerprint(
                self.site_id, self.project_name, "", self.announcement_type, self.url_a
            )
        with self.assertRaises(ValueError):
            generate_fingerprint(
                self.site_id, self.project_name, self.publish_date, "", self.url_a
            )
        with self.assertRaises(ValueError):
            generate_fingerprint(
                self.site_id, self.project_name, self.publish_date, self.announcement_type, ""
            )


if __name__ == "__main__":
    unittest.main()


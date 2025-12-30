import unittest
from crawler.storage.doris_writer import write_announcement


class TestDorisWriter(unittest.TestCase):
    def valid_record(self):
        return {
            "id": "1",
            "site_id": "siteA",
            "announcement_type": "招标公告",
            "project_name": "项目名称",
            "publish_date": "2024-12-01",
            "fingerprint": "fp123",
            "parser_version": "v1",
            "create_time": "2024-12-01T00:00:00Z",
        }

    def test_valid_record_no_exception(self):
        r = self.valid_record()
        self.assertIsNone(write_announcement(r))

    def test_missing_any_field_raises_value_error(self):
        fields = list(self.valid_record().keys())
        for miss in fields:
            r = self.valid_record()
            r.pop(miss)
            with self.assertRaises(ValueError):
                write_announcement(r)
        for miss in fields:
            r = self.valid_record()
            r[miss] = ""
            with self.assertRaises(ValueError):
                write_announcement(r)
        for miss in fields:
            r = self.valid_record()
            r[miss] = None
            with self.assertRaises(ValueError):
                write_announcement(r)

    def test_record_not_dict_raises_value_error(self):
        with self.assertRaises(ValueError):
            write_announcement("not a dict")
        with self.assertRaises(ValueError):
            write_announcement(["list"])
        with self.assertRaises(ValueError):
            write_announcement(123)


if __name__ == "__main__":
    unittest.main()


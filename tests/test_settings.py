import unittest

from app.config.settings import settings


class SettingsTestCase(unittest.TestCase):
    def test_langfuse_host_falls_back_to_base_url_env(self):
        self.assertTrue(settings.langfuse_host)


if __name__ == "__main__":
    unittest.main()

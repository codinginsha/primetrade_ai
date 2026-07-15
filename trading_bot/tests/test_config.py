import os
import sys
import tempfile
import unittest
from pathlib import Path


class ConfigLoadingTests(unittest.TestCase):
    def test_validate_uses_dotenv_values_over_existing_env(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            env_file = Path(tmpdir) / ".env"
            env_file.write_text("API_KEY=test_key\nAPI_SECRET=test_secret\n", encoding="utf-8")

            old_cwd = os.getcwd()
            old_api_key = os.environ.get("API_KEY")
            old_api_secret = os.environ.get("API_SECRET")

            try:
                os.chdir(tmpdir)
                os.environ["API_KEY"] = "your_api_key_here"
                os.environ["API_SECRET"] = "your_api_secret_here"

                sys.modules.pop("bot.config", None)
                sys.modules.pop("bot.utils", None)

                import bot.config as config_module

                config_module.Config.validate()

                self.assertEqual(config_module.Config.API_KEY, "test_key")
                self.assertEqual(config_module.Config.API_SECRET, "test_secret")
            finally:
                os.chdir(old_cwd)
                if old_api_key is None:
                    os.environ.pop("API_KEY", None)
                else:
                    os.environ["API_KEY"] = old_api_key

                if old_api_secret is None:
                    os.environ.pop("API_SECRET", None)
                else:
                    os.environ["API_SECRET"] = old_api_secret

    def test_validate_strips_wrapping_quotes_and_whitespace(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            env_file = Path(tmpdir) / ".env"
            env_file.write_text("API_KEY=\"trimmed_key\"\nAPI_SECRET='trimmed_secret'\n", encoding="utf-8")

            old_cwd = os.getcwd()
            old_api_key = os.environ.get("API_KEY")
            old_api_secret = os.environ.get("API_SECRET")

            try:
                os.chdir(tmpdir)

                sys.modules.pop("bot.config", None)
                sys.modules.pop("bot.utils", None)

                import bot.config as config_module

                config_module.Config.validate()

                self.assertEqual(config_module.Config.API_KEY, "trimmed_key")
                self.assertEqual(config_module.Config.API_SECRET, "trimmed_secret")
            finally:
                os.chdir(old_cwd)
                if old_api_key is None:
                    os.environ.pop("API_KEY", None)
                else:
                    os.environ["API_KEY"] = old_api_key

                if old_api_secret is None:
                    os.environ.pop("API_SECRET", None)
                else:
                    os.environ["API_SECRET"] = old_api_secret


if __name__ == "__main__":
    unittest.main()

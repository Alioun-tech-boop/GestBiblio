
import unittest
from unittest.mock import patch

import main


class TestMenuPrincipal(unittest.TestCase):

    @patch("builtins.input", side_effect=["0"])
    def test_quitter_application(self, mock_input):
        with patch("builtins.print") as mock_print:
            main.main()

        mock_print.assert_called()

    @patch("builtins.input", side_effect=["choix_invalide", "0"])
    def test_choix_invalide(self, mock_input):
        with patch("builtins.print") as mock_print:
            main.main()

        messages = [
            str(call) for call in mock_print.call_args_list
        ]
        self.assertTrue(
            any("Choix invalide" in message for message in messages)
        )


if __name__ == "__main__":
    unittest.main()

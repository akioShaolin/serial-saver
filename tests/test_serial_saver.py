import contextlib
import datetime
import io
from pathlib import Path
import sys
import tempfile
import threading
from types import SimpleNamespace
import unittest
from collections import deque
from unittest.mock import patch

import serial_saver as app


class SerialSaverTests(unittest.TestCase):
    def test_port_selection(self):
        ports = [SimpleNamespace(device="COM9", description="Porta de teste")]
        with patch.object(app, "list_ports", return_value=ports):
            with patch("builtins.input", side_effect=["-1", "2", "0"]):
                self.assertEqual(app.choose_port_interactive(), "COM9")
            with patch("builtins.input", return_value="q"):
                self.assertIsNone(app.choose_port_interactive())
        with patch.object(app, "list_ports", return_value=[]):
            self.assertIsNone(app.choose_port_interactive())

    def test_help_and_timestamp(self):
        with (
            patch.object(sys, "argv", ["serial_saver.py", "--help"]),
            contextlib.redirect_stdout(io.StringIO()) as output,
        ):
            with self.assertRaises(SystemExit) as raised:
                app.main()
        self.assertEqual(raised.exception.code, 0)
        self.assertIn("115200", output.getvalue())
        self.assertIn("0.1", output.getvalue())
        fixed = datetime.datetime(2025, 10, 10, 9, 30, 12)
        with patch.object(app.datetime, "datetime", wraps=app.datetime.datetime) as clock:
            clock.now.return_value = fixed
            self.assertEqual(app.timestamp_filename(), "data_20251010_093012.txt")

    def test_reader_both_paths_and_invalid_utf8(self):
        stop = threading.Event()
        buffer = deque()
        device = SimpleNamespace(in_waiting=2, is_open=True, close=lambda: None)

        def read(size):
            if size == 2:
                device.in_waiting = 0
                return b"A\xff"
            self.assertEqual(size, 1)
            stop.set()
            return b"!"

        device.read = read
        with patch.object(app.time, "sleep"):
            app.SerialReader(device, buffer, stop, threading.Lock()).run()
        self.assertEqual(list(buffer), ["A�", "!"])

    def test_commands_preserve_data_arriving_during_save(self):
        state = {}

        class Reader:
            def __init__(self, device, buffer, stop, lock):
                state.update(buffer=buffer, lock=lock, stop=stop)

            def start(self):
                state["buffer"].append("bancada: início\n")

            def join(self, timeout):
                state["joined"] = state["stop"].is_set()

            def is_alive(self):
                return False

        original_open = open

        def write_with_concurrent_input(name, *args, **kwargs):
            if str(name).endswith("primeiro.txt"):
                with state["lock"]:
                    state["buffer"].append("chegou durante save\n")
            return original_open(name, *args, **kwargs)

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            first, second = root / "primeiro.txt", root / "segundo.txt"
            commands = iter(["show", f"save {root / 'ausente' / 'falha.txt'}", f"save {first}", "show",
                             f"save {second}", "clear", "show", "exit"])

            def input_with_concurrent_data(_prompt):
                cmd = next(commands)
                if cmd == "clear":
                    with state["lock"]:
                        state["buffer"].append("texto que deve sumir")
                return cmd

            with (
                patch.object(sys, "argv", ["serial_saver.py", "COM9"]),
                patch.object(app.serial, "Serial") as device,
                patch.object(app, "SerialReader", Reader),
                patch("builtins.input", side_effect=input_with_concurrent_data),
                patch("builtins.open", side_effect=write_with_concurrent_input),
                contextlib.redirect_stdout(io.StringIO()) as output,
            ):
                app.main()
            device.assert_called_once_with(port="COM9", baudrate=115200, timeout=0.1)
            self.assertEqual(first.read_bytes(), "bancada: início\n".encode())
            self.assertEqual(second.read_bytes(), b"chegou durante save\n")
            self.assertIn("Erro ao salvar", output.getvalue())
            self.assertIn("bancada: início", output.getvalue())
            self.assertIn("[buffer vazio]", output.getvalue())
            self.assertNotIn("texto que deve sumir", output.getvalue())
            self.assertTrue(state["joined"])


if __name__ == "__main__":
    unittest.main()

"""Offline checks: every notebook runs, the tool loops work, and strict tools reach Claude."""

import asyncio
import contextlib
import io
import json
import os
import sys
import unittest
import warnings
from pathlib import Path
from unittest import mock

import nbformat
from litellm.llms.custom_httpx.http_handler import HTTPHandler
from nbclient import NotebookClient
from nbformat.v4 import new_code_cell

ROOT = Path(__file__).resolve().parents[1]
TESTS = ROOT / "tests"
sys.path[:0] = [str(ROOT), str(TESTS)]

import llm  # noqa: E402

import claude_strict  # noqa: E402, F401
import fake_llm  # noqa: E402
import mcp_agent  # noqa: E402

FAKE_SETUP = f"""import sys
sys.path[:0] = [{str(ROOT)!r}, {str(TESTS)!r}]
import fake_llm
fake_llm.install()"""


class Notebooks(unittest.TestCase):
    def test_every_notebook_runs_with_a_fake_model(self):
        books = sorted(ROOT.glob("*.ipynb"))
        self.assertEqual(len(books), 6)
        for path in books:
            with self.subTest(path.name):
                book = nbformat.read(path, as_version=4)
                nbformat.validate(book)
                book.cells.insert(0, new_code_cell(FAKE_SETUP))
                NotebookClient(
                    book, timeout=120, kernel_name="python3",
                    resources={"metadata": {"path": str(ROOT)}},
                    extra_arguments=["--IPKernelApp.log_level=ERROR"],
                ).execute()


class Tools(unittest.TestCase):
    def test_mcp_loop_calls_the_real_server(self):
        output = io.StringIO()
        with mock.patch.object(llm, "chat", fake_llm.chat), contextlib.redirect_stdout(output):
            answer = asyncio.run(mcp_agent.ask("What is the weather in London today?"))
        self.assertEqual(answer, "A fake reply.")
        self.assertIn("Called list_cities", output.getvalue())
        self.assertIn("Called get_weather with {'city': 'London'}", output.getvalue())
        self.assertIn('"rain_chance_percent": 80', output.getvalue())

    @unittest.skipUnless(llm.STRONG.startswith("anthropic/"), "only Claude needs this")
    def test_strict_and_thinking_reach_the_request_for_claude(self):
        """Read the request body and stop before it leaves this computer."""
        bodies = []

        def capture(handler, url, *args, **kwargs):
            bodies.append(json.loads(kwargs["data"]))
            raise ConnectionError("stopped before the network")

        tool = llm.tool("add", "Add", a={"type": "number"})
        tool["function"]["strict"] = True
        with mock.patch.object(HTTPHandler, "post", capture), warnings.catch_warnings():
            # The library builds its own types on first use, and Pydantic warns about them.
            warnings.filterwarnings("ignore", message=".*ReadOnly.*", category=UserWarning)
            with mock.patch.dict(os.environ, {"ANTHROPIC_API_KEY": "not-a-key"}):
                with contextlib.redirect_stdout(io.StringIO()), self.assertRaises(Exception):
                    llm.chat(
                        "hi", model=llm.STRONG, tools=[tool], max_tokens=6000,
                        thinking={"type": "adaptive", "display": "summarized"},
                    )
        self.assertTrue(bodies[0]["tools"][0]["strict"])
        self.assertEqual(bodies[0]["thinking"], {"type": "adaptive", "display": "summarized"})


if __name__ == "__main__":
    unittest.main()

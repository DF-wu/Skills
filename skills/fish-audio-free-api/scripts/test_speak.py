"""Exercise the CLI and HTTP framing with in-memory socket responses."""

from contextlib import redirect_stderr, redirect_stdout
import io
import json
import os
from pathlib import Path
import socket
import ssl
import struct
import tempfile
import unittest
from unittest.mock import Mock, patch
import wave

import speak


DUMMY_KEY = "mock-fish-key"
NATSUME = "23d37feb258f4235a2282e8bd280cf4d"
KANNA = "837b4699a18b41e49d0418c26e406893"
DIALOGUE = "<|speaker:1|>[curious] まだ帰らないの？\n<|speaker:0|>もう少しだけ。"
OPENAPI_PATH = "/api-reference/openapi.json"
PRICING_PATH = "/developer-guide/models-pricing/pricing-and-rate-limits.md"
MODEL_HEADER = {"in": "header", "name": "model", "schema": {
    "type": "string", "enum": ["s3-pro", "s3-pro-free"],
}}
FREE_ROW = r"| `s3-pro-free` | \$0.00 / M UTF-8 bytes |"
PRICING = (
    "## API Pricing\n\n### Text-to-Speech (TTS) Models\n\n"
    "| Model Name | Price (USD) |\n| - | - |\n" + FREE_ROW + "\n"
)


def openapi(*parameters):
    return json.dumps({"paths": {"/v1/tts": {"post": {"parameters": parameters}}}})


def http_response(status, body, headers=None):
    headers = headers or f"Content-Length: {len(body)}\r\n"
    return f"HTTP/1.1 {status} Mock\r\n{headers}\r\n".encode("ascii") + body


def wav_bytes(frames=b"\x01\x00\x02\x00"):
    wav = io.BytesIO()
    with wave.open(wav, "wb") as audio:
        audio.setparams((1, 2, 44100, 0, "NONE", "not compressed"))
        audio.writeframes(frames)
    return wav.getvalue()


def streaming_wav(frames=b"\x01\x00\x02\x00"):
    data = bytearray(wav_bytes(frames))
    data[4:8] = b"\x24\xff\xff\xff"
    data[40:44] = b"\x00\xff\xff\xff"
    return bytes(data)


class SpeakTest(unittest.TestCase):
    def setUp(self):
        temp = self.managed(tempfile.TemporaryDirectory())
        self.output = Path(temp) / "take.wav"
        self.env = self.managed(patch.dict(os.environ, {}, clear=True))
        self.wire = Mock()
        self.docs_wire = Mock()
        self.docs_wire.makefile.side_effect = self.public_doc_response
        self.docs_responses = {
            OPENAPI_PATH: http_response(200, openapi(MODEL_HEADER).encode()),
            PRICING_PATH: http_response(200, PRICING.encode()),
        }
        self.connect = self.managed(patch.object(socket, "create_connection"))
        self.wrap = self.managed(patch.object(
            ssl.SSLContext, "wrap_socket", autospec=True, side_effect=self.tls_socket
        ))
        self.stdout = self.managed(redirect_stdout(io.StringIO()))
        self.stderr = self.managed(redirect_stderr(io.StringIO()))

    # Keep the test harness compatible with Python 3.8, like the CLI.
    def managed(self, manager):
        result = manager.__enter__()
        self.addCleanup(manager.__exit__, None, None, None)
        return result

    def respond(self, status, body, headers=None):
        self.wire.makefile.return_value = io.BytesIO(http_response(status, body, headers))

    def tls_socket(self, context, raw_socket, server_hostname):
        return {"docs.fish.audio": self.docs_wire, "api.fish.audio": self.wire}[server_hostname]

    def public_doc_response(self, *args, **kwargs):
        request = self.docs_wire.sendall.call_args[0][0]
        path = request.split(b" ", 2)[1].decode("ascii")
        return io.BytesIO(self.docs_responses[path])

    def reset_network_calls(self):
        self.connect.reset_mock()
        self.wrap.reset_mock()
        self.wire.reset_mock()
        self.docs_wire.reset_mock()

    def connected_hosts(self):
        addresses = [call[0][0] for call in self.connect.call_args_list]
        self.assertTrue(all(port == 443 for _, port in addresses))
        return [host for host, _ in addresses]

    def assert_public_gets(self, *paths):
        requests = [call[0][0] for call in self.docs_wire.sendall.call_args_list]
        self.assertEqual(len(requests), len(paths))
        for request, path in zip(requests, paths):
            header, body = request.split(b"\r\n\r\n", 1)
            self.assertEqual(body, b"")
            first, *lines = header.decode("ascii").split("\r\n")
            self.assertEqual(first, f"GET {path} HTTP/1.1")
            headers = dict(line.split(": ", 1) for line in lines)
            self.assertEqual(headers, {
                "Host": "docs.fish.audio", "Accept-Encoding": "identity",
                "Accept": "application/json" if path == OPENAPI_PATH else "text/markdown",
                "Cache-Control": "no-cache",
            })

    def run_send(self, *args):
        speak.main([*args, "--send", "--confirm-free-terms", "-o", str(self.output)])

    def test_preview_needs_no_key_and_does_not_read_environment(self):
        with patch.object(os.environ, "get", wraps=os.environ.get) as read_env:
            speak.main(["--voice", "natsume", "--lang", "ja", "--text", "[soft tone] おかえり。"])
        self.assertNotIn("FISH_API_KEY", [call[0][0] for call in read_env.call_args_list])
        request = json.loads(self.stdout.getvalue())
        self.assertEqual(request["method"], "POST")
        self.assertEqual(request["url"], "https://api.fish.audio/v1/tts")
        self.assertEqual(request["headers"], {"Content-Type": "application/json", "model": "s3-pro-free"})
        self.assertEqual(
            request["body"],
            {"text": "[soft tone] おかえり。", "reference_id": NATSUME, "format": "wav",
             "latency": "balanced", "language": "ja"},
        )
        self.connect.assert_not_called()
        self.assertEqual(list(self.output.parent.iterdir()), [])

    def test_single_voice_wire_requests_and_wav(self):
        self.env["FISH_API_KEY"] = DUMMY_KEY
        for voice, reference in (("natsume", NATSUME), ("kanna", KANNA)):
            with self.subTest(voice=voice):
                data = wav_bytes()
                self.respond(200, data)
                self.run_send("--voice", voice, "--lang", "zh-TW", "--text", "雨停了。")
                self.assertEqual(self.request_payload(), {
                    "text": "雨停了。", "reference_id": reference, "format": "wav",
                    "latency": "balanced", "language": "zh-TW",
                })
                self.assertEqual(self.output.read_bytes(), data)
                self.assertEqual(self.output.stat().st_mode & 0o777, 0o600)
                self.output.unlink()
                self.reset_network_calls()
        self.assertEqual(list(self.output.parent.iterdir()), [])
        self.assertNotIn(DUMMY_KEY, self.stdout.getvalue())
        self.assertEqual(self.stderr.getvalue(), "")

    def test_dialogue_wire_order_and_chunked_wav(self):
        self.env["FISH_API_KEY"] = DUMMY_KEY
        self.env["HTTPS_PROXY"] = "http://invalid.example:9"
        self.env["SSLKEYLOGFILE"] = str(self.output.parent / "tls.log")
        data = wav_bytes()
        chunks = [data[:10], data[10:]]
        framed = b"".join(f"{len(part):x}\r\n".encode() + part + b"\r\n" for part in chunks)
        self.respond(200, framed + b"0\r\n\r\n", "Transfer-Encoding: chunked\r\n")
        script = self.output.with_suffix(".txt")
        script.write_bytes(DIALOGUE.encode("utf-8"))
        self.run_send("--dialogue", "--text-file", str(script))
        self.assertEqual(self.request_payload(), {
            "text": DIALOGUE, "reference_id": [NATSUME, KANNA],
            "format": "wav", "latency": "balanced",
        })
        self.assertEqual(self.output.read_bytes(), data)
        self.assertCountEqual(self.output.parent.iterdir(), [script, self.output])

    def test_streamed_pcm_is_preserved_and_only_lengths_change(self):
        self.env["FISH_API_KEY"] = DUMMY_KEY
        frames = bytes(range(256)) * 300
        data = streaming_wav(frames)
        for chunked in (False, True):
            with self.subTest(chunked=chunked):
                if chunked:
                    framed = f"{len(data):x}\r\n".encode() + data + b"\r\n0\r\n\r\n"
                    self.respond(200, framed, "Transfer-Encoding: chunked\r\n")
                else:
                    self.respond(200, data)
                self.run_send("--voice", "kanna", "--text", "Line.")
                self.assertEqual(self.output.read_bytes(), wav_bytes(frames))
                with wave.open(str(self.output), "rb") as audio:
                    self.assertEqual(audio.getnframes(), len(frames) // 2)
                    self.assertEqual(audio.readframes(audio.getnframes()), frames)
                self.output.unlink()
                self.assertEqual(list(self.output.parent.iterdir()), [])

    def test_only_observed_fish_header_is_repaired(self):
        data = streaming_wav()
        for body in (
            data[:4] + b"\xff" * 4 + data[8:40] + b"\xff" * 4 + data[44:],
            data[:4] + struct.pack("<I", 0xFFFFFF22) + data[8:40]
            + struct.pack("<I", 0xFFFFFEFE) + data[44:],
            data[:24] + struct.pack("<II", 48000, 96000) + data[32:],
            data[:36] + b"JUNK\x00\x00\x00\x00" + data[36:],
        ):
            with self.subTest(body=body):
                self.assert_audio_failure(body)

    def test_ordinary_wav_preserves_padded_metadata(self):
        self.env["FISH_API_KEY"] = DUMMY_KEY
        data = bytearray(wav_bytes())
        data[36:36] = b"JUNK\x03\x00\x00\x00abc\x00"
        struct.pack_into("<I", data, 4, len(data) - 8)
        self.respond(200, bytes(data))
        self.run_send("--voice", "kanna", "--text", "Line.")
        self.assertEqual(self.output.read_bytes(), data)

    def test_streaming_markers_never_excuse_incomplete_http(self):
        data = streaming_wav()
        self.assert_audio_failure(data, f"Content-Length: {len(data) + 2}\r\n")
        chunk = f"{len(data):x}\r\n".encode() + data + b"\r\n"
        self.assert_audio_failure(chunk, "Transfer-Encoding: chunked\r\n")

    def test_malformed_wav_is_not_repaired(self):
        data = streaming_wav()
        ordinary = wav_bytes()
        for body in (
            streaming_wav(b""), data[:-1], data[:42], wav_bytes(b"abc"),
            b"RIFX" + data[4:], data[:8] + b"NOPE" + data[12:],
            data[:12] + b"junk" + data[16:], data[:36] + b"junk" + data[40:],
            data[:20] + b"\x03\x00" + data[22:],  # floating point
            data[:24] + bytes(4) + data[28:],  # zero sample rate
            data[:32] + b"\x04\x00" + data[34:],  # inconsistent block alignment
            data[:8] + ordinary[8:], ordinary[:8] + data[8:],
            ordinary[:4] + struct.pack("<I", len(ordinary)) + ordinary[8:],
            ordinary[:40] + struct.pack("<I", 6) + ordinary[44:],
            ordinary[:40] + struct.pack("<I", 2) + ordinary[44:],
            data[:16] + struct.pack("<I", 1024) + data[20:],
        ):
            with self.subTest(body=body):
                self.assert_audio_failure(body)

    def test_openapi_missing_changed_or_ambiguous_blocks_post(self):
        changed_model = {
            **MODEL_HEADER, "schema": {"type": "string", "enum": ["s3-pro", "s3-pro-free-v2"]},
        }
        for body in (
            "{}",
            "{invalid JSON",
            openapi(),
            openapi({**MODEL_HEADER, "in": "query"}),
            openapi(changed_model),
            openapi({**MODEL_HEADER, "deprecated": True}),
            openapi(MODEL_HEADER, changed_model),
            openapi(MODEL_HEADER, {**changed_model, "name": "Model"}),
            openapi(MODEL_HEADER).replace('"enum":', '"enum": ["s3-pro"], "enum":'),
        ):
            with self.subTest(body=body):
                self.assert_docs_failure(OPENAPI_PATH, http_response(200, body.encode()))

    def test_pricing_missing_changed_or_ambiguous_blocks_post(self):
        for document in (
            PRICING.replace(FREE_ROW, ""),
            PRICING.replace("s3-pro-free", "s3-pro-free-v2"),
            PRICING.replace("$0.00", "$0.01"),
            PRICING.replace("$0.00", "$0.00 promotional"),
            PRICING.replace("Text-to-Speech (TTS) Models", "Other Models"),
            PRICING + FREE_ROW + "\n",
            PRICING + FREE_ROW.replace("$0.00", "$15.00") + "\n",
            PRICING.replace("| Model Name", "```md\n| Model Name") + "```\n",
            "<!--\n" + PRICING + "-->\n",
        ):
            with self.subTest(document=document):
                self.assert_docs_failure(PRICING_PATH, http_response(200, document.encode()))

    def test_unavailable_redirected_or_incomplete_docs_block_post(self):
        for path, good_body in ((OPENAPI_PATH, openapi(MODEL_HEADER)), (PRICING_PATH, PRICING)):
            with self.subTest(path=path):
                self.assert_docs_failure(path, http_response(503, DUMMY_KEY.encode()))
                self.assert_docs_failure(path, http_response(
                    302, b"", "Location: https://invalid.example/\r\nContent-Length: 0\r\n"
                ))
                self.assert_docs_failure(path, http_response(
                    200, good_body.encode(), f"Content-Length: {len(good_body) + 2}\r\n"
                ))

    def assert_docs_failure(self, path, response):
        self.reset_network_calls()
        self.env["FISH_API_KEY"] = DUMMY_KEY
        with patch.dict(self.docs_responses, {path: response}):
            with self.assertRaises(SystemExit) as raised:
                self.run_send("--voice", "kanna", "--text", "Private script line.")
        self.assertEqual(raised.exception.code, 1)
        self.assertIn("Fish Audio", self.stderr.getvalue())
        self.assertNotIn(DUMMY_KEY, self.stderr.getvalue())
        self.assertEqual(list(self.output.parent.iterdir()), [])
        self.wire.sendall.assert_not_called()
        if path == OPENAPI_PATH:
            self.assertEqual(self.connected_hosts(), ["docs.fish.audio"])
            self.assert_public_gets(OPENAPI_PATH)
        else:
            self.assertEqual(self.connected_hosts(), ["docs.fish.audio"] * 2)
            self.assert_public_gets(OPENAPI_PATH, PRICING_PATH)

    def test_send_requires_explicit_free_terms_and_new_wav_path(self):
        self.env["FISH_API_KEY"] = DUMMY_KEY
        args = ["--voice", "natsume", "--text", "Line", "--send"]
        cases = (
            ["-o", str(self.output)],
            ["--confirm-free-terms"],
            ["--confirm-free-terms", "-o", str(self.output.with_suffix(".mp3"))],
        )
        for extra in cases:
            with self.subTest(extra=extra), self.assertRaises(SystemExit) as raised:
                speak.main([*args, *extra])
            self.assertEqual(raised.exception.code, 2)
        self.connect.assert_not_called()

    def test_rejects_billing_bypass_and_request_overrides(self):
        for flags in (
            ["--model", "s3-pro"], ["--url", "https://invalid.example"],
            ["--latency", "low"], ["--skip-preflight"],
        ):
            with self.subTest(flags=flags), self.assertRaises(SystemExit) as raised:
                self.run_send("--voice", "kanna", "--text", "Line", *flags)
            self.assertEqual(raised.exception.code, 2)
        self.connect.assert_not_called()

    def test_dialogue_requires_valid_nonempty_turns_and_both_voices(self):
        for text in (
            "Untagged " + DIALOGUE,
            "<|speaker:1|>Alone.",
            "<|speaker:1|><|speaker:0|>Line.",
            DIALOGUE + "<|speaker:2|>Invalid.",
        ):
            with self.subTest(text=text), self.assertRaises(SystemExit):
                speak.main(["--dialogue", "--text", text])
        with self.assertRaises(SystemExit):
            speak.main(["--voice", "natsume", "--text", DIALOGUE])
        self.connect.assert_not_called()

    def test_status_errors_have_no_redirect_retry_fallback_or_sensitive_body(self):
        self.env["FISH_API_KEY"] = DUMMY_KEY
        for status in (301, 302, 303, 307, 308, 401, 402, 403, 429, 503):
            with self.subTest(status=status):
                body = f"Echo of {DUMMY_KEY}".encode()
                self.respond(
                    status, body,
                    f"Location: https://invalid.example/\r\nContent-Length: {len(body)}\r\n",
                )
                with self.assertRaises(SystemExit) as raised:
                    self.run_send("--voice", "kanna", "--text", "Line.")
                self.assertEqual(raised.exception.code, 1)
                self.assertEqual(self.request_payload()["reference_id"], KANNA)
                self.assertIn(f"HTTP {status}", self.stderr.getvalue())
                self.assertNotIn(DUMMY_KEY, self.stderr.getvalue())
                self.assertEqual(list(self.output.parent.iterdir()), [])
                self.reset_network_calls()

    def test_missing_or_invalid_key_does_not_connect(self):
        for key in ("", f"{DUMMY_KEY}\r\nmodel: s3-pro"):
            self.env["FISH_API_KEY"] = key
            with self.assertRaises(SystemExit):
                self.run_send("--voice", "kanna", "--text", "Line.")
        self.connect.assert_not_called()
        self.assertNotIn(DUMMY_KEY, self.stderr.getvalue())
        self.assertEqual(list(self.output.parent.iterdir()), [])

    def test_network_exception_is_sanitized_and_does_not_retry(self):
        self.env["FISH_API_KEY"] = DUMMY_KEY
        self.connect.side_effect = TimeoutError(f"Sensitive transport detail: {DUMMY_KEY}")
        with self.assertRaises(SystemExit):
            self.run_send("--voice", "natsume", "--text", "Line.")
        self.connect.assert_called_once()
        self.assertEqual(self.connected_hosts(), ["docs.fish.audio"])
        self.assertNotIn(DUMMY_KEY, self.stderr.getvalue())
        self.assertEqual(list(self.output.parent.iterdir()), [])

    def test_tts_transport_failure_does_not_retry_after_preflight(self):
        self.env["FISH_API_KEY"] = DUMMY_KEY
        self.wire.sendall.side_effect = TimeoutError(f"Sensitive transport detail: {DUMMY_KEY}")
        with self.assertRaises(SystemExit):
            self.run_send("--voice", "natsume", "--text", "Line.")
        self.assertEqual(self.connected_hosts(), ["docs.fish.audio", "docs.fish.audio", "api.fish.audio"])
        self.wire.sendall.assert_called_once()
        self.assertNotIn(DUMMY_KEY, self.stderr.getvalue())
        self.assertEqual(list(self.output.parent.iterdir()), [])

    def test_invalid_empty_or_incomplete_audio_is_never_published(self):
        data = wav_bytes()
        for body, headers in (
            (b"", None),
            (json.dumps({"error": DUMMY_KEY}).encode(), None),
            (wav_bytes(b""), None),
            (data[:-2], f"Content-Length: {len(data)}\r\n"),
            (data[:-2], None),
        ):
            with self.subTest(body=body):
                self.assert_audio_failure(body, headers)

    def assert_audio_failure(self, body, headers=None):
        self.env["FISH_API_KEY"] = DUMMY_KEY
        self.respond(200, body, headers)
        with self.assertRaises(SystemExit) as raised:
            self.run_send("--voice", "kanna", "--text", "Line.")
        self.assertEqual(raised.exception.code, 1)
        self.assertEqual(list(self.output.parent.iterdir()), [])
        self.assertNotIn(DUMMY_KEY, self.stderr.getvalue())

    def test_existing_output_or_symlink_stops_before_request(self):
        self.env["FISH_API_KEY"] = DUMMY_KEY
        self.output.write_bytes(b"existing")
        with self.assertRaises(SystemExit):
            self.run_send("--voice", "kanna", "--text", "Line.")
        self.assertEqual(self.output.read_bytes(), b"existing")
        self.output.unlink()
        target = self.output.parent / "missing.wav"
        self.output.symlink_to(target)
        with self.assertRaises(SystemExit):
            self.run_send("--voice", "kanna", "--text", "Line.")
        self.connect.assert_not_called()
        self.assertEqual(Path(os.readlink(self.output)), target)
        self.assertFalse(target.exists())

    def test_file_created_during_request_is_preserved(self):
        self.env["FISH_API_KEY"] = DUMMY_KEY
        self.respond(200, streaming_wav())
        makefile = self.wire.makefile.return_value

        def create_output(*args, **kwargs):
            self.output.write_bytes(b"concurrent output")
            return makefile

        self.wire.makefile.side_effect = create_output
        with self.assertRaises(SystemExit):
            self.run_send("--voice", "kanna", "--text", "Line.")
        self.assertEqual(self.connected_hosts(), ["docs.fish.audio", "docs.fish.audio", "api.fish.audio"])
        self.assertEqual(self.output.read_bytes(), b"concurrent output")
        self.assertEqual(list(self.output.parent.iterdir()), [self.output])

    def request_payload(self):
        hosts = ["docs.fish.audio", "docs.fish.audio", "api.fish.audio"]
        self.assertEqual(self.connected_hosts(), hosts)
        self.assert_public_gets(OPENAPI_PATH, PRICING_PATH)
        self.assertEqual([call[1]["server_hostname"] for call in self.wrap.call_args_list], hosts)
        for call in self.wrap.call_args_list:
            context = call[0][0]
            self.assertEqual(context.verify_mode, ssl.CERT_REQUIRED)
            self.assertTrue(context.check_hostname)
            self.assertIsNone(context.keylog_filename)
        wire_bytes = b"".join(call[0][0] for call in self.wire.sendall.call_args_list)
        header, body = wire_bytes.split(b"\r\n\r\n", 1)
        request_line, *fields = header.decode("ascii").split("\r\n")
        self.assertEqual(request_line, "POST /v1/tts HTTP/1.1")
        self.assertEqual([field for field in fields if field.lower().startswith("model:")], ["model: s3-pro-free"])
        headers = dict(field.split(": ", 1) for field in fields)
        self.assertEqual(headers["Host"], "api.fish.audio")
        self.assertEqual(headers["Content-Type"], "application/json")
        self.assertEqual(headers["Authorization"], f"Bearer {DUMMY_KEY}")
        self.assertEqual(int(headers["Content-Length"]), len(body))
        self.assertNotIn(DUMMY_KEY.encode(), body)
        return json.loads(body)


if __name__ == "__main__":
    unittest.main()

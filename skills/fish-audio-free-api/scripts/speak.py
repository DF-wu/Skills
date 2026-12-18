#!/usr/bin/env python3
"""Preview a Fish Audio free-tier request, or send it once and save a WAV."""

import argparse
from contextlib import closing
import http.client
import json
import os
from pathlib import Path
import re
import ssl
import struct
import sys
import tempfile
import wave


HOST = "api.fish.audio"
ENDPOINT = "/v1/tts"
MODEL = "s3-pro-free"
DOCS_HOST = "docs.fish.audio"
OPENAPI_PATH = "/api-reference/openapi.json"
PRICING_PATH = "/developer-guide/models-pricing/pricing-and-rate-limits.md"
MAX_DOC_BYTES = 4 * 1024 * 1024
# Fish streams a canonical mono 44.1 kHz PCM16 header with these exact lengths.
FISH_STREAM_HEADER = struct.pack(
    "<4sI8sIHHIIHH4sI", b"RIFF", 0xFFFFFF24, b"WAVEfmt ", 16,
    1, 1, 44100, 88200, 2, 16, b"data", 0xFFFFFF00,
)
VOICES = {
    "natsume": "23d37feb258f4235a2282e8bd280cf4d",
    "kanna": "837b4699a18b41e49d0418c26e406893",
}
SPEAKER_ORDER = ("natsume", "kanna")
SPEAKER_TAGS = ("<|speaker:0|>", "<|speaker:1|>")


class TTSError(Exception):
    """An error whose message is safe to print."""


def build_payload(text, voice, language):
    if not text.strip():
        raise TTSError("Supply nonempty speech text.")

    parts = re.split(r"(<\|speaker[^>]*>)", text)
    tags = parts[1::2]
    if voice is None:
        if (
            parts[0].strip()
            or set(tags) != set(SPEAKER_TAGS)
            or any(not turn.strip() for turn in parts[2::2])
        ):
            raise TTSError(
                "Dialogue needs nonempty turns starting with <|speaker:0|> "
                "(natsume) or <|speaker:1|> (kanna), and both speakers must appear."
            )
        reference = [VOICES[speaker] for speaker in SPEAKER_ORDER]
    else:
        if tags:
            raise TTSError("Use --dialogue for text with speaker tags.")
        reference = VOICES[voice]

    payload = {
        "text": text,
        "reference_id": reference,
        "format": "wav",
        "latency": "balanced",
    }
    if language != "auto":
        payload["language"] = language
    return payload


def https_connection(host, timeout):
    # Verify the server certificate and hostname without enabling TLS key logging.
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.load_default_certs()
    return http.client.HTTPSConnection(host, port=443, timeout=timeout, context=context)


def fetch_public_doc(path, accept):
    with closing(https_connection(DOCS_HOST, timeout=15)) as connection:
        connection.request("GET", path, headers={"Accept": accept, "Cache-Control": "no-cache"})
        with connection.getresponse() as response:
            if response.status != 200:
                raise TTSError(f"Could not verify Fish Audio free-tier docs (HTTP {response.status}).")
            document = response.read(MAX_DOC_BYTES + 1)
            if len(document) > MAX_DOC_BYTES or response.length not in (0, None):
                raise TTSError("Fish Audio free-tier document is too large or incomplete.")
    return document.decode("utf-8")


def unique_json_object(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Duplicate OpenAPI object member.")
    return obj


def openapi_lists_free_model(document):
    try:
        spec = json.loads(document, object_pairs_hook=unique_json_object)
        parameters = spec["paths"][ENDPOINT]["post"]["parameters"]
        if not isinstance(parameters, list):
            return False
        # An unresolved parameter reference could also define the model header.
        if any(not isinstance(param, dict) or "$ref" in param for param in parameters):
            return False
        model, = (
            param for param in parameters
            if param.get("in") == "header" and param["name"].lower() == "model"
        )
        schema = model["schema"]
        choices = schema["enum"]
    except (AttributeError, KeyError, TypeError, ValueError, RecursionError):
        return False
    return (
        model.get("deprecated", False) is False
        and schema.get("deprecated", False) is False
        and schema.get("type") == "string"
        and isinstance(choices, list)
        and all(isinstance(choice, str) for choice in choices)
        and choices.count(MODEL) == 1
    )


def pricing_lists_free_model(document):
    # Use the current two-column TTS pricing table. Any competing row blocks send.
    model_token = rf"(?<![\w.-]){re.escape(MODEL)}(?![\w.-])"
    model_rows = [
        line.strip() for line in document.splitlines()
        if "|" in line and re.search(model_token, line)
    ]
    if len(model_rows) != 1:
        return False
    tts_sections = re.findall(
        r"^### Text-to-Speech \(TTS\) Models[ \t]*\r?\n(.*?)(?=^#{1,6}[ \t]+|\Z)",
        document, flags=re.MULTILINE | re.DOTALL,
    )
    if len(tts_sections) != 1 or re.search(r"```|~~~|<!--|-->", tts_sections[0]):
        return False
    tables = re.findall(
        r"(?m)^\| Model Name \| Price \(USD\) \|[ \t]*\r?\n"
        r"\|[ \t]*:?-+:?[ \t]*\|[ \t]*:?-+:?[ \t]*\|[ \t]*\r?\n"
        r"((?:\|[^\r\n]+\r?\n?)+)",
        tts_sections[0],
    )
    row = model_rows[0]
    return (
        len(tables) == 1
        and row in (line.strip() for line in tables[0].splitlines())
        and re.fullmatch(
            rf"\|\s*`{re.escape(MODEL)}`\s*\|\s*\\?\$0(?:\.0+)? / M UTF-8 bytes\s*\|", row
        ) is not None
    )


def verify_free_tier():
    try:
        if not openapi_lists_free_model(fetch_public_doc(OPENAPI_PATH, "application/json")):
            raise TTSError("Fish Audio OpenAPI does not confirm the s3-pro-free model header.")
        if not pricing_lists_free_model(fetch_public_doc(PRICING_PATH, "text/markdown")):
            raise TTSError("Fish Audio pricing does not confirm one $0 TTS row for s3-pro-free.")
    except (http.client.HTTPException, OSError, UnicodeError):
        raise TTSError("Could not verify Fish Audio free-tier docs over HTTPS.") from None


def receive_wav(payload, key, destination):
    connection = https_connection(HOST, timeout=90)
    try:
        connection.request(
            "POST",
            ENDPOINT,
            body=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "model": MODEL,
                "Authorization": f"Bearer {key}",
            },
        )
        with connection.getresponse() as response:
            if response.status != 200:
                raise TTSError(f"Fish Audio returned HTTP {response.status}.")
            while chunk := response.read(64 * 1024):
                destination.write(chunk)
            if response.length not in (0, None):
                raise TTSError("Fish Audio returned an incomplete response.")
    except (http.client.HTTPException, OSError):
        raise TTSError("Could not complete the HTTPS request or write its response.") from None
    finally:
        connection.close()


def finish_wav(file):
    """Validate the completed download and finalize unknown PCM lengths in place."""
    end = file.tell()
    file.seek(0)
    invalid = TTSError("Fish Audio returned an invalid or incomplete WAV.")
    try:
        with wave.open(file, "rb") as audio:
            frame_size = audio.getnchannels() * audio.getsampwidth()
            rate = audio.getframerate()
            data_start = file.tell()
    except (EOFError, RuntimeError, wave.Error, struct.error):
        raise invalid from None

    file.seek(0)
    header = file.read(len(FISH_STREAM_HEADER))
    if header == FISH_STREAM_HEADER:
        size = end - len(header)
        if not size or size % frame_size or end - 8 > 0xFFFFFFFF:
            raise invalid
        file.seek(4)
        file.write(struct.pack("<I", end - 8))
        file.seek(len(header) - 4)
        file.write(struct.pack("<I", size))
        return

    if int.from_bytes(header[4:8], "little") != end - 8:
        raise invalid

    # wave rounds partial frames down and ignores the PCM byte rate and alignment.
    # Walk chunk boundaries so metadata and padding never count as samples.
    file.seek(12)
    while file.tell() < end:
        if end - file.tell() < 8:
            raise invalid
        chunk, size = struct.unpack("<4sI", file.read(8))
        start = file.tell()
        if chunk == b"fmt ":
            if size < 16 or start + size > data_start:
                raise invalid
            file.seek(start + 8)
            byte_rate, align = struct.unpack("<IH", file.read(6))
            if not rate or align != frame_size or byte_rate != rate * frame_size:
                raise invalid
        elif chunk == b"data":
            if start != data_start or not size or size % frame_size:
                raise invalid
        if start + size > end:
            raise invalid
        file.seek(start + size + size % 2)


def save_wav(payload, output):
    if os.path.lexists(output):
        raise TTSError("Output already exists. Choose a new path.")
    key = os.environ.get("FISH_API_KEY", "")
    if not re.fullmatch(r"[A-Za-z0-9._~+/-]+=*", key):
        raise TTSError("Supply a valid FISH_API_KEY through the process environment.")

    temporary_path = None
    try:
        with tempfile.NamedTemporaryFile(
            dir=output.parent, prefix=".fish-audio-", suffix=".tmp", delete=False
        ) as temporary:
            temporary_path = Path(temporary.name)
            verify_free_tier()
            receive_wav(payload, key, temporary)
            finish_wav(temporary)

        # Publish atomically without replacing a file or symlink created concurrently.
        os.link(temporary_path, output)
    except FileExistsError:
        raise TTSError("Output already exists. Choose a new path.") from None
    except OSError:
        raise TTSError("Could not save WAV in the output directory.") from None
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    speaker = parser.add_mutually_exclusive_group(required=True)
    speaker.add_argument("--voice", choices=VOICES)
    speaker.add_argument("--dialogue", action="store_true", help="Use speaker 0 (natsume) and 1 (kanna).")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--text", help="Speech text with optional Fish Audio directions.")
    source.add_argument("--text-file", help="UTF-8 speech text file, or - for standard input.")
    parser.add_argument("--lang", choices=("auto", "zh-TW", "ja", "en"), default="auto")
    parser.add_argument("--send", action="store_true", help="Send one request to Fish Audio.")
    parser.add_argument("--confirm-free-terms", action="store_true", help="Confirm current free-tier terms.")
    parser.add_argument("-o", "--output", type=Path, help="New .wav file for --send.")
    args = parser.parse_args(argv)

    if args.send and not args.confirm_free_terms:
        parser.error("--send requires --confirm-free-terms.")
    if args.send and (args.output is None or args.output.suffix.lower() != ".wav"):
        parser.error("--send requires --output pointing to a new .wav file.")

    try:
        if args.text_file == "-":
            text = sys.stdin.buffer.read().decode("utf-8")
        elif args.text_file is not None:
            text = Path(args.text_file).read_bytes().decode("utf-8")
        else:
            text = args.text
        payload = build_payload(text, args.voice, args.lang)
    except (UnicodeError, OSError):
        parser.exit(1, "Could not read speech text as UTF-8.\n")
    except TTSError as error:
        parser.exit(1, f"{error}\n")

    if not args.send:
        print(json.dumps({
            "method": "POST",
            "url": f"https://{HOST}{ENDPOINT}",
            "headers": {"Content-Type": "application/json", "model": MODEL},
            "body": payload,
        }, ensure_ascii=False, indent=2))
        return

    try:
        save_wav(payload, args.output)
    except (TTSError, OSError) as error:
        message = str(error) if isinstance(error, TTSError) else "Could not clean up the temporary output."
        parser.exit(1, f"{message}\n")
    print(args.output)


if __name__ == "__main__":
    main()

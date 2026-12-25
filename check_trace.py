import argparse
import json
import re
import sys

DRIVE_PATH = re.compile(r"^[A-Za-z]:[\\/]")

def compare(editor, response):
    if not isinstance(response, dict) or response.get("command") != "stackTrace" or response.get("success") is not True:
        raise ValueError("expected one successful DAP stackTrace response")
    body = response.get("body")
    frames = body.get("stackFrames") if isinstance(body, dict) else None
    if not isinstance(frames, list):
        raise ValueError("expected body.stackFrames array")
    findings = []
    for frame in frames:
        if not isinstance(frame, dict):
            raise ValueError("expected stack frame object")
        source = frame.get("source")
        path = source.get("path") if isinstance(source, dict) else None
        if not isinstance(path, str) or not path:
            kind = "missing-path"
        elif path == editor:
            kind = "exact"
        elif DRIVE_PATH.match(editor) and DRIVE_PATH.match(path) and editor[0].lower() == path[0].lower() and editor[1:] == path[1:]:
            kind = "drive-case-only"
        else:
            kind = "different"
        findings.append({"id": frame.get("id"), "line": frame.get("line"), "match": kind})
    return findings

def main():
    p = argparse.ArgumentParser(description="Report drive-letter-only mismatches in a DAP stack trace.")
    p.add_argument("editor_path")
    p.add_argument("trace", help="single DAP stackTrace response as JSON; '-' reads stdin")
    a = p.parse_args()
    try:
        if a.trace == "-":
            response = json.load(sys.stdin)
        else:
            with open(a.trace, encoding="utf-8-sig") as handle:
                response = json.load(handle)
        findings = compare(a.editor_path, response)
    except (OSError, ValueError) as exc:
        print(f"Invalid input: {exc}", file=sys.stderr)
        return 2
    print(json.dumps({"frames": findings}, indent=2))
    return int(any(frame["match"] == "drive-case-only" for frame in findings))

if __name__ == "__main__":
    raise SystemExit(main())

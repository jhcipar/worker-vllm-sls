import hashlib
import json
import os
from pathlib import Path

import runpod


def handler(job):
    requested = job.get("input", {}).get("files", ["0", "31"])
    expected = json.loads(Path("/smoke-payload/hashes.json").read_text())
    results = {}
    for name in requested:
        if name not in expected:
            raise ValueError("unknown payload file")
        digest = hashlib.sha256(Path("/smoke-payload", name).read_bytes()).hexdigest()
        if digest != expected[name]:
            raise ValueError("payload digest mismatch")
        results[name] = digest
    writable = Path("/tmp/soci-smoke-write")
    writable.write_text("write-through-userns")
    return {
        "files": results,
        "uid": os.getuid(),
        "gid": os.getgid(),
        "uid_map": Path("/proc/self/uid_map").read_text().strip(),
        "gid_map": Path("/proc/self/gid_map").read_text().strip(),
        "write_ok": writable.read_text() == "write-through-userns",
        "write_uid": writable.stat().st_uid,
    }


runpod.serverless.start({"handler": handler})

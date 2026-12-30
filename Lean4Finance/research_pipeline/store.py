"""Immutable source snapshots and an explicit, non-exhaustive corpus registry."""
from datetime import datetime, timezone
import hashlib
import fcntl
import json
from pathlib import Path
import re
import subprocess
import tempfile
from urllib.parse import urlparse

PROJECT = Path(__file__).resolve().parents[1]
DEFAULT_CORPUS = PROJECT / "corpus" / "nvidia"


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def write_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".writing")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    temporary.replace(path)


class Store:
    def __init__(self, root=DEFAULT_CORPUS):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self.lock = (self.root / ".registry.lock").open("a+")
        fcntl.flock(self.lock, fcntl.LOCK_EX)
        self.path = self.root / "registry.json"
        if self.path.exists():
            self.registry = json.loads(self.path.read_text())
        else:
            self.registry = {
                "schema_version": "0.1",
                "original_objective": "按照项目计划完整拆分英伟达的所有研报",
                "scope": {
                    "status": "awaiting_user_boundary",
                    "working_inventory": "Existing corpus plus discovered publicly accessible NVIDIA research; not a claim of global exhaustiveness.",
                    "cutoff_date": "2026-12-09",
                    "global_discovery_complete": False,
                },
                "sources": {}, "discovery_runs": [], "events": [],
            }

    def save(self):
        self.registry["updated_at"] = now()
        write_json(self.path, self.registry)

    def candidate(self, source_id, url, publisher, **metadata):
        if not re.fullmatch(r"[A-Za-z0-9_-]+", source_id):
            raise ValueError("Unsafe source ID")
        if self.registry.get('scope', {}).get('subject') == 'nvidia_company' and metadata.get('kind','report') == 'report' and metadata.get('subject_scope') not in [None,'nvidia_company']:
            raise ValueError('Only NVIDIA company-research reports are in scope')
        language = metadata.get('language')
        if self.registry.get('scope', {}).get('language') == 'en' and language and not str(language).lower().startswith('en'):
            raise ValueError('Only English-language source material is in scope')
        source = self.registry["sources"].setdefault(source_id, {
            "id": source_id, "url": url, "publisher": publisher,
            "availability": "discovered_not_fetched", "snapshots": [],
            "semantic_status": "not_reviewed", "formalization_status": "not_started",
            "split": "unassigned", "canonical": None, "kind": "report",
        })
        if source["url"] != url:
            raise ValueError("Source ID already refers to another URL")
        source.update(metadata)
        return source

    def close(self):
        if not self.lock.closed:
            fcntl.flock(self.lock, fcntl.LOCK_UN)
            self.lock.close()

    def snapshot(self, source_id, content, *, effective_url=None, http_status=None, imported_from=None):
        source = self.registry["sources"][source_id]
        digest = hashlib.sha256(content).hexdigest()
        head = content[:1000].lstrip().lower()
        if content.startswith(b"%PDF"):
            kind, suffix, status = "pdf", ".pdf", "available"
        elif b"<html" in head or b"<!doctype html" in head:
            kind, suffix, status = "html", ".html", "available_access_review_pending"
        elif head.startswith(b"<?xml") or b"<sitemapindex" in head or b"<urlset" in head:
            kind, suffix, status = "xml", ".xml", "available"
        else:
            kind, suffix, status = "unknown", ".bin", "invalid_or_unrecognized_payload"
        relative = Path("raw") / (digest + suffix)
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists():
            assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
        else:
            path.write_bytes(content)
        record = {"sha256": digest, "file": str(relative), "bytes": len(content),
                  "kind": kind, "retrieved_at": now(), "effective_url": effective_url or source["url"],
                  "http_status": http_status, "imported_from": imported_from}
        existing = next((s for s in source["snapshots"] if s["sha256"] == digest), None)
        if existing is None:
            source["snapshots"].append(record)
        source["active_sha256"] = digest
        source["availability"] = status
        self.registry["events"].append({"at": now(), "action": "snapshot", "source_id": source_id,
                                        "sha256": digest, "availability": status})
        self.save()
        return record

    def fetch(self, source_id, proxy="http://127.0.0.1:1082", timeout=60):
        source = self.registry["sources"][source_id]
        if urlparse(source["url"]).scheme not in {"http", "https"}:
            raise ValueError("Only HTTP(S) source URLs may be fetched")
        with tempfile.TemporaryDirectory(prefix="finresearch-fetch-") as d:
            target = Path(d) / "payload"
            cmd = ["curl", "--proxy", proxy, "-L", "-sS", "--connect-timeout", "15",
                   "--max-time", str(timeout), "-o", str(target), "-w", "%{http_code}\n%{url_effective}", source["url"]]
            p = subprocess.run(cmd, capture_output=True, text=True)
            lines = p.stdout.splitlines()
            status = int(lines[0]) if lines and lines[0].isdigit() else None
            if p.returncode or status is None or status >= 400:
                source["availability"] = "access_denied" if status in {401, 403} else "fetch_failed"
                source["last_error"] = {"at": now(), "exit_code": p.returncode,
                                        "http_status": status, "message": p.stderr[-1000:]}
                self.registry["events"].append({"action": "fetch_failed", "source_id": source_id, **source["last_error"]})
                self.save()
                return None
            return self.snapshot(source_id, target.read_bytes(), http_status=status,
                                 effective_url=lines[1] if len(lines) > 1 else source["url"])

    def active_snapshot(self, source_id):
        source = self.registry["sources"][source_id]
        return next(s for s in source["snapshots"] if s["sha256"] == source["active_sha256"])

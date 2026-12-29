"""Read-only Design Atlas maintenance. Only an explicit --live may contact upstreams."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from http.client import HTTPException
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

sys.dont_write_bytecode = True
from upstream_versions import ROOT, VERSION, load_manifest

SAMPLES = ROOT / "assets/upstream-samples.json"
MAX_PAGES = 5
MAX_BYTES = 32 * 1024 * 1024


class QueryError(Exception):
    """A public diagnostic. Never include response data, credentials or transport exceptions."""


def check_status(status: int):
    if status == 429:
        raise QueryError("Rate limit reached.")
    if 300 <= status < 400:
        raise QueryError("Redirect refused. Review the upstream identity.")
    if status != 200:
        raise QueryError(f"HTTP {status:d}.")


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def live_response(url: str) -> tuple[bytes, bool]:
    request = Request(url, headers={"User-Agent": "Design-Atlas-public-metadata-check"})
    try:
        with build_opener(NoRedirect).open(request, timeout=12) as response:
            check_status(response.status)
            body = response.read(MAX_BYTES + 1)
            if len(body) > MAX_BYTES:
                raise QueryError("Response size limit reached.")
            length = response.headers.get("Content-Length")
            if length is not None and len(body) != int(length):
                raise QueryError("Incomplete response.")
            # Never follow a URL supplied by an upstream, including in Link headers.
            return body, 'rel="next"' in response.headers.get("Link", "")
    except HTTPError as error:
        error.close()
        if error.code == 403 and error.headers.get("X-RateLimit-Remaining") == "0":
            raise QueryError("Rate limit reached.") from None
        check_status(error.code)
    except URLError as error:
        if isinstance(error.reason, TimeoutError):
            raise TimeoutError from None
        raise QueryError("Network request failed.") from None


def sample_response(sample: dict) -> tuple[bytes, bool]:
    if sample.get("timeout"):
        raise TimeoutError
    check_status(sample.get("status", 200))
    if "records" in sample:
        text = "\n".join(json.dumps(item) for item in sample["records"])
    elif "json" in sample:
        text = json.dumps(sample["json"])
    else:
        text = sample["text"]
    return text.encode(), sample.get("next", False)


def stable(version: str) -> bool:
    return bool(re.fullmatch(VERSION, version, re.ASCII))


def numbers(version: str) -> tuple[int, ...]:
    return tuple(map(int, version.split(".")))


def compatible(version: str, constraint: str) -> bool:
    minimum, candidate = numbers(constraint[1:]), numbers(version)
    if constraint.startswith("="):
        return candidate == minimum
    # Schema 1 permits only full ^x.y.z ranges or exact pins.
    width = 1 if minimum[0] else 2 if minimum[1] else 3
    return candidate >= minimum and candidate[:width] == minimum[:width]


def releases(query, get):
    url = query["url"]
    for page in range(1, MAX_PAGES + 1):
        body, more = get(url if page == 1 else f"{url}&page={page}")
        prefix = query["prefix"]
        items = json.loads(body)
        if not isinstance(items, list):
            raise QueryError("Invalid release listing.")
        for item in items:
            tag = item["tag_name"]
            if item["draft"] is False and item["prerelease"] is False and tag.startswith(prefix):
                yield tag[len(prefix):]
        if not more:
            return
    raise QueryError("Release page limit reached.")


def check_publication(item, row, version):
    repo = row.get("published_repository", row["repository"])
    url = item.get("repository", {})
    if isinstance(url, dict):
        url = url.get("url", "")
    allowed = rf"(?:git\+)?https://github\.com/{re.escape(repo)}(?:\.git)?"
    if "major" in row["query"]:
        allowed += rf"(?:#v{row['query']['major']})?"
    if (item["name"] != row["package"] or item["version"] != version
            or not re.fullmatch(allowed, url, re.IGNORECASE | re.ASCII)):
        raise QueryError("Publication identity mismatch.")


def versions(row, get):
    query = row["query"]
    if query["kind"] == "tag":
        yield from releases(query, get)
        return
    body, _ = get(query["url"])
    if not body.strip():
        raise QueryError("Invalid empty response.")
    if query["kind"] == "cargo":
        for line in body.splitlines():
            item = json.loads(line)
            if item["name"] != row["package"]:
                raise QueryError("Crate identity mismatch.")
            if item["yanked"] is False:
                yield item["vers"]
        return
    data = json.loads(body)
    if data["name"] != row["package"]:
        raise QueryError("Package identity mismatch.")
    if "unpublished" in data.get("time", {}):
        return
    for version, item in data["versions"].items():
        if "major" in query and not version.startswith(f"{query['major']}."):
            continue
        if stable(version) and not item.get("deprecated") and not item.get("_unpublished"):
            if numbers(version) >= numbers(row["reference"]):
                check_publication(item, row, version)
            yield version


def evaluate(row, get) -> dict:
    result = {
        "id": row["id"], "current": row["reference"], "compatibility": row["compatibility"],
        "source": row["query"]["url"], "last_verified": row["upstream"], "verified_at": row["verified_at"],
        "candidate": None, "latest_stable": None, "status": "same",
        "recommendation": "Keep the reference.", "review_reason": None,
    }
    try:
        return compare(row, get, result)
    except QueryError as error:
        reason = str(error)
    except TimeoutError:
        reason = "Network timeout."
    except (OSError, HTTPException):
        reason = "Network request failed."
    except (KeyError, AttributeError, TypeError, IndexError, ValueError, RecursionError):
        reason = "Invalid upstream response."
    result.update(status="query_failed", candidate=None, latest_stable=None, review_reason=reason,
                  recommendation="Retain the last verified value. Check the source and retry later.")
    return result


def compare(row, get, result):
    query, current = row["query"], row["reference"]
    if query["kind"] in ("commit", "document"):
        body, _ = get(query["url"])
        if query["kind"] == "document":
            if not body.strip():
                raise QueryError("Invalid empty document.")
            value = hashlib.sha256(body).hexdigest()
        else:
            value = json.loads(body)[0]["sha"]
            if not re.fullmatch(r"[0-9a-f]{40}", value):
                raise QueryError("Invalid commit.")
        result["candidate"] = value
        if value != current:
            result.update(status="snapshot_changed", recommendation="Review the relevant diff and license.",
                          review_reason="A snapshot changed. This says nothing about release compatibility.")
        return result

    stable_versions = sorted(filter(stable, versions(row, get)), key=numbers, reverse=True)
    if not stable_versions:
        result.update(status="unknown", recommendation="Keep the reference and check the release channel.",
                      review_reason="No eligible stable release.")
        return result
    latest = result["latest_stable"] = stable_versions[0]
    if latest == current:
        result["candidate"] = latest
    elif numbers(latest) < numbers(current):
        result.update(status="unknown", recommendation="Check for withdrawals before changing the lock.",
                      review_reason="The registry is behind the reference.")
    else:
        candidate = next((v for v in stable_versions if v != current and compatible(v, row["compatibility"])), None)
        if candidate:
            reason = "Check the project lock, peer constraints, APIs and license."
            if candidate != latest:
                reason += f" {latest} falls outside the declared range."
            result.update(status="compatible_update", candidate=candidate, review_reason=reason,
                          recommendation="Test the compatible candidate and rollback first.")
        else:
            result.update(status="potentially_incompatible", candidate=latest,
                          recommendation="Keep the reference pending a migration review.",
                          review_reason="The stable update violates the pin or range.")
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--offline", action="store_true", help="replay bundled samples (default)")
    mode.add_argument("--live", action="store_true", help="query public upstream metadata")
    args = parser.parse_args()
    try:
        rows = sorted(load_manifest()["components"], key=lambda r: r["id"])
        if args.live:
            queried_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            get = live_response
        else:
            samples = json.loads(SAMPLES.read_text(encoding="utf-8"))
            queried_at = samples["sampled_at"]

            def get(url):
                return sample_response(samples["responses"][url])

    except (KeyError, ValueError, OSError, TypeError, RecursionError):
        print("Invalid or missing upstream manifest or samples", file=sys.stderr)
        return 2
    components = [evaluate(row, get) for row in rows]
    report = {"mode": "live" if args.live else "offline", "queried_at": queried_at, "components": components}
    print(json.dumps(report, indent=2))
    failures = [r for r in components if r["status"] == "query_failed"]
    for failure in failures:
        print(f"{failure['id']}: {failure['review_reason']}", file=sys.stderr)
    return int(bool(failures))


if __name__ == "__main__":
    sys.exit(main())

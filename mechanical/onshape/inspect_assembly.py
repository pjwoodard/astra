"""Read the top-level instance list of an Onshape assembly."""
import argparse
import base64
import getpass
import json
import os
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def endpoint(url):
    match = re.fullmatch(
        r"https://cad\.onshape\.com/documents/([a-zA-Z0-9]+)/([wv])/"
        r"([a-zA-Z0-9]+)/e/([a-zA-Z0-9]+)/?", url.strip()
    )
    if not match:
        raise ValueError("Use a standard cad.onshape.com assembly URL without query or fragment.")
    doc, kind, revision, element = match.groups()
    return f"https://cad.onshape.com/api/v9/assemblies/d/{doc}/{kind}/{revision}/e/{element}"


def fetch(url):
    target = endpoint(url)
    access = os.getenv("ONSHAPE_ACCESS_KEY") or getpass.getpass("Access key: ")
    secret = os.getenv("ONSHAPE_SECRET_KEY") or getpass.getpass("Secret key: ")
    if not access or not secret:
        raise ValueError("Both keys are required.")
    token = base64.b64encode(f"{access}:{secret}".encode()).decode()
    request = Request(target, headers={"Authorization": "Basic " + token,
                                       "Accept": "application/json"})
    with build_opener(NoRedirect()).open(request, timeout=30) as response:
        return json.load(response)


def inventory(data):
    instances = data["rootAssembly"]["instances"]
    if not isinstance(instances, list):
        raise ValueError("Expected an assembly instance list.")
    return [{"name": item["name"], "type": item["type"], "id": item["id"],
             "suppressed": item.get("suppressed", False)} for item in instances]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--url", help="Assembly tab URL (workspace or version)")
    source.add_argument("--file", help="Saved getAssemblyDefinition JSON")
    args = parser.parse_args()
    try:
        if args.file:
            with open(args.file, encoding="utf-8") as stream:
                data = json.load(stream)
        else:
            data = fetch(args.url)
        print(json.dumps(inventory(data), indent=2))
    except HTTPError as exc:
        sys.exit(f"Onshape HTTP {exc.code}. Check read access, keys and assembly URL.")
    except (URLError, OSError, TimeoutError):
        sys.exit("Could not read the assembly. Check the file path or connection.")
    except (KeyError, TypeError, ValueError) as exc:
        sys.exit(f"Invalid URL or assembly data: {exc}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Repository checks for hitechcloud-copilot-studio.

1. Each connector's apiDefinition.swagger.json, apiProperties.json and settings.json validate against
   the official Power Platform connector schemas from microsoft/PowerPlatformConnectors (pinned commit).
   Those schemas predate MCP, so `x-ms-agentic-protocol` is checked separately instead.
2. Copilot Studio MCP rules: Swagger 2.0, https only, one POST operation marked
   `x-ms-agentic-protocol: mcp-streamable-1.0` on the HiTechCloud MCP host.
3. OAuth connector: PKCE S256, the resource indicator, no client secret, read scopes; token connector:
   secure string sent as `Authorization: Bearer` through the setheader policy.
4. Icons are square PNG files under 1 MB; relative Markdown links resolve.
"""

from __future__ import annotations

import json
import re
import struct
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONNECTORS = ["connector-oauth", "connector-token"]
SCHEMA_COMMIT = "55dce1e153ca1830056c4bf588355845ec4ae95f"
SCHEMA_BASE = f"https://raw.githubusercontent.com/microsoft/PowerPlatformConnectors/{SCHEMA_COMMIT}/schemas/"
SCHEMAS = {
    "apiDefinition.swagger.json": "apiDefinition.swagger.schema.json",
    "apiProperties.json": "paconn-apiProperties.schema.json",
    "settings.json": "paconn-settings.schema.json",
}
HOST = "mcp.hitechcloud.vn"
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
errors: list[str] = []


def fail(msg: str) -> None:
    errors.append(msg)


def load(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as err:
        fail(f"{path.relative_to(ROOT)}: invalid JSON ({err})")
        return None


def official_schema(name: str):
    # The upstream schema files contain trailing commas, so they are parsed as JSON5.
    import json5  # type: ignore[import-untyped]

    with urllib.request.urlopen(SCHEMA_BASE + name, timeout=30) as resp:
        return json5.loads(resp.read().decode())


def schema_validate(doc: dict, schema: dict, where: str) -> None:
    import jsonschema  # type: ignore[import-untyped]

    validator = jsonschema.validators.validator_for(schema)(schema)
    for err in validator.iter_errors(doc):
        fail(f"{where}: {'/'.join(map(str, err.path)) or '<root>'}: {err.message[:200]}")


def without_agentic(definition: dict) -> dict:
    copy = json.loads(json.dumps(definition))
    for item in copy.get("paths", {}).values():
        for op in item.values():
            if isinstance(op, dict):
                op.pop("x-ms-agentic-protocol", None)
    return copy


def check_definition(d: dict, where: str, oauth: bool) -> None:
    if d.get("swagger") != "2.0":
        fail(f"{where}: Power Platform connectors use Swagger 2.0")
    if d.get("host") != HOST or d.get("basePath") != "/" or d.get("schemes") != ["https"]:
        fail(f"{where}: host/basePath/schemes must be {HOST}, /, [https]")
    ops = [(p, m, op) for p, item in d.get("paths", {}).items() for m, op in item.items()]
    mcp = [(p, m, op) for p, m, op in ops if op.get("x-ms-agentic-protocol") == "mcp-streamable-1.0"]
    if len(mcp) != 1 or mcp[0][0] != "/mcp" or mcp[0][1] != "post":
        fail(f"{where}: exactly one POST /mcp operation with x-ms-agentic-protocol mcp-streamable-1.0")
    for _, _, op in ops:
        if not op.get("operationId"):
            fail(f"{where}: every operation needs an operationId")
    sec = d.get("securityDefinitions", {})
    if oauth:
        if len(sec) != 1 or next(iter(sec.values())).get("type") != "oauth2":
            fail(f"{where}: OAuth connector needs one oauth2 security definition")
    elif sec:
        fail(f"{where}: token connector sends the token through a policy; no securityDefinitions")


def check_properties(p: dict, where: str, oauth: bool) -> None:
    props = p.get("properties", {})
    params = props.get("connectionParameters", {})
    if not re.fullmatch(r"#[0-9A-Fa-f]{6}", props.get("iconBrandColor", "")):
        fail(f"{where}: iconBrandColor must be a #RRGGBB colour")
    if oauth:
        settings = params.get("token", {}).get("oAuthSettings", {})
        custom = settings.get("customParameters", {})
        query = custom.get("authorizationUrlQueryStringTemplate", {}).get("value", "")
        body = custom.get("tokenBodyTemplate", {}).get("value", "")
        if settings.get("identityProvider") != "oauth2generic":
            fail(f"{where}: use oauth2generic so PKCE and the resource indicator can be sent")
        if "code_challenge_method=S256" not in query or "{CodeVerifier}" not in body:
            fail(f"{where}: PKCE (S256) is required by the HiTechCloud authorization server")
        for template in (query, body, custom.get("refreshBodyTemplate", {}).get("value", "")):
            if "resource=https%3A%2F%2Fmcp.hitechcloud.vn%2Fmcp" not in template:
                fail(f"{where}: every OAuth request must carry the resource indicator")
            if "client_secret" in template:
                fail(f"{where}: the client is public; never send a client secret")
        if any(not s.endswith(":read") for s in settings.get("scopes", [])):
            fail(f"{where}: ship read scopes only; users add write scopes themselves")
        if settings.get("redirectUrl", "").split("/redirect")[0] != "https://global.consent.azure-apim.net":
            fail(f"{where}: redirectUrl must be the Power Platform consent redirect")
    else:
        key = params.get("api_key", {})
        if key.get("type") != "securestring":
            fail(f"{where}: the token parameter must be a securestring")
        header = [
            t for t in props.get("policyTemplateInstances", [])
            if t.get("templateId") == "setheader"
            and t["parameters"].get("x-ms-apimTemplateParameter.name") == "Authorization"
        ]  # fmt: skip
        if not header or "@connectionParameters('api_key')" not in header[0]["parameters"].get(
            "x-ms-apimTemplateParameter.value", ""
        ):
            fail(f"{where}: send the token with a setheader policy on Authorization")


def check_icon(path: Path) -> None:
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        fail(f"{path.relative_to(ROOT)}: icon must be PNG")
        return
    width, height = struct.unpack(">II", data[16:24])
    if width != height or len(data) > 1_000_000:
        fail(f"{path.relative_to(ROOT)}: icon must be square and under 1 MB")


def check_links() -> None:
    for md in ROOT.rglob("*.md"):
        if ".git" in md.parts:
            continue
        for target in LINK_RE.findall(md.read_text(encoding="utf-8")):
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            if not (md.parent / target.split("#")[0]).exists():
                fail(f"{md.relative_to(ROOT)}: broken link {target}")


def main() -> int:
    offline = "--offline" in sys.argv
    schemas = {} if offline else {f: official_schema(s) for f, s in SCHEMAS.items()}
    for name in CONNECTORS:
        folder = ROOT / name
        oauth = name.endswith("oauth")
        docs = {f: load(folder / f) for f in SCHEMAS}
        for f, doc in docs.items():
            if doc is None:
                continue
            where = f"{name}/{f}"
            if schemas:
                target = without_agentic(doc) if f == "apiDefinition.swagger.json" else doc
                schema_validate(target, schemas[f], where)
        if docs["apiDefinition.swagger.json"]:
            check_definition(docs["apiDefinition.swagger.json"], f"{name}/apiDefinition.swagger.json", oauth)
        if docs["apiProperties.json"]:
            check_properties(docs["apiProperties.json"], f"{name}/apiProperties.json", oauth)
        check_icon(folder / "icon.png")
    check_links()
    for e in errors:
        print(f"ERROR: {e}", file=sys.stderr)
    if errors:
        return 1
    print("All repository checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

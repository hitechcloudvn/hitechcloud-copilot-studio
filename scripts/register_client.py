#!/usr/bin/env python3
"""Register an OAuth client for the Copilot Studio / Power Platform custom connector.

The HiTechCloud authorization server supports Dynamic Client Registration (RFC 7591) for public
clients (PKCE, no client secret). Power Platform custom connectors need a fixed client ID, so register
one with the Power Platform redirect URL and paste the printed client ID into
connector-oauth/apiProperties.json (clientId). Nothing secret is created.

Usage:
  python -I scripts/register_client.py [--name "Copilot Studio - Contoso"] [--redirect URL] [--dry-run]
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.request

REGISTRATION = "https://mcp.hitechcloud.vn/oauth/register"
DEFAULT_REDIRECT = "https://global.consent.azure-apim.net/redirect"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--name", default="Microsoft Copilot Studio", help="client name shown on the consent screen")
    parser.add_argument(
        "--redirect",
        default=DEFAULT_REDIRECT,
        help="redirect URL from the connector Security tab (default: the Power Platform global redirect)",
    )
    parser.add_argument("--dry-run", action="store_true", help="print the request without sending it")
    args = parser.parse_args()
    if not args.redirect.startswith("https://"):
        print("redirect URL must use https", file=sys.stderr)
        return 2
    body = {
        "client_name": args.name,
        "redirect_uris": [args.redirect],
        "grant_types": ["authorization_code", "refresh_token"],
        "response_types": ["code"],
        "token_endpoint_auth_method": "none",
    }
    if args.dry_run:
        print(f"POST {REGISTRATION}\n{json.dumps(body, indent=2)}")
        return 0
    request = urllib.request.Request(
        REGISTRATION,
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "User-Agent": "hitechcloud-copilot-studio"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        client = json.load(response)
    print(f"client_id: {client['client_id']}")
    print("Put it in connector-oauth/apiProperties.json (oAuthSettings.clientId) before importing the connector.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

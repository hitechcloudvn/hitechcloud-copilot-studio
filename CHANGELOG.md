# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.1.0] - 2026-12-27

### Added

1. Guide for the Copilot Studio MCP onboarding wizard (OAuth Dynamic discovery, API key fallback).
2. Power Platform custom connectors for `https://mcp.hitechcloud.vn/mcp`: `connector-oauth` (generic OAuth
   with PKCE and resource indicator, public client) and `connector-token` (personal access token via a
   `setheader` policy).
3. `scripts/register_client.py` to register the connector's OAuth client by Dynamic Client Registration.
4. CI: validation against the official microsoft/PowerPlatformConnectors schemas plus MCP and OAuth rules,
   Swagger 2.0 lint (Redocly CLI), gitleaks and public-content scan. Release workflow.

[Unreleased]: https://github.com/hitechcloudvn/hitechcloud-copilot-studio/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/hitechcloudvn/hitechcloud-copilot-studio/releases/tag/v0.1.0

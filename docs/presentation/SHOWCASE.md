<p align="center"><img src="images/banner-en.png" alt="HiTechCloud for Copilot Studio"></p>

# HiTechCloud for Copilot Studio: showcase

**English** · [Tiếng Việt](SHOWCASE.vi.md) · [Back to README](../../README.md)

Give a Microsoft Copilot Studio agent access to a customer's HiTechCloud account.

Download: [PowerPoint](hitechcloud-copilot-studio-en.pptx) · [PDF](hitechcloud-copilot-studio-en.pdf)

## Three ways, one server

| Before | With this project |
| --- | --- |
| Build a connector definition from scratch | Two connectors with definition, properties and icon |
| All users share one service account | With OAuth each person signs in to their own account |
| Register an app and keep a client secret | The wizard uses dynamic discovery, with no secret |

## Connection options

<img src="images/features-en.png" alt="MCP wizard; OAuth connector; Token connector; Admin control">

## Adding the server with the wizard

<img src="images/flow-en.png" alt="Open Tools → Fill in → Authenticate → Create connection → Add to agent">

## What is in the repository

| Part | What it does |
| --- | --- |
| connector-oauth/ | Custom connector with HiTechCloud ID sign-in |
| connector-token/ | Custom connector with a personal access token |
| scripts/register_client.py | Registers a public client and prints its client_id |
| scripts/check_repo.py | Checks the connectors against Microsoft's schemas and MCP rules |

## Connect an agent

1. Try the wizard with dynamic discovery
2. If your tenant blocks it, use the API key option
3. Tell the agent never to set confirm by itself
4. Test with a read-only connection before publishing

```bash
# recommended: the MCP wizard, URL https://mcp.hitechcloud.vn/mcp

# or import the token connector
cd connector-token
pac connector create --environment <environment-id> \
  --api-definition-file apiDefinition.swagger.json \
  --api-properties-file apiProperties.json --icon-file icon.png

# or register a client for the OAuth connector
python ../scripts/register_client.py --name "Copilot Studio"
```

## Good to know

- **Fixed client ID for OAuth.** The OAuth connector needs one registered client; put its ID in apiProperties.json
- **Not validated by paconn in CI.** paconn validate needs a Power Platform sign-in, so CI checks the public schemas instead
- **Read scopes first.** Edit the connector's scopes to let the agent change services or DNS

## Deck preview

[<img src="images/deck-en.png" alt="Deck preview">](hitechcloud-copilot-studio-en.pdf)

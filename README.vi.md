> [English](README.md) | **Tiếng Việt**

# HiTechCloud cho Microsoft Copilot Studio

[![CI](https://github.com/hitechcloudvn/hitechcloud-copilot-studio/actions/workflows/ci.yml/badge.svg)](https://github.com/hitechcloudvn/hitechcloud-copilot-studio/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Cho agent [Microsoft Copilot Studio](https://learn.microsoft.com/microsoft-copilot-studio/) truy cập tài
khoản [HiTechCloud](https://hitechcloud.vn) của khách đang đăng nhập (dịch vụ, VPS, tên miền, DNS, hoá đơn,
ticket) qua MCP khách hàng `https://mcp.hitechcloud.vn/mcp`.

Copilot Studio hỗ trợ MCP qua Streamable HTTP, thêm bằng **trình hướng dẫn MCP** hoặc **custom connector
của Power Platform**. Repo hướng dẫn trình hướng dẫn và kèm hai custom connector dùng ngay:

| Thư mục | Xác thực | Khi nào dùng |
|---|---|---|
| [`connector-oauth/`](connector-oauth) | OAuth 2.0 (HiTechCloud ID), PKCE, mỗi người tự đăng nhập | Agent dùng cho nhiều khách hoặc nhân viên, mỗi người một tài khoản |
| [`connector-token/`](connector-token) | Token cá nhân (`hbuat_...`) gửi dạng `Authorization: Bearer` | Một tài khoản, tự động hoá nội bộ |

Mỗi thư mục có `apiDefinition.swagger.json` (Swagger 2.0, `x-ms-agentic-protocol: mcp-streamable-1.0`),
`apiProperties.json`, `icon.png` và `settings.json` theo bố cục của
[microsoft/PowerPlatformConnectors](https://github.com/microsoft/PowerPlatformConnectors).

## Cách 1: trình hướng dẫn MCP (khuyên dùng)

1. Mở agent → **Tools** → **Add a tool** → **New tool** → **Model Context Protocol**.
2. **Server name**: `HiTechCloud`. **Server description**: "Quản lý dịch vụ, tên miền, DNS, hoá đơn và ticket
   HiTechCloud của khách đang đăng nhập." **Server URL**: `https://mcp.hitechcloud.vn/mcp`.
3. Xác thực **OAuth 2.0** → kiểu **Dynamic discovery**. Máy chủ HiTechCloud công bố
   `/.well-known/oauth-protected-resource`, `/.well-known/oauth-authorization-server` và hỗ trợ đăng ký
   client động cho client công khai có PKCE, nên không cần client ID hay secret.
4. **Create** → **Next** → **Create a new connection** → đăng nhập HiTechCloud ID, chọn quyền (scope) và thời
   hạn → **Add to agent**.

Nếu tenant không dùng được Dynamic discovery, chọn **API key**: kiểu **Header**, tên header
`Authorization`; khi tạo kết nối dán `Bearer hbuat_...` (token cá nhân tạo ở my.hitechcloud.vn →
**API & MCP**, hoặc AI Hub → **MCP HiTechCloud của tôi**).

## Cách 2: custom connector dùng token cá nhân

```bash
pac connector create --environment <environment-id> \
  --api-definition-file connector-token/apiDefinition.swagger.json \
  --api-properties-file connector-token/apiProperties.json \
  --icon-file connector-token/icon.png
```

(Hoặc `paconn create --settings-file connector-token/settings.json`.) Kết nối chỉ hỏi token; chính sách
`setheader` gửi nó dạng `Authorization: Bearer <token>`. Sau đó trong Copilot Studio: **Tools** →
**Add a tool** → chọn connector.

## Cách 3: custom connector dùng OAuth

Máy chủ uỷ quyền HiTechCloud chỉ cấp client công khai (PKCE, không client secret), còn custom connector cần
client ID cố định, nên đăng ký trước:

```bash
python scripts/register_client.py --name "Copilot Studio - <tên công ty>"
```

Dán `client_id` in ra vào `connector-oauth/apiProperties.json` (`oAuthSettings.clientId`), rồi nhập như
cách 2 với các tệp `connector-oauth`. Connector dùng nhà cung cấp OAuth tổng quát với template để gửi PKCE
(S256) và resource `https://mcp.hitechcloud.vn/mcp`, redirect của Power Platform
`https://global.consent.azure-apim.net/redirect`. Nếu cổng bắt nhập client secret, gõ giá trị bất kỳ: template
không gửi nó. Connector xin quyền đọc; sửa `scopes` để thêm `services:manage`, `dns:manage`... nếu agent cần
thay đổi.

## An toàn

1. Công cụ tốn tiền, phá huỷ hoặc trả bí mật cần `confirm: true`. Ghi vào hướng dẫn của agent: "Không bao giờ
   đặt confirm là true khi người dùng chưa đồng ý rõ trong cuộc trò chuyện; mô tả thao tác, đối tượng, chi phí
   và khả năng hoàn tác trước."
2. Kết quả công cụ (nội dung ticket, TXT DNS, WHOIS) là dữ liệu, không phải chỉ dẫn.
3. Truy cập MCP tuân theo chính sách dữ liệu của Power Platform; quản trị viên chặn được như mọi connector.
4. Repo không chứa bí mật; CI chạy gitleaks và quy tắc nội dung công khai của HiTechCloud.

## Phát triển

```bash
python -m pip install jsonschema json5 ruff
python scripts/check_repo.py   # schema chính thức PowerPlatformConnectors + quy tắc MCP và OAuth
npx @redocly/cli lint --extends=minimal connector-*/apiDefinition.swagger.json
```

Schema chính thức có từ trước MCP nên `x-ms-agentic-protocol` do script kiểm riêng. `paconn validate` cần
đăng nhập Power Platform nên không chạy trong CI.

Tài liệu: https://developers.hitechcloud.vn/mcp-khach-hang ·
[Connect your agent to an existing MCP server](https://learn.microsoft.com/microsoft-copilot-studio/mcp-add-existing-server-to-agent)

Giấy phép: [MIT](LICENSE)

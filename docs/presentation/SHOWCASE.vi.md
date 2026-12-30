<p align="center"><img src="images/banner-vi.png" alt="HiTechCloud cho Copilot Studio"></p>

# Showcase: HiTechCloud cho Copilot Studio

[English](SHOWCASE.md) · **Tiếng Việt** · [Về README](../../README.vi.md)

Cho agent Microsoft Copilot Studio truy cập tài khoản HiTechCloud của khách.

Tải về: [PowerPoint](hitechcloud-copilot-studio-vi.pptx) · [PDF](hitechcloud-copilot-studio-vi.pdf)

## Ba cách, một máy chủ

| Trước đây | Với dự án này |
| --- | --- |
| Tự viết định nghĩa connector từ đầu | Hai connector có sẵn định nghĩa, thuộc tính và biểu tượng |
| Mọi người dùng chung một tài khoản dịch vụ | Với OAuth, mỗi người đăng nhập tài khoản của mình |
| Đăng ký ứng dụng và giữ client secret | Trình hướng dẫn dùng dynamic discovery, không cần secret |

## Các cách kết nối

<img src="images/features-vi.png" alt="Trình hướng dẫn MCP; Connector OAuth; Connector token; Quản trị kiểm soát">

## Thêm máy chủ bằng trình hướng dẫn

<img src="images/flow-vi.png" alt="Mở Tools → Điền thông tin → Xác thực → Tạo kết nối → Thêm vào agent">

## Trong repo có gì

| Thành phần | Nhiệm vụ |
| --- | --- |
| connector-oauth/ | Custom connector đăng nhập bằng HiTechCloud ID |
| connector-token/ | Custom connector dùng token cá nhân |
| scripts/register_client.py | Đăng ký client công khai và in ra client_id |
| scripts/check_repo.py | Kiểm connector theo schema của Microsoft và quy tắc MCP |

## Kết nối một agent

1. Thử trình hướng dẫn với dynamic discovery
2. Tenant không cho thì chọn cách API key
3. Dặn agent không bao giờ tự đặt confirm
4. Thử với kết nối chỉ đọc trước khi xuất bản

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

## Điều cần biết

- **OAuth cần client ID cố định.** Connector OAuth cần đăng ký một client rồi ghi ID vào apiProperties.json
- **CI không chạy paconn validate.** Lệnh này cần đăng nhập Power Platform, nên CI kiểm theo schema công khai
- **Mặc định chỉ đọc.** Sửa scopes của connector nếu muốn agent đổi dịch vụ hoặc DNS

## Xem trước bài giới thiệu

[<img src="images/deck-vi.png" alt="Xem trước bài giới thiệu">](hitechcloud-copilot-studio-vi.pdf)

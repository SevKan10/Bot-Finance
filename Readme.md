# Telegram Finance Bot

Bot Telegram quản lý tài chính cá nhân sử dụng Python, Google Sheets và Telegram Bot API.

## Tính năng hiện tại

* Ghi nhận giao dịch thu/chi từ Telegram
* Tự động cập nhật số dư tài khoản
* Lưu lịch sử giao dịch vào Google Sheets
* Kiểm tra tài khoản tồn tại trước khi ghi dữ liệu
* Không cho phép số dư âm
* Báo lỗi khi cú pháp không hợp lệ
* Tự động khởi động cùng server bằng systemd

---

## Kiến trúc hệ thống

```text
Telegram
    ↓
Finance Bot (Python)
    ↓
Google Sheets
 ├─ Balance
 └─ Transactions
```

---

## Công nghệ sử dụng

* Python 3.12
* python-telegram-bot
* gspread
* Google Sheets API
* Google Drive API
* Ubuntu Server

---

# Hướng dẫn tạo Telegram Finance Bot từ đầu

## Bước 1: Tạo Bot Telegram

### 1. Mở BotFather

Trên Telegram tìm:

```text
@BotFather
```

### 2. Tạo bot mới

Gửi:

```text
/newbot
```

BotFather sẽ hỏi:

```text
Choose a name for your bot
```

Ví dụ:

```text
Khang Finance Bot
```

Tiếp theo:

```text
Choose a username for your bot
```

Ví dụ:

```text
khang_finance_bot
```

> Username phải kết thúc bằng `bot`.

### 3. Lấy Token

BotFather sẽ trả về:

```text
Use this token to access the HTTP API:

1234567890:AAxxxxxxxxxxxxxxxxxxxxxxxx
```

Lưu token này lại.

### 4. Tạo file .env

```bash
nano .env
```

```env
BOT_TOKEN=1234567890:AAxxxxxxxxxxxxxxxxxxxxxxxx
```

---

## Bước 2: Tạo Google Sheet

Tạo Google Sheet:

```text
Khang Finance
```

Tạo 2 sheet:

### Balance

| Account | Balance |
| ------- | ------: |
| Main    |  274000 |
| Saving  |  400000 |
| Cash    |  320000 |

Lưu ý:

* Chỉ lưu số nguyên
* Không dùng dấu chấm
* Không dùng ký hiệu ₫

Ví dụ đúng:

```text
274000
```

Ví dụ sai:

```text
274.000 ₫
```

---

### Transactions

| Time | Type | Account | Amount | Note |
| ---- | ---- | ------- | -----: | ---- |

Ví dụ:

| 2026-06-01 21:00:00 | chi | Cash | 10000 | bánh mì |

---

## Bước 3: Tạo Google Cloud Project

Truy cập:

```text
https://console.cloud.google.com
```

Tạo project mới:

```text
Finance Bot
```

---

## Bước 4: Bật API

Vào:

```text
APIs & Services
→ Library
```

Bật:

```text
Google Sheets API
Google Drive API
```

---

## Bước 5: Tạo Service Account

```text
IAM & Admin
→ Service Accounts
→ Create Service Account
```

Tên:

```text
finance-bot
```

---

## Bước 6: Tạo Key

```text
Keys
→ Add Key
→ Create New Key
→ JSON
```

Tải file:

```text
credentials.json
```

---

## Bước 7: Upload credentials.json lên Server

Nếu dùng MobaXterm:

Kéo thả file:

```text
credentials.json
```

vào:

```text
~/apps/finance-bot
```

Kiểm tra:

```bash
ls
```

Kết quả:

```text
bot.py
finance.py
credentials.json
.env
```

---

## Bước 8: Chia sẻ Google Sheet

Mở:

```text
credentials.json
```

Tìm:

```json
"client_email": "finance-bot@xxxx.iam.gserviceaccount.com"
```

Copy email này.

Mở Google Sheet:

```text
Share
```

Thêm email trên với quyền:

```text
Editor
```

---

## Bước 9: Tạo môi trường Python

```bash
sudo apt update

sudo apt install python3-venv

python3 -m venv venv

source venv/bin/activate
```

---

## Bước 10: Cài thư viện

```bash
pip install python-telegram-bot
pip install python-dotenv
pip install gspread
pip install google-auth
```

---

## Cấu trúc thư mục

```text
finance-bot/
├── bot.py
├── finance.py
├── credentials.json
├── .env
├── venv/
└── README.md
```

---

## Bước 11: Test Google Sheet

```bash
python test_sheet.py
```

Nếu thành công:

```text
[['Account', 'Balance'], ...]
```

---

## Bước 12: Chạy Bot

```bash
source venv/bin/activate

python bot.py
```

Nếu thành công:

```text
Bot đang chạy...
```

---

# Cú pháp sử dụng

## Chi tiền

```text
chi Cash 10000 bánh mì
```

## Thu tiền

```text
thu Main 2700000 người yêu trả
```

---

## Phản hồi thành công

```text
✅ Đã ghi nhận

Loại: chi
Tài khoản: Cash
Số tiền: 10,000đ

Số dư mới:
290,000đ
```

---

# Các lỗi được kiểm tra

## Sai tài khoản

```text
thu Casnh 500000 bán hàn
```

Kết quả:

```text
❌ Không tìm thấy tài khoản Casnh
```

Không ghi lịch sử giao dịch.

---

## Sai loại giao dịch

```text
rut Cash 100000
```

Kết quả:

```text
❌ Loại giao dịch phải là 'chi' hoặc 'thu'
```

---

## Số dư không đủ

```text
chi Cash 999999999 mua xe tăng
```

Kết quả:

```text
❌ Số dư không đủ
```

Không ghi lịch sử giao dịch.

---

# Chạy Bot 24/7 bằng systemd

## Tạo service

```bash
sudo nano /etc/systemd/system/finance-bot.service
```

Nội dung:

```ini
[Unit]
Description=Telegram Finance Bot
After=network.target

[Service]
Type=simple
User=sevkan
WorkingDirectory=/home/sevkan/apps/finance-bot

ExecStart=/home/sevkan/apps/finance-bot/venv/bin/python bot.py

Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

---

## Kích hoạt

```bash
sudo systemctl daemon-reload

sudo systemctl enable finance-bot

sudo systemctl start finance-bot
```

---

## Kiểm tra trạng thái

```bash
sudo systemctl status finance-bot
```

---

## Xem log

```bash
journalctl -u finance-bot -f
```

---

## Khởi động lại bot

```bash
sudo systemctl restart finance-bot
```

---

# Bảo mật

Tạo file `.gitignore`

```gitignore
venv/
.env
credentials.json
__pycache__/
```

Không commit:

* `.env`
* `credentials.json`

lên GitHub.

---

# Tính năng dự kiến

* `/sodu` xem số dư
* `/lichsu` xem 10 giao dịch gần nhất
* Hỗ trợ nhập `10k`, `50k`, `2.7tr`
* Dashboard thống kê trên Google Sheets
* Backup dữ liệu tự động
* Phân loại chi tiêu
* Docker deployment

---

# Tác giả

**Khưu Triều Minh Khang**

Sinh viên ngành Điện tử - Viễn thông

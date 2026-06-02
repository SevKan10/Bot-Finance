import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

creds = Credentials.from_service_account_file(
    "credentials.json",
    scopes=SCOPES
)

client = gspread.authorize(creds)

sheet = client.open("Khang Finance")

transactions = sheet.worksheet("Transactions")
balance_sheet = sheet.worksheet("Balance")


def process_transaction(action, account, amount, note):

    action = action.strip().lower()
    account = account.strip()

    # Kiểm tra loại giao dịch
    if action not in ["chi", "thu"]:
        raise Exception(
            "Loại giao dịch phải là 'chi' hoặc 'thu'"
        )

    # Kiểm tra số tiền
    if amount <= 0:
        raise Exception(
            "Số tiền phải lớn hơn 0"
        )

    rows = balance_sheet.get_all_values()

    found_row = None
    current_balance = None

    # Tìm tài khoản
    for i, row in enumerate(rows[1:], start=2):

        acc_name = row[0].strip()

        if acc_name.lower() == account.lower():

            found_row = i

            try:
                current_balance = int(row[1])
            except ValueError:
                raise Exception(
                    f"Số dư của tài khoản {acc_name} không hợp lệ"
                )

            break

    # Không tìm thấy tài khoản
    if found_row is None:
        raise Exception(
            f"Không tìm thấy tài khoản {account}"
        )

    # Tính số dư mới
    if action == "chi":

        if amount > current_balance:
            raise Exception(
                f"Số dư không đủ. Hiện còn {current_balance:,}đ"
            )

        new_balance = current_balance - amount

    else:  # thu

        new_balance = current_balance + amount

    # Cập nhật Balance
    balance_sheet.update(
        f"B{found_row}",
        [[new_balance]]
    )

    # ==========================
    # Chèn dòng phân cách ngày
    # ==========================

    today = datetime.now().strftime("%Y-%m-%d")

    all_rows = transactions.get_all_values()

    need_separator = True

    # Chỉ kiểm tra khoảng 20 dòng cuối
    for row in reversed(all_rows[-20:]):

        if len(row) > 0 and row[0] == f"📅 {today}":
            need_separator = False
            break

    if need_separator:

        transactions.append_row([
            f"📅 {today}",
            "",
            "",
            "",
            ""
        ])

    # ==========================
    # Ghi giao dịch
    # ==========================

    transactions.append_row([
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        action,
        account,
        amount,
        note
    ])

    return new_balance
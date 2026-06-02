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

transactions.append_row([
    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "chi",
    "Cash",
    10000,
    "test"
])

print("Đã ghi")

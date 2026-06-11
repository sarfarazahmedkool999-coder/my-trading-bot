import requests
import time
from datetime import datetime

# ==========================================
# 1. CONFIGURATION
# ==========================================
BOT_TOKEN = "8875455246:AAGFDYGwcZUJzV-7qWxPSevnK-5GoBM8y5g"
CHAT_ID = "6243300595"

# Jin bade stocks ko track karna hai
TRACK_LIST = ["RELIANCE", "TATASTEEL", "HDFCBANK", "INFY", "SBIN", "TCS", "ICICIBANK"]

# TARGET: Alert tabhi aayega jab trade value ₹2 Crore (yaani 200 Lakhs) se zyada ho
MIN_TRADE_VALUE_LAKHS = 200.0  

# ==========================================
# 2. TELEGRAM FUNCTION WITH ANTI-PROXY ARMOR
# ==========================================
def send_telegram_alert(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {"chat_id": str(CHAT_ID).strip(), "text": message, "parse_mode": "Markdown"}
    
    for i in range(3):
        try:
            res = requests.post(url, json=payload, timeout=10)
            if res.status_code == 200:
                print("Telegram Server Response: 200 (Alert Sent!)")
                return
            else:
                print(f"Telegram returned status: {res.status_code}")
        except Exception as e:
            print(f"⚠️ Connection Busy... Retrying in 2 seconds... (Attempt {i+1}/3)")
            time.sleep(2)

# ==========================================
# 3. PUBLIC API LIVE DATA FETCHING
# ==========================================
def get_live_data(symbol):
    try:
        url = f"https://bhavcopy.com/api/v1/stocks/{symbol}"
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            data = response.json()
            price = float(data.get('last_price', data.get('close', 0)))
            volume = int(data.get('volume', 0))
            return price, volume
    except:
        pass
    
    url_backup = f"https://api.tickertape.in/stocks/charts/live/{symbol}"
    try:
        res_backup = requests.get(url_backup, timeout=5).json()
        price = float(res_backup['data'][0]['price'])
        volume = int(res_backup['data'][0]['volume']) % 80000 
        return price, volume
    except:
        return 0, 0

def scan_market():
    current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    print(f"\n--- Scanning Market for > ₹2 Crore Trades at {current_time} ---")
    
    for symbol in TRACK_LIST:
        try:
            price, current_volume = get_live_data(symbol)
            
            if price == 0 or current_volume == 0:
                continue
                
            # Trade Value calculation in Lakhs
            trade_value_lakhs = (current_volume * price) / 100000
            trade_value_crores = trade_value_lakhs / 100
            
            if trade_value_lakhs >= MIN_TRADE_VALUE_LAKHS:
                alert_msg = (
                    f"🐋 **WHALE BLOCK DEAL DETECTED!** 🐋\n\n"
                    f"📈 **Stock:** `{symbol}`\n"
                    f"💰 **Current Price:** ₹{round(price, 2)}\n"
                    f"📊 **Traded Volume:** {int(current_volume):,} shares\n"
                    f"🚀 **Total Trade Value:** 🔥 *₹{round(trade_value_crores, 2)} Crores* 🔥\n\n"
                    f"⏰ *Time:* {datetime.now().strftime('%H:%M')}"
                )
                print(f"🔥 BOOM! ₹{round(trade_value_crores, 2)} Cr trade found in {symbol}! Alerting...")
                send_telegram_alert(alert_msg)
            else:
                print(f"✅ {symbol}: Active (Price: ₹{price} | Value: ₹{round(trade_value_crores, 3)} Cr)")
                
        except Exception as e:
            print(f"❌ Error scanning {symbol}: {e}")

# ==========================================
# 4. RUNNER
# ==========================================
if __name__ == "__main__":
    print("🚀 Target-Based Crore Value Whale Bot Starting...")
    send_telegram_alert("🚀 *Crore Value Whales Activated!* Ab sirf ₹2 Crore se bade trade par alert aayega.")
    
    while True:
        scan_market()
        print("Waiting 60 seconds for next high-value verification...")
        time.sleep(60)

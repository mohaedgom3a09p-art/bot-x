from telethon import TelegramClient, events
from telethon.tl.types import InputMessagesFilterPinned
from telethon.tl.functions.messages import GetBotCallbackAnswerRequest
import asyncio
import re
import hashlib

# --- ACCOUNT SESSION ---
api_id = 31541707
api_hash = "66f62afdcb99e43bbde91eec457067db"
bot_username = "XprepaidsExchangeBot"

START_PRICE = 10.00
END_PRICE   = 25.00
REFRESH_DELAY = 0.4
BURST_COUNT = 12 

client = TelegramClient("loay_no_delay_sniper", api_id, api_hash)
last_clicked_data = None
previous_hashes = {}
BLACKLIST = ['🅶', 'G', 'g', 'p', '🔄', 'used', 'google', 'pay', 'paypal', 're-listed', 'old', '⚠️', '🅿️']

async def safe_fire_burst(message, target_data):
    """هجوم آمن بدون أخطاء"""
    tasks = [client(GetBotCallbackAnswerRequest(
        peer=message.peer_id,
        msg_id=message.id,
        data=target_data
    )) for _ in range(BURST_COUNT)]
    
    for task in tasks:
        try:
            asyncio.ensure_future(task)
        except:
            pass

def ultra_fast_blacklist_check(line_low):
    """فحص **أسرع 4x**"""
    if ('🅶' in line_low or 'g' in line_low or 'used' in line_low or 
        'google' in line_low or 'pay' in line_low or 'old' in line_low or
        're-listed' in line_low or '🔄' in line_low or '🅿️' in line_low):
        return False
    return True

def detect_new_viza(current_lines):
    """كشف الفيزة الجديدة"""
    global previous_hashes
    
    current_hashes = {}
    new_vizas = []
    
    for i, line in enumerate(current_lines[:25]):
        line_hash = hashlib.md5(line.encode()).hexdigest()
        current_hashes[i] = line_hash
        
        if i not in previous_hashes or previous_hashes[i] != line_hash:
            line_low = line.lower()
            if re.match(r"^\d+\.", line_low):
                price_match = re.search(r"\$(\d+\.\d+)", line_low)
                if price_match:
                    price_val = float(price_match.group(1))
                    if START_PRICE <= price_val <= END_PRICE:
                        if ultra_fast_blacklist_check(line_low):
                            new_vizas.append(i)
                            print(f"🆕 NEW VIZA L{i} ${price_val}")
    
    previous_hashes = current_hashes
    return new_vizas

async def fast_scan_and_buy(message):
    global last_clicked_data
    if not message or not message.buttons or "Confirm" in message.raw_text:
        return False

    raw_text = message.raw_text
    purchase_btns = [btn.data for row in message.buttons for btn in row if btn.data and b'purchase_' in btn.data]
    
    if not purchase_btns: 
        return False

    lines = raw_text.split('\n')
    
    # كشف جديد
    detect_new_viza(lines)
    
    btn_ptr = 0
    for line in lines:
        line_low = line.lower()
        if re.match(r"^\d+\.", line_low):
            if ultra_fast_blacklist_check(line_low) and not re.search(r"\b(g|p)\b", line_low):
                price_match = re.search(r"\$(\d+\.\d+)", line_low)
                if price_match:
                    price_val = float(price_match.group(1))
                    if START_PRICE <= price_val <= END_PRICE:
                        if btn_ptr < len(purchase_btns):
                            t_data = purchase_btns[btn_ptr]
                            if last_clicked_data != t_data:
                                last_clicked_data = t_data
                                print(f">> [ULTRA BUY] ${price_val}")
                                asyncio.create_task(safe_fire_burst(message, t_data))
                                return True 
            btn_ptr += 1
    return False

@client.on(events.MessageEdited(from_users=bot_username))
async def on_edit(event):
    previous_hashes.clear()
    await fast_scan_and_buy(event.message)

async def auto_refresh_loop():
    print(f">> [NEW VIZA + PERFECT REFRESH] Active!")
    while True:
        try:
            # جلب الرسالة المثبتة **زي الكود الأصلي بالظبط**
            pinned = await client.get_messages(bot_username, filter=InputMessagesFilterPinned(), limit=1)
            if pinned:
                # اسكان
                await fast_scan_and_buy(pinned[0])
                
                # 🔥 ريفريش **مثالي زي الأصلي**
                if pinned[0].buttons:
                    for r_idx, row in enumerate(pinned[0].buttons):
                        for c_idx, btn in enumerate(row):
                            if any(x in btn.text for x in ['Refresh', '🔄']):
                                print("> 🔄 REFRESH WORKING!")
                                await pinned[0].click(r_idx, c_idx)
                                break  # كسر الـ loop الأول
            await asyncio.sleep(REFRESH_DELAY)
        except:
            await asyncio.sleep(0.1)

async def main():
    await client.start()
    print(">> ✅ NEW VIZA DETECTOR + ORIGINAL REFRESH!")
    client.loop.create_task(auto_refresh_loop())
    await client.run_until_disconnected()

import sys
import os
import re
import json
import time
import threading
import asyncio
import random
import hashlib
import csv
from io import StringIO
from datetime import datetime, timedelta
from collections import defaultdict
from typing import Optional, Any, Dict, List, Tuple

# ============= ПРОВЕРКА ЗАВИСИМОСТЕЙ =============
def install_dependencies():
    try:
        import telebot
        import httpx
        import requests
        from bs4 import BeautifulSoup
    except ImportError:
        print("📦 Устанавливаю зависимости...")
        os.system("pip install pyTelegramBotAPI httpx requests beautifulsoup4")
        print("✅ Зависимости установлены!")

install_dependencies()

import telebot
from telebot import types
import httpx
import requests
from bs4 import BeautifulSoup

# ============= ВСЕ ТОКЕНЫ И API КЛЮЧИ =============
BOT_TOKEN = "8664921734:AAGffE6Bmq4wZ850A_Q_3RRvypX88huFhqk"
VK_TOKEN = "0af157510af157510af15751aa0a89e69600af10af157516a0bc15996e74fe2b440998c"
LEAKCHECK_KEY = "4344cd645b6e6cc2559c1a92017d9bfa12e4e4b1"
SMSC_LOGIN = "kirahacker333"
SMSC_PSW = "Zangar5050!"
NUMLOOKUP_KEY = "num_live_sL8EgCimFaiqCAxcd8peRCkInxUWX2Zg1h1ceMIf"
IPGEO_API_KEY = "73d99145d2e948779263360bfeb67ecc"
SHODAN_KEY = "i7SlTEgdEoz3aNPKn6tH7aHFKwqmPrPF"
ABUSEIPDB_KEY = "70bcb231c3ae0194917804f23f6f96843bffec2bf2304f09f24b327c3f340d2d769689af42c8790d"
HUNTER_API_KEY = "c750a854258bf1a9c264f6166ca7e34f0a3c783d"
DEPSEARCH_TOKEN = "WDTHx2vqZGE38gchBe7oAewzB9ZPNpxU"
DEPSEARCH_BACKUP_TOKEN = "XV1rGjJyryowCyGMKqfJ72ozJtF0bhoF"

# ============= CRYVEN.INFO API =============
CRYVEN_API_URL = "https://cryven.info/api/search"
CRYVEN_API_TELEGRAM_URL = "https://cryven.info/api/telegram/search"
CRYVEN_API_PHOTO_URL = "https://cryven.info/api/photo/search"
CRYVEN_API_TOKEN = "@thremorr:v6QYvafY"

# ============= SNUSBASE API =============
SNUSBASE_API_KEY = "sbmeovhou6ecsn9fd9wcwnwwvsvwnc"
SNUSBASE_API_URL = "https://api.snusbase.com/data/search"

# ============= AI КОНФИГУРАЦИЯ =============
AI_PROVIDER = "ollama"
OPENAI_API_KEY = ""
OPENAI_MODEL = "gpt-4o"
ANTHROPIC_API_KEY = ""
ANTHROPIC_MODEL = "claude-3-sonnet-20240229"
GEMINI_API_KEY = ""
GEMINI_MODEL = "gemini-2.0-flash"
OLLAMA_URL = "http://localhost:11434/api/chat"
OLLAMA_MODEL = "llama3.2"
CUSTOM_URL = ""
CUSTOM_API_KEY = ""
CUSTOM_MODEL = ""
AI_SYSTEM_PROMPT = "Ты профессиональный OSINT аналитик. Отвечай точно, структурированно, без лишней информации."

if not BOT_TOKEN:
    print("❌ ОШИБКА: BOT_TOKEN не найден!")
    sys.exit(1)

# ============= КОНФИГУРАЦИЯ =============
ADMIN_IDS = [8557521484, 6138292855, 5277564584]
OWNER_ID = 8557521484

# ============= ПРОВЕРКА ПОДПИСКИ НА КАНАЛЫ =============
REQUIRED_CHANNELS = [
    {"link": "https://t.me/+6mIvAkR24xQ5N2Jk", "id": -1003939172746, "name": "INFO CLEARANCE"},
    {"link": "https://t.me/+OjvGvh5YlnI1NGJl", "id": -1003897657756, "name": "ВТОРОЙ КАНАЛ"}
]

# ============= ДОПОЛНИТЕЛЬНЫЙ КАНАЛ ДЛЯ БЕСПЛАТНЫХ ЗАПРОСОВ =============
FREE_REQUESTS_CHANNEL = {"link": "https://t.me/+nyCiIfZPFPdhYmI8", "id": -3904312064, "name": "БЕСПЛАТНЫЕ ЗАПРОСЫ"}
free_bonus_given = defaultdict(bool)

def check_free_channel_member(user_id):
    try:
        member = bot.get_chat_member(FREE_REQUESTS_CHANNEL["id"], user_id)
        return member.status in ['member', 'creator', 'administrator']
    except:
        return False

def give_free_requests_bonus(user_id):
    if free_bonus_given[user_id]:
        return False, "вы уже получали бонус"
    if check_free_channel_member(user_id):
        add_requests(user_id, 2)
        free_bonus_given[user_id] = True
        save_free_bonus_data()
        return True, "✓ получено 2 обычных запроса"
    return False, "вы не подписаны на канал"

def save_free_bonus_data():
    try:
        with open("free_bonus.json", "w", encoding="utf-8") as f:
            json.dump({k: v for k, v in free_bonus_given.items()}, f, indent=2)
    except:
        pass

def load_free_bonus_data():
    global free_bonus_given
    try:
        if os.path.exists("free_bonus.json"):
            with open("free_bonus.json", "r", encoding="utf-8") as f:
                data = json.load(f)
                free_bonus_given = defaultdict(bool, {int(k): v for k, v in data.items()})
    except:
        pass

load_free_bonus_data()

def is_member_all(user_id):
    for channel in REQUIRED_CHANNELS:
        try:
            member = bot.get_chat_member(channel["id"], user_id)
            if member.status not in ['member', 'creator', 'administrator']:
                return False
        except:
            return False
    return True

def require_subscription(func):
    def wrapper(message):
        user_id = message.from_user.id
        if is_admin(user_id):
            return func(message)
        if is_member_all(user_id):
            return func(message)
        markup = types.InlineKeyboardMarkup(row_width=1)
        for channel in REQUIRED_CHANNELS:
            markup.add(types.InlineKeyboardButton(f"📢 ВСТУПИТЬ В КАНАЛ", url=channel["link"]))
        markup.add(types.InlineKeyboardButton("🔄 ПРОВЕРИТЬ ПОДПИСКУ", callback_data="check_member_all"))
        channels_list = "\n".join([f"• {c['link']}" for c in REQUIRED_CHANNELS])
        bot.send_message(
            message.chat.id,
            f"⟡ INFO CLEARANCE ⟡\n\n⌕ ДЛЯ ИСПОЛЬЗОВАНИЯ БОТА ПОДПИШИТЕСЬ НА ВСЕ КАНАЛЫ:\n{channels_list}\n\n⛁ ПОСЛЕ ПОДПИСКИ НАЖМИТЕ «ПРОВЕРИТЬ ПОДПИСКУ»",
            parse_mode="HTML",
            reply_markup=markup
        )
        return
    return wrapper

# ============= ДАННЫЕ ПОЛЬЗОВАТЕЛЕЙ =============
user_requests = defaultdict(list)           
user_premium_requests = defaultdict(int)    
user_premium_unlimited = defaultdict(bool)  
user_request_history = defaultdict(list)
promocodes = {}
user_promo_used = defaultdict(list)
banned_users = set()
user_captcha = {}
ai_histories = {}
ai_sessions = set()
last_menu_msg = {}
pending_prompt_msg = {}
search_mode = defaultdict(lambda: "normal")  

referral_data = defaultdict(dict)
referral_links = {}

CAPTCHA_QUESTIONS = [
    {"q": "2 + 2 = ?", "a": "4"}, {"q": "5 - 3 = ?", "a": "2"},
    {"q": "3 * 3 = ?", "a": "9"}, {"q": "10 / 2 = ?", "a": "5"},
]

# ============= ПРАЙС =============
NORMAL_PRICES = {20: 15, 50: 30, 65: 40, 80: 50, 120: 85, 250: 150, "unlimited": 350}
PREMIUM_PRICES = {20: 30, 50: 60, 65: 75, 80: 100, 120: 150, 250: 299, "unlimited": 500}

# ============= ASYNC НАСТРОЙКИ =============
try:
    _loop = asyncio.get_running_loop()
except RuntimeError:
    _loop = asyncio.new_event_loop()
    _loop_thread = threading.Thread(target=_loop.run_forever, daemon=True)
    _loop_thread.start()

def run_async(coro):
    if not _loop.is_running():
        return asyncio.run(coro)
    future = asyncio.run_coroutine_threadsafe(coro, _loop)
    return future.result(timeout=90)

_client = None
_client_lock = asyncio.Lock()

async def get_client():
    global _client
    async with _client_lock:
        if _client is None or _client.is_closed:
            _client = httpx.AsyncClient(
                timeout=httpx.Timeout(30.0),
                limits=httpx.Limits(max_keepalive_connections=30),
                headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"},
                follow_redirects=True,
            )
    return _client

async def _get(url, headers=None, retries=2, timeout=15.0):
    for attempt in range(retries):
        try:
            client = await get_client()
            response = await client.get(url, headers=headers or {}, timeout=timeout)
            if response.status_code == 200:
                return response
        except:
            continue
    return None

# ============= ФУНКЦИИ ДЛЯ DEPSEARCH =============

def format_depsearch_query(query: str, query_type: str) -> str:
    query = query.strip()
    if any(query.startswith(p) for p in ['nick:', 'pass:', 'snils', 'inn', 'ip:', 'vkid', 'tt:', 'addr:', 'адрес:']):
        return query
    prefixes = {
        'nick': 'nick:',
        'password': 'pass:',
        'snils': 'snils',
        'inn': 'inn',
        'ip': 'ip:',
        'vk': 'vkid',
        'address': 'addr:',
    }
    if query_type in prefixes:
        return prefixes[query_type] + query
    return query

async def query_depsearch(query: str, query_type: str = "auto") -> Optional[str]:
    formatted_query = format_depsearch_query(query, query_type)
    for token in [DEPSEARCH_TOKEN, DEPSEARCH_BACKUP_TOKEN]:
        try:
            url = f"https://api.depsearch.sbs/quest={formatted_query}&token={token}&lang=ru"
            r = await _get(url, timeout=15.0)
            if r and r.status_code == 200:
                try:
                    data = r.json()
                    if isinstance(data, dict) and 'error' not in data:
                        return json.dumps(data, indent=2, ensure_ascii=False)
                    elif isinstance(data, list) and len(data) > 0:
                        return json.dumps(data, indent=2, ensure_ascii=False)
                except:
                    if r.text and len(r.text) > 10 and 'error' not in r.text.lower():
                        return r.text
        except:
            continue
    return None

# ============= ФУНКЦИИ ДЛЯ CRYVEN =============

async def cryven_search(search_query: str) -> Optional[Dict]:
    try:
        url = f"{CRYVEN_API_URL}?search={search_query}&key={CRYVEN_API_TOKEN}"
        r = await _get(url, timeout=20.0)
        if r and r.status_code == 200:
            try:
                return r.json()
            except:
                return {"raw_response": r.text[:500]}
        return None
    except:
        return None

async def cryven_telegram_search(username: str) -> Optional[Dict]:
    try:
        url = f"{CRYVEN_API_TELEGRAM_URL}?search={username}&key={CRYVEN_API_TOKEN}"
        r = await _get(url, timeout=20.0)
        if r and r.status_code == 200:
            try:
                return r.json()
            except:
                return {"text": r.text[:500]}
        return None
    except:
        return None

# ============= SNUSBASE API =============

async def snusbase_search(email: str) -> Optional[Dict]:
    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            response = await client.post(
                SNUSBASE_API_URL,
                headers={"Auth": SNUSBASE_API_KEY},
                json={"terms": [email], "types": ["email"]}
            )
            if response.status_code == 200:
                return response.json()
            return None
    except:
        return None

# ============= API ЗАПРОСЫ =============

async def check_smsc(phone):
    try:
        r = await _get(f"https://smsc.ru/sys/info.php?get_operator=1&login={SMSC_LOGIN}&psw={SMSC_PSW}&phone={phone}", timeout=10.0)
        return r.text.strip() if r and r.status_code == 200 else None
    except:
        return None

async def check_numlookup(phone):
    try:
        r = await _get(f"https://api.numlookupapi.com/v1/validate/{phone}?apikey={NUMLOOKUP_KEY}", timeout=10.0)
        if r and r.status_code == 200:
            try:
                return r.json()
            except:
                return r.text
    except:
        return None

async def check_leakcheck(query):
    try:
        r = await _get(f"https://leakcheck.net/api/public?key={LEAKCHECK_KEY}&check={query}", timeout=10.0)
        if r and r.status_code == 200:
            try:
                return r.json()
            except:
                return r.text
    except:
        return None

async def check_ipinfo(ip):
    try:
        r = await _get(f"https://ipinfo.io/{ip}/json", timeout=10.0)
        if r and r.status_code == 200:
            try:
                return r.json()
            except:
                return r.text
    except:
        return None

async def check_ipwhois(ip):
    try:
        r = await _get(f"https://ipwhois.app/json/{ip}", timeout=10.0)
        if r and r.status_code == 200:
            try:
                return r.json()
            except:
                return r.text
    except:
        return None

async def check_ipgeolocation(ip):
    try:
        r = await _get(f"https://api.ipgeolocation.io/ipgeo?apiKey={IPGEO_API_KEY}&ip={ip}", timeout=10.0)
        if r and r.status_code == 200:
            try:
                return r.json()
            except:
                return r.text
    except:
        return None

async def check_shodan(ip):
    try:
        r = await _get(f"https://api.shodan.io/shodan/host/{ip}?key={SHODAN_KEY}", timeout=10.0)
        if r and r.status_code == 200:
            try:
                return r.json()
            except:
                return r.text
    except:
        return None

async def check_abuseipdb(ip):
    try:
        r = await _get(f"https://api.abuseipdb.com/api/v2/check?ipAddress={ip}", headers={"Key": ABUSEIPDB_KEY}, timeout=10.0)
        if r and r.status_code == 200:
            try:
                return r.json()
            except:
                return r.text
    except:
        return None

async def check_vk_official(user_id):
    try:
        r = await _get(f"https://api.vk.com/method/users.get?user_ids={user_id}&access_token={VK_TOKEN}&v=5.199&fields=first_name,last_name,bdate,city", timeout=10.0)
        if r and r.status_code == 200:
            try:
                data = r.json()
                if 'response' in data and data['response']:
                    return data['response'][0]
            except:
                pass
    except:
        pass
    return None

async def check_egrul(inn):
    try:
        r = await _get(f"https://egrul.itsoft.ru/{inn}.json", timeout=10.0)
        if r and r.status_code == 200:
            return r.text[:2000]
    except:
        pass
    return None

async def check_zvonili(phone):
    phone_url = phone[1:] if phone.startswith('7') else phone
    try:
        r = await _get(f"https://zvonili.com/phone/{phone_url}", timeout=10.0)
        if r and r.status_code == 200:
            try:
                soup = BeautifulSoup(r.text, 'html.parser')
                result = {}
                main_content = soup.find('div', class_='col-lg-9')
                if main_content:
                    full_text = main_content.get_text()
                    op = re.search(r'оператору\s+([^в]+?)\s+в', full_text)
                    if op:
                        result['operator'] = op.group(1).strip()
                    reg = re.search(r'регионе\s+([^\n]+)', full_text)
                    if reg:
                        result['region'] = reg.group(1).strip()
                return result if result else None
            except:
                return None
    except:
        pass
    return None

async def check_htmlweb_geo(phone):
    try:
        r = await _get(f"https://htmlweb.ru/geo/api.php?json&telcod={phone}", timeout=10.0)
        if r and r.status_code == 200:
            try:
                return r.json()
            except:
                return r.text
    except:
        return None

async def check_phone_reputation(phone):
    try:
        r = await _get(f"https://phone-reputation-api.com/check?number={phone}", timeout=10.0)
        if r and r.status_code == 200:
            try:
                return r.json()
            except:
                return r.text
    except:
        return None

async def check_proxynova(email):
    try:
        r = await _get(f"https://api.proxynova.com/comb?query={email}", timeout=10.0)
        if r and r.status_code == 200:
            try:
                return r.json()
            except:
                return r.text
    except:
        return None

async def check_cavalier(email):
    try:
        r = await _get(f"https://cavalier.hudsonrock.com/api/json/v2/osint-tools/search-by-email?email={email}", timeout=10.0)
        if r and r.status_code == 200:
            try:
                return r.json()
            except:
                return r.text
    except:
        return None

async def check_hunter_verify(email):
    try:
        r = await _get(f"https://api.hunter.io/v2/email-verifier?email={email}&api_key={HUNTER_API_KEY}", timeout=10.0)
        if r and r.status_code == 200:
            try:
                return r.json()
            except:
                return r.text
    except:
        return None

async def check_xposed(email):
    try:
        r = await _get(f"https://api.xposedornot.com/v1/check-email/{email}", timeout=10.0)
        if r and r.status_code == 200:
            try:
                return r.json()
            except:
                return r.text
    except:
        return None

async def check_freegeoip(ip):
    try:
        r = await _get(f"https://freegeoip.app/json/{ip}", timeout=10.0)
        if r and r.status_code == 200:
            try:
                return r.json()
            except:
                return r.text
    except:
        return None

async def check_ip2location(ip):
    try:
        r = await _get(f"https://api.ip2location.io/?key=965108E0429BB3E9329066D8D015564C&ip={ip}", timeout=10.0)
        if r and r.status_code == 200:
            try:
                return r.json()
            except:
                return r.text
    except:
        return None

async def check_ipbase(ip):
    try:
        r = await _get(f"https://api.ipbase.com/v1/json/{ip}", timeout=10.0)
        if r and r.status_code == 200:
            try:
                return r.json()
            except:
                return r.text
    except:
        return None

async def check_dbip(ip):
    try:
        r = await _get(f"https://api.db-ip.com/v2/free/{ip}", timeout=10.0)
        if r and r.status_code == 200:
            try:
                return r.json()
            except:
                return r.text
    except:
        return None

async def check_ipleak(ip):
    try:
        r = await _get(f"https://ipleak.net/json/{ip}", timeout=10.0)
        if r and r.status_code == 200:
            try:
                return r.json()
            except:
                return r.text
    except:
        return None

async def check_sypexgeo(ip):
    try:
        r = await _get(f"https://api.sypexgeo.net/json/{ip}", timeout=10.0)
        if r and r.status_code == 200:
            try:
                return r.json()
            except:
                return r.text
    except:
        return None

async def check_geoplugin(ip):
    try:
        r = await _get(f"http://www.geoplugin.net/json.gp?ip={ip}", timeout=10.0)
        if r and r.status_code == 200:
            try:
                return r.json()
            except:
                return r.text
    except:
        return None

# ============= ПОИСКОВЫЕ ФУНКЦИИ =============

async def search_phone(phone: str):
    results = []
    tasks = [
        query_depsearch(phone, "phone"),
        cryven_search(phone),
        check_smsc(phone),
        check_numlookup(phone),
        check_leakcheck(phone),
        check_zvonili(phone),
        check_htmlweb_geo(phone),
        check_phone_reputation(phone)
    ]
    try:
        task_results = await asyncio.wait_for(asyncio.gather(*tasks, return_exceptions=True), timeout=45.0)
    except:
        task_results = []
    labels = ["[DEPSEARCH]", "[CRYVEN.INFO]", "[SMSC]", "[NUMLOOKUP]", "[LEAKCHECK]", "[ZVONILI]", "[HTMLWEB GEO]", "[PHONE REPUTATION]"]
    for label, res in zip(labels, task_results):
        if res and not isinstance(res, Exception):
            if isinstance(res, dict):
                results.append((label, json.dumps(res, ensure_ascii=False, indent=2)))
            elif isinstance(res, str):
                results.append((label, res))
    return results

async def search_email(email: str):
    results = []
    tasks = [
        query_depsearch(email, "email"),
        cryven_search(email),
        snusbase_search(email),
        check_leakcheck(email),
        check_proxynova(email),
        check_cavalier(email),
        check_hunter_verify(email),
        check_xposed(email)
    ]
    try:
        task_results = await asyncio.wait_for(asyncio.gather(*tasks, return_exceptions=True), timeout=45.0)
    except:
        task_results = []
    labels = ["[DEPSEARCH]", "[CRYVEN.INFO]", "[SNUSBASE]", "[LEAKCHECK]", "[PROXYNOVA]", "[CAVALIER]", "[HUNTER]", "[XPOSED]"]
    for label, res in zip(labels, task_results):
        if res and not isinstance(res, Exception):
            if isinstance(res, dict):
                results.append((label, json.dumps(res, ensure_ascii=False, indent=2)))
            elif isinstance(res, str):
                results.append((label, res))
    return results

async def search_ip(ip: str):
    results = []
    tasks = [
        query_depsearch(ip, "ip"),
        cryven_search(ip),
        check_ipinfo(ip),
        check_ipwhois(ip),
        check_ipgeolocation(ip),
        check_freegeoip(ip),
        check_ip2location(ip),
        check_ipbase(ip),
        check_dbip(ip),
        check_ipleak(ip),
        check_sypexgeo(ip),
        check_geoplugin(ip),
        check_shodan(ip),
        check_abuseipdb(ip)
    ]
    try:
        task_results = await asyncio.wait_for(asyncio.gather(*tasks, return_exceptions=True), timeout=50.0)
    except:
        task_results = []
    labels = ["[DEPSEARCH]", "[CRYVEN.INFO]", "[IPINFO]", "[IPWHOIS]", "[IPGEOLOCATION]", "[FREEGEOIP]", "[IP2LOCATION]", "[IPBASE]", "[DB-IP]", "[IPLEAK]", "[SYPEXGEO]", "[GEOPLUGIN]", "[SHODAN]", "[ABUSEIPDB]"]
    for label, res in zip(labels, task_results):
        if res and not isinstance(res, Exception):
            if isinstance(res, dict):
                results.append((label, json.dumps(res, ensure_ascii=False, indent=2)))
            elif isinstance(res, str):
                results.append((label, res))
    return results

async def search_vk(vk_id: str):
    results = []
    tasks = [
        query_depsearch(vk_id, "vk"),
        cryven_search(vk_id),
        check_vk_official(vk_id)
    ]
    try:
        task_results = await asyncio.wait_for(asyncio.gather(*tasks, return_exceptions=True), timeout=30.0)
    except:
        task_results = []
    labels = ["[DEPSEARCH]", "[CRYVEN.INFO]", "[VK OFFICIAL]"]
    for label, res in zip(labels, task_results):
        if res and not isinstance(res, Exception):
            if isinstance(res, dict):
                results.append((label, json.dumps(res, ensure_ascii=False, indent=2)))
            elif isinstance(res, str):
                results.append((label, res))
    return results

async def search_tg(tg_id: str):
    results = []
    tasks = [
        query_depsearch(tg_id, "tg"),
        cryven_telegram_search(tg_id)
    ]
    try:
        task_results = await asyncio.wait_for(asyncio.gather(*tasks, return_exceptions=True), timeout=30.0)
    except:
        task_results = []
    labels = ["[DEPSEARCH]", "[CRYVEN.TELEGRAM]"]
    for label, res in zip(labels, task_results):
        if res and not isinstance(res, Exception):
            if isinstance(res, dict):
                results.append((label, json.dumps(res, ensure_ascii=False, indent=2)))
            elif isinstance(res, str):
                results.append((label, res))
    return results

async def search_nick(nick: str):
    results = []
    tasks = [
        query_depsearch(nick, "nick"),
        cryven_search(nick)
    ]
    try:
        task_results = await asyncio.wait_for(asyncio.gather(*tasks, return_exceptions=True), timeout=30.0)
    except:
        task_results = []
    labels = ["[DEPSEARCH]", "[CRYVEN.INFO]"]
    for label, res in zip(labels, task_results):
        if res and not isinstance(res, Exception):
            if isinstance(res, dict):
                results.append((label, json.dumps(res, ensure_ascii=False, indent=2)))
            elif isinstance(res, str):
                results.append((label, res))
    return results

async def search_egrul(inn: str):
    results = []
    tasks = [
        query_depsearch(inn, "inn"),
        cryven_search(inn),
        check_egrul(inn)
    ]
    try:
        task_results = await asyncio.wait_for(asyncio.gather(*tasks, return_exceptions=True), timeout=30.0)
    except:
        task_results = []
    labels = ["[DEPSEARCH]", "[CRYVEN.INFO]", "[ЕГРЮЛ]"]
    for label, res in zip(labels, task_results):
        if res and not isinstance(res, Exception):
            if isinstance(res, dict):
                results.append((label, json.dumps(res, ensure_ascii=False, indent=2)))
            elif isinstance(res, str):
                results.append((label, res))
    return results

async def search_fio(fio: str):
    results = []
    dep_result = await query_depsearch(fio, "fio")
    if dep_result:
        results.append(("[DEPSEARCH]", dep_result))
    cryven_result = await cryven_search(fio)
    if cryven_result:
        results.append(("[CRYVEN.INFO]", json.dumps(cryven_result, indent=2, ensure_ascii=False)))
    return results

async def search_snils(snils: str):
    results = []
    dep_result = await query_depsearch(snils, "snils")
    if dep_result:
        results.append(("[DEPSEARCH]", dep_result))
    cryven_result = await cryven_search(snils)
    if cryven_result:
        results.append(("[CRYVEN.INFO]", json.dumps(cryven_result, indent=2, ensure_ascii=False)))
    return results

async def search_inn(inn: str):
    results = []
    dep_result = await query_depsearch(inn, "inn")
    if dep_result:
        results.append(("[DEPSEARCH]", dep_result))
    cryven_result = await cryven_search(inn)
    if cryven_result:
        results.append(("[CRYVEN.INFO]", json.dumps(cryven_result, indent=2, ensure_ascii=False)))
    return results

async def search_address(address: str):
    results = []
    dep_result = await query_depsearch(address, "address")
    if dep_result:
        results.append(("[DEPSEARCH]", dep_result))
    cryven_result = await cryven_search(address)
    if cryven_result:
        results.append(("[CRYVEN.INFO]", json.dumps(cryven_result, indent=2, ensure_ascii=False)))
    return results

async def search_passport(passport: str):
    results = []
    dep_result = await query_depsearch(passport, "passport")
    if dep_result:
        results.append(("[DEPSEARCH]", dep_result))
    cryven_result = await cryven_search(passport)
    if cryven_result:
        results.append(("[CRYVEN.INFO]", json.dumps(cryven_result, indent=2, ensure_ascii=False)))
    return results

async def search_car(car: str):
    results = []
    dep_result = await query_depsearch(car, "car")
    if dep_result:
        results.append(("[DEPSEARCH]", dep_result))
    cryven_result = await cryven_search(car)
    if cryven_result:
        results.append(("[CRYVEN.INFO]", json.dumps(cryven_result, indent=2, ensure_ascii=False)))
    return results

async def search_password(password: str):
    results = []
    dep_result = await query_depsearch(password, "password")
    if dep_result:
        results.append(("[DEPSEARCH]", dep_result))
    cryven_result = await cryven_search(password)
    if cryven_result:
        results.append(("[CRYVEN.INFO]", json.dumps(cryven_result, indent=2, ensure_ascii=False)))
    return results

# ============= AI ФУНКЦИИ =============
async def ask_ai(prompt: str, history: list = None) -> str:
    if history is None:
        history = []
    if AI_PROVIDER == "ollama":
        return await ask_ollama(prompt, history)
    else:
        return "🤖 AI ассистент временно недоступен"

async def ask_ollama(prompt: str, history: list) -> str:
    try:
        messages = [{"role": "system", "content": AI_SYSTEM_PROMPT}]
        messages.extend(history[-10:])
        messages.append({"role": "user", "content": prompt})
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                OLLAMA_URL,
                headers={"Content-Type": "application/json"},
                json={"model": OLLAMA_MODEL, "messages": messages, "stream": False, "options": {"temperature": 0.7, "num_predict": 2048}}
            )
            if response.status_code == 200:
                return response.json()["message"]["content"]
            else:
                return f"❌ Ошибка Ollama: {response.status_code}"
    except Exception as e:
        return f"❌ Ошибка: {e}"

# ============= БОТ =============
bot = telebot.TeleBot(BOT_TOKEN)

def get_random_captcha():
    return random.choice(CAPTCHA_QUESTIONS)

def is_admin(user_id):
    return user_id in ADMIN_IDS or user_id == OWNER_ID

def is_owner(user_id):
    return user_id == OWNER_ID

# ============= ФУНКЦИИ ДЛЯ ЗАПРОСОВ =============

def get_all_users():
    users = set()
    users.update(user_requests.keys())
    users.update(user_premium_requests.keys())
    users.update(user_request_history.keys())
    users.update(user_promo_used.keys())
    users.update(referral_data.keys())
    for uid in referral_data:
        users.add(uid)
        if referral_data[uid].get("referrer"):
            users.add(referral_data[uid]["referrer"])
    try:
        if os.path.exists("user_data.json"):
            with open("user_data.json", "r", encoding="utf-8") as f:
                data = json.load(f)
                for k in data.get("user_requests", {}).keys():
                    try:
                        users.add(int(k))
                    except:
                        pass
                for k in data.get("user_premium_requests", {}).keys():
                    try:
                        users.add(int(k))
                    except:
                        pass
    except:
        pass
    return users

def save_user_data():
    data = {
        "user_requests": {k: [d.isoformat() for d in v] for k, v in dict(user_requests).items()},
        "user_premium_requests": dict(user_premium_requests),
        "user_premium_unlimited": {k: v for k, v in user_premium_unlimited.items()},
        "user_request_history": dict(user_request_history),
        "promocodes": promocodes,
        "user_promo_used": dict(user_promo_used),
        "banned_users": list(banned_users)
    }
    try:
        with open("user_data.json", "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    except:
        pass

def load_user_data():
    global user_requests, user_premium_requests, user_premium_unlimited, user_request_history, promocodes, user_promo_used, banned_users
    try:
        if os.path.exists("user_data.json"):
            with open("user_data.json", "r", encoding="utf-8") as f:
                data = json.load(f)
                user_requests = defaultdict(list)
                for k, v in data.get("user_requests", {}).items():
                    for d in v:
                        try:
                            user_requests[int(k)].append(datetime.fromisoformat(d))
                        except:
                            pass
                user_premium_requests = defaultdict(int, {int(k): v for k, v in data.get("user_premium_requests", {}).items()})
                user_premium_unlimited = defaultdict(bool, {int(k): v for k, v in data.get("user_premium_unlimited", {}).items()})
                user_request_history = defaultdict(list, {int(k): v for k, v in data.get("user_request_history", {}).items()})
                promocodes = data.get("promocodes", {})
                user_promo_used = defaultdict(list, {int(k): v for k, v in data.get("user_promo_used", {}).items()})
                banned_users = set(data.get("banned_users", []))
    except:
        pass

load_user_data()

def can_make_request(user_id, premium=False):
    if user_id in banned_users:
        return False, "⛔ ВЫ ЗАБАНЕНЫ"
    if is_admin(user_id):
        return True, "АДМИНИСТРАТОР"
    
    if premium:
        if user_premium_unlimited[user_id]:
            return True, "ПРЕМИУМ (БЕЗЛИМИТ)"
        if user_premium_requests.get(user_id, 0) > 0:
            return True, f"ПРЕМИУМ (ОСТАЛОСЬ {user_premium_requests.get(user_id, 0)})"
        return False, "НЕТ ПРЕМИУМ ЗАПРОСОВ. ПОКУПКА — @thremorr"
    else:
        today = datetime.now().date()
        if user_id in user_requests:
            user_requests[user_id] = [d for d in user_requests[user_id] if d == today]
        daily_used = len(user_requests[user_id])
        if daily_used >= 4:
            return False, "ДНЕВНОЙ ЛИМИТ (4/4)"
        return True, f"ЕЖЕДНЕВНЫЕ (ОСТАЛОСЬ {4 - daily_used}/4)"

def use_request(user_id, query_type, query_value, premium=False):
    if is_admin(user_id):
        user_request_history[user_id].append({"date": datetime.now().isoformat(), "query_type": query_type, "query_value": query_value, "used": "admin"})
        save_user_data()
        return True
    
    if premium:
        if user_premium_unlimited[user_id]:
            user_request_history[user_id].append({"date": datetime.now().isoformat(), "query_type": query_type, "query_value": query_value, "used": "премиум (безлимит)"})
            save_user_data()
            return True
        if user_premium_requests.get(user_id, 0) > 0:
            user_premium_requests[user_id] -= 1
            user_request_history[user_id].append({"date": datetime.now().isoformat(), "query_type": query_type, "query_value": query_value, "used": f"премиум (осталось {user_premium_requests[user_id]})"})
            save_user_data()
            return True
        return False
    else:
        today = datetime.now().date()
        if user_id in user_requests:
            user_requests[user_id] = [d for d in user_requests[user_id] if d == today]
        if len(user_requests[user_id]) < 4:
            user_requests[user_id].append(today)
            user_request_history[user_id].append({"date": datetime.now().isoformat(), "query_type": query_type, "query_value": query_value, "used": f"ежедневный (осталось {3 - len(user_requests[user_id])})"})
            save_user_data()
            return True
        return False

def add_requests(user_id, amount):
    if amount == "unlimited":
        user_premium_unlimited[user_id] = True
        user_premium_requests[user_id] = 0
    else:
        for _ in range(amount):
            user_requests[user_id].append(datetime.now().date())
    save_user_data()

def add_premium_requests(user_id, amount):
    if amount == "unlimited":
        user_premium_unlimited[user_id] = True
        user_premium_requests[user_id] = 0
    else:
        user_premium_requests[user_id] += amount
    save_user_data()

def remove_requests(user_id, amount):
    """Забрать обычные запросы"""
    if amount == "all":
        today = datetime.now().date()
        if user_id in user_requests:
            user_requests[user_id] = [d for d in user_requests[user_id] if d != today]
            if not user_requests[user_id]:
                user_requests[user_id] = []
        save_user_data()
    else:
        if user_id in user_requests and user_requests[user_id]:
            today = datetime.now().date()
            today_count = len([d for d in user_requests[user_id] if d == today])
            to_remove = min(amount, today_count)
            removed = 0
            new_list = []
            for d in reversed(user_requests[user_id]):
                if d == today and removed < to_remove:
                    removed += 1
                    continue
                new_list.append(d)
            user_requests[user_id] = list(reversed(new_list))
            save_user_data()

def remove_premium_requests(user_id, amount):
    if user_premium_unlimited[user_id]:
        user_premium_unlimited[user_id] = False
    current = user_premium_requests.get(user_id, 0)
    user_premium_requests[user_id] = max(0, current - amount)
    save_user_data()

def get_user_requests_left(user_id, premium=False):
    if is_admin(user_id):
        return "БЕЗЛИМИТ"
    
    if premium:
        if user_premium_unlimited[user_id]:
            return "БЕЗЛИМИТ (ПРЕМИУМ)"
        return f"{user_premium_requests.get(user_id, 0)}"
    else:
        today = datetime.now().date()
        daily_used = len([d for d in user_requests.get(user_id, []) if d == today])
        return f"{4 - daily_used}/4"

def create_promocode(code, requests_amount, max_uses, created_by, promo_type="normal"):
    if code in promocodes:
        return False
    promocodes[code] = {
        "requests": requests_amount,
        "max_uses": max_uses,
        "used_by": [],
        "created_by": created_by,
        "created_at": datetime.now().isoformat(),
        "active": True,
        "type": promo_type
    }
    save_user_data()
    return True

def use_promocode(user_id, code):
    if code not in promocodes:
        return False, "⌕ ПРОМОКОД НЕ НАЙДЕН"
    promo = promocodes[code]
    if not promo.get("active", True):
        return False, "⌕ ПРОМОКОД НЕАКТИВЕН"
    if len(promo["used_by"]) >= promo["max_uses"]:
        return False, f"⌕ ПРОМОКОД УЖЕ ИСПОЛЬЗОВАН {promo['max_uses']} РАЗ(А)"
    if user_id in promo["used_by"]:
        return False, "⌕ ВЫ УЖЕ ИСПОЛЬЗОВАЛИ ЭТОТ ПРОМОКОД"
    
    if promo.get("type") == "premium":
        if promo["requests"] == "unlimited":
            add_premium_requests(user_id, "unlimited")
        else:
            add_premium_requests(user_id, promo["requests"])
    else:
        add_requests(user_id, promo["requests"])
    
    promo["used_by"].append(user_id)
    user_promo_used[user_id].append(code)
    save_user_data()
    remaining = promo["max_uses"] - len(promo["used_by"])
    return True, f"⟡ АКТИВИРОВАН! +{promo['requests']} {'ПРЕМИУМ' if promo.get('type') == 'premium' else ''} ЗАПРОСОВ. ОСТАЛОСЬ АКТИВАЦИЙ: {remaining}"

def get_user_stats():
    stats = {}
    all_users = get_all_users()
    for uid in all_users:
        today = datetime.now().date()
        daily_used = len([d for d in user_requests.get(uid, []) if d == today])
        premium_left = user_premium_requests.get(uid, 0)
        premium_unlimited = user_premium_unlimited.get(uid, False)
        total_queries = len(user_request_history.get(uid, []))
        stats[uid] = {
            "daily_used": daily_used,
            "premium_left": "∞" if premium_unlimited else premium_left,
            "total_queries": total_queries,
            "is_admin": uid in ADMIN_IDS,
            "is_owner": uid == OWNER_ID
        }
    return stats

def clean_phone(phone):
    phone = re.sub(r'[\s\-\(\)\+]', '', phone)
    if phone.startswith('8') and len(phone) == 11:
        phone = '7' + phone[1:]
    if len(phone) == 10 and phone.startswith('9'):
        phone = '7' + phone
    return phone

def clean_ip(ip):
    return ip if re.match(r'^(\d{1,3}\.){3}\d{1,3}$', ip) else None

def clean_email(email):
    return email.lower() if re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email) else None

def escape_html(text: str) -> str:
    if not text:
        return text
    return text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')

# ============= ПАРСИНГ ДАННЫХ =============
def is_garbage_text(text: str) -> bool:
    garbage_markers = [
        'лимит', 'бесплатн', 'зарегистрируй', 'сутки', 'осталось',
        'пополни', 'баланс', 'доступ', 'ошибка', 'error',
        'ограничен', 'закончил', 'кончился', 'тариф', 'подписк'
    ]
    text_lower = text.lower()
    for marker in garbage_markers:
        if marker in text_lower:
            return True
    return False

def is_phone_number(value: str) -> bool:
    cleaned = re.sub(r'[\s\-\(\)\+]', '', str(value))
    if re.match(r'^[78]\d{10}$', cleaned):
        return True
    if re.match(r'^9\d{9}$', cleaned):
        return True
    if re.match(r'^\+\d{10,15}$', str(value)):
        return True
    return False

def is_valid_inn(value: str) -> bool:
    value = re.sub(r'\s', '', str(value))
    if not re.match(r'^\d{10}$|^\d{12}$', value):
        return False
    if value[0] == '0':
        return False
    if is_phone_number(value):
        return False
    return True

def is_valid_snils(value: str) -> bool:
    value = re.sub(r'\s', '', str(value))
    if not re.match(r'^\d{11}$', value):
        return False
    if value[0] == '0':
        return False
    if is_phone_number(value):
        return False
    return True

def is_valid_passport(value: str) -> bool:
    value = re.sub(r'\s', '', str(value))
    if not re.match(r'^\d{10}$', value):
        return False
    if is_phone_number(value):
        return False
    return True

def is_likely_address(text: str) -> bool:
    if not text or len(text) < 5:
        return False
    
    text_lower = text.lower()
    
    address_keywords = [
        'улица', 'ул', 'проспект', 'пр', 'переулок', 'пер', 'бульвар', 
        'шоссе', 'дом', 'д', 'квартира', 'кв', 'г', 'город', 'область', 
        'край', 'район', 'деревня', 'поселок', 'пгт', 'село', 'снт', 'жк',
        'строение', 'корпус', 'литер', 'помещение', 'офис', 'этаж'
    ]
    
    if any(kw in text_lower for kw in address_keywords):
        return True
    
    if re.match(r'^[А-Я][а-я]+[-\s]*[А-Я]?[а-я]*,\s*[А-Яа-я]+\s*,\s*\d+[/\\-]?\d*', text):
        return True
    
    if re.match(r'^[А-Я][а-я]+,\s*[А-Яа-я]+\s*,\s*\d+', text):
        return True
    
    if re.match(r'[А-Яа-я]+\s*(ул|улица|пр|проспект)\s*[,.]?\s*(д\.?\s*\d+)', text):
        return True
    
    if ',' in text and re.search(r'\d+', text) and len(text) > 10:
        return True
    
    if re.search(r'\b(дом|д\.)\s*\d+', text_lower):
        return True
    
    return False

def extract_all_data(data_str):
    result = {
        'fio': [], 'phone': [], 'address': [], 'inn': [], 'snils': [],
        'birthdate': [], 'passport': [], 'email': [], 'credit_card': [],
        'operator': [], 'region': [], 'vk_id': [], 'tg_id': [],
        'banks': [], 'profiles': [], 'names_variants': []
    }
    
    lines = data_str.split('\n')
    clean_lines = [l for l in lines if not is_garbage_text(l)]
    clean_data = '\n'.join(clean_lines)
    
    all_phones = set()
    phone_patterns = [r'\+7\d{10}', r'8\d{10}', r'7\d{10}']
    for pattern in phone_patterns:
        matches = re.findall(pattern, clean_data)
        for match in matches:
            phone = re.sub(r'[^\d+]', '', str(match))
            if phone.startswith('8'):
                phone = '+7' + phone[1:]
            elif phone.startswith('7') and len(phone) == 11 and not phone.startswith('+'):
                phone = '+' + phone
            if len(re.sub(r'\D', '', phone)) >= 10:
                all_phones.add(phone)
    
    fio_patterns = [
        r'"fio"\s*:\s*"([А-Я][а-я]+\s+[А-Я][а-я]+\s+[А-Я][а-я]+)"',
        r'"full_name"\s*:\s*"([А-Я][а-я]+\s+[А-Я][а-я]+\s+[А-Я][а-я]+)"',
        r'([А-Я][а-я]+)\s+([А-Я][а-я]+)\s+([А-Я][а-я]+)',
    ]
    seen_fio = set()
    for pattern in fio_patterns:
        matches = re.findall(pattern, clean_data, re.UNICODE)
        for match in matches:
            if isinstance(match, tuple):
                valid_parts = [p.capitalize() for p in match if len(p) >= 2 and re.match(r'^[А-Яа-яЁё]+$', p) and not is_garbage_text(p)]
                if len(valid_parts) >= 2:
                    name = ' '.join(valid_parts)
                    if name not in seen_fio and len(name) > 5:
                        seen_fio.add(name)
                        result['fio'].append(name)
    
    for phone in all_phones:
        if phone not in result['phone']:
            result['phone'].append(phone)
    
    email_patterns = [r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}']
    seen_emails = set()
    for pattern in email_patterns:
        matches = re.findall(pattern, clean_data, re.IGNORECASE)
        for match in matches:
            email = match.lower()
            if email not in seen_emails:
                seen_emails.add(email)
                result['email'].append(email)
    
    addr_patterns = [
        r'"address"\s*:\s*"([^"]{10,})"',
        r'"адрес"\s*:\s*"([^"]{10,})"',
        r'"location"\s*:\s*"([^"]{10,})"',
        r'"city"\s*:\s*"([^"]{5,})"',
        r'"region"\s*:\s*"([^"]{5,})"',
        r'([А-Я][а-я]+[-\s]*[А-Я]?[а-я]*,\s*[А-Яа-я]+\s*,\s*\d+[/\\-]?\d*)',
        r'([А-Я][а-я]+,\s*[А-Яа-я]+\s*,\s*\d+)',
        r'([А-Яа-я]+\s*(ул|улица|пр|проспект|переулок|бульвар|шоссе)\s*[,.]?\s*(д\.?\s*\d+))',
        r'([А-Я][а-я]+,\s*\d{6})',
        r'((?:ул|улица|пр|проспект|пер|переулок|бульвар|шоссе)[\.\s]+[А-Яа-я]+\s*[,.]?\s*\d+)',
        r'([А-Я][а-я]+(?:ская|ский|ой|ая)\s+(?:область|край|район)\s*[,.]?\s*[А-Яа-я]+)',
    ]
    seen_addrs = set()
    for pattern in addr_patterns:
        matches = re.findall(pattern, clean_data, re.IGNORECASE)
        for match in matches:
            addr = match if isinstance(match, str) else match[0]
            addr = re.sub(r'[\\n\\r\t"\'\[\]]', ' ', addr).strip()
            if len(addr) < 5:
                continue
            if is_likely_address(addr):
                if addr not in seen_addrs:
                    seen_addrs.add(addr)
                    result['address'].append(addr[:250])
    
    passport_patterns = [r'\b\d{10}\b']
    seen_passports = set()
    for pattern in passport_patterns:
        matches = re.findall(pattern, clean_data)
        for match in matches:
            passport = re.sub(r'[^\d]', '', str(match))
            if is_valid_passport(passport) and passport not in seen_passports:
                seen_passports.add(passport)
                result['passport'].append(passport)
    
    snils_patterns = [r'\b\d{11}\b']
    seen_snils = set()
    for pattern in snils_patterns:
        matches = re.findall(pattern, clean_data)
        for match in matches:
            snils = re.sub(r'[^\d]', '', str(match))
            if is_valid_snils(snils) and snils not in seen_snils:
                seen_snils.add(snils)
                result['snils'].append(snils)
    
    inn_patterns = [r'\b\d{10}\b', r'\b\d{12}\b']
    seen_inn = set()
    for pattern in inn_patterns:
        matches = re.findall(pattern, clean_data)
        for match in matches:
            inn = re.sub(r'[^\d]', '', str(match))
            if is_valid_inn(inn) and inn not in seen_inn:
                seen_inn.add(inn)
                result['inn'].append(inn)
    
    date_patterns = [r'\d{2}[./-]\d{2}[./-]\d{4}', r'\d{4}-\d{2}-\d{2}']
    seen_dates = set()
    for pattern in date_patterns:
        matches = re.findall(pattern, clean_data)
        for match in matches:
            if match not in seen_dates:
                seen_dates.add(match)
                result['birthdate'].append(match)
    
    for key in result:
        result[key] = list(dict.fromkeys(result[key][:50]))
    
    return result

def calculate_counts(data_str, structured_data):
    counts = {}
    for fio in structured_data.get('fio', []):
        counts[f'fio_{fio}'] = len(re.findall(re.escape(fio), data_str, re.IGNORECASE))
    for phone in structured_data.get('phone', []):
        counts[f'phone_{phone}'] = len(re.findall(re.escape(phone), data_str))
    for email in structured_data.get('email', []):
        counts[f'email_{email}'] = len(re.findall(re.escape(email), data_str, re.IGNORECASE))
    for address in structured_data.get('address', []):
        counts[f'address_{address}'] = len(re.findall(re.escape(address), data_str, re.IGNORECASE))
    for passport in structured_data.get('passport', []):
        counts[f'passport_{passport}'] = len(re.findall(re.escape(passport), data_str))
    for snils in structured_data.get('snils', []):
        counts[f'snils_{snils}'] = len(re.findall(re.escape(snils), data_str))
    for inn in structured_data.get('inn', []):
        counts[f'inn_{inn}'] = len(re.findall(re.escape(inn), data_str))
    return counts

def format_telegram_response(structured_data, counts):
    total_fields = sum(len(v) for v in structured_data.values())
    if total_fields == 0:
        return "⟡ INFO CLEARANCE ⟡\n\n⌕ ДАННЫЕ НЕ НАЙДЕНЫ\n\n¤ ПОКУПКА — @thremorr"
    
    text = "⟡ INFO CLEARANCE ⟡\n\n"
    
    if structured_data.get('fio'):
        text += f"👤 ФИО: {escape_html(structured_data['fio'][0])}\n\n"
    if structured_data.get('phone'):
        text += f"📞 ТЕЛЕФОН: {escape_html(structured_data['phone'][0])}\n\n"
    if structured_data.get('email'):
        text += f"✉ EMAIL: {escape_html(structured_data['email'][0])}\n\n"
    if structured_data.get('address'):
        text += f"📍 АДРЕСА:\n"
        for addr in structured_data['address'][:3]:
            text += f"  └─ {escape_html(addr[:100])}\n"
        text += "\n"
    if structured_data.get('snils'):
        text += f"🆔 СНИЛС: {escape_html(structured_data['snils'][0])}\n\n"
    if structured_data.get('inn'):
        text += f"🔢 ИНН: {escape_html(structured_data['inn'][0])}\n\n"
    if structured_data.get('passport'):
        text += f"🛂 ПАСПОРТ: {escape_html(structured_data['passport'][0])}\n\n"
    if structured_data.get('birthdate'):
        text += f"🎂 ДАТА РОЖДЕНИЯ: {escape_html(structured_data['birthdate'][0])}\n\n"
    
    text += f"▣ НАЙДЕНО ПОЛЕЙ: {total_fields}\n"
    text += f"⏱ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
    text += "¤ ПОКУПКА — @thremorr"
    return text

def create_html_report(title, sections, report_type, fio_info=None, address_info=None, additional_results=None):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    request_id = hashlib.md5(f"{title}{timestamp}".encode()).hexdigest()[:8]

    all_sections = list(sections)
    if additional_results:
        for label, data in additional_results:
            if label not in [s[0] for s in all_sections]:
                all_sections.append((f"[ДОП. ПОИСК] {label}", data))

    all_data_str = ""
    for _, data in all_sections:
        all_data_str += str(data) + " "
    
    structured_data = extract_all_data(all_data_str)
    counts = calculate_counts(all_data_str, structured_data)
    
    info_blocks = ""
    
    if structured_data.get('fio'):
        info_blocks += '<div class="info-block"><div class="info-title">👤 ФИО</div><div class="info-grid">'
        for fio in structured_data['fio'][:15]:
            count = counts.get(f'fio_{fio}', 0)
            info_blocks += f'<div class="info-item" onclick="copyToClipboard(\'{escape_html(fio)}\')"><span class="info-value">{escape_html(fio)}</span><span class="info-count">✖ {count}</span></div>'
        info_blocks += '</div></div>'
    
    if structured_data.get('phone'):
        info_blocks += '<div class="info-block"><div class="info-title">📞 ТЕЛЕФОНЫ</div><div class="info-grid">'
        for phone in structured_data['phone'][:15]:
            count = counts.get(f'phone_{phone}', 0)
            info_blocks += f'<div class="info-item" onclick="copyToClipboard(\'{escape_html(phone)}\')"><span class="info-value">{escape_html(phone)}</span><span class="info-count">✖ {count}</span></div>'
        info_blocks += '</div></div>'
    
    if structured_data.get('email'):
        info_blocks += '<div class="info-block"><div class="info-title">✉ EMAIL</div><div class="info-grid">'
        for email in structured_data['email'][:15]:
            count = counts.get(f'email_{email}', 0)
            info_blocks += f'<div class="info-item" onclick="copyToClipboard(\'{escape_html(email)}\')"><span class="info-value">{escape_html(email)}</span><span class="info-count">✖ {count}</span></div>'
        info_blocks += '</div></div>'
    
    if structured_data.get('address'):
        info_blocks += '<div class="info-block"><div class="info-title">📍 АДРЕСА</div><div class="info-grid">'
        for addr in structured_data['address'][:15]:
            esc_addr = escape_html(addr).replace("'", "&#39;").replace('"', '&quot;')
            count = counts.get(f'address_{addr}', 0)
            info_blocks += f'<div class="info-item" onclick="copyToClipboard(\'{esc_addr}\')"><span class="info-value">{escape_html(addr[:150])}</span><span class="info-count">✖ {count}</span></div>'
        info_blocks += '</div></div>'
    
    if structured_data.get('passport'):
        info_blocks += '<div class="info-block"><div class="info-title">🛂 ПАСПОРТА</div><div class="info-grid">'
        for passport in structured_data['passport'][:10]:
            info_blocks += f'<div class="info-item" onclick="copyToClipboard(\'{passport}\')"><span class="info-value">{passport}</span></div>'
        info_blocks += '</div></div>'
    
    if structured_data.get('snils'):
        info_blocks += '<div class="info-block"><div class="info-title">🆔 СНИЛС</div><div class="info-grid">'
        for snils in structured_data['snils'][:10]:
            info_blocks += f'<div class="info-item" onclick="copyToClipboard(\'{snils}\')"><span class="info-value">{snils}</span></div>'
        info_blocks += '</div></div>'
    
    if structured_data.get('inn'):
        info_blocks += '<div class="info-block"><div class="info-title">🔢 ИНН</div><div class="info-grid">'
        for inn in structured_data['inn'][:10]:
            info_blocks += f'<div class="info-item" onclick="copyToClipboard(\'{inn}\')"><span class="info-value">{inn}</span></div>'
        info_blocks += '</div></div>'
    
    if structured_data.get('birthdate'):
        info_blocks += '<div class="info-block"><div class="info-title">🎂 ДАТЫ РОЖДЕНИЯ</div><div class="info-grid">'
        for bdate in structured_data['birthdate'][:10]:
            info_blocks += f'<div class="info-item" onclick="copyToClipboard(\'{bdate}\')"><span class="info-value">{bdate}</span></div>'
        info_blocks += '</div></div>'

    total_fields = sum(len(v) for v in structured_data.values())
    
    html_template = f'''<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>⟡ INFO CLEARANCE ⟡ {escape_html(title)}</title>
<style>
    @import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&display=swap');
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    body {{
        background: linear-gradient(135deg, #0a0a0f 0%, #0d0b14 100%);
        color: #e2ddf5;
        font-family: 'Share Tech Mono', 'Courier New', monospace;
        font-size: 13px;
        line-height: 1.6;
        min-height: 100vh;
        padding: 24px 16px 48px;
        position: relative;
        overflow-x: hidden;
    }}
    #particle-canvas {{ position: fixed; top: 0; left: 0; width: 100%; height: 100%; pointer-events: none; z-index: 0; }}
    .container {{ max-width: 1000px; margin: 0 auto; position: relative; z-index: 2; }}
    .header {{
        background: linear-gradient(135deg, rgba(15,10,25,0.95), rgba(10,8,18,0.95));
        backdrop-filter: blur(12px);
        border: 1px solid rgba(124,77,220,0.5);
        border-radius: 20px;
        padding: 28px 32px;
        margin-bottom: 32px;
        text-align: center;
    }}
    .neon-title {{ font-size: 34px; font-weight: 800; background: linear-gradient(135deg, #c4a5ff, #9b6eff, #7c4ddc, #c4a5ff); -webkit-background-clip: text; background-clip: text; color: transparent; animation: textGlow 2s ease-in-out infinite alternate; }}
    @keyframes textGlow {{ from {{ text-shadow: 0 0 15px rgba(176,132,245,0.3); }} to {{ text-shadow: 0 0 25px rgba(176,132,245,0.7); }} }}
    .subtitle {{ font-size: 10px; color: #7c4ddc; letter-spacing: 3px; margin-top: 8px; }}
    .query {{
        background: rgba(0,0,0,0.5);
        border: 1px solid #3d2d6e;
        border-radius: 12px;
        padding: 14px 22px;
        font-size: 14px;
        color: #c4a5ff;
        font-family: monospace;
        margin: 20px 0;
        text-align: center;
    }}
    .stats {{
        display: flex;
        justify-content: center;
        gap: 20px;
        margin-bottom: 32px;
        flex-wrap: wrap;
    }}
    .stat-card {{
        background: rgba(10,8,18,0.9);
        border: 1px solid #3d2d6e;
        border-radius: 14px;
        padding: 12px 24px;
        text-align: center;
        min-width: 100px;
    }}
    .stat-num {{ font-size: 32px; font-weight: 800; background: linear-gradient(135deg, #b084f5, #7c4ddc); -webkit-background-clip: text; background-clip: text; color: transparent; }}
    .stat-label {{ font-size: 9px; color: #9b90c8; text-transform: uppercase; margin-top: 5px; }}
    .info-block {{
        background: rgba(10,8,18,0.85);
        border: 1px solid #2a1f3a;
        border-radius: 16px;
        padding: 20px;
        margin-bottom: 20px;
        transition: all 0.3s;
    }}
    .info-block:hover {{ border-color: #7c4ddc; transform: translateX(5px); }}
    .info-title {{
        font-size: 16px;
        font-weight: 700;
        color: #c084fc;
        margin-bottom: 16px;
        padding-bottom: 8px;
        border-bottom: 1px solid #2a1f3a;
        display: flex;
        align-items: center;
        gap: 8px;
    }}
    .info-grid {{
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
        gap: 12px;
    }}
    .info-item {{
        background: #0a0a0f;
        border-radius: 10px;
        padding: 10px 14px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        cursor: pointer;
        transition: all 0.2s;
        border: 1px solid #1a1a2a;
    }}
    .info-item:hover {{
        background: #1a1a2a;
        border-color: #7c4ddc;
        transform: translateX(3px);
    }}
    .info-value {{ font-family: monospace; font-size: 12px; color: #c4a5ff; word-break: break-all; }}
    .info-count {{ font-size: 10px; color: #a855f7; }}
    .footer {{
        margin-top: 40px;
        padding-top: 20px;
        text-align: center;
        border-top: 1px solid #2a1f3a;
        font-size: 10px;
        color: #5c5280;
        display: flex;
        justify-content: space-between;
        flex-wrap: wrap;
    }}
    .toast {{
        position: fixed;
        bottom: 20px;
        right: 20px;
        background: #1a1a2a;
        border: 1px solid #a855f7;
        border-radius: 10px;
        padding: 10px 18px;
        font-size: 12px;
        color: #c084fc;
        z-index: 1000;
        animation: fadeOut 2s ease;
    }}
    @keyframes fadeOut {{
        0% {{ opacity: 1; }}
        70% {{ opacity: 1; }}
        100% {{ opacity: 0; visibility: hidden; }}
    }}
    @media (max-width: 700px) {{
        .header {{ padding: 20px; }}
        .neon-title {{ font-size: 24px; }}
        .info-grid {{ grid-template-columns: 1fr; }}
    }}
</style>
</head>
<body>
<canvas id="particle-canvas"></canvas>
<div class="container">
<div class="header">
<div class="neon-title">⟡ INFO CLEARANCE ⟡</div>
<div class="subtitle">OSINT INTELLIGENCE SYSTEM</div>
<div class="query">⌕ {escape_html(title)}</div>
<div class="stats">
<div class="stat-card"><div class="stat-num">{len([v for v in structured_data.values() if v])}</div><div class="stat-label">КАТЕГОРИЙ</div></div>
<div class="stat-card"><div class="stat-num">{total_fields}</div><div class="stat-label">НАЙДЕНО</div></div>
<div class="stat-card"><div class="stat-num">{timestamp.split()[1]}</div><div class="stat-label">ВРЕМЯ</div></div>
</div>
</div>
{info_blocks if info_blocks else '<div class="info-block" style="text-align:center; padding:40px;">⌕ ДАННЫЕ НЕ НАЙДЕНЫ</div>'}
<div class="footer"><span>INFO CLEARANCE — ОСИНТ ОТЧЁТ</span><span>#{request_id}</span><span>{timestamp}</span></div>
</div>
<script>
    function copyToClipboard(text) {{
        if (!text || text === '—') return;
        navigator.clipboard.writeText(text).then(() => {{
            showToast('✓ ' + text.slice(0, 50));
        }}).catch(() => {{
            const textarea = document.createElement('textarea');
            textarea.value = text;
            document.body.appendChild(textarea);
            textarea.select();
            document.execCommand('copy');
            document.body.removeChild(textarea);
            showToast('✓ ' + text.slice(0, 50));
        }});
    }}
    function showToast(message) {{
        const toast = document.createElement('div');
        toast.className = 'toast';
        toast.textContent = message;
        document.body.appendChild(toast);
        setTimeout(() => toast.remove(), 2000);
    }}
    (function() {{
        const canvas = document.getElementById('particle-canvas');
        const ctx = canvas.getContext('2d');
        let width, height, particles = [];
        function resizeCanvas() {{ width = window.innerWidth; height = window.innerHeight; canvas.width = width; canvas.height = height; }}
        class Particle {{
            constructor() {{
                this.x = Math.random() * width;
                this.y = Math.random() * height;
                this.size = Math.random() * 2 + 0.5;
                this.speedY = Math.random() * 0.5 + 0.1;
                this.speedX = (Math.random() - 0.5) * 0.2;
                this.opacity = Math.random() * 0.3 + 0.05;
                this.color = `rgba(124, 77, 220, ${{this.opacity}})`;
            }}
            update() {{
                this.x += this.speedX;
                this.y += this.speedY;
                if (this.y > height) {{ this.y = -5; this.x = Math.random() * width; }}
            }}
            draw() {{ ctx.beginPath(); ctx.arc(this.x, this.y, this.size, 0, Math.PI * 2); ctx.fillStyle = this.color; ctx.fill(); }}
        }}
        function initParticles() {{ particles = []; for (let i = 0; i < 120; i++) particles.push(new Particle()); }}
        function animate() {{ ctx.clearRect(0, 0, width, height); particles.forEach(p => {{ p.update(); p.draw(); }}); requestAnimationFrame(animate); }}
        window.addEventListener('resize', () => {{ resizeCanvas(); initParticles(); }});
        resizeCanvas(); initParticles(); animate();
    }})();
</script>
</body>
</html>'''
    return html_template

def _send_report(message, title_str, report_type, filename_prefix, sections, original_query=None, premium=False):
    if not sections:
        bot.send_message(message.chat.id, "⟡ INFO CLEARANCE ⟡\n\n⌕ ДАННЫЕ НЕ НАЙДЕНЫ")
        send_banner_with_menu(message.chat.id)
        return
    
    all_data_str = ""
    for _, data in sections:
        all_data_str += str(data) + " "
    
    structured_data = extract_all_data(all_data_str)
    total_fields = sum(len(v) for v in structured_data.values())
    
    if total_fields == 0:
        bot.send_message(message.chat.id, "⟡ INFO CLEARANCE ⟡\n\n⌕ ДАННЫЕ НЕ НАЙДЕНЫ\n\n¤ ПОКУПКА — @thremorr")
        send_banner_with_menu(message.chat.id)
        return
    
    counts = calculate_counts(all_data_str, structured_data)
    
    telegram_text = format_telegram_response(structured_data, counts)
    bot.send_message(message.chat.id, telegram_text, parse_mode="HTML")
    
    html = create_html_report(title_str, sections, report_type)
    fname = f"report_{hashlib.md5(title_str.encode()).hexdigest()[:16]}.html"
    with open(fname, 'w', encoding='utf-8') as f:
        f.write(html)
    with open(fname, 'rb') as f:
        bot.send_document(message.chat.id, f, caption="⟡ INFO CLEARANCE — ОТЧЁТ")
    os.remove(fname)
    
    left = get_user_requests_left(message.from_user.id, premium)
    send_banner_with_menu(message.chat.id, f"✅ ГОТОВО. ОСТАЛОСЬ ЗАПРОСОВ: {left}")

def _check_limit(message, premium=False):
    uid = message.from_user.id
    can, reason = can_make_request(uid, premium)
    if not can:
        bot.send_message(message.chat.id, f"❌ НЕВОЗМОЖНО СДЕЛАТЬ ЗАПРОС: {reason}")
        return False
    return True

def _run_thread(fn, *args):
    threading.Thread(target=fn, args=args, daemon=True).start()

# ============= ОБРАБОТЧИКИ =============
def process_phone(m, premium=False):
    phone = clean_phone(m.text)
    if len(phone) < 10:
        return bot.send_message(m.chat.id, "❌ НЕВЕРНЫЙ ФОРМАТ НОМЕРА")
    if not _check_limit(m, premium): return
    if not use_request(m.from_user.id, "phone", phone, premium):
        bot.send_message(m.chat.id, "❌ НЕВОЗМОЖНО СДЕЛАТЬ ЗАПРОС")
        return
    bot.send_message(m.chat.id, f"⌕ ПОИСК: +{phone}...")
    def do_search():
        try:
            sections = run_async(search_phone(phone))
            _send_report(m, f"Phone: +{phone}", "phone", "phone", sections, phone, premium)
        except Exception as e:
            bot.send_message(m.chat.id, f"❌ Ошибка: {e}")
            send_banner_with_menu(m.chat.id)
    threading.Thread(target=do_search, daemon=True).start()

def process_email(m, premium=False):
    email = clean_email(m.text)
    if not email:
        return bot.send_message(m.chat.id, "❌ НЕВЕРНЫЙ EMAIL")
    if not _check_limit(m, premium): return
    if not use_request(m.from_user.id, "email", email, premium):
        bot.send_message(m.chat.id, "❌ НЕВОЗМОЖНО СДЕЛАТЬ ЗАПРОС")
        return
    bot.send_message(m.chat.id, f"⌕ ПОИСК: {email}...")
    def do_search():
        try:
            sections = run_async(search_email(email))
            _send_report(m, f"Email: {email}", "email", "email", sections, email, premium)
        except Exception as e:
            bot.send_message(m.chat.id, f"❌ Ошибка: {e}")
            send_banner_with_menu(m.chat.id)
    threading.Thread(target=do_search, daemon=True).start()

def process_nick(m, premium=False):
    nick = m.text.strip()
    if not nick:
        return bot.send_message(m.chat.id, "❌ ПУСТОЙ НИКНЕЙМ")
    if not premium:
        return bot.send_message(m.chat.id, "❌ ДОСТУПНО ТОЛЬКО В ПРЕМИУМ РЕЖИМЕ\n¤ ПОКУПКА — @thremorr")
    if not _check_limit(m, premium): return
    if not use_request(m.from_user.id, "nick", nick, premium):
        bot.send_message(m.chat.id, "❌ НЕВОЗМОЖНО СДЕЛАТЬ ЗАПРОС")
        return
    bot.send_message(m.chat.id, f"⌕ ПОИСК НИКНЕЙМА: {nick}...")
    def do_search():
        try:
            sections = run_async(search_nick(nick))
            _send_report(m, f"Nick: {nick}", "nick", "nick", sections, nick, premium)
        except Exception as e:
            bot.send_message(m.chat.id, f"❌ Ошибка: {e}")
            send_banner_with_menu(m.chat.id)
    threading.Thread(target=do_search, daemon=True).start()

def process_ip(m, premium=False):
    ip = clean_ip(m.text.strip())
    if not ip:
        return bot.send_message(m.chat.id, "❌ НЕВЕРНЫЙ IP")
    if not premium:
        return bot.send_message(m.chat.id, "❌ ДОСТУПНО ТОЛЬКО В ПРЕМИУМ РЕЖИМЕ\n¤ ПОКУПКА — @thremorr")
    if not _check_limit(m, premium): return
    if not use_request(m.from_user.id, "ip", ip, premium):
        bot.send_message(m.chat.id, "❌ НЕВОЗМОЖНО СДЕЛАТЬ ЗАПРОС")
        return
    bot.send_message(m.chat.id, f"⌕ ПОИСК IP: {ip}...")
    def do_search():
        try:
            sections = run_async(search_ip(ip))
            _send_report(m, f"IP: {ip}", "ip", "ip", sections, ip, premium)
        except Exception as e:
            bot.send_message(m.chat.id, f"❌ Ошибка: {e}")
            send_banner_with_menu(m.chat.id)
    threading.Thread(target=do_search, daemon=True).start()

def process_vk(m, premium=False):
    vk = m.text.strip()
    if not vk:
        return bot.send_message(m.chat.id, "❌ ПУСТОЙ VK ID")
    if not _check_limit(m, premium): return
    if not use_request(m.from_user.id, "vk", vk, premium):
        bot.send_message(m.chat.id, "❌ НЕВОЗМОЖНО СДЕЛАТЬ ЗАПРОС")
        return
    bot.send_message(m.chat.id, f"⌕ ПОИСК VK: {vk}...")
    def do_search():
        try:
            sections = run_async(search_vk(vk))
            _send_report(m, f"VK: {vk}", "vk", "vk", sections, vk, premium)
        except Exception as e:
            bot.send_message(m.chat.id, f"❌ Ошибка: {e}")
            send_banner_with_menu(m.chat.id)
    threading.Thread(target=do_search, daemon=True).start()

def process_tg(m, premium=False):
    tg = m.text.strip()
    if not tg:
        return bot.send_message(m.chat.id, "❌ ПУСТОЙ TG ID")
    if not premium:
        return bot.send_message(m.chat.id, "❌ ДОСТУПНО ТОЛЬКО В ПРЕМИУМ РЕЖИМЕ\n¤ ПОКУПКА — @thremorr")
    if not _check_limit(m, premium): return
    if not use_request(m.from_user.id, "tg", tg, premium):
        bot.send_message(m.chat.id, "❌ НЕВОЗМОЖНО СДЕЛАТЬ ЗАПРОС")
        return
    bot.send_message(m.chat.id, f"⌕ ПОИСК TG: {tg}...")
    def do_search():
        try:
            sections = run_async(search_tg(tg))
            _send_report(m, f"TG: {tg}", "tg", "tg", sections, tg, premium)
        except Exception as e:
            bot.send_message(m.chat.id, f"❌ Ошибка: {e}")
            send_banner_with_menu(m.chat.id)
    threading.Thread(target=do_search, daemon=True).start()

def process_mac(m, premium=False):
    mac = m.text.strip()
    if not mac:
        return bot.send_message(m.chat.id, "❌ ПУСТОЙ MAC")
    if not premium:
        return bot.send_message(m.chat.id, "❌ ДОСТУПНО ТОЛЬКО В ПРЕМИУМ РЕЖИМЕ\n¤ ПОКУПКА — @thremorr")
    if not _check_limit(m, premium): return
    if not use_request(m.from_user.id, "mac", mac, premium):
        bot.send_message(m.chat.id, "❌ НЕВОЗМОЖНО СДЕЛАТЬ ЗАПРОС")
        return
    bot.send_message(m.chat.id, f"⌕ ПОИСК MAC: {mac}...")
    try:
        r = requests.get(f'https://www.macvendorlookup.com/api/v2/{mac}', timeout=15)
        s = r.json()[0]
        res = f"ПРОИЗВОДИТЕЛЬ: {s.get('company','N/A')}\nСТРАНА: {s.get('country','N/A')}"
    except:
        res = "ДАННЫЕ НЕ НАЙДЕНЫ"
    _send_report(m, f"MAC: {mac}", "mac", "mac", [("[MACVENDORLOOKUP]", res)], mac, premium)

def process_egrul(m, premium=False):
    inn = m.text.strip()
    if not inn:
        return bot.send_message(m.chat.id, "❌ ПУСТОЙ ИНН")
    if not premium:
        return bot.send_message(m.chat.id, "❌ ДОСТУПНО ТОЛЬКО В ПРЕМИУМ РЕЖИМЕ\n¤ ПОКУПКА — @thremorr")
    if not _check_limit(m, premium): return
    if not use_request(m.from_user.id, "egrul", inn, premium):
        bot.send_message(m.chat.id, "❌ НЕВОЗМОЖНО СДЕЛАТЬ ЗАПРОС")
        return
    bot.send_message(m.chat.id, f"⌕ ПОИСК ЕГРЮЛ: {inn}...")
    def do_search():
        try:
            sections = run_async(search_egrul(inn))
            _send_report(m, f"EGRUL: {inn}", "egrul", "egrul", sections, inn, premium)
        except Exception as e:
            bot.send_message(m.chat.id, f"❌ Ошибка: {e}")
            send_banner_with_menu(m.chat.id)
    threading.Thread(target=do_search, daemon=True).start()

def process_fio(m, premium=False):
    fio = m.text.strip()
    if not fio:
        return bot.send_message(m.chat.id, "❌ ПУСТОЕ ФИО")
    if not _check_limit(m, premium): return
    if not use_request(m.from_user.id, "fio", fio, premium):
        bot.send_message(m.chat.id, "❌ НЕВОЗМОЖНО СДЕЛАТЬ ЗАПРОС")
        return
    bot.send_message(m.chat.id, f"⌕ ПОИСК ФИО: {fio}...")
    def do_search():
        try:
            sections = run_async(search_fio(fio))
            _send_report(m, f"FIO: {fio}", "fio", "fio", sections, fio, premium)
        except Exception as e:
            bot.send_message(m.chat.id, f"❌ Ошибка: {e}")
            send_banner_with_menu(m.chat.id)
    threading.Thread(target=do_search, daemon=True).start()

def process_car(m, premium=False):
    car = m.text.strip()
    if not car:
        return bot.send_message(m.chat.id, "❌ ПУСТОЙ АВТОНОМЕР/VIN")
    if not premium:
        return bot.send_message(m.chat.id, "❌ ДОСТУПНО ТОЛЬКО В ПРЕМИУМ РЕЖИМЕ\n¤ ПОКУПКА — @thremorr")
    if not _check_limit(m, premium): return
    if not use_request(m.from_user.id, "car", car, premium):
        bot.send_message(m.chat.id, "❌ НЕВОЗМОЖНО СДЕЛАТЬ ЗАПРОС")
        return
    bot.send_message(m.chat.id, f"⌕ ПОИСК АВТО: {car}...")
    def do_search():
        try:
            sections = run_async(search_car(car))
            _send_report(m, f"CAR: {car}", "car", "car", sections, car, premium)
        except Exception as e:
            bot.send_message(m.chat.id, f"❌ Ошибка: {e}")
            send_banner_with_menu(m.chat.id)
    threading.Thread(target=do_search, daemon=True).start()

def process_snils(m, premium=False):
    snils = m.text.strip()
    if not snils:
        return bot.send_message(m.chat.id, "❌ ПУСТОЙ СНИЛС")
    if not premium:
        return bot.send_message(m.chat.id, "❌ ДОСТУПНО ТОЛЬКО В ПРЕМИУМ РЕЖИМЕ\n¤ ПОКУПКА — @thremorr")
    if not _check_limit(m, premium): return
    if not use_request(m.from_user.id, "snils", snils, premium):
        bot.send_message(m.chat.id, "❌ НЕВОЗМОЖНО СДЕЛАТЬ ЗАПРОС")
        return
    bot.send_message(m.chat.id, f"⌕ ПОИСК СНИЛС: {snils}...")
    def do_search():
        try:
            sections = run_async(search_snils(snils))
            _send_report(m, f"SNILS: {snils}", "snils", "snils", sections, snils, premium)
        except Exception as e:
            bot.send_message(m.chat.id, f"❌ Ошибка: {e}")
            send_banner_with_menu(m.chat.id)
    threading.Thread(target=do_search, daemon=True).start()

def process_address(m, premium=False):
    address = m.text.strip()
    if not address:
        return bot.send_message(m.chat.id, "❌ ПУСТОЙ АДРЕС")
    if not premium:
        return bot.send_message(m.chat.id, "❌ ДОСТУПНО ТОЛЬКО В ПРЕМИУМ РЕЖИМЕ\n¤ ПОКУПКА — @thremorr")
    if not _check_limit(m, premium): return
    if not use_request(m.from_user.id, "address", address, premium):
        bot.send_message(m.chat.id, "❌ НЕВОЗМОЖНО СДЕЛАТЬ ЗАПРОС")
        return
    bot.send_message(m.chat.id, f"⌕ ПОИСК АДРЕСА: {address}...")
    def do_search():
        try:
            sections = run_async(search_address(address))
            _send_report(m, f"ADDRESS: {address}", "address", "address", sections, address, premium)
        except Exception as e:
            bot.send_message(m.chat.id, f"❌ Ошибка: {e}")
            send_banner_with_menu(m.chat.id)
    threading.Thread(target=do_search, daemon=True).start()

def process_passport(m, premium=False):
    passport = m.text.strip()
    if not passport:
        return bot.send_message(m.chat.id, "❌ ПУСТОЙ ПАСПОРТ")
    if not premium:
        return bot.send_message(m.chat.id, "❌ ДОСТУПНО ТОЛЬКО В ПРЕМИУМ РЕЖИМЕ\n¤ ПОКУПКА — @thremorr")
    if not _check_limit(m, premium): return
    if not use_request(m.from_user.id, "passport", passport, premium):
        bot.send_message(m.chat.id, "❌ НЕВОЗМОЖНО СДЕЛАТЬ ЗАПРОС")
        return
    bot.send_message(m.chat.id, f"⌕ ПОИСК ПАСПОРТА: {passport}...")
    def do_search():
        try:
            sections = run_async(search_passport(passport))
            _send_report(m, f"PASSPORT: {passport}", "passport", "passport", sections, passport, premium)
        except Exception as e:
            bot.send_message(m.chat.id, f"❌ Ошибка: {e}")
            send_banner_with_menu(m.chat.id)
    threading.Thread(target=do_search, daemon=True).start()

def process_inn(m, premium=False):
    inn = m.text.strip()
    if not inn:
        return bot.send_message(m.chat.id, "❌ ПУСТОЙ ИНН")
    if not premium:
        return bot.send_message(m.chat.id, "❌ ДОСТУПНО ТОЛЬКО В ПРЕМИУМ РЕЖИМЕ\n¤ ПОКУПКА — @thremorr")
    if not _check_limit(m, premium): return
    if not use_request(m.from_user.id, "inn", inn, premium):
        bot.send_message(m.chat.id, "❌ НЕВОЗМОЖНО СДЕЛАТЬ ЗАПРОС")
        return
    bot.send_message(m.chat.id, f"⌕ ПОИСК ИНН: {inn}...")
    def do_search():
        try:
            sections = run_async(search_inn(inn))
            _send_report(m, f"INN: {inn}", "inn", "inn", sections, inn, premium)
        except Exception as e:
            bot.send_message(m.chat.id, f"❌ Ошибка: {e}")
            send_banner_with_menu(m.chat.id)
    threading.Thread(target=do_search, daemon=True).start()

def process_password(m, premium=False):
    password = m.text.strip()
    if not password:
        return bot.send_message(m.chat.id, "❌ ПУСТОЙ ПАРОЛЬ")
    if not premium:
        return bot.send_message(m.chat.id, "❌ ДОСТУПНО ТОЛЬКО В ПРЕМИУМ РЕЖИМЕ\n¤ ПОКУПКА — @thremorr")
    if not _check_limit(m, premium): return
    if not use_request(m.from_user.id, "password", password, premium):
        bot.send_message(m.chat.id, "❌ НЕВОЗМОЖНО СДЕЛАТЬ ЗАПРОС")
        return
    bot.send_message(m.chat.id, f"⌕ ПОИСК ПАРОЛЯ: {password}...")
    def do_search():
        try:
            sections = run_async(search_password(password))
            _send_report(m, f"PASSWORD: {password}", "password", "password", sections, password, premium)
        except Exception as e:
            bot.send_message(m.chat.id, f"❌ Ошибка: {e}")
            send_banner_with_menu(m.chat.id)
    threading.Thread(target=do_search, daemon=True).start()

# ============= РЕФЕРАЛЬНАЯ СИСТЕМА =============

def generate_referral_link(user_id):
    if user_id not in referral_links:
        code = hashlib.md5(f"{user_id}{BOT_TOKEN}".encode()).hexdigest()[:12]
        referral_links[user_id] = code
        save_referral_data()
    return f"https://t.me/{bot.get_me().username}?start=ref_{referral_links[user_id]}"

def process_referral(new_user_id, ref_code):
    inviter_id = None
    for uid, code in referral_links.items():
        if code == ref_code:
            inviter_id = uid
            break
    if not inviter_id or inviter_id == new_user_id:
        return False
    if new_user_id in referral_data and referral_data[new_user_id].get("referrer"):
        return False
    
    referral_data[new_user_id]["referrer"] = inviter_id
    referral_data[new_user_id]["daily_bonus_date"] = None
    save_referral_data()
    
    add_requests(inviter_id, 1)
    
    try:
        bot.send_message(inviter_id, f"♚ по вашей реферальной ссылке зарегистрировался новый пользователь!\nвы получили +1 обычный запрос")
    except:
        pass
    return True

def give_daily_referral_bonus():
    today = datetime.now().date().isoformat()
    for uid, data in list(referral_data.items()):
        if data.get("daily_bonus_date") == today:
            continue
        inviter = data.get("referrer")
        if inviter:
            add_requests(inviter, 1)
            data["daily_bonus_date"] = today
    save_referral_data()

def save_referral_data():
    data = {
        "referral_data": {k: v for k, v in dict(referral_data).items()},
        "referral_links": referral_links
    }
    try:
        with open("referral_data.json", "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    except:
        pass

def load_referral_data():
    global referral_data, referral_links
    try:
        if os.path.exists("referral_data.json"):
            with open("referral_data.json", "r", encoding="utf-8") as f:
                data = json.load(f)
                referral_data = defaultdict(dict, {int(k): v for k, v in data.get("referral_data", {}).items()})
                referral_links = {int(k): v for k, v in data.get("referral_links", {}).items()}
    except:
        pass

load_referral_data()

# ============= РАССЫЛКА =============

def send_broadcast(message_text, admin_id):
    all_users = get_all_users()
    success_count = 0
    fail_count = 0
    blocked_count = 0
    
    for user_id in all_users:
        try:
            bot.send_message(user_id, message_text, parse_mode="HTML")
            success_count += 1
            time.sleep(0.05)
        except Exception as e:
            if "bot was blocked" in str(e) or "user is deactivated" in str(e):
                blocked_count += 1
            else:
                fail_count += 1
    
    bot.send_message(admin_id, f"📢 ОТЧЁТ О РАССЫЛКЕ\n\n✅ ДОСТАВЛЕНО: {success_count}\n❌ ОШИБОК: {fail_count}\n🚫 ЗАБЛОКИРОВАЛИ: {blocked_count}\n👥 ВСЕГО: {len(all_users)}")

pending_broadcast = {}

# ============= АДМИН-ФУНКЦИИ =============

def process_give_requests(message):
    try:
        parts = message.text.strip().split()
        target_id = int(parts[0])
        amount = int(parts[1])
        add_requests(target_id, amount)
        bot.send_message(message.chat.id, f"✅ ПОЛЬЗОВАТЕЛЮ {target_id} ВЫДАНО {amount} ОБЫЧНЫХ ЗАПРОСОВ")
    except:
        bot.send_message(message.chat.id, "❌ ОШИБКА. ИСПОЛЬЗУЙТЕ: ID КОЛИЧЕСТВО")

def process_give_premium(message):
    try:
        parts = message.text.strip().split()
        target_id = int(parts[0])
        amount = parts[1]
        if amount == "unlimited":
            add_premium_requests(target_id, "unlimited")
            bot.send_message(message.chat.id, f"✅ ПОЛЬЗОВАТЕЛЮ {target_id} ВЫДАН БЕЗЛИМИТНЫЙ ПРЕМИУМ")
        else:
            add_premium_requests(target_id, int(amount))
            bot.send_message(message.chat.id, f"✅ ПОЛЬЗОВАТЕЛЮ {target_id} ВЫДАНО {amount} ПРЕМИУМ ЗАПРОСОВ")
    except:
        bot.send_message(message.chat.id, "❌ ОШИБКА. ИСПОЛЬЗУЙТЕ: ID КОЛИЧЕСТВО ИЛИ ID UNLIMITED")

def process_take_requests(message):
    try:
        parts = message.text.strip().split()
        target_id = int(parts[0])
        amount = parts[1]
        if amount == "all":
            remove_requests(target_id, "all")
            bot.send_message(message.chat.id, f"✅ У ПОЛЬЗОВАТЕЛЯ {target_id} ЗАБРАНЫ ВСЕ ОБЫЧНЫЕ ЗАПРОСЫ")
        else:
            remove_requests(target_id, int(amount))
            bot.send_message(message.chat.id, f"✅ У ПОЛЬЗОВАТЕЛЯ {target_id} ЗАБРАНО {amount} ОБЫЧНЫХ ЗАПРОСОВ")
    except:
        bot.send_message(message.chat.id, "❌ ОШИБКА. ИСПОЛЬЗУЙТЕ: ID КОЛИЧЕСТВО ИЛИ ID ALL")

def process_take_premium(message):
    try:
        parts = message.text.strip().split()
        target_id = int(parts[0])
        amount = int(parts[1])
        remove_premium_requests(target_id, amount)
        bot.send_message(message.chat.id, f"✅ У ПОЛЬЗОВАТЕЛЯ {target_id} ЗАБРАНО {amount} ПРЕМИУМ ЗАПРОСОВ")
    except:
        bot.send_message(message.chat.id, "❌ ОШИБКА. ИСПОЛЬЗУЙТЕ: ID КОЛИЧЕСТВО")

def process_create_promo(message):
    try:
        parts = message.text.strip().split()
        code = parts[0].upper()
        amount = parts[1]
        promo_type = parts[2].lower() if len(parts) > 2 else "normal"
        max_uses = int(parts[3]) if len(parts) > 3 else 1
        requests_amount = "unlimited" if amount == "unlimited" else int(amount)
        if create_promocode(code, requests_amount, max_uses, message.from_user.id, promo_type):
            bot.send_message(message.chat.id, f"✅ ПРОМОКОД СОЗДАН:\nКОД: <code>{code}</code>\nТИП: {promo_type}\nЗАПРОСОВ: {requests_amount}\nАКТИВАЦИЙ: {max_uses}", parse_mode="HTML")
        else:
            bot.send_message(message.chat.id, "❌ ПРОМОКОД УЖЕ СУЩЕСТВУЕТ")
    except:
        bot.send_message(message.chat.id, "❌ ОШИБКА. ИСПОЛЬЗУЙТЕ: КОД ЗАПРОСЫ ТИП АКТИВАЦИИ")

def process_activate_promo(message, user_id):
    code = message.text.strip().upper()
    success, msg = use_promocode(user_id, code)
    bot.send_message(message.chat.id, f"{'✅' if success else '❌'} {msg}")
    send_banner_with_menu(message.chat.id)

def process_ban_user(message):
    try:
        target_id = int(message.text.strip())
        if target_id in banned_users:
            banned_users.remove(target_id)
            bot.send_message(message.chat.id, f"✅ ПОЛЬЗОВАТЕЛЬ {target_id} РАЗБАНЕН")
        else:
            banned_users.add(target_id)
            bot.send_message(message.chat.id, f"✅ ПОЛЬЗОВАТЕЛЬ {target_id} ЗАБАНЕН")
        save_user_data()
    except:
        bot.send_message(message.chat.id, "❌ ОШИБКА. ВВЕДИТЕ ID")

def process_user_history(message):
    try:
        target_id = int(message.text.strip())
        history = user_request_history.get(target_id, [])
        if not history:
            bot.send_message(message.chat.id, f"📋 ИСТОРИЯ ЗАПРОСОВ {target_id}\n\n❌ ЗАПРОСОВ НЕТ")
            return
        text = f"📋 ИСТОРИЯ ЗАПРОСОВ {target_id}\n\n"
        for i, req in enumerate(reversed(history[-20:]), 1):
            date = req.get('date', '—')[:16]
            qtype = req.get('query_type', '—').upper()
            qvalue = req.get('query_value', '—')[:50]
            req_type = req.get('used', 'normal')
            icon = "★" if 'премиум' in req_type else "⌕"
            text += f"\n{i:2d}. {icon} {qtype}\n   └─ {qvalue}\n   └─ {date}\n"
        text += f"\n▣ ВСЕГО: {len(history)}"
        bot.send_message(message.chat.id, text, parse_mode="HTML")
    except:
        bot.send_message(message.chat.id, "❌ ВВЕДИТЕ ID")

def process_broadcast(message):
    admin_id = message.from_user.id
    if not is_admin(admin_id):
        return
    broadcast_text = message.text.strip()
    if not broadcast_text:
        bot.send_message(message.chat.id, "❌ ТЕКСТ ПУСТ")
        return
    confirm_markup = types.InlineKeyboardMarkup(row_width=2)
    confirm_markup.add(
        types.InlineKeyboardButton("✅ ОТПРАВИТЬ", callback_data=f"confirm_broadcast_{admin_id}"),
        types.InlineKeyboardButton("❌ ОТМЕНА", callback_data="cancel_broadcast")
    )
    bot.send_message(message.chat.id, f"📢 ПОДТВЕРЖДЕНИЕ РАССЫЛКИ\n\n{broadcast_text[:500]}\n\nОТПРАВИТЬ ВСЕМ?", parse_mode="HTML", reply_markup=confirm_markup)
    pending_broadcast[admin_id] = broadcast_text

def process_user_info(message):
    try:
        target_id = int(message.text.strip())
        stats = get_user_stats()
        if target_id in stats:
            s = stats[target_id]
            text = f"👤 <b>ПОЛЬЗОВАТЕЛЬ {target_id}</b>\n\n📊 ЕЖЕДНЕВНЫХ: {s['daily_used']}/4\n★ ПРЕМИУМ: {s['premium_left']}\n📈 ВСЕГО ЗАПРОСОВ: {s['total_queries']}\n👑 АДМИН: {'ДА' if s['is_admin'] else 'НЕТ'}"
            bot.send_message(message.chat.id, text, parse_mode="HTML")
        else:
            bot.send_message(message.chat.id, f"❌ ПОЛЬЗОВАТЕЛЬ {target_id} НЕ НАЙДЕН")
    except:
        bot.send_message(message.chat.id, "❌ ОШИБКА. ВВЕДИТЕ ID")

def show_profile(chat_id, user_id, message_id=None):
    normal_left = get_user_requests_left(user_id, premium=False)
    premium_left = get_user_requests_left(user_id, premium=True)
    can, status = can_make_request(user_id)
    total_queries = len(user_request_history.get(user_id, []))
    invited_count = sum(1 for uid, data in referral_data.items() if data.get("referrer") == user_id)
    ref_link = generate_referral_link(user_id)
    
    status_icon = "≡" if is_admin(user_id) else "◎"
    text = f"⟡ ПРОФИЛЬ {user_id}\n\n{status_icon} СТАТУС: {status.upper()}\n⌕ ОБЫЧНЫЕ: {normal_left}\n★ ПРЕМИУМ: {premium_left}\n▣ ВСЕГО: {total_queries}\n⌁ ПРИГЛАШЕНО: {invited_count}\n\n⌁ РЕФЕРАЛЬНАЯ ССЫЛКА:\n<code>{ref_link}</code>\n\n+1 ОБЫЧНЫЙ ЗАПРОС В ДЕНЬ\n\n¤ ПОКУПКА — @thremorr"
    
    if message_id:
        try:
            bot.edit_message_text(text, chat_id, message_id, reply_markup=get_main_menu(user_id), parse_mode="HTML")
        except:
            bot.send_message(chat_id, text, reply_markup=get_main_menu(user_id), parse_mode="HTML")
    else:
        bot.send_message(chat_id, text, reply_markup=get_main_menu(user_id), parse_mode="HTML")

def show_prices(chat_id, message_id=None):
    normal_text = "¤ ОБЫЧНЫЕ ЗАПРОСЫ ¤\n\n"
    for amount, price in NORMAL_PRICES.items():
        if amount == "unlimited":
            normal_text += f"∞ ЗАПРОСОВ → {price} ★\n"
        else:
            normal_text += f"{amount} ЗАПРОСОВ → {price} ★\n"
    
    premium_text = "★ ПРЕМИУМ ЗАПРОСЫ ★\n\n"
    for amount, price in PREMIUM_PRICES.items():
        if amount == "unlimited":
            premium_text += f"∞ ЗАПРОСОВ → {price} ★\n"
        else:
            premium_text += f"{amount} ЗАПРОСОВ → {price} ★\n"
    
    text = normal_text + "\n" + premium_text + "\n¤ ПОКУПКА — @thremorr"
    
    if message_id:
        try:
            bot.edit_message_text(text, chat_id, message_id, reply_markup=get_main_menu(chat_id), parse_mode="HTML")
        except:
            bot.send_message(chat_id, text, reply_markup=get_main_menu(chat_id), parse_mode="HTML")
    else:
        bot.send_message(chat_id, text, reply_markup=get_main_menu(chat_id), parse_mode="HTML")

def show_promo_prompt(chat_id, user_id):
    msg = bot.send_message(chat_id, "⟡ ВВЕДИТЕ ПРОМОКОД:", parse_mode="HTML")
    pending_prompt_msg[chat_id] = msg.message_id
    bot.register_next_step_handler(msg, lambda m: process_activate_promo(m, user_id))

def show_ai_activated(chat_id, message_id=None):
    ai_sessions.add(chat_id)
    if message_id:
        try:
            bot.delete_message(chat_id, message_id)
        except:
            pass
    bot.send_message(chat_id, "⌬ AI ASSISTANT АКТИВИРОВАН\n💬 ВОПРОСЫ СЮДА. /exit ДЛЯ ВЫХОДА", parse_mode="HTML")

def show_referral_link(chat_id, user_id, message_id=None):
    ref_link = generate_referral_link(user_id)
    invited_count = sum(1 for uid, data in referral_data.items() if data.get("referrer") == user_id)
    text = f"♚ РЕФЕРАЛЬНАЯ ССЫЛКА\n\n<code>{ref_link}</code>\n\nПРИГЛАШЕНО: {invited_count}\n+1 ОБЫЧНЫЙ ЗАПРОС В ДЕНЬ"
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("← НАЗАД", callback_data="back_main"))
    if message_id:
        try:
            bot.edit_message_text(text, chat_id, message_id, reply_markup=markup, parse_mode="HTML")
        except:
            bot.send_message(chat_id, text, reply_markup=markup, parse_mode="HTML")
    else:
        bot.send_message(chat_id, text, reply_markup=markup, parse_mode="HTML")

def process_free_requests(chat_id, user_id, message_id=None):
    is_member = check_free_channel_member(user_id)
    already_got = free_bonus_given[user_id]
    
    text = f"♚ БЕСПЛАТНЫЕ ЗАПРОСЫ\n\nПОДПИШИТЕСЬ НА КАНАЛ И ПОЛУЧИТЕ +2 ЗАПРОСА:\n{FREE_REQUESTS_CHANNEL['link']}\n\n"
    
    if is_member and not already_got:
        text += "✓ ВЫ ПОДПИСАНЫ! НАЖМИТЕ «ПОЛУЧИТЬ»"
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("✓ ПОЛУЧИТЬ 2 ЗАПРОСА", callback_data="claim_free_bonus"))
        markup.add(types.InlineKeyboardButton("← НАЗАД", callback_data="back_main"))
    elif already_got:
        text += "⌁ БОНУС УЖЕ ПОЛУЧЕН"
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("← НАЗАД", callback_data="back_main"))
    else:
        text += "⌁ ПОДПИШИТЕСЬ И НАЖМИТЕ «ПРОВЕРИТЬ»"
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("🔄 ПРОВЕРИТЬ ПОДПИСКУ", callback_data="check_free_channel"))
        markup.add(types.InlineKeyboardButton("← НАЗАД", callback_data="back_main"))
    
    if message_id:
        try:
            bot.edit_message_text(text, chat_id, message_id, reply_markup=markup, parse_mode="HTML")
        except:
            bot.send_message(chat_id, text, reply_markup=markup, parse_mode="HTML")
    else:
        bot.send_message(chat_id, text, reply_markup=markup, parse_mode="HTML")

def process_ai(m):
    uid = m.from_user.id
    if uid not in ai_sessions: return
    text = m.text.strip()
    if text.lower() == '/exit':
        ai_sessions.discard(uid)
        ai_histories.pop(uid, None)
        return send_banner_with_menu(m.chat.id, "⌬ СЕССИЯ ЗАВЕРШЕНА")
    try:
        bot.delete_message(m.chat.id, m.message_id)
    except:
        pass
    wait = bot.send_message(m.chat.id, "💭 ...")
    def _do():
        try:
            history = ai_histories.get(uid, [])
            reply = run_async(ask_ai(text, history))
            history.append({"role": "user", "content": text})
            history.append({"role": "assistant", "content": reply})
            ai_histories[uid] = history[-20:]
        except Exception as e:
            reply = f"❌ ОШИБКА: {e}"
        try:
            bot.delete_message(m.chat.id, wait.message_id)
        except:
            pass
        for chunk in [reply[i:i+4000] for i in range(0, len(reply), 4000)]:
            bot.send_message(m.chat.id, chunk, parse_mode="HTML")
        if uid in ai_sessions:
            bot.register_next_step_handler(m, process_ai)
    threading.Thread(target=_do, daemon=True).start()

# ============= МЕНЮ =============
def get_main_menu(user_id):
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.row(
        types.InlineKeyboardButton("⌕ ПРОБИВ", callback_data="probitie_menu"),
        types.InlineKeyboardButton("◎ ПРОФИЛЬ", callback_data="profile")
    )
    markup.row(
        types.InlineKeyboardButton("⌁ РЕФЕРАЛЬНАЯ ССЫЛКА", callback_data="referral_link"),
        types.InlineKeyboardButton("¤ ПРАЙС", callback_data="prices")
    )
    markup.row(
        types.InlineKeyboardButton("⟡ ПРОМОКОД", callback_data="activate_promo"),
        types.InlineKeyboardButton("♚ БЕСПЛАТНЫЕ ЗАПРОСЫ", callback_data="free_requests")
    )
    if is_admin(user_id):
        markup.row(types.InlineKeyboardButton("≡ АДМИН-ПАНЕЛЬ", callback_data="admin_panel"))
    return markup

def get_probitie_menu():
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.row(
        types.InlineKeyboardButton("⌕ ОБЫЧНЫЙ ПОИСК", callback_data="normal_search"),
        types.InlineKeyboardButton("⌕ ПРЕМИУМ ПОИСК", callback_data="premium_search")
    )
    markup.row(types.InlineKeyboardButton("← НАЗАД", callback_data="back_main"))
    return markup

def get_normal_search_menu():
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.row(
        types.InlineKeyboardButton("⌁ НОМЕР", callback_data="phone"),
        types.InlineKeyboardButton("⌁ ПОЧТА", callback_data="email")
    )
    markup.row(
        types.InlineKeyboardButton("⌁ ВК АЙДИ", callback_data="vk"),
        types.InlineKeyboardButton("⌁ ФИО", callback_data="fio")
    )
    markup.row(types.InlineKeyboardButton("← НАЗАД", callback_data="probitie_menu"))
    return markup

def get_premium_search_menu():
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.row(
        types.InlineKeyboardButton("⌁ НОМЕР", callback_data="phone"),
        types.InlineKeyboardButton("⌁ ПОЧТА", callback_data="email")
    )
    markup.row(
        types.InlineKeyboardButton("⌁ НИК", callback_data="nick"),
        types.InlineKeyboardButton("⌁ ТГ АЙДИ", callback_data="tg")
    )
    markup.row(
        types.InlineKeyboardButton("⌁ ВК АЙДИ", callback_data="vk"),
        types.InlineKeyboardButton("⌁ АЙПИ", callback_data="ip")
    )
    markup.row(
        types.InlineKeyboardButton("⌁ МАК", callback_data="mac"),
        types.InlineKeyboardButton("⌁ ИНН", callback_data="inn")
    )
    markup.row(
        types.InlineKeyboardButton("⌁ СНИЛС", callback_data="snils"),
        types.InlineKeyboardButton("⌁ ПАСПОРТ", callback_data="passport")
    )
    markup.row(
        types.InlineKeyboardButton("⌁ АВТО", callback_data="car"),
        types.InlineKeyboardButton("⌁ АДРЕС", callback_data="address")
    )
    markup.row(
        types.InlineKeyboardButton("⌁ ПАРОЛЬ", callback_data="password"),
        types.InlineKeyboardButton("⌁ ЕГРЮЛ", callback_data="egrul")
    )
    markup.row(types.InlineKeyboardButton("← НАЗАД", callback_data="probitie_menu"))
    return markup

def get_admin_menu():
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.row(
        types.InlineKeyboardButton("✚ ВЫДАТЬ ОБЫЧНЫЕ", callback_data="admin_give"),
        types.InlineKeyboardButton("★ ВЫДАТЬ ПРЕМИУМ", callback_data="admin_give_premium")
    )
    markup.row(
        types.InlineKeyboardButton("⨯ ЗАБРАТЬ ОБЫЧНЫЕ", callback_data="admin_take"),
        types.InlineKeyboardButton("⨯ ЗАБРАТЬ ПРЕМИУМ", callback_data="admin_take_premium")
    )
    markup.row(
        types.InlineKeyboardButton("⟡ СОЗДАТЬ ПРОМО", callback_data="admin_create_promo"),
        types.InlineKeyboardButton("⟠ СТАТИСТИКА", callback_data="admin_stats")
    )
    markup.row(
        types.InlineKeyboardButton("⦸ БАН", callback_data="admin_ban"),
        types.InlineKeyboardButton("≡ ПОЛЬЗОВАТЕЛИ", callback_data="admin_users")
    )
    markup.row(
        types.InlineKeyboardButton("📋 ИСТОРИЯ ЗАПРОСОВ", callback_data="admin_history"),
        types.InlineKeyboardButton("📢 РАССЫЛКА", callback_data="admin_broadcast")
    )
    markup.row(types.InlineKeyboardButton("← НАЗАД", callback_data="back_main"))
    return markup

def send_banner_with_menu(chat_id, status=None, clear_ai=False):
    if clear_ai:
        ai_sessions.discard(chat_id)
        ai_histories.pop(chat_id, None)
    if status:
        bot.send_message(chat_id, status, parse_mode="HTML")
    if chat_id in last_menu_msg:
        try:
            bot.delete_message(chat_id, last_menu_msg[chat_id])
        except:
            pass
        del last_menu_msg[chat_id]
    m = bot.send_message(chat_id, "⟡ INFO CLEARANCE ⟡\n⌕ СТРУКТУРИРОВАННЫЙ OSINT", reply_markup=get_main_menu(chat_id))
    last_menu_msg[chat_id] = m.message_id

def send_admin_panel(chat_id):
    m = bot.send_message(chat_id, "≡ АДМИН-ПАНЕЛЬ\n⌕ ВЫБЕРИТЕ ДЕЙСТВИЕ:", parse_mode="HTML", reply_markup=get_admin_menu())
    last_menu_msg[chat_id] = m.message_id

# ============= КОМАНДЫ =============
@bot.message_handler(commands=['start'])
def start(m):
    uid = m.from_user.id
    
    if len(m.text.split()) > 1:
        ref_code = m.text.split()[1]
        if ref_code.startswith("ref_"):
            process_referral(uid, ref_code[4:])
    
    if is_admin(uid):
        send_banner_with_menu(m.chat.id, "⟡ ДОСТУП ПОЛУЧЕН (АДМИН)")
        return
    if is_member_all(uid):
        send_banner_with_menu(m.chat.id, "⟡ ДОСТУП ПОЛУЧЕН")
        return
    
    captcha = get_random_captcha()
    user_captcha[uid] = captcha["a"]
    bot.send_message(m.chat.id, "⟡ INFO CLEARANCE ⟡\n\n⌕ ДЛЯ ДОСТУПА РЕШИТЕ:\n<b>" + captcha['q'] + "</b>", parse_mode="HTML")

@bot.message_handler(commands=['admin', 'ppnl'])
def admin_panel(m):
    uid = m.from_user.id
    if is_admin(uid):
        send_admin_panel(m.chat.id)
    else:
        bot.send_message(m.chat.id, "⛔ НЕТ ДОСТУПА")

@bot.message_handler(func=lambda m: m.from_user.id in user_captcha)
def captcha_check(m):
    uid = m.from_user.id
    if uid not in user_captcha: return
    if m.text.strip() == user_captcha[uid]:
        del user_captcha[uid]
        send_banner_with_menu(m.chat.id, "⟡ ДОСТУП ПОЛУЧЕН")
    else:
        captcha = get_random_captcha()
        user_captcha[uid] = captcha["a"]
        bot.send_message(m.chat.id, "❌ НЕВЕРНО! ПОПРОБУЙТЕ:\n<b>" + captcha['q'] + "</b>", parse_mode="HTML")

@bot.message_handler(commands=['exit'])
def exit_cmd(m):
    uid = m.from_user.id
    if uid in ai_sessions:
        ai_sessions.discard(uid)
        ai_histories.pop(uid, None)
        send_banner_with_menu(m.chat.id, "⌬ AI СЕССИЯ ЗАВЕРШЕНА")
    else:
        bot.send_message(m.chat.id, "⌕ НЕТ АКТИВНОЙ AI СЕССИИ")

# ============= CALLBACK =============
@bot.callback_query_handler(func=lambda c: True)
def callback(c):
    uid = c.from_user.id
    if uid in banned_users:
        return bot.answer_callback_query(c.id, "⛔ ВЫ ЗАБАНЕНЫ")
    if uid in user_captcha:
        return bot.answer_callback_query(c.id, "🔒 СНАЧАЛА ПРОЙДИТЕ КАПЧУ")
    
    data = c.data
    chat_id = c.message.chat.id
    msg_id = c.message.message_id
    
    if data == "check_member_all":
        if is_member_all(uid):
            bot.answer_callback_query(c.id, "✅ Подписка подтверждена! Используйте /start")
            bot.delete_message(chat_id, msg_id)
            send_banner_with_menu(chat_id, "⟡ ДОСТУП ПОЛУЧЕН")
        else:
            bot.answer_callback_query(c.id, "❌ Подпишитесь на все каналы", show_alert=True)
        return
    
    if data == "back_main":
        try:
            bot.delete_message(chat_id, msg_id)
        except:
            pass
        send_banner_with_menu(chat_id)
    
    elif data == "probitie_menu":
        try:
            bot.delete_message(chat_id, msg_id)
        except:
            pass
        m = bot.send_message(chat_id, "⌕ ВЫБЕРИТЕ РЕЖИМ ПОИСКА:", reply_markup=get_probitie_menu())
        last_menu_msg[chat_id] = m.message_id
    
    elif data == "normal_search":
        try:
            bot.delete_message(chat_id, msg_id)
        except:
            pass
        m = bot.send_message(chat_id, "⌕ ОБЫЧНЫЙ ПОИСК\n⌁ ВЫБЕРИТЕ ТИП:", reply_markup=get_normal_search_menu())
        last_menu_msg[chat_id] = m.message_id
        search_mode[uid] = "normal"
    
    elif data == "premium_search":
        try:
            bot.delete_message(chat_id, msg_id)
        except:
            pass
        m = bot.send_message(chat_id, "⌕ ПРЕМИУМ ПОИСК\n⌁ ВЫБЕРИТЕ ТИП:", reply_markup=get_premium_search_menu())
        last_menu_msg[chat_id] = m.message_id
        search_mode[uid] = "premium"
    
    elif data == "admin_panel" and is_admin(uid):
        try:
            bot.delete_message(chat_id, msg_id)
        except:
            pass
        send_admin_panel(chat_id)
    
    elif data == "profile":
        show_profile(chat_id, uid, msg_id)
    
    elif data == "referral_link":
        show_referral_link(chat_id, uid, msg_id)
    
    elif data == "prices":
        show_prices(chat_id, msg_id)
    
    elif data == "activate_promo":
        show_promo_prompt(chat_id, uid)
    
    elif data == "free_requests":
        process_free_requests(chat_id, uid, msg_id)
    
    elif data == "check_free_channel":
        if check_free_channel_member(uid):
            process_free_requests(chat_id, uid, msg_id)
        else:
            bot.answer_callback_query(c.id, "❌ ВЫ НЕ ПОДПИСАНЫ НА КАНАЛ", show_alert=True)
    
    elif data == "claim_free_bonus":
        success, msg = give_free_requests_bonus(uid)
        if success:
            bot.answer_callback_query(c.id, msg, show_alert=True)
            show_profile(chat_id, uid, msg_id)
        else:
            bot.answer_callback_query(c.id, msg, show_alert=True)
            process_free_requests(chat_id, uid, msg_id)
    
    elif data == "admin_give" and is_admin(uid):
        msg = bot.send_message(chat_id, "✚ ВЫДАТЬ ОБЫЧНЫЕ\n⌁ ВВЕДИТЕ: ID КОЛИЧЕСТВО\nПРИМЕР: <code>123456789 10</code>", parse_mode="HTML")
        pending_prompt_msg[chat_id] = msg.message_id
        bot.register_next_step_handler(msg, process_give_requests)
    
    elif data == "admin_give_premium" and is_admin(uid):
        msg = bot.send_message(chat_id, "★ ВЫДАТЬ ПРЕМИУМ\n⌁ ВВЕДИТЕ: ID КОЛИЧЕСТВО ИЛИ ID UNLIMITED\nПРИМЕР: <code>123456789 10</code>", parse_mode="HTML")
        pending_prompt_msg[chat_id] = msg.message_id
        bot.register_next_step_handler(msg, process_give_premium)
    
    elif data == "admin_take" and is_admin(uid):
        msg = bot.send_message(chat_id, "⨯ ЗАБРАТЬ ОБЫЧНЫЕ\n⌁ ВВЕДИТЕ: ID КОЛИЧЕСТВО ИЛИ ID ALL\nПРИМЕР: <code>123456789 2</code> ИЛИ <code>123456789 all</code>", parse_mode="HTML")
        pending_prompt_msg[chat_id] = msg.message_id
        bot.register_next_step_handler(msg, process_take_requests)
    
    elif data == "admin_take_premium" and is_admin(uid):
        msg = bot.send_message(chat_id, "⨯ ЗАБРАТЬ ПРЕМИУМ\n⌁ ВВЕДИТЕ: ID КОЛИЧЕСТВО\nПРИМЕР: <code>123456789 10</code>", parse_mode="HTML")
        pending_prompt_msg[chat_id] = msg.message_id
        bot.register_next_step_handler(msg, process_take_premium)
    
    elif data == "admin_create_promo" and is_admin(uid):
        msg = bot.send_message(chat_id, "⟡ СОЗДАТЬ ПРОМОКОД\n⌁ ВВЕДИТЕ: КОД ЗАПРОСЫ ТИП АКТИВАЦИИ\nПРИМЕР: <code>PROMO2024 10 premium 5</code>", parse_mode="HTML")
        pending_prompt_msg[chat_id] = msg.message_id
        bot.register_next_step_handler(msg, process_create_promo)
    
    elif data == "admin_stats" and is_admin(uid):
        stats = get_user_stats()
        total_users = len(stats)
        total_queries = sum(s['total_queries'] for s in stats.values())
        active_today = sum(1 for s in stats.values() if s['daily_used'] > 0)
        text = "⟠ СТАТИСТИКА ⟠\n\n◉ ПОЛЬЗОВАТЕЛЕЙ: {}\n⇧ ЗАПРОСОВ: {}\n★ АКТИВНЫХ СЕГОДНЯ: {}".format(total_users, total_queries, active_today)
        try:
            bot.edit_message_text(text, chat_id, msg_id, reply_markup=get_admin_menu(), parse_mode="HTML")
        except:
            bot.send_message(chat_id, text, reply_markup=get_admin_menu(), parse_mode="HTML")
    
    elif data == "admin_ban" and is_admin(uid):
        msg = bot.send_message(chat_id, "⦸ БАН/РАЗБАН\n⌁ ВВЕДИТЕ ID:", parse_mode="HTML")
        pending_prompt_msg[chat_id] = msg.message_id
        bot.register_next_step_handler(msg, process_ban_user)
    
    elif data == "admin_users" and is_admin(uid):
        stats = get_user_stats()
        if not stats:
            try:
                bot.edit_message_text("≡ СПИСОК ПОЛЬЗОВАТЕЛЕЙ\n\n❌ НЕТ ПОЛЬЗОВАТЕЛЕЙ", chat_id, msg_id, reply_markup=get_admin_menu(), parse_mode="HTML")
            except:
                bot.send_message(chat_id, "≡ СПИСОК ПОЛЬЗОВАТЕЛЕЙ\n\n❌ НЕТ ПОЛЬЗОВАТЕЛЕЙ", reply_markup=get_admin_menu(), parse_mode="HTML")
            return
        sorted_users = sorted(stats.items(), key=lambda x: x[1]['total_queries'], reverse=True)
        text = "≡ СПИСОК ПОЛЬЗОВАТЕЛЕЙ\n\n"
        for uid_user, s in sorted_users[:50]:
            admin_mark = " 👑" if s['is_owner'] else " ⭐" if s['is_admin'] else ""
            text += f"<code>{uid_user}</code> — {s['total_queries']} запросов{admin_mark}\n"
        if len(sorted_users) > 50:
            text += f"\n... и ещё {len(sorted_users)-50} пользователей"
        markup = get_admin_menu()
        markup.row(types.InlineKeyboardButton("📋 ЭКСПОРТ ВСЕХ", callback_data="export_users"))
        try:
            bot.edit_message_text(text, chat_id, msg_id, reply_markup=markup, parse_mode="HTML")
        except:
            bot.send_message(chat_id, text, reply_markup=markup, parse_mode="HTML")
    
    elif data == "export_users" and is_admin(uid):
        stats = get_user_stats()
        if not stats:
            bot.answer_callback_query(c.id, "❌ НЕТ ПОЛЬЗОВАТЕЛЕЙ")
            return
        output = StringIO()
        writer = csv.writer(output)
        writer.writerow(["ID", "Всего запросов", "Использовано сегодня", "Премиум осталось", "Админ", "Владелец"])
        for uid_user, s in sorted(stats.items(), key=lambda x: x[1]['total_queries'], reverse=True):
            writer.writerow([uid_user, s['total_queries'], s['daily_used'], s['premium_left'], "Да" if s['is_admin'] else "Нет", "Да" if s['is_owner'] else "Нет"])
        output.seek(0)
        bot.send_document(chat_id, ("users.csv", output.getvalue().encode('utf-8')), caption=f"📊 ЭКСПОРТ ПОЛЬЗОВАТЕЛЕЙ\nВсего: {len(stats)} пользователей", reply_markup=get_admin_menu())
        bot.answer_callback_query(c.id, "✅ Файл отправлен")
    
    elif data == "admin_user_info" and is_admin(uid):
        msg = bot.send_message(chat_id, "◉ ИНФО ПОЛЬЗОВАТЕЛЯ\n⌁ ВВЕДИТЕ ID:", parse_mode="HTML")
        pending_prompt_msg[chat_id] = msg.message_id
        bot.register_next_step_handler(msg, process_user_info)
    
    elif data == "admin_history" and is_owner(uid):
        msg = bot.send_message(chat_id, "📋 ВВЕДИТЕ ID ПОЛЬЗОВАТЕЛЯ ДЛЯ ПРОСМОТРА ИСТОРИИ:", parse_mode="HTML")
        pending_prompt_msg[chat_id] = msg.message_id
        bot.register_next_step_handler(msg, process_user_history)
    
    elif data == "admin_broadcast" and is_admin(uid):
        msg = bot.send_message(chat_id, "📢 ВВЕДИТЕ ТЕКСТ РАССЫЛКИ:", parse_mode="HTML")
        pending_prompt_msg[chat_id] = msg.message_id
        bot.register_next_step_handler(msg, process_broadcast)
    
    elif data.startswith("confirm_broadcast_"):
        if not is_admin(uid):
            return
        admin_id = int(data.replace("confirm_broadcast_", ""))
        if uid in pending_broadcast:
            threading.Thread(target=send_broadcast, args=(pending_broadcast[uid], uid)).start()
            del pending_broadcast[uid]
            bot.answer_callback_query(c.id, "✅ РАССЫЛКА НАЧАТА")
            bot.delete_message(chat_id, msg_id)
        else:
            bot.answer_callback_query(c.id, "❌ НЕТ ТЕКСТА")
    
    elif data == "cancel_broadcast":
        if uid in pending_broadcast:
            del pending_broadcast[uid]
        bot.answer_callback_query(c.id, "❌ ОТМЕНЕНО")
        bot.delete_message(chat_id, msg_id)
        send_banner_with_menu(chat_id)
    
    elif data in ["email","nick","phone","ip","vk","tg","mac","inn","egrul","fio","car","snils","address","passport","password"]:
        prompts = {
            "email":"✉ EMAIL:", "nick":"⌁ НИКНЕЙМ:", "phone":"⌁ НОМЕР:",
            "ip":"⌁ IP:", "vk":"⌁ VK ID:", "tg":"⌁ TG ID:", "mac":"⌁ MAC:",
            "inn":"⌁ ИНН:", "egrul":"⌁ ИНН:", "fio":"⌁ ФИО:",
            "car":"⌁ АВТО:", "snils":"⌁ СНИЛС:", "address":"⌁ АДРЕС:",
            "passport":"⌁ ПАСПОРТ:", "password":"⌁ ПАРОЛЬ:"
        }
        handlers = {
            "email":process_email, "nick":process_nick, "phone":process_phone,
            "ip":process_ip, "vk":process_vk, "tg":process_tg, "mac":process_mac,
            "inn":process_inn, "egrul":process_egrul, "fio":process_fio,
            "car":process_car, "snils":process_snils, "address":process_address,
            "passport":process_passport, "password":process_password
        }
        premium_types = ["nick", "tg", "ip", "mac", "inn", "egrul", "car", "snils", "address", "passport", "password"]
        is_premium = data in premium_types or search_mode.get(uid, "normal") == "premium"
        msg = bot.send_message(chat_id, prompts[data])
        pending_prompt_msg[chat_id] = msg.message_id
        bot.register_next_step_handler(msg, lambda m: handlers[data](m, premium=is_premium))
    
    bot.answer_callback_query(c.id)

# ============= ЗАПУСК =============
if __name__ == "__main__":
    print("🚀 INFO CLEARANCE БОТ ЗАПУЩЕН")
    print("👑 АДМИНЫ:", ADMIN_IDS)
    print("⭐ ВЛАДЕЛЕЦ:", OWNER_ID)
    try:
        bot.remove_webhook()
    except:
        pass
    while True:
        try:
            bot.infinity_polling(timeout=30, allowed_updates=["message", "callback_query"])
            break
        except Exception as e:
            print(f"ОШИБКА: {e}")
            time.sleep(5)
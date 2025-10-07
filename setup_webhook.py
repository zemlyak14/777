#!/usr/bin/env python3
"""
Скрипт для настройки webhook в ЮKassa
"""
import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()

# Получаем учетные данные из config.py
try:
    from config import YOOKASSA_SHOP_ID, YOOKASSA_SECRET_KEY
    shop_id = YOOKASSA_SHOP_ID
    secret_key = YOOKASSA_SECRET_KEY
except ImportError:
    print("❌ Не найден файл config.py с учетными данными ЮKassa")
    exit(1)

if not shop_id or not secret_key:
    print("❌ Не найдены учетные данные ЮKassa в config.py")
    exit(1)

print(f"🔑 Shop ID: {shop_id}")
print(f"🔑 Secret Key: {secret_key[:10]}...")

# URL для webhook
webhook_url = "http://147.45.214.68:5001/webhook/yookassa"

# Проверяем текущие webhook'и
print("\n📋 Проверяем текущие webhook'и...")

try:
    # Получаем список webhook'ов
    response = requests.get(
        "https://api.yookassa.ru/v3/webhooks",
        auth=(shop_id, secret_key),
        headers={"Content-Type": "application/json"}
    )
    
    if response.status_code == 200:
        webhooks = response.json()
        print(f"✅ Найдено webhook'ов: {len(webhooks.get('items', []))}")
        
        for webhook in webhooks.get('items', []):
            print(f"  - ID: {webhook['id']}")
            print(f"    URL: {webhook['event']}")
            print(f"    События: {webhook.get('event', 'N/A')}")
            print(f"    URL: {webhook.get('url', 'N/A')}")
            print()
    else:
        print(f"❌ Ошибка получения webhook'ов: {response.status_code}")
        print(f"Ответ: {response.text}")
        
except Exception as e:
    print(f"❌ Ошибка при проверке webhook'ов: {e}")

# Создаем новый webhook
print("\n🔧 Создаем новый webhook...")

webhook_data = {
    "event": "payment.succeeded",
    "url": webhook_url
}

try:
    response = requests.post(
        "https://api.yookassa.ru/v3/webhooks",
        auth=(shop_id, secret_key),
        headers={"Content-Type": "application/json"},
        data=json.dumps(webhook_data)
    )
    
    if response.status_code == 200:
        webhook = response.json()
        print(f"✅ Webhook успешно создан!")
        print(f"  ID: {webhook['id']}")
        print(f"  URL: {webhook['url']}")
        print(f"  Событие: {webhook['event']}")
    else:
        print(f"❌ Ошибка создания webhook: {response.status_code}")
        print(f"Ответ: {response.text}")
        
except Exception as e:
    print(f"❌ Ошибка при создании webhook: {e}")

print("\n📝 Инструкции:")
print("1. Замените 'your-domain.com' на ваш реальный домен")
print("2. Убедитесь, что ваш сервер доступен по HTTPS")
print("3. Webhook должен быть доступен по адресу: https://your-domain.com/webhook")
print("4. Ваш webhook_handler.py должен быть запущен и доступен")

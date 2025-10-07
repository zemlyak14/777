#!/usr/bin/env python3
"""
Скрипт для обработки завершенных платежей, которые не были обработаны webhook'ом
"""
import asyncio
from database import SessionLocal, Payment, User, Subscription
from xui_client import XUIClient
from datetime import datetime, timedelta
from config import TARIFFS

async def process_pending_payments():
    """Обрабатывает все завершенные платежи, которые не были обработаны"""
    db = SessionLocal()
    xui_client = XUIClient()
    
    try:
        # Находим все завершенные платежи, которые не были обработаны
        pending_payments = db.query(Payment).filter(
            Payment.status == 'succeeded',
            Payment.completed_at.isnot(None)
        ).all()
        
        print(f"Найдено завершенных платежей: {len(pending_payments)}")
        
        for payment in pending_payments:
            print(f"\n--- Обрабатываем платеж {payment.id} ---")
            
            # Находим пользователя
            user = db.query(User).filter(User.id == payment.user_id).first()
            if not user:
                print(f"❌ Пользователь не найден для платежа {payment.id}")
                continue
                
            print(f"Пользователь: {user.full_name} (@{user.telegram_id})")
            
            # Проверяем, есть ли уже активная подписка
            active_sub = db.query(Subscription).filter(
                Subscription.user_id == user.id,
                Subscription.status == 'active'
            ).first()
            
            if active_sub:
                print(f"У пользователя уже есть активная подписка: {active_sub.id}")
                
                # Проверяем, нужно ли продлить
                if active_sub.expires_at < datetime.utcnow() + timedelta(days=1):
                    print("Подписка истекает в течение дня, продлеваем...")
                    
                    # Продлеваем подписку
                    tariff = TARIFFS.get(payment.subscription_type, TARIFFS['test'])
                    old_expires = active_sub.expires_at
                    active_sub.expires_at = active_sub.expires_at + timedelta(days=tariff['days'])
                    db.commit()
                    
                    print(f"✅ Подписка продлена!")
                    print(f"  Было: {old_expires}")
                    print(f"  Стало: {active_sub.expires_at}")
                else:
                    print("Подписка еще активна, продлеваем на дополнительный период...")
                    
                    # Продлеваем подписку на дополнительный период
                    tariff = TARIFFS.get(payment.subscription_type, TARIFFS['test'])
                    old_expires = active_sub.expires_at
                    active_sub.expires_at = active_sub.expires_at + timedelta(days=tariff['days'])
                    db.commit()
                    
                    print(f"✅ Подписка продлена на дополнительный период!")
                    print(f"  Было: {old_expires}")
                    print(f"  Стало: {active_sub.expires_at}")
            else:
                print("Создаем новую подписку...")
                
                # Создаем новую подписку
                tariff = TARIFFS.get(payment.subscription_type, TARIFFS['test'])
                subscription = Subscription(
                    user_id=user.id,
                    plan=payment.subscription_type,
                    plan_name=tariff['name'],
                    status='active',
                    subscription_number=1,
                    expires_at=datetime.utcnow() + timedelta(days=tariff['days'])
                )
                db.add(subscription)
                db.flush()  # Получаем ID подписки
                
                print(f"Создана подписка: {subscription.id}")
                
                # Создаем пользователя в 3xUI
                user_email = user.email if user.email else f'user_{user.telegram_id}@vpn.local'
                unique_email = f'SeaMiniVpn-{user.telegram_id}-{subscription.subscription_number}'
                
                print(f"Создаем пользователя в 3xUI: {unique_email}")
                
                xui_result = await xui_client.create_user(
                    user_email,
                    tariff['days'],
                    f'{user.full_name} ({tariff["name"]})',
                    str(user.telegram_id),
                    unique_email
                )
                
                if xui_result and xui_result.get('success'):
                    subscription.unique_name = unique_email
                    db.commit()
                    print(f"✅ Подписка успешно создана! Ключ: {unique_email}")
                else:
                    db.rollback()
                    print("❌ Ошибка создания в 3xUI, откатываем изменения")
                    
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()
        await xui_client.close()

if __name__ == "__main__":
    asyncio.run(process_pending_payments())

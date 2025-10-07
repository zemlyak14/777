#!/usr/bin/env python3
"""
Добавляет поле unique_name в таблицу subscriptions
"""

from database import engine
from sqlalchemy import text

def add_unique_name_column():
    """Добавляет поле unique_name в таблицу subscriptions"""
    try:
        with engine.connect() as conn:
            # Проверяем, существует ли уже поле
            result = conn.execute(text("""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name = 'subscriptions' 
                AND column_name = 'unique_name'
            """))
            
            if result.fetchone():
                print("Поле unique_name уже существует")
                return
            
            # Добавляем поле
            conn.execute(text("""
                ALTER TABLE subscriptions 
                ADD COLUMN unique_name VARCHAR(255)
            """))
            
            conn.commit()
            print("Поле unique_name успешно добавлено в таблицу subscriptions")
            
    except Exception as e:
        print(f"Ошибка при добавлении поля: {e}")

if __name__ == "__main__":
    add_unique_name_column()

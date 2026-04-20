import sqlite3
import asyncio
from aiogram import Bot,Dispatcher, types
from aiogram.filters import Command

API_TOKEN = '8394318195:AAEtOir6D_KK84NkmiYgCzGv0zv_VHmNJpo'
bot = Bot(token = API_TOKEN)
dp = Dispatcher()

def init_db():
    conn = sqlite3.connect('poop_tracker.db')
    cursor = conn.cursor()
    cursor.execute(''' 
                   CREATE TABLE IF NOT EXISTS users(
                       user_id INTEGER PRIMARY KEY,
                       username TEXT,
                       count INTEGER DEFAULT 0,
                       last_added INTEGER DEFAULT 0
                   )
                   ''')
    conn.commit()
    conn.close()
init_db()

@dp.message(Command("poop"))
async def cmd_poop(message: types.Message):
    user_id = message.from_user.id
    username = message.from_user.full_name
    
    args = message.text.split()
    amount = 1
    
    if len(args) > 1 and args[1].isdigit():
        amount = int(args[1])
        
    conn = sqlite3.connect('poop_tracker.db')
    cursor = conn.cursor()
    
    cursor.execute(''' 
        INSERT INTO users (user_id, username, count, last_added)
        VALUES(?, ?, ?, ?)
        ON CONFLICT(user_id) DO UPDATE SET
            count = count + excluded.count,
            last_added = excluded.count
    ''', (user_id, username, amount, amount))
    
    conn.commit()
    conn.close()
    
    await message.answer(f"Ух, мощно! +{amount}. Ты на шаг ближе к победе!")
    
@dp.message(Command("undo"))
async def cmd_undo(message:types.Message):
    conn = sqlite3.connect('poop_tracker.db')
    cursor = conn.cursor()
    cursor.execute('UPDATE users SET count = count - last_added,last_added = 0 WHERE user_id = ?',(message.from_user.id,))
    conn.commit()
    conn.close()
    await message.answer("Последнее действие отменено ")

@dp.message(Command("stats"))
async def cmd_stats(message:types.Message):
    user_id = message.from_user.id
    conn = sqlite3.connect('poop_tracker.db')
    cursor = conn.cursor()
    cursor.execute('SELECT count FROM users WHERE user_id = ? ',(message.from_user.id,))
    result = cursor.fetchone()
    user_count = result[0] if result else 0
    conn.close()
    await message.answer(f'Твои успехи: {user_count}')

@dp.message(Command('leaderboard'))
async def cmd_leaderboard(message:types.Message):
    conn = sqlite3.connect('poop_tracker.db')
    cursor = conn.cursor()
    cursor.execute('SELECT username, count FROM users ORDER BY count DESC')
    row = cursor.fetchall()
    conn.close()
    text = "Таблица лидеров:\n" 
    for i, row in enumerate(row, 1):
     text += f"{i}. {row[0]}:{row[1]}\n"
    await message.answer(text)
    
@dp.message(Command("finish"))
async def cmd_finish(message: types.Message):
    conn = sqlite3.connect('poop_tracker.db')
    cursor = conn.cursor()
    
    
    cursor.execute('SELECT username, count FROM users WHERE count > 0 ORDER BY count DESC')
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        await message.answer("Статистики пока нет. Команде нечем хвастаться!")
        return

    # Заголовок в твоем стиле
    text = "Мы уже серьезное какательное предприятие, можно чуть подытожить  (в скобочках какать/день):\n\n"
    
    days_in_year = 365 

    for row in rows:
        username = row[0]
        total = row[1]
       
        daily_avg = round(total / days_in_year, 2)
        
        
        text += f"{username} — {total} ({daily_avg})\n"

    
    text += ("\nПродолжаем, дальше-больше, братья по оружию, не забываем "
             "добавлять своих друзей-родственников-бабушек, так веселее!")

    await message.answer(text)
@dp.message(Command("start_new_year"))
async def cmd_start_new_year(message: types.Message):
    user_id = message.from_user.id
    conn = sqlite3.connect('poop_tracker.db')
    cursor = conn.cursor()
    
   
    cursor.execute('''
        UPDATE users 
        SET count = 0, last_added = 0 
        WHERE user_id = ?
    ''', (user_id,))
    
    conn.commit()
    conn.close()
    
    await message.answer("Счетчик обнулен! С новым годом, с новым чистым листом! 🕊️")
    
async def main():
    print("Бот запущен...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
import aiosqlite

DB = "bot.db"

async def init_db():
    async with aiosqlite.connect(DB) as db:
        await db.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            balance INTEGER DEFAULT 0
        )
        """)
        await db.execute("""
        CREATE TABLE IF NOT EXISTS services (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            plan TEXT,
            expiry TEXT
        )
        """)
        await db.commit()

async def add_user(user_id):
    async with aiosqlite.connect(DB) as db:
        await db.execute(
            "INSERT OR IGNORE INTO users(user_id) VALUES(?)",
            (user_id,)
        )
        await db.commit()

async def get_balance(user_id):
    async with aiosqlite.connect(DB) as db:
        cur = await db.execute(
            "SELECT balance FROM users WHERE user_id=?",
            (user_id,)
        )
        row = await cur.fetchone()
        return row[0] if row else 0

async def add_balance(user_id, amount):
    async with aiosqlite.connect(DB) as db:
        await db.execute(
            "UPDATE users SET balance = balance + ? WHERE user_id=?",
            (amount, user_id)
        )
        await db.commit()

async def add_service(user_id, plan, expiry):
    async with aiosqlite.connect(DB) as db:
        await db.execute(
            "INSERT INTO services(user_id, plan, expiry) VALUES(?,?,?)",
            (user_id, plan, expiry)
        )
        await db.commit()

async def get_services(user_id):
    async with aiosqlite.connect(DB) as db:
        cur = await db.execute(
            "SELECT plan, expiry FROM services WHERE user_id=?",
            (user_id,)
        )
        return await cur.fetchall()
import json
import os
import random
import string
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

# ==================== تنظیمات ====================
BOT_TOKEN = "8824262579:AAHQDp0-Eo6FxyrG-qs5v3TJxwObISqLwJI"
ADMIN_PASSWORD = "26"
SUPPORT_USERNAME = "Tz_seaport"
CARD_NUMBER = "6037998253524325"
CARD_OWNER = "ایلسان"
BANK_NAME = "بانک ملی"

# ==================== پاک کردن فایل‌های قدیمی ====================
for file in ["users.json", "gifts.json", "configs.json", "orders.json"]:
    if os.path.exists(file):
        os.remove(file)
        print(f"🗑️ فایل {file} پاک شد!")

# ==================== دیتابیس ====================
users_db = {}
gifts_db = {}
configs_db = {}
orders_db = {}

# ==================== توابع کاربر ====================
def get_user(user_id):
    user_id = str(user_id)
    if user_id not in users_db:
        users_db[user_id] = {"balance": 0, "phone": ""}
        save_all_data()
    return users_db[user_id]

def add_balance(user_id, amount):
    user_id = str(user_id)
    if user_id not in users_db:
        users_db[user_id] = {"balance": 0, "phone": ""}
    users_db[user_id]["balance"] = users_db[user_id].get("balance", 0) + amount
    save_all_data()

def deduct_balance(user_id, amount):
    user_id = str(user_id)
    if user_id not in users_db:
        users_db[user_id] = {"balance": 0, "phone": ""}
        save_all_data()
        return False
    
    current_balance = users_db[user_id].get("balance", 0)
    if current_balance >= amount:
        users_db[user_id]["balance"] = current_balance - amount
        save_all_data()
        return True
    return False

def get_balance(user_id):
    user_id = str(user_id)
    if user_id not in users_db:
        users_db[user_id] = {"balance": 0, "phone": ""}
        save_all_data()
    return users_db[user_id].get("balance", 0)

# ==================== توابع کد هدیه ====================
def generate_gift_codes(amount, count):
    codes = []
    for _ in range(count):
        code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=12))
        gifts_db[code] = {"amount": amount, "used": False}
        codes.append(code)
    save_all_data()
    return codes

def use_gift_code(user_id, code):
    if code not in gifts_db:
        return False, "❌ کد نامعتبر است!"
    
    if gifts_db[code]["used"]:
        return False, "❌ این کد قبلاً استفاده شده!"
    
    amount = gifts_db[code]["amount"]
    gifts_db[code]["used"] = True
    add_balance(user_id, amount)
    save_all_data()
    return True, f"✅ {amount} تومان به کیف پول شما اضافه شد!"

# ==================== توابع کانفیگ ====================
def add_config(name, description, link, price):
    config_id = len(configs_db) + 1
    configs_db[str(config_id)] = {
        "id": config_id,
        "name": name,
        "description": description,
        "link": link,
        "price": price
    }
    save_all_data()
    return config_id

def get_all_configs():
    return configs_db

def get_config(config_id):
    return configs_db.get(str(config_id))

# ==================== توابع سفارش ====================
def add_order(user_id, config_name, price, method, status="pending"):
    order_id = len(orders_db) + 1
    orders_db[str(order_id)] = {
        "order_id": order_id,
        "user_id": user_id,
        "config": config_name,
        "price": price,
        "method": method,
        "status": status
    }
    save_all_data()
    return order_id

def get_all_orders():
    return orders_db

# ==================== ذخیره و بارگذاری ====================
def save_all_data():
    try:
        with open("users.json", "w", encoding="utf-8") as f:
            json.dump(users_db, f, ensure_ascii=False, indent=2)
        
        with open("gifts.json", "w", encoding="utf-8") as f:
            json.dump(gifts_db, f, ensure_ascii=False, indent=2)
        
        with open("configs.json", "w", encoding="utf-8") as f:
            json.dump(configs_db, f, ensure_ascii=False, indent=2)
        
        with open("orders.json", "w", encoding="utf-8") as f:
            json.dump(orders_db, f, ensure_ascii=False, indent=2)
    except:
        pass

def load_all_data():
    global users_db, gifts_db, configs_db, orders_db
    
    try:
        with open("users.json", "r", encoding="utf-8") as f:
            users_db = json.load(f)
    except:
        users_db = {}
    
    try:
        with open("gifts.json", "r", encoding="utf-8") as f:
            gifts_db = json.load(f)
    except:
        gifts_db = {}
    
    try:
        with open("configs.json", "r", encoding="utf-8") as f:
            configs_db = json.load(f)
    except:
        configs_db = {}
    
    try:
        with open("orders.json", "r", encoding="utf-8") as f:
            orders_db = json.load(f)
    except:
        orders_db = {}

# ==================== کیبوردها ====================
def main_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("💰 کیف پول", callback_data="wallet")],
        [InlineKeyboardButton("🛒 خرید کانفیگ", callback_data="buy_config")],
        [InlineKeyboardButton("💳 افزایش کیف پول", callback_data="increase_wallet")],
        [InlineKeyboardButton("🎁 کد هدیه", callback_data="gift_code")],
        [InlineKeyboardButton("⚙️ پنل ادمین", callback_data="admin_panel")]
    ])

def admin_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🎁 ساخت کد هدیه", callback_data="admin_make_gift")],
        [InlineKeyboardButton("📋 سفارش‌ها", callback_data="admin_orders")],
        [InlineKeyboardButton("💰 افزایش موجودی", callback_data="admin_add_balance")],
        [InlineKeyboardButton("📦 اضافه کردن کانفیگ", callback_data="admin_add_config")],
        [InlineKeyboardButton("🔙 بازگشت", callback_data="back")]
    ])

def buy_menu():
    buttons = []
    if configs_db:
        for c in configs_db.values():
            buttons.append([InlineKeyboardButton(f"{c['name']} - {c['price']} تومان", callback_data=f"buy_{c['id']}")])
    buttons.append([InlineKeyboardButton("🔙 بازگشت", callback_data="back")])
    return InlineKeyboardMarkup(buttons)

def payment_menu(config_id):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("✅ برداشت از کیف پول", callback_data=f"pay_wallet_{config_id}")],
        [InlineKeyboardButton("💳 کارت به کارت", callback_data=f"pay_card_{config_id}")],
        [InlineKeyboardButton("🔙 بازگشت", callback_data="buy_config")]
    ])

def card_payment_menu(config_id):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📋 کپی شماره کارت", callback_data=f"copy_card_{config_id}")],
        [InlineKeyboardButton("💰 کپی مبلغ", callback_data=f"copy_amount_{config_id}")],
        [InlineKeyboardButton("❌ انصراف", callback_data="buy_config")]
    ])

# متغیرهای حالت
user_states = {}

# ==================== هندلرها ====================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    get_user(user_id)
    await update.message.reply_text(
        "🤖 به ربات VPN TOP خوش آمدید!\n\nاز دکمه‌های زیر استفاده کنید:",
        reply_markup=main_menu()
    )

async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    data = query.data

    # ====== کیف پول ======
    if data == "wallet":
        balance = get_balance(user_id)
        await query.edit_message_text(
            f"💰 موجودی کیف پول شما:\n\n{balance} تومان",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت", callback_data="back")]])
        )

    # ====== افزایش کیف پول ======
    elif data == "increase_wallet":
        user_states[user_id] = "waiting_for_amount"
        await query.edit_message_text(
            "💳 مبلغ دلخواه خود را به تومان وارد کنید:\n\n(مثلاً: 10000)",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت", callback_data="back")]])
        )

    # ====== کد هدیه ======
    elif data == "gift_code":
        user_states[user_id] = "waiting_for_gift"
        await query.edit_message_text(
            "🎁 کد هدیه خود را وارد کنید:",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت", callback_data="back")]])
        )

    # ====== خرید کانفیگ ======
    elif data == "buy_config":
        if not configs_db:
            await query.edit_message_text(
                "❌ هیچ کانفیگی موجود نیست!",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت", callback_data="back")]])
            )
            return
        await query.edit_message_text(
            "🛒 لطفاً یکی از کانفیگ‌های زیر را انتخاب کنید:",
            reply_markup=buy_menu()
        )

    # ====== انتخاب کانفیگ ======
    elif data.startswith("buy_"):
        config_id = int(data.split("_")[1])
        config_item = get_config(config_id)
        
        if not config_item:
            await query.edit_message_text("❌ کانفیگ یافت نشد!")
            return
        
        text = f"📌 {config_item['name']}\n\n"
        text += f"📝 {config_item['description']}\n"
        text += f"💰 قیمت: {config_item['price']} تومان\n\n"
        text += "روش پرداخت را انتخاب کنید:"
        
        await query.edit_message_text(
            text,
            reply_markup=payment_menu(config_id)
        )

    # ====== پرداخت با کیف پول ======
    elif data.startswith("pay_wallet_"):
        config_id = int(data.split("_")[2])
        config_item = get_config(config_id)
        
        if not config_item:
            await query.edit_message_text("❌ خطا!")
            return
        
        balance = get_balance(user_id)
        if balance < config_item["price"]:
            await query.edit_message_text(
                f"❌ موجودی کافی نیست!\nموجودی شما: {balance} تومان\nقیمت کانفیگ: {config_item['price']} تومان",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت", callback_data="buy_config")]])
            )
            return
        
        if deduct_balance(user_id, config_item["price"]):
            add_order(user_id, config_item["name"], config_item["price"], "wallet", "completed")
            
            await query.edit_message_text(
                f"✅ پرداخت موفق!\n\n🎉 مبارک باشه!\n\nکانفیگ {config_item['name']}:\n{config_item['link']}",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🏠 منوی اصلی", callback_data="back")]])
            )

    # ====== پرداخت با کارت به کارت ======
    elif data.startswith("pay_card_"):
        config_id = int(data.split("_")[2])
        config_item = get_config(config_id)
        
        if not config_item:
            await query.edit_message_text("❌ خطا!")
            return
        
        order_id = add_order(user_id, config_item["name"], config_item["price"], "card", "pending")
        
        text = f"💳 پرداخت با کارت به کارت\n\n"
        text += f"🏦 {BANK_NAME}\n"
        text += f"💳 شماره کارت: {CARD_NUMBER}\n"
        text += f"👤 به نام: {CARD_OWNER}\n"
        text += f"💰 مبلغ: {config_item['price']} تومان\n\n"
        text += f"🆔 کد خرید: {order_id}\n\n"
        text += f"📌 پس از واریز، رسید و شماره موبایل و ایدی عددی خود را ارسال کنید:\n"
        text += f"@{SUPPORT_USERNAME}"
        
        await query.edit_message_text(
            text,
            reply_markup=card_payment_menu(config_id)
        )

    # ====== کپی شماره کارت ======
    elif data.startswith("copy_card_"):
        await query.edit_message_text(
            f"✅ شماره کارت کپی شد:\n{CARD_NUMBER}",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت", callback_data="back")]])
        )

    # ====== کپی مبلغ ======
    elif data.startswith("copy_amount_"):
        config_id = int(data.split("_")[2])
        config_item = get_config(config_id)
        if config_item:
            await query.edit_message_text(
                f"✅ مبلغ کپی شد:\n{config_item['price']} تومان",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت", callback_data="back")]])
            )

    # ====== پنل ادمین ======
    elif data == "admin_panel":
        user_states[user_id] = "waiting_for_admin_password"
        await query.edit_message_text(
            "🔐 پنل ادمین\n\nرمز عبور را وارد کنید:",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت", callback_data="back")]])
        )

    # ====== منوی ادمین ======
    elif data == "admin_menu":
        await query.edit_message_text(
            "⚙️ پنل ادمین\n\nیکی از گزینه‌های زیر را انتخاب کنید:",
            reply_markup=admin_menu()
        )

    # ====== ساخت کد هدیه ======
    elif data == "admin_make_gift":
        user_states[user_id] = "admin_gift_amount"
        await query.edit_message_text(
            "🎁 ساخت کد هدیه\n\nمبلغ جایزه را به تومان وارد کنید:",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت", callback_data="admin_menu")]])
        )

    # ====== سفارش‌ها ======
    elif data == "admin_orders":
        if not orders_db:
            await query.edit_message_text(
                "📋 سفارش‌ها\n\nهیچ سفارشی ثبت نشده است!",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت", callback_data="admin_menu")]])
            )
            return
        
        text = "📋 لیست سفارش‌ها:\n\n"
        for order in orders_db.values():
            text += f"🆔 سفارش: {order['order_id']}\n"
            text += f"👤 کاربر: {order['user_id']}\n"
            text += f"📦 کانفیگ: {order['config']}\n"
            text += f"💰 قیمت: {order['price']} تومان\n"
            text += f"💳 روش: {order['method']}\n"
            text += f"📌 وضعیت: {order['status']}\n"
            text += "-------------------\n"
        
        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت", callback_data="admin_menu")]])
        )

    # ====== افزایش موجودی ======
    elif data == "admin_add_balance":
        user_states[user_id] = "admin_add_balance_user"
        await query.edit_message_text(
            "💰 افزایش موجودی کاربر\n\nایدی عددی کاربر را وارد کنید:",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت", callback_data="admin_menu")]])
        )

    # ====== اضافه کردن کانفیگ ======
    elif data == "admin_add_config":
        user_states[user_id] = "admin_config_name"
        await query.edit_message_text(
            "📦 اضافه کردن کانفیگ جدید\n\nاسم کانفیگ را وارد کنید:",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت", callback_data="admin_menu")]])
        )

    # ====== بازگشت ======
    elif data == "back":
        await query.edit_message_text(
            "🔙 منوی اصلی:",
            reply_markup=main_menu()
        )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text
    user_state = user_states.get(user_id)

    # ====== رمز ادمین ======
    if user_state == "waiting_for_admin_password":
        if text == ADMIN_PASSWORD:
            user_states[user_id] = None
            await update.message.reply_text(
                "✅ رمز عبور صحیح! به پنل ادمین خوش آمدید.",
                reply_markup=admin_menu()
            )
        else:
            await update.message.reply_text("❌ رمز عبور اشتباه است! دوباره تلاش کنید.")

    # ====== مبلغ افزایش کیف پول ======
    elif user_state == "waiting_for_amount":
        try:
            amount = int(text)
            if amount <= 0:
                await update.message.reply_text("❌ لطفاً یک عدد مثبت وارد کنید!")
                return
            
            increase_code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
            user_states[user_id] = None
            
            await update.message.reply_text(
                f"✅ کد افزایش شما: {increase_code}\n\n"
                f"لطفاً کد افزایش و شماره موبایل و ایدی عددی خود را به پشتیبانی ارسال کنید:\n"
                f"@{SUPPORT_USERNAME}\n\n"
                f"📌 مبلغ: {amount} تومان"
            )
        except ValueError:
            await update.message.reply_text("❌ لطفاً یک عدد معتبر وارد کنید!")

    # ====== کد هدیه ======
    elif user_state == "waiting_for_gift":
        code = text.strip().upper()
        success, msg = use_gift_code(user_id, code)
        user_states[user_id] = None
        await update.message.reply_text(msg, reply_markup=main_menu())

    # ====== ساخت کد هدیه - مبلغ ======
    elif user_state == "admin_gift_amount":
        try:
            amount = int(text)
            if amount <= 0:
                await update.message.reply_text("❌ لطفاً یک عدد مثبت وارد کنید!")
                return
            user_states[user_id] = f"admin_gift_count_{amount}"
            await update.message.reply_text("🔢 تعداد کدهای هدیه را وارد کنید:")
        except ValueError:
            await update.message.reply_text("❌ لطفاً یک عدد معتبر وارد کنید!")

    # ====== ساخت کد هدیه - تعداد ======
    elif user_state and user_state.startswith("admin_gift_count_"):
        try:
            amount = int(user_state.split("_")[3])
            count = int(text)
            if count <= 0 or count > 1000:
                await update.message.reply_text("❌ تعداد باید بین 1 تا 1000 باشد!")
                return
            
            codes = generate_gift_codes(amount, count)
            codes_text = "\n".join(codes)
            user_states[user_id] = None
            
            await update.message.reply_text(
                f"✅ {count} کد هدیه با موفقیت ساخته شد!\n\n"
                f"🎁 هر کد: {amount} تومان\n\n"
                f"کدها:\n{codes_text}"
            )
        except ValueError:
            await update.message.reply_text("❌ لطفاً یک عدد معتبر وارد کنید!")

    # ====== افزایش موجودی - ایدی کاربر ======
    elif user_state == "admin_add_balance_user":
        try:
            target_user_id = int(text)
            user_states[user_id] = f"admin_add_balance_amount_{target_user_id}"
            await update.message.reply_text("💰 مبلغ مورد نظر را به تومان وارد کنید:")
        except ValueError:
            await update.message.reply_text("❌ لطفاً یک عدد معتبر وارد کنید!")

    # ====== افزایش موجودی - مبلغ ======
    elif user_state and user_state.startswith("admin_add_balance_amount_"):
        try:
            target_user_id = int(user_state.split("_")[4])
            amount = int(text)
            if amount <= 0:
                await update.message.reply_text("❌ لطفاً یک عدد مثبت وارد کنید!")
                return
            
            add_balance(target_user_id, amount)
            user_states[user_id] = None
            
            await update.message.reply_text(
                f"✅ {amount} تومان به موجودی کاربر {target_user_id} اضافه شد!"
            )
        except ValueError:
            await update.message.reply_text("❌ لطفاً یک عدد معتبر وارد کنید!")

    # ====== اضافه کردن کانفیگ - اسم ======
    elif user_state == "admin_config_name":
        user_states[user_id] = f"admin_config_desc_{text}"
        await update.message.reply_text("📝 توضیحات کانفیگ را وارد کنید:")

    # ====== اضافه کردن کانفیگ - توضیحات ======
    elif user_state and user_state.startswith("admin_config_desc_"):
        name = user_state.replace("admin_config_desc_", "")
        user_states[user_id] = f"admin_config_link_{name}_{text}"
        await update.message.reply_text("🔗 لینک کانفیگ را ارسال کنید:")

    # ====== اضافه کردن کانفیگ - لینک ======
    elif user_state and user_state.startswith("admin_config_link_"):
        parts = user_state.split("_")
        name = parts[3]
        description = parts[4]
        link = text
        user_states[user_id] = f"admin_config_price_{name}_{description}_{link}"
        await update.message.reply_text("💰 قیمت کانفیگ را به تومان وارد کنید:")

    # ====== اضافه کردن کانفیگ - قیمت ======
    elif user_state and user_state.startswith("admin_config_price_"):
        try:
            parts = user_state.split("_")
            name = parts[3]
            description = parts[4]
            link = parts[5]
            price = int(text)
            
            if price <= 0:
                await update.message.reply_text("❌ لطفاً یک عدد مثبت وارد کنید!")
                return
            
            config_id = add_config(name, description, link, price)
            user_states[user_id] = None
            
            await update.message.reply_text(
                f"✅ کانفیگ با موفقیت اضافه شد!\n\n"
                f"🆔 شناسه: {config_id}\n"
                f"📌 نام: {name}\n"
                f"💰 قیمت: {price} تومان"
            )
        except ValueError:
            await update.message.reply_text("❌ لطفاً یک عدد معتبر وارد کنید!")

# ==================== راه‌اندازی ====================
def main():
    # پاک کردن فایل‌های قدیمی و شروع از صفر
    for file in ["users.json", "gifts.json", "configs.json", "orders.json"]:
        if os.path.exists(file):
            os.remove(file)
    
    # بارگذاری دیتا
    load_all_data()
    
    # ساخت اپلیکیشن
    application = Application.builder().token(BOT_TOKEN).build()
    
    # اضافه کردن هندلرها
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(handle_callback))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # اجرا
    print("🚀 ربات VPN TOP روشن شد!")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()

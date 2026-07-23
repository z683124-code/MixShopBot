import asyncio
import logging
import re
import sys
from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
    ReplyKeyboardRemove,
)

# =============================================================
# SOZLAMALAR (TOKEN, ADMIN ID VA MANZILLARNI O'ZGARTIRING)
# =============================================================
BOT_TOKEN = "8600909706:AAFgIpZDVBBJAxWqXPiy9gXpx6Y8WS5nO-0"  # Bot tokeni
ADMIN_ID = 8735232214  # Admin ID raqami

# 👇 MANA SHU YERGA O'ZINGIZNING KANAL VA ADMIN USERNAME'INGIZNI YOZING:
# (Boshidagi @ belgisiz yozing)
CHANNEL_USERNAME = "MixShop_Kanal"  # Masalan: mixshop_uz
ADMIN_USERNAME = "MixShop_Admin"    # Masalan: ali_admin

# Mahsulotlar bazasi
PRODUCTS = {
    "001": {
        "name": "Soch geli",
        "price": "50 000 so'm",
        "photo": "https://picsum.photos/400/300",
    },
    "002": {
        "name": "Soat",
        "price": "150 000 so'm",
        "photo": "https://picsum.photos/400/301",
    },
}

# =============================================================
# FSM HOLATLARI
# =============================================================
class OrderState(StatesGroup):
    waiting_product_code = State()
    waiting_payment_type = State()
    waiting_name = State()
    waiting_phone = State()
    waiting_location = State()
    waiting_quantity = State()

# =============================================================
# INITIALIZATION
# =============================================================
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

# =============================================================
# HANDLERS (LOGIKA)
# =============================================================

# Bekor qilish (/cancel)
@dp.message(Command("cancel"))
async def cancel_handler(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "❌ Buyurtma bekor qilindi.\n\nYangi buyurtma uchun mahsulot kodini yuboring:",
        reply_markup=ReplyKeyboardRemove()
    )
    await state.set_state(OrderState.waiting_product_code)

# 🟢 1. START (Tugmalar sizning kanalingizga va adminingizga olib boradi)
@dp.message(CommandStart())
async def cmd_start(message: types.Message, state: FSMContext):
    await state.clear()
    
    # Silkali chiroyli tugmalar (O'zingizning havolalaringiz o'rnatildi)
    social_keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="📢 Bizning Kanal", url=f"https://t.me/{CHANNEL_USERNAME}"),
                InlineKeyboardButton(text="💬 Admin", url=f"https://t.me/{ADMIN_USERNAME}")
            ]
        ]
    )

    await message.answer(
        "👋 **MixShop** ga xush kelibsiz!\n\n"
        "📦 Mahsulot kodini kiriting.\n\n"
        "Masalan: `001`",
        parse_mode="Markdown",
        reply_markup=social_keyboard
    )
    await state.set_state(OrderState.waiting_product_code)

# 🟢 2. Mahsulot kodini kiritish
@dp.message(OrderState.waiting_product_code)
async def process_product_code(message: types.Message, state: FSMContext):
    code = message.text.strip() if message.text else ""

    if code in PRODUCTS:
        product = PRODUCTS[code]
        await state.update_data(product_code=code, product_name=product["name"])

        keyboard = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="🛒 Buyurtma berish", callback_data="start_order")]
            ]
        )

        caption_text = f"📦 **{product['name']}**\n\n💰 **Narxi:** {product['price']}"

        try:
            if product.get("photo"):
                await message.answer_photo(
                    photo=product["photo"],
                    caption=caption_text,
                    reply_markup=keyboard,
                    parse_mode="Markdown"
                )
            else:
                await message.answer(caption_text, reply_markup=keyboard, parse_mode="Markdown")
        except Exception:
            await message.answer(caption_text, reply_markup=keyboard, parse_mode="Markdown")
    else:
        await message.answer(
            "❌ Bunday kodli mahsulot topilmadi.\nQaytadan kiriting (Masalan: `001`):",
            parse_mode="Markdown"
        )

# 🟢 3. Buyurtma berish tugmasi
@dp.callback_query(F.data == "start_order")
async def start_order_callback(callback_query: types.CallbackQuery, state: FSMContext):
    await callback_query.answer()

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="💳 Karta", callback_data="pay_card")],
            [InlineKeyboardButton(text="💵 Naqd pul", callback_data="pay_cash")]
        ]
    )

    await callback_query.message.answer("To'lov turini tanlang:", reply_markup=keyboard)
    await state.set_state(OrderState.waiting_payment_type)

# 🟢 4. To'lov turi tanlovi
@dp.callback_query(OrderState.waiting_payment_type, F.data.in_(["pay_card", "pay_cash"]))
async def process_payment_type(callback_query: types.CallbackQuery, state: FSMContext):
    await callback_query.answer()
    pay_type = "💳 Karta" if callback_query.data == "pay_card" else "💵 Naqd pul"
    await state.update_data(payment_type=pay_type)

    await callback_query.message.answer("👤 Ismingizni kiriting:")
    await state.set_state(OrderState.waiting_name)

# 🟢 5. Ism kiritildi -> Telefon so'rash
@dp.message(OrderState.waiting_name, F.text)
async def process_name(message: types.Message, state: FSMContext):
    await state.update_data(user_name=message.text.strip())

    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📞 Telefon raqamni yuborish", request_contact=True)]
        ],
        resize_keyboard=True,
        one_time_keyboard=True
    )

    await message.answer("📞 Telefon raqamingizni kiriting yoki quyidagi tugmani bosing:", reply_markup=keyboard)
    await state.set_state(OrderState.waiting_phone)

# 🟢 6. Telefon qabul qilish -> Lokatsiya so'rash
@dp.message(OrderState.waiting_phone)
async def process_phone(message: types.Message, state: FSMContext):
    if message.contact:
        phone = message.contact.phone_number
    elif message.text and re.match(r"^\+?[0-9]{9,15}$", message.text.replace(" ", "")):
        phone = message.text.strip()
    else:
        await message.answer("⚠️ Iltimos, to'g'ri telefon raqam kiriting yoki tugmadan foydalaning!")
        return

    await state.update_data(user_phone=phone)

    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📍 Lokatsiyani yuborish", request_location=True)]
        ],
        resize_keyboard=True,
        one_time_keyboard=True
    )

    await message.answer(
        "📍 Lokatsiyangizni yuboring (tugmani bosing yoki manzilni matn ko'rinishida yozing):",
        reply_markup=keyboard
    )
    await state.set_state(OrderState.waiting_location)

# 🟢 7. Lokatsiya qabul qilish (Matn yoki GPS)
@dp.message(OrderState.waiting_location)
async def process_location(message: types.Message, state: FSMContext):
    if message.location:
        await state.update_data(
            latitude=message.location.latitude,
            longitude=message.location.longitude,
            address_text=None
        )
    elif message.text:
        await state.update_data(
            latitude=None,
            longitude=None,
            address_text=message.text.strip()
        )
    else:
        await message.answer("⚠️ Iltimos, lokatsiyangizni yuboring yoki manzilni matn shaklida yozing!")
        return

    await message.answer(
        "🔢 Nechta mahsulot olasiz?\n\nMasalan: 4",
        reply_markup=ReplyKeyboardRemove()
    )
    await state.set_state(OrderState.waiting_quantity)

# 🟢 8. Miqdor va Adminga buyurtma yuborish
@dp.message(OrderState.waiting_quantity, F.text)
async def process_quantity(message: types.Message, state: FSMContext):
    if not message.text.isdigit() or int(message.text) <= 0:
        await message.answer("⚠️ Iltimos, faqat musbat raqam kiriting (Masalan: 1, 2, 4)!")
        return

    await state.update_data(quantity=message.text.strip())
    user_data = await state.get_data()

    location_info = ""
    if user_data.get('address_text'):
        location_info = f"📍 **Manzil:** {user_data['address_text']}\n"

    admin_text = (
        f"🛒 **YANGI BUYURTMA**\n\n"
        f"📦 **{user_data['product_name']}**\n"
        f"🆔 Kod: `{user_data['product_code']}`\n\n"
        f"👤 {user_data['user_name']}\n"
        f"📞 {user_data['user_phone']}\n"
        f"{location_info}"
        f"🔢 {user_data['quantity']} ta\n\n"
        f"{user_data['payment_type']}"
    )

    admin_keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ Tasdiqlash", callback_data=f"confirm_{message.from_user.id}"),
                InlineKeyboardButton(text="❌ Bekor qilish", callback_data=f"cancel_{message.from_user.id}")
            ]
        ]
    )

    try:
        # Adminga xabar yuborish
        await bot.send_message(chat_id=ADMIN_ID, text=admin_text, reply_markup=admin_keyboard, parse_mode="Markdown")

        # GPS bo'lsa karta-lokatsiyani yuborish
        if user_data.get('latitude') and user_data.get('longitude'):
            await bot.send_location(chat_id=ADMIN_ID, latitude=user_data['latitude'], longitude=user_data['longitude'])

        await message.answer("🎉 Buyurtmangiz qabul qilindi! Operatordan javob kutishingizni so'raymiz.")
    except Exception as e:
        logging.error(f"Adminga yuborishda xatolik: {e}")
        await message.answer("⚠️ Tizimda xatolik yuz berdi, qaytadan urinib ko'ring.")

    await state.clear()

# 🟢 9 & 10. Admin qarori (Tasdiqlash/Bekor qilish)
@dp.callback_query(F.data.startswith("confirm_") | F.data.startswith("cancel_"))
async def process_admin_decision(callback_query: types.CallbackQuery):
    action, user_id = callback_query.data.split("_")
    user_id = int(user_id)

    if action == "confirm":
        try:
            await bot.send_message(
                chat_id=user_id,
                text="✅ Buyurtmangiz tasdiqlandi.\n\n📞 Operator tez orada bog'lanadi."
            )
            await callback_query.message.edit_text(
                f"{callback_query.message.text}\n\n🟢 **HOLAT:** TASDIQLANDI",
                parse_mode="Markdown"
            )
        except Exception:
            await callback_query.answer("Mijozga xabar yetib bormadi", show_alert=True)

    elif action == "cancel":
        try:
            await bot.send_message(
                chat_id=user_id,
                text="❌ Buyurtmangiz bekor qilindi."
            )
            await callback_query.message.edit_text(
                f"{callback_query.message.text}\n\n🔴 **HOLAT:** BEKOR QILINDI",
                parse_mode="Markdown"
            )
        except Exception:
            await callback_query.answer("Mijozga xabar yetib bormadi", show_alert=True)

    await callback_query.answer()

# =============================================================
# RUN
# =============================================================
async def main():
    logging.basicConfig(level=logging.INFO)
    await dp.start_polling(bot)

if __name__ == "__main__":
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logging.info("Bot to'xtatildi!")
        import os
from http.server import HTTPServer, BaseHTTPRequestHandler
import threading

class SimpleHTTPRequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is alive!")

def run_dummy_server():
    port = int(os.environ.get("PORT", 8080))
    server = HTTPServer(("0.0.0.0", port), SimpleHTTPRequestHandler)
    server.serve_forever()

threading.Thread(target=run_dummy_server, daemon=True).start()

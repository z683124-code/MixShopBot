import asyncio
import logging
import re
import sys
from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import Command, CommandObject, CommandStart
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
# SOZLAMALAR
# =============================================================
BOT_TOKEN = "8600909706:AAFgIpZDVBBJAxWqXPiy9gXpx6Y8WS5nO-0"
ADMIN_ID = 8735232214

CHANNEL_USERNAME = "MixShop_Kanal"
ADMIN_USERNAME = "MixShop_Admin"

# Mahsulotlar bazasi (Aynan siz bergan ma'lumotlar bilan)
PRODUCTS = {
    "1": {
        "id": 1,
        "title": "Vannaxona Organayzeri",
        "description": "✨ Tish pastasi dispenseri va stakanlari bor qulay organayzer. Devorga teshmasdan yopishtiriladi.",
        "price": "180,000 so'm",
        "image_url": "https://picsum.photos/400/300"
    },
    "2": {
        "id": 2,
        "title": "Converse All Star (Qora)",
        "description": "👟 Klassik va har doim urfda bo'lgan qora ketsi. Razmerlar: 36-44.",
        "price": "100,000 so'm",
        "image_url": "https://picsum.photos/400/301"
    },
    "3": {
        "id": 3,
        "title": "Converse All Star (Qizil)",
        "description": "👟 Yorqin va zamonaviy qizil Converse ketsi. Razmerlar: 36-44.",
        "price": "100,000 so'm",
        "image_url": "https://picsum.photos/400/302"
    },
    "4": {
        "id": 4,
        "title": "Aylanuvchi Organayzer 360°",
        "description": "🌾 Guruch va boshqa dukkakli mahsulotlar uchun 360 daraja aylanuvchi,cshinam organayzer.",
        "price": "324,000 so'm",
        "image_url": "https://picsum.photos/400/303"
    },
    "5": {
        "id": 5,
        "title": "Dori Bo'lgich va Maydalagich",
        "description": "💊 Tabletka va dorilarni teng bo'lish hamda maydalash uchun 2-in-1 moslama.",
        "price": "36,000 so'm",
        "image_url": "https://picsum.photos/400/304"
    },
    "6": {
        "id": 6,
        "title": "Jo'mrakli Ichimlik Idishi (3.5L)",
        "description": "🍹 Muzlatgich uchun maxsus jo'mrakli limonad va suv idishi.",
        "price": "80,000 so'm",
        "image_url": "https://picsum.photos/400/305"
    }
}

# Kodni tozalash funksiyasi (001 -> 1, prod_1 -> 1 ga aylantiradi)
def normalize_code(code: str) -> str:
    cleaned = code.lower().replace("prod_", "").lstrip("0")
    return cleaned if cleaned else "0"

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
# HANDLERS
# =============================================================

async def send_product_info(message: types.Message, state: FSMContext, code: str):
    norm_code = normalize_code(code)
    
    if norm_code in PRODUCTS:
        product = PRODUCTS[norm_code]
        await state.update_data(product_code=norm_code, product_name=product["title"])

        keyboard = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="🛒 Buyurtma berish", callback_data="start_order")]
            ]
        )

        caption_text = f"📦 **{product['title']}**\n\n{product['description']}\n\n💰 **Narxi:** {product['price']}"

        try:
            await message.answer_photo(
                photo=product["image_url"],
                caption=caption_text,
                reply_markup=keyboard,
                parse_mode="Markdown"
            )
        except Exception:
            await message.answer(caption_text, reply_markup=keyboard, parse_mode="Markdown")
    else:
        await message.answer(
            "❌ Bunday kodli mahsulot topilmadi.\nQaytadan kiriting (Masalan: `1` yoki `001`):",
            parse_mode="Markdown"
        )

# Bekor qilish (/cancel)
@dp.message(Command("cancel"))
async def cancel_handler(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "❌ Buyurtma bekor qilindi.\n\nYangi buyurtma uchun mahsulot kodini yuboring:",
        reply_markup=ReplyKeyboardRemove()
    )
    await state.set_state(OrderState.waiting_product_code)

# 🟢 1. START
@dp.message(CommandStart())
async def cmd_start(message: types.Message, command: CommandObject, state: FSMContext):
    await state.clear()
    args = command.args

    if args:
        await send_product_info(message, state, args)
    else:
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
            "Masalan: `1` yoki `001`",
            parse_mode="Markdown",
            reply_markup=social_keyboard
        )
        await state.set_state(OrderState.waiting_product_code)

# 🟢 2. Mahsulot kodini kiritish
@dp.message(OrderState.waiting_product_code)
async def process_product_code(message: types.Message, state: FSMContext):
    code = message.text.strip() if message.text else ""
    await send_product_info(message, state, code)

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

# 🟢 5. Ism -> Telefon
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

# 🟢 6. Telefon -> Lokatsiya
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

# 🟢 7. Lokatsiya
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
        "🔢 Nechta mahsulot olasiz?\n\nMasalan: 1",
        reply_markup=ReplyKeyboardRemove()
    )
    await state.set_state(OrderState.waiting_quantity)

# 🟢 8. Miqdor -> Adminga yuborish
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
        await bot.send_message(chat_id=ADMIN_ID, text=admin_text, reply_markup=admin_keyboard, parse_mode="Markdown")

        if user_data.get('latitude') and user_data.get('longitude'):
            await bot.send_location(chat_id=ADMIN_ID, latitude=user_data['latitude'], longitude=user_data['longitude'])

        await message.answer("🎉 Buyurtmangiz qabul qilindi! Operatordan javob kutishingizni so'raymiz.")
    except Exception as e:
        logging.error(f"Adminga yuborishda xatolik: {e}")
        await message.answer("⚠️ Tizimda xatolik yuz berdi, qaytadan urinib ko'ring.")

    await state.clear()

# 🟢 9 & 10. Admin tasdiqlashi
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

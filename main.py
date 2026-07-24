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

# Mahsulotlar bazasi (Sintaksis va kalitlar to'g'rilandi)
PRODUCTS = {
    "1": {
        "id": 1,
        "title": "Vannaxona Organayzeri",
        "description": "✨ Tish pastasi dispenseri va stakanlari bor organayzer.\nDevorga teshmasdan yopishtiriladi.",
        "price": "120,000 so'm",
        "image_url": "https://lh3.googleusercontent.com/gg/ACRwjavvB2ggCYflOHoV3PAA7r9yBX5sio7nwMq3I2coe_zf4fZg8IhDRss64JRZZxanCZCeaLxbBcuKT027Ztcn2ab9y_4FxAzbkXsKv9Vsm1EXhohW4o6-vT_BClxrpQRyKxhbHc2X40cJD9yvFGi8bdjYpPIWRFVRjWCDOKtcfytJ1_MwhjEIIyR2WnTwjmLhogPAW-ltCd5TGXoZqC2LVSVuwrjN74OPLsY0iTueZNET9CN5sXuS1Cq3lRnZPOsSEiyD-VZfsDp2f4rZuzcuooFCLowu8Xnn5w"
    },
    "2": {
        "id": 2,
        "title": "Converse All Star (Qora)",
        "description": "👟 Klassik qora Converse ketsi. Razmerlar: 36-44.",
        "price": "250,000 so'm",
        "image_url": "https://lh3.googleusercontent.com/gg/ACRwjauoA_JHxK2NWPUMsH2jVcZRflDTpyIsOCs0pm4wC3JipNhZpF1iVeoRKYm1-WNG6tkISyGsShFcYAxe_YPqi4jlJf1PkrHLXsOd5wt0loiuS3ZDHtPyJ9QUd0U5iAw8s9ql1CJD-oUTHiubDmZCOEi67cfoWLh8wZRehwen4Zxk9UPVoIfPV9CY13yAMc9hHHEAL1lNgG_a6mpMr6NqrLr3GjnJ2yFYgrFCdg_pTMjMSIxGIwbkQW4uRGWLgUWWsXEZMF3biBw1-XG9HfMllU8Sa1DESLcOMw"
    },
    "3": {
        "id": 3,
        "title": "Converse All Star (Qizil)",
        "description": "👟 Yorqin qizil Converse ketsi. Razmerlar: 36-44.",
        "price": "250,000 so'm",
        "image_url": "https://lh3.googleusercontent.com/gg/ACRwjatfD2V_CHTIYWr7-2xwWLMv5UAiMofEpGu4Qgl8IMoBliWSxPCZsqNeyK3pb_tzkIJwI3l4diP2DOmMEwJ4ia3x5PRB6CMKan9Ue38pgwOR66XTYvuzNaIN4fxPT7tNvu4tENAD8Pp3ZzULoIfTnCT91S4DpR-Eg3167XdbGzcHXKXRuNDdOn5SAHoAFKkDuDSFCiSJROZU8KJWBr91PQp7HiWCxXxZ-EOZ6hdwT0HvsLveVYfs7WUOZCPTaE5_fpul-BWBZDRX3KkIGwhxC8skzHSe4wcUMw"
    },
    "4": {
        "id": 4,
        "title": "Aylanuvchi Organayzer 360°",
        "description": "🌀 Kosmetika va buyumlar uchun 360 daraja aylanuvchi organayzer.",
        "price": "85,000 so'm",
        "image_url": "https://lh3.googleusercontent.com/gg/ACRwjatytwIfenHY9ia6HxJgViCUgQ8-Orv0VvO4yjc3g7cW9GZOBFwkQCHbVPZcozX_JVo3KKujDhlzp0Ys_G0rlo2lzRXsSod6yDLTnMh1dUt6qAwhntNe_A_-e0yOKn258OIdEYxVvQ5YwK5brb9w1A-inp3PBdcl7A56cJhNV4jX6eOK8i9OXIz43x1mGXsnIeR56cY_6NjMSCk72LhzU_YsVNxzHNFo4MpOkT7dv0TYydCSYSnSHA-OIuS0yukriKETWZAZzNyOhrDzxEQRdZR46w6o-1ry"
    },
    "5": {
        "id": 5,
        "title": "Dori Bo'lgich va Maydalagich",
        "description": "💊 Tabletka va dorilarni bo'lish hamda maydalash uchun 2-in-1 moslama.",
        "price": "35,000 so'm",
        "image_url": "https://lh3.googleusercontent.com/gg/ACRwjatD70s_zmIHQOnVl5O9YP0oyVTalj-oQRKlglmkndOoV0GGwRYmsLGBcaAy3jjX-McK77DY6liAH6Qd3dXhNMKfGziKEOrM_VrpQfUylTI1UMwJNuVdPQIaNu0p73wUv8JkresaZJKSxGo6RLL_3yJn_PUa55s29HusAQyxZpf9fT-ek4wvXb5y5HsHFn4T6pd7XBAhwN82av6ZcA88hgZZDkxAi6QOUGakk7E6M2WkKFb45Pgtpe_ucmhZW34XELql1xvBbKGnllOK2Z6C_uIETetfV2Jd"
    },
    "6": {
        "id": 6,
        "title": "Jo'mrakli Ichimlik Idishi (3.5L)",
        "description": "🍹 Muzlatgich uchun jo'mrakli 3.5 litrli limonad va suv idishi.",
        "price": "75,000 so'm",
        "image_url": "https://lh3.googleusercontent.com/gg/ACRwjavv8IihExaFyLcGOeumBTnqpPqiyhtsHAL7JZRKBz6gwapZSSRVqQjMCJGDbc0eTmrEu7ZfbwVhw7HOR_osC4Y97Ith1gj5glZorzWQkzgQLLeaw-zlxqBnN9AGbX0g6iowb0DzUMlCsBQMgykLhzBqoyyGlTYWegJrbynjaSbEFp3G72ulZ_EHhN6D2sVYpHYjZOn5xL3mble3Ah8yaZcjdstzUouEmt_7f0pqSfAn6IMWAl-prdc9Ggf0dQUepJdG0s6ED3r86gh91sSdj2C-tIIRVko5BA"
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
    
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logging.info("Bot to'xtatildi!")

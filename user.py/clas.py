# from telethon import TelegramClient, events
# import asyncio

# api_id = '16718649'
# api_hash = 'ba2441c8cf479eb37f0e55cf5117d689'
# phone = '+998330970908'

# client = TelegramClient('session_name', api_id, api_hash)

# @client.on(events.NewMessage)
# async def handler(event):
#     # Faqat o'zingizga kelgan habarlarni tekshirish
#     if event.is_private:
#         # Vaqtli xabarlarni aniqlash
#         if hasattr(event.message, 'media') and event.message.media:
#             if hasattr(event.message.media, 'ttl_seconds'):
#                 print(f"Vaqtli media topildi: {event.message.media.ttl_seconds} soniya")
                
#                 # O'zingizning maqsad chat ID sini kiriting
#                 target_chat_id = -1003461900028  # O'z chat ID ingiz
                
#                 # Media yuklab olish va yuborish
#                 try:
#                     downloaded_file = await client.download_media(event.message.media)
#                     await client.send_file(target_chat_id, downloaded_file)
#                     print("Media saqlandi va yuborildi")
#                 except Exception as e:
#                     print(f"Xatolik: {e}")

# async def main():
#     await client.start(phone)
#     print("Bot ishga tushdi...")
#     await client.run_until_disconnected()

# if __name__ == '__main__':
#     asyncio.run(main())







# media_saver_bot.py
from telethon import TelegramClient, events
import asyncio
import os
from datetime import datetime
import logging

# Log konfiguratsiyasi
logging.basicConfig(
    format='%(asctime)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class MediaSaverBot:
    def __init__(self):
        # 🔒 API ma'lumotlaringizni kiriting
        self.api_id = 16718649  # my.telegram.org dan yangisini oling
        self.api_hash = 'ba2441c8cf479eb37f0e55cf5117d689'  # yangilang
        self.phone = '+998958905456'
        self.session_name = 'media_saver_session'
        self.client = None
        self.saved_folder = 'saved_media'
        
        # Saved media papkasini yaratish
        os.makedirs(self.saved_folder, exist_ok=True)
    
    async def start(self):
        """Botni ishga tushirish"""
        self.client = TelegramClient(self.session_name, self.api_id, self.api_hash)
        
        # Event handlerlarni biriktirish
        self.client.add_event_handler(self.handle_incoming_message, events.NewMessage(incoming=True))
        self.client.add_event_handler(self.handle_command, events.NewMessage(pattern='(?i)/start'))
        self.client.add_event_handler(self.handle_command, events.NewMessage(pattern='(?i)/help'))
        self.client.add_event_handler(self.handle_command, events.NewMessage(pattern='(?i)/stats'))
        
        # Clientni ishga tushirish
        logger.info("Telegramga ulanmoqda...")
        await self.client.start(self.phone)
        
        me = await self.client.get_me()
        logger.info(f"✅ Bot ishga tushdi: {me.first_name} (@{me.username})")
        logger.info(f"📞 Telefon: {me.phone}")
        
        # Boshlang'ich xabar
        await self.client.send_message('me', 
            f"🤖 Media Saver Bot ishga tushdi!\n"
            f"⏰ Vaqt: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
            f"📁 Saqlanadigan papka: {self.saved_folder}"
        )
        
        logger.info("\n" + "="*50)
        logger.info("📥 Endi kimdir sizga vaqtli media yuborsa:")
        logger.info("   1. Rasm/golos 'Saqlangan xabarlar' ga saqlanadi")
        logger.info("   2. Log faylga yoziladi")
        logger.info("="*50)
        
        # Botni ish tutish
        await self.client.run_until_disconnected()
    
    async def handle_incoming_message(self, event):
        """Kelgan xabarlarni qayta ishlash"""
        try:
            # Faqat shaxsiy xabarlar
            if not event.is_private or event.out:
                return
            
            sender = await event.get_sender()
            logger.info(f"📩 Yangi xabar: {sender.first_name} ({sender.id})")
            
            # Media mavjudligini tekshirish
            if event.message.media:
                await self.save_media(event)
            else:
                logger.info(f"   Matn: {event.message.text[:100] if event.message.text else '...'}")
        
        except Exception as e:
            logger.error(f"Xatolik handle_incoming_message: {e}")
    
    async def save_media(self, event):
        """Media ni saqlash"""
        try:
            message = event.message
            sender = await event.get_sender()
            
            # TTL (vaqtli ochilish) borligini tekshirish
            ttl = None
            if hasattr(message.media, 'ttl_seconds'):
                ttl = message.media.ttl_seconds
                logger.info(f"⏰ Vaqtli media aniqlandi: {ttl} soniya")
            
            # Media turini aniqlash
            media_type = self.get_media_type(message.media)
            logger.info(f"🖼️ Media turi: {media_type}")
            
            # Fayl nomini yaratish
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            file_name = f"{sender.id}_{timestamp}_{message.id}"
            
            # Media ni yuklab olish
            file_path = await self.client.download_media(
                message,
                file=os.path.join(self.saved_folder, file_name)
            )
            
            if file_path:
                logger.info(f"💾 Media saqlandi: {os.path.basename(file_path)}")
                
                # Saved Messages ga yuborish
                caption = (
                    f"⚠️ **Vaqtli Media Saqlandi**\n"
                    f"👤 **Kimdan:** {sender.first_name}\n"
                    f"📞 **ID:** {sender.id}\n"
                    f"⏰ **TTL:** {ttl}s (vaqtli)\n"
                    f"🕒 **Vaqt:** {datetime.now().strftime('%H:%M:%S')}\n"
                    f"📁 **Fayl:** {os.path.basename(file_path)}"
                )
                
                # Media ni yuborish
                await self.client.send_file(
                    'me',  # Saqlangan xabarlar
                    file_path,
                    caption=caption
                )
                
                logger.info(f"✅ Media 'Saqlangan xabarlar' ga yuborildi")
                
                # Foydalanuvchiga notification (ixtiyoriy)
                try:
                    await event.reply(
                        f"📸 Sizning vaqtli {media_type}ingiz saqlandi!",
                        silent=True
                    )
                except:
                    pass
        
        except Exception as e:
            logger.error(f"❌ Media saqlashda xatolik: {e}")
    
    def get_media_type(self, media):
        """Media turini aniqlash"""
        if hasattr(media, 'photo'):
            return 'rasm'
        elif hasattr(media, 'voice'):
            return 'golos'
        elif hasattr(media, 'video'):
            return 'video'
        elif hasattr(media, 'document'):
            return 'hujjat'
        return 'noma\'lum'
    
    async def handle_command(self, event):
        """Commandlarni qayta ishlash"""
        try:
            command = event.message.message.lower()
            
            if '/start' in command or '/help' in command:
                help_text = (
                    "🤖 **Media Saver Bot**\n\n"
                    "📸 **Vazifasi:** Vaqtli ochiladigan (TTL) rasmlar va goloslarni "
                    "avtomatik ravishda 'Saqlangan xabarlar' ga saqlash.\n\n"
                    "⚙️ **Ishlash tartibi:**\n"
                    "1. Kimdir sizga vaqtli rasm/golos yuboradi\n"
                    "2. Bot avtomatik uni saqlaydi\n"
                    "3. 'Saqlangan xabarlar' ga yuboradi\n\n"
                    "📊 **Statistika:** /stats\n"
                    "❓ **Yordam:** /help\n\n"
                    "⚠️ **Diqqat:** Faqat o'zingizga kelgan shaxsiy xabarlar saqlanadi."
                )
                await event.reply(help_text)
            
            elif '/stats' in command:
                # Saqlangan fayllar sonini hisoblash
                files = os.listdir(self.saved_folder)
                stats_text = (
                    f"📊 **Bot Statistikalari**\n\n"
                    f"💾 **Saqlangan fayllar:** {len(files)} ta\n"
                    f"📁 **Papka:** {self.saved_folder}\n"
                    f"🕒 **Ish vaqti:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
                )
                await event.reply(stats_text)
        
        except Exception as e:
            logger.error(f"Commandda xatolik: {e}")
    
    async def stop(self):
        """Botni to'xtatish"""
        if self.client:
            await self.client.disconnect()
            logger.info("Bot to'xtatildi")

async def main():
    bot = MediaSaverBot()
    try:
        await bot.start()
    except KeyboardInterrupt:
        logger.info("Ctrl+C bosildi, bot to'xtatilmoqda...")
        await bot.stop()
    except Exception as e:
        logger.error(f"Botda xatolik: {e}")
        await bot.stop()

if __name__ == '__main__':
    print("="*60)
    print("🤖 MEDIA SAVER BOT")
    print("="*60)
    print("Vazifa: Vaqtli media (golos/rasm) ni avtomatik saqlash")
    print("To'xtatish uchun: Ctrl+C")
    print("="*60)
    
    asyncio.run(main())
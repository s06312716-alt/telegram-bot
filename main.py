import os
import telebot
import yt_dlp
import imageio_ffmpeg

TOKEN = '9158102504:AAHjG7zhjltaHpg3688jRPBGKPDkZ14cMys'
bot = telebot.TeleBot(TOKEN)
ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()

@bot.message_handler(content_types=['text'])
def send_music(message):
    query = message.text
    msg = bot.send_message(message.chat.id, f"Ищу: {query}...")

    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': '%(id)s.%(ext)s',
        'ffmpeg_location': ffmpeg_path,
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        'default_search': 'ytsearch1',
        'noplaylist': True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(query, download=True)
            entry = info['entries'][0] if 'entries' in info else info
            filename = f"{entry['id']}.mp3"

        with open(filename, 'rb') as audio:
            bot.send_audio(message.chat.id, audio, title=entry.get('title', query))

        os.remove(filename)
        bot.delete_message(message.chat.id, msg.message_id)

    except Exception as e:
        print("ОШИБКА:", e)
        bot.edit_message_text("Не удалось найти или скачать трек.", message.chat.id, msg.message_id)

bot.polling(none_stop=True)

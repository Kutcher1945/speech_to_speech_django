import asyncio
import logging
import os
from contextlib import suppress
from typing import Dict

from aiogram import F, Router
from aiogram.enums import ChatAction
from aiogram.types import Message, FSInputFile

from audio_processing.response_generator import get_mistral_response
from audio_processing.text_to_speech import text_to_speech
from audio_processing.transcriber import transcribe_audio
from bot.config import load_config
from bot.storage import cleanup_job_dir, create_job_dir
from bot.video_note import build_video_note_from_template

logger = logging.getLogger(__name__)
router = Router()
_user_locks: Dict[int, asyncio.Lock] = {}


def _get_user_lock(user_id: int) -> asyncio.Lock:
    lock = _user_locks.get(user_id)
    if lock is None:
        lock = asyncio.Lock()
        _user_locks[user_id] = lock
    return lock


@router.message(F.voice)
async def handle_voice(message: Message):
    config = load_config()
    user_id = message.from_user.id
    lock = _get_user_lock(user_id)

    if lock.locked():
        await message.answer("Я еще обрабатываю ваше предыдущее сообщение.")
        return

    if message.voice.duration and message.voice.duration > 60:
        await message.answer("Сообщение слишком длинное. Пожалуйста, до 60 секунд.")
        return

    await message.bot.send_chat_action(message.chat.id, ChatAction.RECORD_VIDEO_NOTE)

    job_dir = create_job_dir(config.media_root, user_id)
    input_path = os.path.join(job_dir, "input.ogg")
    tts_path = os.path.join(job_dir, "tts.wav")
    video_path = os.path.join(job_dir, "video_note.mp4")
    template_map = {
        "thinking": "anime_thinking.mp4",
        "answering": "anime_answering_calmly.mp4",
        "confused": "anime_slightly_confused.mp4",
        "idle": "anime_idle.mp4",
        "talking": "anime_talking.mp4",
        "asking": "anime_asking_a_question.mp4",
    }
    template_path = os.path.join(config.video_dir, template_map["thinking"])
    status_msg = await message.answer("⏳ Обрабатываю голосовое сообщение...")

    async with lock:
        try:
            file = await message.bot.get_file(message.voice.file_id)
            await message.bot.download_file(file.file_path, destination=input_path)

            await status_msg.edit_text("📝 Распознаю речь...")
            transcript = await asyncio.to_thread(transcribe_audio, input_path)
            if not transcript:
                await message.answer("Не удалось распознать речь. Попробуйте еще раз.")
                return

            await status_msg.edit_text("🤖 Готовлю ответ...")
            response = await asyncio.to_thread(get_mistral_response, transcript)
            if not response:
                await message.answer("Ответ сейчас недоступен. Попробуйте позже.")
                return

            await status_msg.edit_text("🔊 Генерирую озвучку...")
            try:
                await asyncio.to_thread(
                    text_to_speech,
                    response,
                    output_filename="tts.wav",
                    media_dir=job_dir,
                )
            except ValueError as exc:
                logger.exception("TTS failed for response: %r", response)
                await message.answer("Не удалось озвучить ответ. Попробуйте другой запрос.")
                return
            await status_msg.edit_text("🎬 Собираю видео...")
            final_template = template_map["answering"]
            template_path = os.path.join(config.video_dir, final_template)
            await asyncio.to_thread(
                build_video_note_from_template,
                tts_path,
                template_path,
                video_path,
            )

            await message.answer_video_note(FSInputFile(video_path))
            with suppress(Exception):
                await status_msg.delete()
        finally:
            cleanup_job_dir(job_dir)


@router.message(F.text)
async def handle_text(message: Message):
    config = load_config()
    user_id = message.from_user.id
    lock = _get_user_lock(user_id)

    if lock.locked():
        await message.answer("Я еще обрабатываю ваше предыдущее сообщение.")
        return

    await message.bot.send_chat_action(message.chat.id, ChatAction.RECORD_VIDEO_NOTE)

    job_dir = create_job_dir(config.media_root, user_id)
    tts_path = os.path.join(job_dir, "tts.wav")
    video_path = os.path.join(job_dir, "video_note.mp4")
    template_map = {
        "thinking": "anime_thinking.mp4",
        "answering": "anime_answering_calmly.mp4",
        "confused": "anime_slightly_confused.mp4",
        "idle": "anime_idle.mp4",
        "talking": "anime_talking.mp4",
        "asking": "anime_asking_a_question.mp4",
    }
    template_path = os.path.join(config.video_dir, template_map["thinking"])
    status_msg = await message.answer("⏳ Обрабатываю сообщение...")

    async with lock:
        try:
            await status_msg.edit_text("🤖 Готовлю ответ...")
            response = await asyncio.to_thread(get_mistral_response, message.text)
            if not response:
                await message.answer("Ответ сейчас недоступен. Попробуйте позже.")
                return

            await status_msg.edit_text("🔊 Генерирую озвучку...")
            try:
                await asyncio.to_thread(
                    text_to_speech,
                    response,
                    output_filename="tts.wav",
                    media_dir=job_dir,
                )
            except ValueError as exc:
                logger.exception("TTS failed for response: %r", response)
                await message.answer("Не удалось озвучить ответ. Попробуйте другой запрос.")
                return
            await status_msg.edit_text("🎬 Собираю видео...")
            final_template = template_map["answering"]
            template_path = os.path.join(config.video_dir, final_template)
            await asyncio.to_thread(
                build_video_note_from_template,
                tts_path,
                template_path,
                video_path,
            )

            await message.answer_video_note(FSInputFile(video_path))
            with suppress(Exception):
                await status_msg.delete()
        finally:
            cleanup_job_dir(job_dir)

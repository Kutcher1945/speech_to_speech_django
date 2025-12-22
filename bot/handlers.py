import asyncio
import os
from contextlib import suppress
from typing import Dict

from aiogram import Router, F
from aiogram.enums import ChatAction
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import FSInputFile
from aiogram.filters import CommandStart

from audio_processing.response_generator import get_mistral_response
from audio_processing.text_to_speech import text_to_speech
from audio_processing.transcriber import transcribe_audio

from .storage import create_job_dir, cleanup_job_dir
from .video_note import build_video_note_from_template
from .config import load_config


router = Router()
_user_locks: Dict[int, asyncio.Lock] = {}


class BotState(StatesGroup):
    idle = State()
    thinking = State()
    answering = State()


def _get_user_lock(user_id: int) -> asyncio.Lock:
    lock = _user_locks.get(user_id)
    if lock is None:
        lock = asyncio.Lock()
        _user_locks[user_id] = lock
    return lock


@router.message(CommandStart())
async def handle_start(message, state: FSMContext):
    await state.set_state(BotState.idle)
    await message.answer("Send a voice message and I will reply with a video note.")


@router.message(F.voice)
async def handle_voice(message, state: FSMContext):
    config = load_config()
    user_id = message.from_user.id
    lock = _get_user_lock(user_id)

    if lock.locked():
        await message.answer("I'm still processing your previous request. Please wait.")
        return

    await state.set_state(BotState.thinking)
    await message.bot.send_chat_action(message.chat.id, ChatAction.RECORD_VIDEO_NOTE)

    job_dir = create_job_dir(config.media_root, user_id)
    input_path = os.path.join(job_dir, "input.ogg")
    tts_path = os.path.join(job_dir, "tts.wav")
    video_path = os.path.join(job_dir, "video_note.mp4")
    template_map = {
        "thinking": "anime_thinking.mp4",
        "answering": "anime_talking.mp4",
        "idle": "anime_idle.mp4",
    }

    async with lock:
        try:
            file = await message.bot.get_file(message.voice.file_id)
            await message.bot.download_file(file.file_path, destination=input_path)

            transcript = await asyncio.to_thread(transcribe_audio, input_path)
            if not transcript:
                await message.answer("I couldn't transcribe that. Please try again.")
                return

            response = await asyncio.to_thread(get_mistral_response, transcript)
            if not response:
                await message.answer("I couldn't generate a response right now.")
                return

            await state.set_state(BotState.answering)
            await asyncio.to_thread(text_to_speech, response, output_filename="tts.wav", media_dir=job_dir)

            template_name = template_map.get("answering", "anime_talking.mp4")
            template_path = os.path.join(config.video_dir, template_name)
            await asyncio.to_thread(build_video_note_from_template, tts_path, template_path, video_path)

            await message.answer_video_note(FSInputFile(video_path))
            await state.set_state(BotState.idle)
        finally:
            cleanup_job_dir(job_dir)
            with suppress(Exception):
                await state.set_state(BotState.idle)

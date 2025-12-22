import os
from moviepy import AudioFileClip, ColorClip, VideoFileClip, concatenate_videoclips


def _center_crop_square(clip, size: int):
    width, height = clip.size
    min_side = min(width, height)
    x1 = (width - min_side) // 2
    y1 = (height - min_side) // 2
    if hasattr(clip, "crop"):
        clip = clip.crop(x1=x1, y1=y1, width=min_side, height=min_side)
    else:
        clip = clip.cropped(x1=x1, y1=y1, width=min_side, height=min_side)

    if hasattr(clip, "resize"):
        clip = clip.resize(newsize=(size, size))
    else:
        clip = clip.resized((size, size))
    return clip


def build_video_note(audio_path: str, output_path: str, size: int = 480) -> str:
    audio_clip = AudioFileClip(audio_path)
    duration = audio_clip.duration
    color_clip = ColorClip(size=(size, size), color=(20, 20, 20), duration=duration)
    color_clip = color_clip.set_audio(audio_clip)
    color_clip.write_videofile(
        output_path,
        fps=30,
        codec="libx264",
        audio_codec="aac",
        verbose=False,
        logger=None,
    )
    audio_clip.close()
    color_clip.close()
    return output_path


def build_video_note_from_template(audio_path: str, template_path: str, output_path: str, size: int = 480) -> str:
    if not os.path.exists(template_path):
        return build_video_note(audio_path, output_path, size=size)

    audio_clip = AudioFileClip(audio_path)
    video_clip = VideoFileClip(template_path)
    duration = audio_clip.duration

    if video_clip.duration < duration:
        loop_count = int(duration // video_clip.duration) + 1
        video_clip = concatenate_videoclips([video_clip] * loop_count, method="compose")

    if hasattr(video_clip, "subclip"):
        video_clip = video_clip.subclip(0, duration)
    else:
        video_clip = video_clip.subclipped(0, duration)
    video_clip = _center_crop_square(video_clip, size)
    if hasattr(video_clip, "set_audio"):
        video_clip = video_clip.set_audio(audio_clip)
    else:
        video_clip = video_clip.with_audio(audio_clip)
    video_clip.write_videofile(
        output_path,
        fps=30,
        codec="libx264",
        audio_codec="aac",
        logger=None,
    )
    audio_clip.close()
    video_clip.close()
    return output_path

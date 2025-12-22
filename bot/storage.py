import os
import shutil
import uuid


def create_job_dir(media_root: str, user_id: int) -> str:
    job_id = f"{user_id}_{uuid.uuid4().hex}"
    path = os.path.join(media_root, job_id)
    os.makedirs(path, exist_ok=True)
    return path


def cleanup_job_dir(path: str) -> None:
    if path and os.path.isdir(path):
        shutil.rmtree(path, ignore_errors=True)

"""文件存储服务"""

import os
import uuid
from app.config import get_settings
from app.utils.logger import logger


class FileStorage:
    @staticmethod
    def save_file(user_id: int, doc_id: int, filename: str, file_content: bytes) -> str:
        """保存文件到本地，返回相对路径"""
        settings = get_settings()
        ext = os.path.splitext(filename)[1]
        safe_name = f"{doc_id}_{uuid.uuid4().hex[:8]}{ext}"
        user_dir = os.path.join(settings.UPLOAD_DIR, str(user_id))
        os.makedirs(user_dir, exist_ok=True)
        file_path = os.path.join(user_dir, safe_name)
        with open(file_path, "wb") as f:
            f.write(file_content)
        logger.info(f"文件已保存: {file_path} ({len(file_content)} bytes)")
        return file_path

    @staticmethod
    def delete_file(file_path: str) -> bool:
        """删除物理文件"""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"文件已删除: {file_path}")
                return True
            return False
        except Exception as e:
            logger.error(f"文件删除失败: {file_path}, error={e}")
            return False


file_storage = FileStorage()

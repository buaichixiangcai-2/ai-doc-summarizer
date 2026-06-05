"""文档解析引擎 - 支持 PDF / DOCX / TXT / Markdown"""

import os
import re
from app.utils.logger import logger

# tiktoken 延迟加载
_enc = None


def _get_encoder():
    global _enc
    if _enc is None:
        import tiktoken
        _enc = tiktoken.get_encoding("cl100k_base")
    return _enc


def estimate_tokens(text: str) -> int:
    return len(_get_encoder().encode(text))


class DocParser:
    """文档解析器"""

    ALLOWED_EXTENSIONS = {".pdf", ".txt", ".md", ".docx"}

    @staticmethod
    def get_file_type(filename: str) -> str | None:
        ext = os.path.splitext(filename)[1].lower()
        mapping = {".pdf": "pdf", ".txt": "txt", ".md": "md", ".docx": "docx"}
        return mapping.get(ext)

    @staticmethod
    def parse(file_path: str, file_type: str) -> dict:
        """
        解析文档，返回 { text, page_count, char_count, token_count, sections }
        """
        if file_type == "pdf":
            return DocParser._parse_pdf(file_path)
        elif file_type == "docx":
            return DocParser._parse_docx(file_path)
        elif file_type == "md":
            return DocParser._parse_markdown(file_path)
        elif file_type == "txt":
            return DocParser._parse_txt(file_path)
        else:
            raise ValueError(f"不支持的文件格式: {file_type}")

    @staticmethod
    def _parse_pdf(file_path: str) -> dict:
        import pdfplumber
        pages_text = []
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                text = page.extract_text() or ""
                pages_text.append(text.strip())
        full_text = "\n\n".join(pages_text)
        return {
            "text": full_text,
            "page_count": len(pages_text),
            "char_count": len(full_text),
            "token_count": estimate_tokens(full_text),
            "sections": DocParser._split_sections(full_text),
        }

    @staticmethod
    def _parse_docx(file_path: str) -> dict:
        from docx import Document
        doc = Document(file_path)
        paragraphs = []
        for para in doc.paragraphs:
            if para.text.strip():
                paragraphs.append(para.text.strip())
        full_text = "\n\n".join(paragraphs)
        return {
            "text": full_text,
            "page_count": None,
            "char_count": len(full_text),
            "token_count": estimate_tokens(full_text),
            "sections": DocParser._split_sections(full_text),
        }

    @staticmethod
    def _parse_markdown(file_path: str) -> dict:
        with open(file_path, "r", encoding="utf-8") as f:
            text = f.read()
        return {
            "text": text,
            "page_count": None,
            "char_count": len(text),
            "token_count": estimate_tokens(text),
            "sections": DocParser._split_sections(text),
        }

    @staticmethod
    def _parse_txt(file_path: str) -> dict:
        with open(file_path, "r", encoding="utf-8") as f:
            text = f.read()
        return {
            "text": text,
            "page_count": None,
            "char_count": len(text),
            "token_count": estimate_tokens(text),
            "sections": DocParser._split_sections(text),
        }

    @staticmethod
    def _split_sections(text: str) -> list[dict]:
        """按标题/段落切分文档为 sections"""
        lines = text.split("\n")
        sections = []
        current = {"heading": "", "level": 0, "content": []}

        for line in lines:
            stripped = line.strip()
            # Markdown 标题
            md_match = re.match(r"^(#{1,6})\s+(.+)", stripped)
            if md_match:
                if current["content"]:
                    current["content"] = "\n".join(current["content"]).strip()
                    if current["content"]:
                        sections.append(current)
                current = {
                    "heading": md_match.group(2),
                    "level": len(md_match.group(1)),
                    "content": [],
                }
            elif stripped:
                current["content"].append(stripped)

        if current["content"]:
            current["content"] = "\n".join(current["content"]).strip()
            if current["content"]:
                sections.append(current)

        return sections

    @staticmethod
    def chunk_text(text: str, max_tokens: int = 2000, overlap_tokens: int = 200) -> list[str]:
        """将文本按 Token 数切分为 chunks，带上下文重叠"""
        enc = _get_encoder()
        tokens = enc.encode(text)
        chunks = []
        start = 0
        while start < len(tokens):
            end = min(start + max_tokens, len(tokens))
            chunk_tokens = tokens[start:end]
            chunks.append(enc.decode(chunk_tokens))
            start = end - overlap_tokens
            if start >= len(tokens) - overlap_tokens:
                break
        return chunks

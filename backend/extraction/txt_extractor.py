class TXTExtractor:
    @staticmethod
    def extract_text_from_txt(file_bytes: bytes) -> str:
        """
        Extracts textual content from a raw TXT file byte stream.
        """
        try:
            return file_bytes.decode("utf-8", errors="ignore")
        except Exception as e:
            raise RuntimeError(f"Error decoding TXT file: {e}")

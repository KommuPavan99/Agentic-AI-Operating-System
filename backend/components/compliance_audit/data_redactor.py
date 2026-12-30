import re


class DataRedactor:

    PATTERNS = {

        "email": re.compile(
            r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b'
        ),

        "phone": re.compile(
            r'(?<!\w)(?:\+?\d[\d\s().-]{7,}\d)(?!\w)'
        ),

        "api_key": re.compile(
            r'(?i)\b(api[_-]?key|token|secret|password)'
            r'(\s*[:=]\s*)["\']?[^,\s"\']+'
        )
    }

    def redact(self, text):

        if not isinstance(text, str):
            return text

        text = self.PATTERNS["email"].sub(
            "[REDACTED_EMAIL]",
            text
        )

        text = self.PATTERNS["phone"].sub(
            "[REDACTED_PHONE]",
            text
        )

        text = self.PATTERNS["api_key"].sub(
            r'\1\2[REDACTED]',
            text
        )

        return text
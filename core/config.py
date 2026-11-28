import os
import streamlit as st
from typing import Optional

class AppConfig:
    """Central configuration loader supporting Streamlit secrets and .env files."""
    
    @staticmethod
    def get(key: str, default: Optional[str] = None) -> Optional[str]:
        # 1. First priority: Streamlit secrets (safely handled for both Streamlit and CLI environments)
        try:
            if hasattr(st, "secrets") and key in st.secrets:
                return st.secrets[key]
        except Exception:
            pass

        # 2. Second priority: Environment variables (for local dev)
        return os.environ.get(key, default)

    @classmethod
    def get_google_api_key(cls) -> Optional[str]:
        return cls.get("GOOGLE_API_KEY")

    @classmethod
    def get_supabase_url(cls) -> Optional[str]:
        return cls.get("SUPABASE_URL")

    @classmethod
    def get_supabase_key(cls) -> Optional[str]:
        return cls.get("SUPABASE_KEY")

    @classmethod
    def get_database_backend(cls) -> str:
        """Returns 'supabase' if Supabase URL and Key are present, else 'local' (SQLite+ChromaDB)."""
        if cls.get_supabase_url() and cls.get_supabase_key():
            return "supabase"
        return "local"

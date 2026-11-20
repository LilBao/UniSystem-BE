from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "DACN Evaluation API"
    app_env: str = "local"
    database_url: str = "postgresql+asyncpg://dacn:dacn@localhost:5432/dacn"
    redis_url: str = "redis://localhost:6379/0"
    parser_timeout_seconds: float = 300
    parser_max_response_bytes: int = 32 * 1024 * 1024
    artifact_download_timeout_seconds: float = 120
    source_extract_max_files: int = 10_000
    source_extract_max_total_bytes: int = 512 * 1024 * 1024
    source_extract_max_file_bytes: int = 10 * 1024 * 1024
    source_extract_max_depth: int = 20
    source_extract_max_ratio: float = 100
    source_parse_max_file_bytes: int = 2 * 1024 * 1024
    ocr_provider: Literal["paddle_official", "local", "colab"] = "paddle_official"
    ocr_colab_url: str = ""
    paddleocr_upload_mode: Literal["auto", "file", "pages"] = "auto"
    paddleocr_access_token: str = ""
    paddleocr_model: Literal["PaddleOCR-VL", "PaddleOCR-VL-1.5", "PaddleOCR-VL-1.6"] = (
        "PaddleOCR-VL-1.6"
    )
    paddleocr_job_url: str = "https://paddleocr.aistudio-app.com/api/v2/ocr/jobs"
    paddleocr_connect_timeout_seconds: float = 30
    paddleocr_request_timeout_seconds: float = 300
    paddleocr_upload_timeout_seconds: float = 60
    paddleocr_poll_timeout_seconds: float = 1800
    paddleocr_poll_interval_seconds: float = 5
    paddleocr_retry_attempts: int = 4
    paddleocr_retry_backoff_seconds: float = 2
    paddleocr_page_concurrency: int = 3
    ocr_device: str = "cpu"
    ocr_pipeline_version: Literal["v1", "v1.5", "v1.6"] = "v1.5"
    ocr_max_output_bytes: int = 32 * 1024 * 1024
    llm_provider: Literal["local", "colab"] = "local"
    llm_local_url: str = ""
    llm_local_model: str = ""
    llm_local_api_key: str = "ollama"
    llm_colab_url: str = ""
    llm_colab_model: str = ""
    llm_colab_api_key: str = "ollama"
    claim_llm_url: str = ""
    claim_llm_api_key: str = ""
    claim_llm_model: str = ""
    claim_max_input_chars: int = 24000
    citation_llm_url: str = ""
    citation_llm_api_key: str = ""
    citation_llm_model: str = ""
    citation_judge_max_input_chars: int = 24000
    citation_judge_max_evidence_items: int = 12
    citation_judge_max_atomic_claims: int = 8
    citation_judge_confidence_threshold: float = 0.8
    code_llm_url: str = ""
    code_llm_api_key: str = ""
    code_llm_model: str = ""
    code_judge_max_cards: int = 6
    code_judge_concurrency: int = 4
    rubric_llm_url: str = ""
    rubric_llm_api_key: str = ""
    rubric_llm_model: str = ""
    rubric_geval_runs: int = 3
    rubric_variance_threshold: float = 0.15
    rubric_max_evidence_blocks: int = 10
    rubric_judge_max_input_chars: int = 6000
    rubric_max_item_chars: int = 800
    rubric_ollama_num_ctx: int = 0
    cache_dir: Path = Path(".cache")
    cache_ttl_days: int = 7
    graphify_version: str = "0.9.55"
    graphify_timeout_seconds: float = 1800
    graphify_max_workers: int = 4

    cloudinary_cloud_name: str = ""
    cloudinary_api_key: str = ""
    cloudinary_api_secret: str = ""
    cloudinary_folder: str = "dacn"
    cloudinary_delivery_type: str = "authenticated"

    max_report_bytes: int = 50 * 1024 * 1024
    max_source_bytes: int = 200 * 1024 * 1024

    academic_contact_email: str = ""
    crossref_base_url: str = "https://api.crossref.org"
    crossref_mailto: str = ""
    reference_resolver_timeout_seconds: float = 20
    reference_resolver_max_candidates: int = 3
    reference_resolver_match_threshold: float = 0.85
    reference_resolver_margin_threshold: float = 0.10
    reference_resolver_concurrency: int = 4
    reference_resolver_version: str = "multi-tier-1"

    enable_web_resolver: bool = True
    web_resolver_timeout_seconds: float = 8.0

    enable_book_resolver: bool = True
    open_library_base_url: str = "https://openlibrary.org"
    book_resolver_timeout_seconds: float = 10.0

    enable_open_access_enrichment: bool = True

    @property
    def contact_email(self) -> str:
        return self.academic_contact_email or self.crossref_mailto
    reference_resolver_version: str = "crossref-1"

    auth_service_url: str = "http://localhost:8001"
    auth_service_timeout_seconds: float = 5.0
    auth_verify_remote: bool = False
    auth_enforced: bool = False
    jwt_secret_key: str = "unisystem-dev-jwt-secret-key-change-in-production-32b"
    jwt_algorithm: Literal["HS256", "HS384", "HS512"] = "HS256"
    jwt_issuer: str = "unisystem-api"

    @model_validator(mode="after")
    def validate_processing_limits(self) -> "Settings":
        for name in (
            "parser_timeout_seconds",
            "parser_max_response_bytes",
            "ocr_max_output_bytes",
            "paddleocr_connect_timeout_seconds",
            "paddleocr_request_timeout_seconds",
            "paddleocr_upload_timeout_seconds",
            "paddleocr_poll_timeout_seconds",
            "paddleocr_poll_interval_seconds",
            "paddleocr_retry_attempts",
            "paddleocr_retry_backoff_seconds",
            "paddleocr_page_concurrency",
            "artifact_download_timeout_seconds",
            "source_extract_max_files",
            "source_extract_max_total_bytes",
            "source_extract_max_file_bytes",
            "source_extract_max_depth",
            "source_extract_max_ratio",
            "source_parse_max_file_bytes",
            "claim_max_input_chars",
            "citation_judge_max_input_chars",
            "citation_judge_max_evidence_items",
            "citation_judge_max_atomic_claims",
            "citation_judge_confidence_threshold",
            "code_judge_max_cards",
            "code_judge_concurrency",
            "rubric_geval_runs",
            "rubric_variance_threshold",
            "rubric_max_evidence_blocks",
            "rubric_judge_max_input_chars",
            "cache_ttl_days",
            "graphify_timeout_seconds",
            "graphify_max_workers",
            "max_report_bytes",
            "max_source_bytes",
            "reference_resolver_timeout_seconds",
            "reference_resolver_max_candidates",
            "reference_resolver_match_threshold",
            "reference_resolver_margin_threshold",
            "reference_resolver_concurrency",
            "web_resolver_timeout_seconds",
            "book_resolver_timeout_seconds",
            "jwt_access_token_expire_minutes",
            "jwt_refresh_token_expire_days",
            "password_bcrypt_rounds",
        ):
            value = float(getattr(self, name))
            if not 0 < value < float("inf"):
                raise ValueError(f"{name} must be positive and finite")
        if self.reference_resolver_match_threshold > 1:
            raise ValueError("reference_resolver_match_threshold must be at most 1")
        if self.reference_resolver_margin_threshold > 1:
            raise ValueError("reference_resolver_margin_threshold must be at most 1")
        if self.citation_judge_confidence_threshold > 1:
            raise ValueError("citation_judge_confidence_threshold must be at most 1")

        if self.llm_provider == "colab":
            provider_url = self.llm_colab_url
            provider_model = self.llm_colab_model
            provider_key = self.llm_colab_api_key
        else:
            provider_url = self.llm_local_url
            provider_model = self.llm_local_model
            provider_key = self.llm_local_api_key

        if provider_url:
            stripped = provider_url.rstrip("/")
            if not stripped.endswith("/v1"):
                provider_url = f"{stripped}/v1/"
            else:
                provider_url = f"{stripped}/"

        if not self.claim_llm_url and provider_url:
            self.claim_llm_url = provider_url
        if not self.claim_llm_model and provider_model:
            self.claim_llm_model = provider_model
        if not self.claim_llm_api_key and provider_key:
            self.claim_llm_api_key = provider_key

        if not 4 <= self.password_bcrypt_rounds <= 31:
            raise ValueError("password_bcrypt_rounds must be between 4 and 31")
        if len(self.jwt_secret_key.strip()) < 16:
            raise ValueError("jwt_secret_key must be at least 16 characters long")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()

import pytest

from app import voice
from app.config import Settings
from app.errors import APIError


def test_loads_selected_version_verbatim(tmp_path, monkeypatch):
    monkeypatch.setattr(voice, "PROMPTS", tmp_path)
    first = "레나 기준본\r\n\r\n    본문\r\n"
    second = "다른 버전\n\n    본문\n"
    (tmp_path / "lena_v1.md").write_bytes(first.encode("utf-8"))
    (tmp_path / "lena_v2.md").write_bytes(second.encode("utf-8"))

    assert voice._load_realtime_instructions(" 1 ") == first
    assert voice._load_realtime_instructions("2") == second


@pytest.mark.parametrize(
    ("dotenv_text", "environment_version", "expected"),
    [
        ("", None, "1"),
        ("OPENAI_REALTIME_PROMPT_ID=legacy\nOPENAI_REALTIME_PROMPT_VERSION=5\n", None, "1"),
        ("OPENAI_REALTIME_PROMPT_VERSION=5\nLENA_PROMPT_VERSION=2\n", None, "2"),
        ("OPENAI_REALTIME_PROMPT_VERSION=5\nLENA_PROMPT_VERSION=2\n", "1", "1"),
        ("OPENAI_REALTIME_PROMPT_VERSION=5\n", "", ""),
    ],
)
def test_prompt_version_uses_only_repository_setting(
    tmp_path, monkeypatch, dotenv_text, environment_version, expected,
):
    for name in ("OPENAI_REALTIME_PROMPT_ID", "OPENAI_REALTIME_PROMPT_VERSION", "LENA_PROMPT_VERSION"):
        monkeypatch.delenv(name, raising=False)
    if environment_version is not None:
        monkeypatch.setenv("LENA_PROMPT_VERSION", environment_version)
    dotenv = tmp_path / ".env"
    dotenv.write_text(dotenv_text, encoding="utf-8")

    assert Settings(_env_file=dotenv).lena_prompt_version == expected


@pytest.mark.parametrize("data", [None, b"  \n", b"\xff"])
def test_unavailable_prompt_fails_without_fallback(tmp_path, monkeypatch, data):
    monkeypatch.setattr(voice, "PROMPTS", tmp_path)
    (tmp_path / "lena_v1.md").write_text("An available version", encoding="utf-8")
    if data is not None:
        (tmp_path / "lena_v2.md").write_bytes(data)

    with pytest.raises(APIError) as error:
        voice._load_realtime_instructions("2")

    assert error.value.status_code == 503
    assert error.value.code == "REALTIME_PROMPT_NOT_CONFIGURED"

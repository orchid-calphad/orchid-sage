import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "protocols" / "tools"))
import public_sanitize as P  # noqa: E402


def sanitize(t):
    for rx, rep in P.RULES:
        t = rx.sub(rep, t)
    return t


def test_decision_numbers_become_placeholder():
    t = "rule (<decision>, <decision>; <decision>..<decision>) applies"
    assert sanitize(t) == "rule (<decision>, <decision>; <decision>..<decision>) applies"


def test_other_tokens_untouched():
    for t in ["3D-printed", "ND-123x", "D-12", "UD-2024", "D-1234", "BCC_A2"]:
        assert sanitize(t) == t

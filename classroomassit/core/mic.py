from __future__ import annotations

MIC_ENABLED: bool = True


def mic_off() -> None:
    global MIC_ENABLED
    MIC_ENABLED = False
    print("🎤 Microphone OFF")


def mic_on() -> None:
    global MIC_ENABLED
    MIC_ENABLED = True
    print("🎤 Microphone ON")


def is_mic_on() -> bool:
    return MIC_ENABLED


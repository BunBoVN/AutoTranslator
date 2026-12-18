# -*- coding: utf-8 -*-
"""
Architectural interface contracts (Protocols & TypedDicts) for AutoTranslator v2.0.0.

Exposes only public type boundaries between subsystems so reviewers can inspect
modular software design without revealing proprietary engine implementations.
"""

from __future__ import annotations

from typing import Any, Callable, Literal, Optional, Protocol, TypedDict

LanguageCode = Literal["auto", "vi", "en", "ja", "ko", "zh", "es"]
VoiceGender = Literal["nam", "nu", "auto"]
ContentContext = Literal["video", "game", "phim", "bai_giang", "tin_tuc"]


class SpeechSegment(TypedDict, total=False):
    """Normalized utterance payload emitted by speech or caption recognition."""

    id: int
    t0: float
    t1: float
    text: Optional[str]
    lang: str
    final: bool
    wav: Optional[bytes]
    conf: float
    gioi_tinh_goc: Optional[Literal["nam", "nu"]]
    la_ve_cuon_chieu: bool
    nguon_bat: Literal["asr", "phu_de_man_hinh"]
    da_la_tieng_viet: bool
    can_khoi_phuc_dau: bool


class TranslatedSegment(SpeechSegment, total=False):
    """Translated utterance ready for overlay rendering and voice synthesis."""

    vi: str
    ms: int
    nguon: Literal["text", "audio", "cache", "phu_de_vi"]


class VisualSpeechCue(TypedDict):
    """Lightweight CPU visual speech-timing signal emitted to assist segmentation."""

    co_khuon_mat: bool
    so_khuon_mat: int
    dang_cu_dong_moi: bool
    vua_khep_mieng: bool
    cuong_do_moi: float
    ts: float


class AudioCaptureEngine(Protocol):
    """Isolated system audio capture and incremental streaming recognition contract."""

    tam_dung_khi_dubber_noi: bool

    def start(self) -> None: ...
    def stop(self) -> None: ...
    def set_ngon_ngu(self, ma: str) -> None: ...
    def tam_dung(self, gia_tri: bool) -> None: ...
    def muc_am_luong(self) -> float: ...
    def cap_nhat_tin_hieu_moi(self, trang_thai: VisualSpeechCue) -> None: ...
    def liet_ke_thiet_bi(self) -> list[str]: ...
    def thong_ke(self) -> dict[str, Any]: ...


class VisualSubtitleAndCueSensor(Protocol):
    """Unified screen scanner for on-screen captions and visual speech cues."""

    def start(self) -> None: ...
    def stop(self) -> None: ...
    def tam_dung(self, gia_tri: bool) -> None: ...
    def thong_ke(self) -> dict[str, Any]: ...


class StreamingTranslationRouter(Protocol):
    """Rate-limited, context-aware translation and batching router contract."""

    def dich(self, doan: SpeechSegment) -> Optional[TranslatedSegment]: ...
    def dich_lo(self, danh_sach: list[SpeechSegment]) -> list[Optional[TranslatedSegment]]: ...
    def dat_ngu_canh(self, ten: ContentContext) -> None: ...
    def reset(self) -> None: ...
    def thong_ke(self) -> dict[str, Any]: ...


class MultiTierVoiceDubber(Protocol):
    """Multi-tier online/offline Vietnamese voice synthesizer with smart audio ducking."""

    def phat(self, doan_da_dich: TranslatedSegment) -> None: ...
    def dung(self) -> None: ...
    def dat_giong(self, giong: VoiceGender) -> None: ...
    def dat_giam_am_goc(self, muc: float) -> None: ...
    def dang_noi(self) -> bool: ...
    def do_tre_hang_doi(self) -> float: ...
    def dong(self) -> None: ...
    def thong_ke(self) -> dict[str, Any]: ...


class PipelineCallbacks(TypedDict, total=False):
    """Thread-safe event callbacks delivered from the audio pipeline to the desktop UI."""

    on_phu_de: Callable[[TranslatedSegment], None]
    on_trang_thai: Callable[[dict[str, Any]], None]
    get_rects_loai_tru: Callable[[], list[tuple[int, int, int, int]]]

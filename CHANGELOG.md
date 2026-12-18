# Changelog

Major product milestones for **AutoTranslator**.

## v2.0.0 — Desktop Suite, Incremental Dubbing & Multilingual UI
- Launched standalone Windows desktop application with custom dark-dusk launcher, Desktop shortcut integration, native Taskbar icon handling, system tray docking, and single-instance wakeup.
- Added instant 4-language UI switching (**Tiếng Việt**, **English**, **中文**, **日本語**) across 200 strings.
- Added local SQLite accounts (`PBKDF2-HMAC-SHA256`), Guest mode, usage statistics, and SHA-256 verified Semver update checker.
- Added incremental streaming dubbing, on-screen caption priority scanning with cross-source deduplication, and lightweight CPU visual speech-cue support.

## v1.5.0 — Real-Time Audio Subtitles, Offline Vietnamese Voice & Rate-Limit Resilience
- Introduced isolated real-time system audio capture (0 feedback loops over 10-minute continuous speaker tests).
- Added automatic multi-language speech recognition and context-aware dialogue translation with adaptive throttling (`0/394` HTTP 429 in 20-minute soak tests).
- Built multi-tier Vietnamese dubbing with 100% offline fallback, male/female/auto voice matching, and crash-safe per-app audio ducking.

## v1.0.0 — Real-Time Manga & Comic Translator
- Built multi-language comic bubble detection, clean artwork-preserving text removal, and contour-aware Vietnamese typesetting (`46/46` auto-language accuracy).
- Added multi-model translation routing and local caching (`3.10s` cold / `0.67s` warm revisit).

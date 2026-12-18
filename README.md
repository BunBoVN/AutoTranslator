<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/logo_banner_dark.png">
  <source media="(prefers-color-scheme: light)" srcset="assets/logo_banner_light.png">
  <img alt="AutoTranslator — Game · Video · Voice" src="assets/logo_banner_dark.png" width="520">
</picture>

### Real-Time Desktop Translator & Voice Dubbing Suite for Manga, Videos & Games

**Language / Ngôn ngữ:** **🇺🇸 English** · [🇻🇳 Tiếng Việt](README.vi.md)

[![Platform](https://img.shields.io/badge/Platform-Windows%2010%2F11-0078D6?style=flat-square&logo=windows)](https://github.com/BunBoVN/AutoTranslator)
[![Version](https://img.shields.io/badge/Version-v2.0.0-FF4D8D?style=flat-square)](CHANGELOG.md)
[![Python](https://img.shields.io/badge/Python-3.14-3776AB?style=flat-square&logo=python&logoColor=white)](docs/ARCHITECTURE.md)
[![UI](https://img.shields.io/badge/UI-PyQt6%20%284%20Languages%29-1BD5FF?style=flat-square)](#screenshots)
[![AI](https://img.shields.io/badge/AI-On--Device%20ONNX%20%2B%20LLM-FF9E44?style=flat-square)](docs/ARCHITECTURE.md)
[![Source](https://img.shields.io/badge/Source%20Code-Private%20%28Commercial%20Prep%29-181E31?style=flat-square)](#source-code-availability)

*Translate comics cleanly inside speech bubbles, generate real-time bilingual subtitles, and live-dub videos & voiced games into Vietnamese — optimized for consumer CPUs with zero game-process hooking.*

</div>

---

## Overview

**AutoTranslator** is a Windows desktop application built to remove language barriers while reading comics, watching international videos, or playing voiced games. Engineered for **low latency on standard laptop CPUs (no dedicated GPU required)** and **anti-cheat safety** (non-invasive system capture + transparent overlay), it unifies three real-time AI workflows inside one lightweight desktop app.

> **Tiếng Việt:** **AutoTranslator** là ứng dụng desktop Windows hợp nhất 3 tính năng dịch thuật thời gian thực trong một giao diện duy nhất: **Dịch Truyện Tranh**, **Phụ Đề Video & Game** và **Lồng Tiếng Việt Trực Tiếp** — tối ưu chạy nhẹ trên CPU phổ thông, không can thiệp tiến trình game. *(Xem đầy đủ tại [README.vi.md](README.vi.md))*

---

## Key Features

### 1. Manga & Comic Translator
- **Automatic Language & Layout Detection:** Automatically identifies source languages (**100% accuracy across 46/46 test pages** — JP Raw & EN), handles double-page spreads, and preserves natural manga reading order.
- **Clean Text Removal & Bubble-Aware Typesetting:** Removes original dialogue cleanly without artifacts while preserving artwork, thin panel borders, and sound effects, then wraps Vietnamese translations dynamically inside each bubble with zero overflow.
- **Smart Local Caching:** Revisiting previously translated pages completes in **`~0.67s`**.

### 2. Real-Time Subtitles & Live Vietnamese Dubbing (Videos & Games)
- **Zero Feedback Loop Audio Capture:** Captures system/game audio while isolating the app's own dubbed output — verified **0 audio feedback loops across continuous 10-minute stress tests**.
- **Low-Latency Hybrid Recognition:**
  - Prioritizes existing on-screen captions when available (bypassing AI translation completely when captions are already Vietnamese for instant voicing) with automatic cross-source deduplication.
  - Streams continuous spoken dialogue incrementally without waiting for long sentences to finish, assisted by lightweight CPU visual speech cues (`~2–3 ms/frame`).
- **Resilient Multi-Tier Dubbing & Smart Audio Ducking:**
  - Seamless failover between online neural voices and a **100% offline Vietnamese TTS fallback**, ensuring continuous voice playback even under API rate limits or network drops.
  - Supports **Male (`~135 Hz`)**, **Female (`~212–233 Hz`)**, and **Automatic speaker-gender matching**.
  - Smoothly lowers only the active video/game volume while speaking and reliably restores original volume on stop, exit, or crash recovery.

### 3. Complete Desktop Application (`v2.0.0`)
- **Modern, Minimalist Desktop UI:** Custom dark-dusk desktop launcher with 4 clean sections (`Home · Settings · Account · Updates`), 3 one-click launch cards, system tray docking, single-instance wakeup, and a click-through floating control bar.
- **4-Language Live UI (`VI / EN / ZH / JA`):** 200 localized UI strings with instant hot-switching without restarting.
- **Local Accounts & Auto-Updater:** Salted `PBKDF2-HMAC-SHA256` (200,000 iterations) SQLite authentication with Guest mode, per-user usage statistics, Semver update checker, and SHA-256 package verification.

---

## High-Level Architecture

```mermaid
flowchart LR
    subgraph Input["Non-Invasive Capture Layer"]
        A1["Screen Capture"]
        A2["Isolated System Audio Capture"]
        A3["Visual Caption & Cue Sensor"]
    end

    subgraph Core["Hybrid AI Engine (CPU + Cloud)"]
        B1["Comic Vision & Typesetting Engine"]
        B2["Streaming Speech Recognition"]
        B3["Context-Aware Translation Router"]
    end

    subgraph Output["Desktop Overlay & Voice Output"]
        C1["PyQt6 Transparent Overlay"]
        C2["Multi-Tier Vietnamese Voice Dubber"]
        C3["Per-App Smart Audio Ducking"]
    end

    A1 --> B1 --> C1
    A1 --> A3 --> B3
    A3 -. "Timing Cues" .-> B2
    A2 --> B2 --> B3
    B3 --> C1
    B3 --> C2 --> C3
```

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for a concise engineering overview.

---

## Verified Benchmarks

Measured on consumer laptop hardware (**Intel Core i7-1355U, 12 threads, CPU-only, Windows 11, Python 3.14**) on real-world test suites (46 manga pages, 60s–20min continuous real YouTube vlogs & game voice acting with empty caches):

| Module & Metric | Measured Result | Notes |
| :--- | :---: | :--- |
| **Manga Auto-Language Detection** | **46 / 46 (100%)** | JP Raw & EN chapters |
| **Manga Cold / Warm Page Translation** | **3.10s** / **0.67s** | JP Raw average; instant local cache revisit |
| **Audio Anti-Loopback Stress Test** | **0 loops / 10.1 min** | Real speakers, continuous live dubbing |
| **Rate-Limit Resilience (20-min soak)** | **0 / 394 HTTP 429** | Adaptive throttling; 0 dropped sentences |
| **TTS Continuity Under Forced 429 / Offline** | **100 / 100 voiced** | Automatic failover to offline Vietnamese TTS |
| **Speaking Rate & Voice Pitch (`F0`)** | **5.1 syl/s** · **135 Hz (M) / 212–233 Hz (F)** | Natural pacing, `0` clipping, `0` overlap |
| **Visual Speech-Cue Overhead** | **2.2–3.0 ms/frame** | `0/361` false positives on masked game scenes |
| **Desktop App Automated QA Suite** | **32 / 32 PASS** | 4-language UI check, PBKDF2 auth, updater, 0 leaks |

---

## Screenshots

### Desktop Launcher — Multilingual (`VI` · `EN` · `ZH` · `JA`)
| English (`EN`) | Tiếng Việt (`VI`) |
| :---: | :---: |
| ![Home EN](assets/preview_home_en.png) | ![Home VI](assets/preview_home_vi.png) |

| 日本語 (`JA`) | 中文 (`ZH`) |
| :---: | :---: |
| ![Home JA](assets/preview_home_ja.png) | ![Home ZH](assets/preview_home_zh.png) |

### Settings & Minimalist Floating Bar
| Clean Settings Panel | Floating Control Bar (4 Languages) |
| :---: | :---: |
| ![Settings VI](assets/preview_settings_vi.png) | ![Floating Bar](assets/preview_floating_bar.png) |

---

## Tech Stack

- **Language & Desktop UI:** Python 3.14, PyQt6 (custom painting, click-through overlays, system tray, single-instance IPC)
- **On-Device AI & Vision:** ONNX Runtime (INT8 quantized models), OpenCV, Computer Vision & OCR
- **Audio & Speech:** Windows Audio Session & Loopback APIs, Streaming Speech Recognition, Offline & Online Vietnamese TTS
- **Translation & Storage:** LLM REST APIs (adaptive rate-limiting & failover), SQLite (`PBKDF2-HMAC-SHA256`), atomic JSON/LRU caching

---

## Public Code Samples

Selected non-proprietary infrastructure modules and interface contracts are published here so engineers and recruiters can review code style, security practices, and modular structure:

| File | Responsibility | Highlights |
| :--- | :--- | :--- |
| [public_modules/contracts.py](public_modules/contracts.py) | Subsystem Interfaces | `typing.Protocol` & `TypedDict` boundaries across Capture, ASR, Visual Sensor, Router, and Dubber |
| [public_modules/tai_khoan.py](public_modules/tai_khoan.py) | Local Accounts & Auth | SQLite store, `PBKDF2-HMAC-SHA256` (200k iterations + 16B salt), Guest mode, usage stats |
| [public_modules/cap_nhat.py](public_modules/cap_nhat.py) | Auto-Updater | Semver comparison, GitHub Releases API, ZIP SHA-256 verification & config preservation |
| [public_modules/i18n.py](public_modules/i18n.py) | 4-Language Localization | 200 keys × 4 languages (`VI/EN/ZH/JA`), live observer updates, atomic config writes |
| [public_modules/tao_shortcut.py](public_modules/tao_shortcut.py) | Windows Desktop Integration | Win32 `SHGetFolderPathW` Unicode Desktop resolution + COM shortcut & icon cache refresh |
| [cau_hinh_ai.example.json](cau_hinh_ai.example.json) | Configuration Schema | Clean JSON schema template (zero secrets) |

## Source Code Availability

> **Note for Recruiters & Reviewers:**
> The core AI engines and desktop interface of **AutoTranslator** are maintained in a **private repository** during pre-release development.
> A **live demo, detailed architecture walkthrough, and code review** are happily available upon request during interviews — feel free to reach out via GitHub ([@BunBoVN](https://github.com/BunBoVN)) or email listed on my profile.

---

<div align="center">
  Built with passion by <a href="https://github.com/BunBoVN"><strong>BunBo (BunBoVN)</strong></a>
</div>

# AutoTranslator — Engineering & Architecture Overview

This document outlines the high-level engineering principles and modular boundaries of **AutoTranslator v2.0.0**. Detailed model selections, inference tuning parameters, and proprietary algorithms remain private during pre-release development and can be walked through directly during technical interviews.

---

## 1. Core Engineering Principles

1. **CPU-First Performance:** Designed to run quantized on-device neural inference alongside 1080p60 videos and modern games on standard laptop CPUs without requiring a discrete GPU.
2. **Anti-Cheat Safety by Design:** Zero DLL injection, zero graphics hooking, and zero process-memory access. All inputs rely strictly on standard OS screen and audio capture APIs, while outputs render on a transparent click-through overlay.
3. **Graceful Degradation:** Network outages, upstream API rate limits (`HTTP 429`), or transient service errors never crash the app or silence voice output — every stage falls back cleanly across multi-tier local/cloud pathways.
4. **Strict Separation of Concerns:** All subsystems communicate through typed Python `Protocol` and `TypedDict` boundaries (see [public_modules/contracts.py](../public_modules/contracts.py)), keeping UI, capture, translation, and audio synthesis independently testable.

---

## 2. Subsystem Responsibilities

- **Comic & Manga Pipeline:** Detects speech bubbles and free text across multiple source scripts, preserves panel borders and background artwork during text erasure, fits localized text dynamically inside bubble geometry without overflow, and accelerates page revisits via local perceptual caching.
- **Real-Time Audio & Visual Pipeline:** Isolates system/game audio from self-generated dubbed speech to prevent feedback loops, combines on-screen caption priority scanning with incremental streaming recognition, and incorporates lightweight CPU visual speech-timing cues.
- **Context-Aware Translation Layer:** Maintains sliding dialogue context for natural tone across genres (vlogs, games, films), manages upstream quotas via adaptive throttling and short-clause batching, and automatically falls back when cloud limits are reached.
- **Voice Synthesis & Audio Mixing Layer:** Orchestrates online and fully offline Vietnamese speech synthesis with consistent male, female, and auto speaker-matched voices, paired with crash-safe per-application volume ducking.
- **Desktop Application Shell:** Provides a 4-language (`VI/EN/ZH/JA`) PyQt6 desktop launcher, local `PBKDF2-HMAC-SHA256` SQLite accounts, single-instance IPC wakeup, system tray controls, and a SHA-256 verified Semver updater.

---

## 3. Quality Assurance & Verification

Every release passes automated verification suites covering:
- **End-to-End Comic Accuracy:** Multi-series JP/EN visual render inspection and auto-language validation (`46/46` pages).
- **Extended Continuous Soak Testing:** 20-minute empty-cache real video & game stress runs validating latency, `0` rate-limit failures, speaking pace, voice pitch (`F0`), CPU utilization, and memory stability.
- **Fault Injection:** Simulated network disconnects, forced upstream `HTTP 429`, invalid credentials, and unexpected process termination recovery.
- **Desktop & Security Audits:** Automated 16-screen multilingual UI layout checks (`32/32` pass) and full secret/credential leak scanning.

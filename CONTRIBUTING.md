# Contributing to RegionSync

Thank you for your interest in contributing to **RegionSync**!

## Development Setup

1. Fork and clone the repository:
   ```bash
   git clone https://github.com/MahdiHpg/RegionSync-tool.git
   cd RegionSync
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run unit tests before opening a pull request:
   ```bash
   python -m unittest discover -s tests -v
   ```

## Guidelines

- Keep UI components modular (`ui/`) and system logic cleanly separated (`core/`).
- If adding new UI strings, update **both** `"fa"` and `"en"` tables in `core/i18n.py` (our unit tests enforce key parity).
- Never add telemetry or third-party tracking.
- Ensure all system-level changes remain reversible and safe.

---
Maintained by **Mahdi Heydarpour** ([mahdi-hp.ir](https://mahdi-hp.ir/)).


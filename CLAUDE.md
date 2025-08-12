# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Chinese subtitle downloader for media files - an automated system that scans media collections, searches multiple subtitle websites, and downloads matching subtitle files. The project follows a **learning-oriented, incremental development approach** where features are implemented one small piece at a time to facilitate understanding.

## Architecture Vision

### Tech Stack

- **Backend**: FastAPI + SQLAlchemy + SQLite + Scrapy/Playwright
- **Frontend**: Svelte 5 + DaisyUI + TailwindCSS + Vite  
- **Deployment**: Docker containerization

### System Architecture (5-Layer)

```
┌─────────────────────┐
│   Web UI (Svelte)   │  ← User interface
├─────────────────────┤
│   API Layer         │  ← FastAPI RESTful API
├─────────────────────┤
│   Business Logic    │  ← Core business services
├─────────────────────┤
│   Crawler Engine    │  ← Scrapy/Playwright crawlers
├─────────────────────┤
│   Data Layer        │  ← SQLite + SQLAlchemy
└─────────────────────┘
```

### Development environment

- python 3.11
- .venv virtual environment
- uv for package managment
- neovim

### Core Modules

1. **Media Scanner**: Scans and parses media files using 'xml.etree.ElementTree'
2. **Subtitle Downloader**: Multi-site subtitle search and download supporting:
   - 射手网 (SubHD)
   - 字幕库 (Zimuku)  (most used)
   - 人人影视 (YYeTs)
   - OpenSubtitles
3. **Crawler Engine**: Automated web crawling with captcha handling and browser automation

## Development Philosophy

**Critical**: This is a learning project. When implementing features:

- Implement only 1-2 small functional pieces at a time
- Avoid generating entire modules in one go
- Focus on incremental, understandable progress
- Discuss implementation approach before coding large features

## Current State

The project has implemented core foundational modules with comprehensive testing:

### ✅ Completed Components

**Core Data Models** (`src/subtitle_finder/models/`):

- `media_info.py` - Media metadata models (Movie, TVShow, Episode, Actor info)
- Modern Python typing (using built-in `dict`, `list` vs deprecated `typing.Dict`, `typing.List`)

**NFO Parser** (`src/subtitle_finder/core/`):

- `nfo_parser.py` - XML-based NFO file parsing for Emby metadata
- Supports movie, tvshow, and episode formats
- Safe parsing with comprehensive error handling

**File Scanner** (`src/subtitle_finder/utils/`):

- `file_scanner.py` - Media file and NFO file discovery system
- Recursive directory scanning with configurable depth
- Media-NFO file pairing logic
- Directory statistics and coverage reporting

**Testing Infrastructure**:

- `tests/test_file_scanner.py` - Comprehensive test suite using pytest fixtures
- `tests/test_nfo_parser.py` - NFO parsing validation tests
- Modern pytest-style testing with fixtures and parametrization
- Full test coverage for core components

**Development Setup**:

- `pyproject.toml` - Modern Python project configuration
- Development dependencies: pytest, black, ruff
- Code quality tools configured and working
- Python 3.10+ compatibility with modern typing

### 🔄 Next Phase Priorities

The MVP will continue with:

- FastAPI web framework setup
- Basic web crawling capabilities (Scrapy/Playwright)
- Database layer (SQLAlchemy + SQLite)
- REST API endpoints
- Basic frontend interface (Svelte)

## Testing Guidelines

**Default Testing Protocol**: All code changes must be validated using the existing testing infrastructure.

### Test Execution Rules

1. **Virtual Environment**: Always use the existing `.venv` virtual environment for testing
2. **Default Test Command**: `source .venv/bin/activate && python -m pytest [test_file] -v`
3. **Test Before Commit**: Run relevant tests after any code modifications
4. **Coverage Requirement**: Maintain existing test coverage levels
5. **Test-Driven Approach**: Write or update tests alongside new features

### Test Structure

- Use pytest fixtures for setup and teardown
- Follow existing naming conventions (`test_*.py`)
- Include both positive and negative test cases
- Test edge cases and error conditions

## Code Quality Standards

**Code Formatting & Linting**: Follow PEP 8 standards with Ruff and Black as configured in `pyproject.toml`.

### Development Best Practices

1. **Code Formatting**: Use Black with 88-character line length
2. **Linting**: Use Ruff for code quality checks with configured rules:
   - pycodestyle (E/W) - Style and whitespace errors/warnings
   - pyflakes (F) - Logical errors and unused imports
   - isort (I) - Import sorting and organization
   - flake8-bugbear (B) - Bug-prone code patterns
   - flake8-comprehensions (C4) - List/dict comprehension improvements
   - pyupgrade (UP) - Modern Python syntax upgrades
3. **Type Hints**: Use modern Python typing (built-in `dict`, `list` vs deprecated `typing.Dict`, `typing.List`)
4. **Import Organization**: Follow isort standards for clean import structure

### Quality Assurance Commands

Always run in virtual environment:
```bash
source .venv/bin/activate

# Format code
black .

# Check code quality
ruff check .

# Auto-fix fixable issues
ruff check . --fix

# Run tests with formatting check
pytest && black --check . && ruff check .
```

### Compliance Requirements

- All code must pass Ruff linting without warnings
- Follow Black formatting standards (88-char line length)
- Maintain consistent code style across the project
- Use descriptive variable names and Chinese docstrings for domain-specific functions
- Run quality checks before commits

## Key Considerations

- Project uses Chinese language extensively in documentation and interface
- Targets Chinese subtitle websites with specific parsing requirements  
- Designed for Docker deployment environment
- Emphasizes educational value over rapid development

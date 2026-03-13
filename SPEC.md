# SPEC.md - Capital API Python Server

## Project Goal
Create a Python-based server that wraps the Capital API (群益證券API) to allow remote or programmatic access to stock/futures login, quoting, and ordering functionality. This follows the official Capital Python samples.

## Tech Stack
- **Language**: Python 3.8+
- **Framework**: FastAPI (Proposed for modern, async-capable API)
- **API Wrapper**: `comtypes` or `ctypes` (following `CapitalAPI_2.13.57_PythonExample`)
- **Dependencies**: 
  - `fastapi`, `uvicorn` (Server)
  - `comtypes` (COM interaction)
  - `pydantic` (Data validation)
- **OS Requirement**: Windows (required by `SKCOM.dll`)

## Architecture
- **API Layer**: FastAPI endpoints for Login, Quote, Order, and Account Information.
- **Service Layer**: A singleton or persistent manager class that handles the connection to `SKCOM.dll`.
- **Event Handling**: Mapping Capital API events (callbacks) to server states or webhooks.
- **Data Flow**: CLIENT -> HTTP REQUEST -> FASTAPI -> CAPITAL API (DLL) -> EXCHANGE.

## Current State
- Research stage completed. Observed `comtypes` usage in `LoginForm.py` and `ctypes` usage in `SKDLLPython.py`.
- Identified necessary DLLs in `SKDLLPythonTester/libs`.
- Initial FastAPI and wrapper structure implemented for Login.
- Planning Quote functionality based on user request.

## Feature Loop
- [x] Initialize FastAPI server structure.
- [x] Implement headless Login logic.
- [ ] Implement Quote subscription logic.
- [x] Implement Order submission logic.
- [ ] Add error handling and return code mapping.

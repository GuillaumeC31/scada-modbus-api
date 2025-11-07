# Copilot Instructions - SCADA Modbus API

## Architecture Overview
This is a **single-file FastAPI application** (`modbus_api.py`) providing SCADA Modbus communication services. It supports both **Modbus TCP** (standard port 502) and **RTU-over-TCP** (Waveshare devices on port 4196) using pymodbus 3.x.

## Core Components
- **FastAPI app**: SCADA Modbus API v1.3.2 with async endpoints
- **Transport modes**: `"tcp"` (standard Modbus TCP) vs `"rtu_over_tcp"` (RTU frames over TCP)
- **Three main endpoints**: `/scan`, `/dio`, `/tcp-check` plus `/health`

## Key Patterns & Conventions

### Transport Handling
- Use `make_client()` function to create properly configured `AsyncModbusTcpClient`
- **TCP mode**: `framer=None` (default Modbus TCP)
- **RTU-over-TCP mode**: `framer=FramerType.RTU` for Waveshare devices
- Always specify timeout in milliseconds, converted to seconds internally

### Device Detection Strategy
1. **MEI (Modbus Encapsulated Interface)**: Try `read_device_information()` first
2. **Fallback probing**: Test holding registers `[0, 1, 100]` and input registers `[0, 1]`
3. **Graceful degradation**: Return detection info even without vendor details

### Error Handling Pattern
- **Structured error strings**: `f"{category}:{exception_class}:{message}"`
- **Examples**: `"modbus:IllegalAddress"`, `"connect_failed:192.168.1.100:502:tcp"`
- **Always close clients** in `finally` blocks with exception suppression

### Timing & Performance
- **Per-unit timeout**: Default 700ms for individual device queries
- **Inter-scan pause**: Default 80ms between unit scans to avoid overwhelming devices
- **Batch processing**: Scan multiple IPs sequentially, not in parallel

## Development Workflow

### Environment Setup
```powershell
# Virtual environment is already configured at .venv/
D:/20_PC_SUPERVISION/modbus-api/.venv/Scripts/python.exe -m pip install fastapi pymodbus uvicorn
```

### Running the API
```powershell
D:/20_PC_SUPERVISION/modbus-api/.venv/Scripts/python.exe -m uvicorn modbus_api:app --reload --host 0.0.0.0 --port 8000
```

### Testing Endpoints
- **Health check**: `GET /health`
- **Network connectivity**: `POST /tcp-check` with `{"ip": "192.168.1.100", "port": 502}`
- **Device scanning**: `POST /scan` with list of IPs and scan parameters
- **Digital I/O reading**: `POST /dio` for discrete inputs and coils

## SCADA Infrastructure
This API serves a specific SCADA network with Waveshare RS485-to-Ethernet converters:

### Waveshare Network Topology
- **192.168.1.200**: RS232/485/422 TO ETH (B) - Port 4196
- **192.168.1.201-204**: 4CH-RS485 to ETH (B) channels 1-4 - Port 4196  
- **192.168.1.205**: 8 I/O Module - Port 4196
- **All devices**: Modbus TCP-to-RTU conversion
- **Target system**: Symfony 7.3 web interface

### Modbus-Specific Considerations
- **Unit addressing**: Scan units 1-10 per converter (industrial devices)
- **Timeouts**: Use 1000ms+ for industrial networks with RS485 delays
- **Register probing**: Test [0, 1, 100, 1000] for HR, [0, 1, 30000] for IR
- **MEI support**: Many industrial devices support device identification

### Production Examples
```json
// Scan all Waveshare converters
{
  "ips": ["192.168.1.200", "192.168.1.201", "192.168.1.202", "192.168.1.203", "192.168.1.204", "192.168.1.205"],
  "port": 4196, 
  "transport": "rtu_over_tcp",
  "per_unit_timeout_ms": 1000,
  "pause_ms": 100
}

// Read I/O module
{"ip": "192.168.1.205", "port": 4196, "transport": "rtu_over_tcp", "unit": 1, "di_count": 8, "coil_count": 8}
```

## Dependencies
- **FastAPI + Pydantic**: API framework with automatic validation
- **pymodbus 3.x**: Async Modbus client library
- **Python 3.13+**: Uses modern typing with `Literal` for transport modes
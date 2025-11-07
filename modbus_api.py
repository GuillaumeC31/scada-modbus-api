# modbus_api.py — FastAPI + pymodbus 3.x
# Supporte: Modbus TCP (port 4196) et RTU-over-TCP (Waveshare, port 4196)
import asyncio
import time
from typing import Any, Dict, List, Optional, Literal

from fastapi import FastAPI
from pydantic import BaseModel
from pymodbus.client import AsyncModbusTcpClient
from pymodbus.exceptions import ModbusException
from pymodbus.framer import FramerType  # 3.x

app = FastAPI(title="SCADA Modbus API", version="1.3.2")

Transport = Literal["tcp", "rtu_over_tcp"]

# ----------------------------- Schemas -----------------------------
class ScanRequest(BaseModel):
    ips: List[str]
    unit_start: int = 1
    unit_end: int = 32
    port: int = 502
    transport: Transport = "tcp"
    per_unit_timeout_ms: int = 700
    pause_ms: int = 80
    try_mei: bool = True
    try_hr: List[int] = [0, 1, 100]
    try_ir: List[int] = [0, 1]

class ScanResult(BaseModel):
    ip: str
    unit: int
    vendor: Optional[str] = None
    product: Optional[str] = None
    revision: Optional[str] = None
    detected: bool = False
    notes: Optional[str] = None
    error: Optional[str] = None

class ScanResponse(BaseModel):
    devices: List[ScanResult]
    elapsed_s: float

class DioRequest(BaseModel):
    ip: str
    port: int = 502
    unit: int = 1
    di_count: int = 8
    coil_count: int = 8
    timeout_ms: int = 700
    transport: Transport = "tcp"

class TcpCheckRequest(BaseModel):
    ip: str
    port: int

class ReadRequest(BaseModel):
    ip: str
    port: int = 502
    unit: int = 1
    register_type: str = "hr"  # hr, ir, co, cr
    address: int
    count: int = 1
    timeout_ms: int = 1000
    transport: Transport = "tcp"

class WriteRequest(BaseModel):
    ip: str
    port: int = 502
    unit: int = 1
    register_type: str = "hr"  # hr, co
    address: int
    values: List[int]
    timeout_ms: int = 1000
    transport: Transport = "tcp"

# --------------------------- Utils ---------------------------
async def _sleep_ms(ms: int) -> None:
    await asyncio.sleep(max(ms, 0) / 1000.0)

def make_client(ip: str, port: int, transport: Transport, timeout_ms: int) -> AsyncModbusTcpClient:
    # tcp = Modbus TCP ; rtu_over_tcp = trames RTU encapsulées TCP (Waveshare 4196)
    framer = FramerType.SOCKET if transport == "tcp" else FramerType.RTU
    return AsyncModbusTcpClient(host=ip, port=port, timeout=timeout_ms / 1000.0, framer=framer)

async def mei_device_id(client: AsyncModbusTcpClient, unit: int) -> Optional[Dict[str, str]]:
    try:
        rr = await client.read_device_information(slave=unit, read_code=0x03)  # Regular ID
        if rr.isError():
            return None
        data = {k.decode(errors="ignore"): v.decode(errors="ignore") for k, v in rr.information.items()}
        return {
            "vendor": data.get("VendorName"),
            "product": data.get("ProductName") or data.get("ProductCode"),
            "revision": data.get("MajorMinorRevision") or data.get("Revision"),
        }
    except Exception:
        return None

async def try_simple_reads(client: AsyncModbusTcpClient, unit: int, hrs: List[int], irs: List[int]) -> bool:
    for a in hrs:
        try:
            rr = await client.read_holding_registers(a, 1, slave=unit)
            if hasattr(rr, "registers"):
                return True
        except Exception:
            pass
    for a in irs:
        try:
            rr = await client.read_input_registers(a, 1, slave=unit)
            if hasattr(rr, "registers"):
                return True
        except Exception:
            pass
    return False

async def scan_ip(ip: str, cfg: ScanRequest) -> List[ScanResult]:
    out: List[ScanResult] = []
    client = make_client(ip, cfg.port, cfg.transport, cfg.per_unit_timeout_ms)
    try:
        if not await client.connect():
            out.append(ScanResult(ip=ip, unit=0, error=f"connect_failed:{ip}:{cfg.port}:{cfg.transport}"))
            return out
        for unit in range(cfg.unit_start, cfg.unit_end + 1):
            res = ScanResult(ip=ip, unit=unit)
            try:
                di = await mei_device_id(client, unit) if cfg.try_mei else None
                if di:
                    res.detected = True
                    res.vendor, res.product, res.revision = di["vendor"], di["product"], di["revision"]
                    res.notes = "MEI"
                    out.append(res)
                elif await try_simple_reads(client, unit, cfg.try_hr, cfg.try_ir):
                    res.detected = True
                    res.notes = "Probed HR/IR"
                    out.append(res)
            except ModbusException as e:
                res.error = f"modbus:{e}"
                out.append(res)
            except Exception as e:
                res.error = f"ex:{e.__class__.__name__}:{e}"
                out.append(res)
            finally:
                await _sleep_ms(cfg.pause_ms)
    except Exception as e:
        out.append(ScanResult(ip=ip, unit=0, error=f"ip_ex:{e.__class__.__name__}:{e}"))
    finally:
        try:
            await client.close()
        except Exception:
            pass
    return out

# ------------------------------ Routes -----------------------------
@app.get("/health")
async def health():
    return {"ok": True, "version": app.version}

@app.post("/read")
async def read_registers(req: ReadRequest):
    client = make_client(req.ip, req.port, req.transport, req.timeout_ms)
    try:
        if not await client.connect():
            return {"ok": False, "error": f"connect_failed:{req.ip}:{req.port}:{req.transport}"}
        
        try:
            if req.register_type.lower() == "hr":
                result = await client.read_holding_registers(req.address, req.count, slave=req.unit)
                values = list(result.registers) if hasattr(result, "registers") else None
            elif req.register_type.lower() == "ir":
                result = await client.read_input_registers(req.address, req.count, slave=req.unit)
                values = list(result.registers) if hasattr(result, "registers") else None
            elif req.register_type.lower() == "co":
                result = await client.read_coils(req.address, req.count, slave=req.unit)
                values = list(result.bits[:req.count]) if hasattr(result, "bits") else None
            elif req.register_type.lower() == "cr":
                result = await client.read_discrete_inputs(req.address, req.count, slave=req.unit)
                values = list(result.bits[:req.count]) if hasattr(result, "bits") else None
            else:
                return {"ok": False, "error": f"invalid_register_type:{req.register_type}"}
            
            return {
                "ok": True,
                "values": values,
                "address": req.address,
                "count": req.count,
                "register_type": req.register_type
            }
            
        except Exception as e:
            return {"ok": False, "error": f"read_ex:{e.__class__.__name__}:{e}"}
    except Exception as e:
        return {"ok": False, "error": f"connect_ex:{e.__class__.__name__}:{e}"}
    finally:
        try:
            await client.close()
        except Exception:
            pass

@app.post("/write")
async def write_registers(req: WriteRequest):
    client = make_client(req.ip, req.port, req.transport, req.timeout_ms)
    try:
        if not await client.connect():
            return {"ok": False, "error": f"connect_failed:{req.ip}:{req.port}:{req.transport}"}
        
        try:
            if req.register_type.lower() == "hr":
                if len(req.values) == 1:
                    result = await client.write_register(req.address, req.values[0], slave=req.unit)
                else:
                    result = await client.write_registers(req.address, req.values, slave=req.unit)
            elif req.register_type.lower() == "co":
                if len(req.values) == 1:
                    result = await client.write_coil(req.address, bool(req.values[0]), slave=req.unit)
                else:
                    result = await client.write_coils(req.address, [bool(v) for v in req.values], slave=req.unit)
            else:
                return {"ok": False, "error": f"invalid_register_type_for_write:{req.register_type}"}
            
            if hasattr(result, 'isError') and result.isError():
                return {"ok": False, "error": f"write_failed:{result}"}
            
            return {
                "ok": True,
                "address": req.address,
                "values": req.values,
                "register_type": req.register_type
            }
            
        except Exception as e:
            return {"ok": False, "error": f"write_ex:{e.__class__.__name__}:{e}"}
    except Exception as e:
        return {"ok": False, "error": f"connect_ex:{e.__class__.__name__}:{e}"}
    finally:
        try:
            await client.close()
        except Exception:
            pass

@app.post("/tcp-check")
async def tcp_check(req: TcpCheckRequest):
    try:
        reader, writer = await asyncio.wait_for(asyncio.open_connection(req.ip, req.port), timeout=1.0)
        writer.close()
        try:
            await writer.wait_closed()
        except Exception:
            pass
        return {"ok": True}
    except Exception as e:
        return {"ok": False, "error": repr(e)}

@app.post("/scan", response_model=ScanResponse)
async def scan(req: ScanRequest):
    t0 = time.time()
    devices: List[ScanResult] = []
    try:
        for ip in req.ips:
            devices.extend(await scan_ip(ip, req))
    except Exception as e:
        devices.append(ScanResult(ip="batch", unit=0, error=f"scan_ex:{e.__class__.__name__}:{e}"))
    return ScanResponse(devices=devices, elapsed_s=round(time.time() - t0, 3))

@app.post("/dio")
async def dio(req: DioRequest):
    client = make_client(req.ip, req.port, req.transport, req.timeout_ms)
    try:
        if not await client.connect():
            return {"ok": False, "error": f"connect_failed:{req.ip}:{req.port}:{req.transport}"}
        try:
            di = await client.read_discrete_inputs(0, req.di_count, slave=req.unit)
            co = await client.read_coils(0, req.coil_count, slave=req.unit)
            di_vals = list(di.bits[:req.di_count]) if hasattr(di, "bits") else None
            co_vals = list(co.bits[:req.coil_count]) if hasattr(co, "bits") else None
            return {
                "ok": True,
                "ip": req.ip,
                "unit": req.unit,
                "transport": req.transport,
                "port": req.port,
                "di": di_vals,
                "coils": co_vals,
            }
        except Exception as e:
            return {"ok": False, "error": f"dio_ex:{e.__class__.__name__}:{e}"}
    except Exception as e:
        return {"ok": False, "error": f"dio_connect_ex:{e.__class__.__name__}:{e}"}
    finally:
        try:
            await client.close()
        except Exception:
            pass

# Point d'entrée pour exécution directe
if __name__ == "__main__":
    import uvicorn
    print("🚀 Démarrage de l'API Modbus SCADA sur http://127.0.0.1:8889")
    print("📚 Documentation disponible sur http://127.0.0.1:8889/docs")
    uvicorn.run(app, host="127.0.0.1", port=8889, reload=False)

#!/usr/bin/env python3
"""Test rapide pour vérifier la signature des méthodes pymodbus"""

import inspect
from pymodbus.client import AsyncModbusTcpClient

client = AsyncModbusTcpClient("127.0.0.1")

# Vérification des signatures
methods = [
    'read_discrete_inputs',
    'read_coils', 
    'read_holding_registers',
    'read_input_registers',
    'read_device_information'
]

for method_name in methods:
    method = getattr(client, method_name)
    sig = inspect.signature(method)
    print(f"{method_name}: {sig}")
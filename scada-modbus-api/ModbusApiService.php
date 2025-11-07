<?php

namespace App\Service;

use App\Entity\Device;
use App\Entity\RegisterMap;
use Symfony\Contracts\HttpClient\HttpClientInterface;
use Symfony\Contracts\HttpClient\Exception\TransportExceptionInterface;
use Psr\Log\LoggerInterface;

class ModbusApiService
{
    private string $apiBaseUrl;
    private HttpClientInterface $httpClient;
    private LoggerInterface $logger;

    public function __construct(
        HttpClientInterface $httpClient, 
        LoggerInterface $logger,
        string $modbusApiUrl = 'http://127.0.0.1:8889'
    ) {
        $this->httpClient = $httpClient;
        $this->logger = $logger;
        $this->apiBaseUrl = $modbusApiUrl;
    }

    /**
     * Scan des appareils Modbus sur les convertisseurs Waveshare
     */
    public function scanWaveshareDevices(): array
    {
        $waveshareIps = [
            '192.168.1.200', // RS232/485/422 TO ETH (B)
            '192.168.1.201', // 4CH-RS485 canal 1
            '192.168.1.202', // 4CH-RS485 canal 2  
            '192.168.1.203', // 4CH-RS485 canal 3
            '192.168.1.204', // 4CH-RS485 canal 4
            '192.168.1.205', // Module 8 E/S
        ];

        $payload = [
            'ips' => $waveshareIps,
            'unit_start' => 1,
            'unit_end' => 10,
            'port' => 4196,
            'transport' => 'rtu_over_tcp',
            'per_unit_timeout_ms' => 1000,
            'pause_ms' => 100,
        ];

        try {
            $response = $this->httpClient->request('POST', $this->apiBaseUrl . '/scan', [
                'json' => $payload,
                'timeout' => 120
            ]);

            return $response->toArray();
        } catch (TransportExceptionInterface $e) {
            throw new \Exception("Erreur scan Modbus: " . $e->getMessage());
        }
    }

    /**
     * Lecture des E/S digitales du module
     */
    public function readDigitalIO(string $ip = '192.168.1.205', int $unit = 1): array
    {
        $payload = [
            'ip' => $ip,
            'port' => 4196,
            'unit' => $unit,
            'transport' => 'rtu_over_tcp',
            'timeout_ms' => 1000,
            'di_count' => 8,
            'coil_count' => 8
        ];

        try {
            $response = $this->httpClient->request('POST', $this->apiBaseUrl . '/dio', [
                'json' => $payload,
                'timeout' => 10
            ]);

            return $response->toArray();
        } catch (TransportExceptionInterface $e) {
            throw new \Exception("Erreur lecture E/S: " . $e->getMessage());
        }
    }

    /**
     * Vérification de l'état de l'API
     */
    public function checkHealth(): array
    {
        try {
            $response = $this->httpClient->request('GET', $this->apiBaseUrl . '/health', [
                'timeout' => 5
            ]);
            return $response->toArray();
        } catch (TransportExceptionInterface $e) {
            $this->logger->error('API Modbus non accessible', ['error' => $e->getMessage()]);
            return ['ok' => false, 'error' => $e->getMessage()];
        }
    }

    /**
     * Lecture d'un registre spécifique sur un appareil
     */
    public function readRegister(Device $device, RegisterMap $register): array
    {
        $payload = [
            'ip' => $device->getGateway()->getHost(),
            'port' => $device->getGateway()->getPort(),
            'unit' => $device->getUnitId(),
            'transport' => $device->getGateway()->getType(),
            'register_type' => strtolower($register->getTable()),
            'address' => $register->getAddress(),
            'count' => $register->getLength(),
            'timeout_ms' => 2000
        ];

        try {
            $response = $this->httpClient->request('POST', $this->apiBaseUrl . '/read', [
                'json' => $payload,
                'timeout' => 10
            ]);

            $result = $response->toArray();
            
            if ($result['ok'] ?? false) {
                $rawValue = $result['values'][0] ?? null;
                $convertedValue = $register->convertRawValue($rawValue);
                
                $this->logger->info('Lecture registre réussie', [
                    'device' => $device->getName(),
                    'register' => $register->getName(),
                    'raw_value' => $rawValue,
                    'converted_value' => $convertedValue
                ]);

                return [
                    'success' => true,
                    'raw_value' => $rawValue,
                    'value' => $convertedValue,
                    'unit' => $register->getUnit()
                ];
            }

            return ['success' => false, 'error' => $result['error'] ?? 'Erreur inconnue'];

        } catch (TransportExceptionInterface $e) {
            $this->logger->error('Erreur lecture registre', [
                'device' => $device->getName(),
                'register' => $register->getName(),
                'error' => $e->getMessage()
            ]);
            return ['success' => false, 'error' => $e->getMessage()];
        }
    }

    /**
     * Écriture d'un registre spécifique sur un appareil
     */
    public function writeRegister(Device $device, RegisterMap $register, mixed $value): array
    {
        if (!$register->isWritable()) {
            return ['success' => false, 'error' => 'Registre en lecture seule'];
        }

        // Conversion de la valeur selon le type et scaling
        $rawValue = $value;
        if ($register->getScale() != 1.0) {
            $rawValue = ($value - $register->getOffset()) / $register->getScale();
        }

        $payload = [
            'ip' => $device->getGateway()->getHost(),
            'port' => $device->getGateway()->getPort(),
            'unit' => $device->getUnitId(),
            'transport' => $device->getGateway()->getType(),
            'register_type' => strtolower($register->getTable()),
            'address' => $register->getAddress(),
            'values' => [$rawValue],
            'timeout_ms' => 2000
        ];

        try {
            $response = $this->httpClient->request('POST', $this->apiBaseUrl . '/write', [
                'json' => $payload,
                'timeout' => 10
            ]);

            $result = $response->toArray();
            
            if ($result['ok'] ?? false) {
                $this->logger->info('Écriture registre réussie', [
                    'device' => $device->getName(),
                    'register' => $register->getName(),
                    'value' => $value,
                    'raw_value' => $rawValue
                ]);

                return ['success' => true, 'written_value' => $value];
            }

            return ['success' => false, 'error' => $result['error'] ?? 'Erreur inconnue'];

        } catch (TransportExceptionInterface $e) {
            $this->logger->error('Erreur écriture registre', [
                'device' => $device->getName(),
                'register' => $register->getName(),
                'value' => $value,
                'error' => $e->getMessage()
            ]);
            return ['success' => false, 'error' => $e->getMessage()];
        }
    }

    /**
     * Lecture de tous les registres d'un appareil
     */
    public function readDeviceValues(Device $device): array
    {
        $results = [];
        $readableRegisters = [];

        foreach ($device->getModel()?->getRegisterMaps() as $register) {
            if ($register->isReadable()) {
                $readableRegisters[] = $register;
            }
        }

        foreach ($readableRegisters as $register) {
            $result = $this->readRegister($device, $register);
            $results[$register->getId()] = [
                'name' => $register->getName(),
                'address' => $register->getAddress(),
                'table' => $register->getTable(),
                'unit' => $register->getUnit(),
                'success' => $result['success'],
                'value' => $result['value'] ?? null,
                'error' => $result['error'] ?? null,
                'timestamp' => (new \DateTimeImmutable())->format('Y-m-d H:i:s')
            ];
        }

        return $results;
    }
}
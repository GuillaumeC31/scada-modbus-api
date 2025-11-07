<?php
// Contrôleur exemple pour Symfony 7.3
// À placer dans src/Controller/ScadaController.php

namespace App\Controller;

use App\Service\ModbusApiService;
use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
use Symfony\Component\HttpFoundation\JsonResponse;
use Symfony\Component\HttpFoundation\Response;
use Symfony\Component\Routing\Annotation\Route;

#[Route('/scada', name: 'scada_')]
class ScadaController extends AbstractController
{
    private ModbusApiService $modbusApi;

    public function __construct(ModbusApiService $modbusApi)
    {
        $this->modbusApi = $modbusApi;
    }

    #[Route('/', name: 'dashboard')]
    public function dashboard(): Response
    {
        try {
            $health = $this->modbusApi->checkHealth();
            $devices = $this->modbusApi->scanWaveshareDevices();
            
            return $this->render('scada/dashboard.html.twig', [
                'api_health' => $health,
                'devices' => $devices['devices'] ?? [],
                'scan_time' => $devices['elapsed_s'] ?? 0,
            ]);
        } catch (\Exception $e) {
            $this->addFlash('error', 'Erreur SCADA: ' . $e->getMessage());
            return $this->render('scada/dashboard.html.twig', [
                'api_health' => ['ok' => false],
                'devices' => [],
                'scan_time' => 0,
            ]);
        }
    }

    #[Route('/scan', name: 'scan', methods: ['POST'])]
    public function scan(): JsonResponse
    {
        try {
            $result = $this->modbusApi->scanWaveshareDevices();
            return $this->json($result);
        } catch (\Exception $e) {
            return $this->json(['error' => $e->getMessage()], 500);
        }
    }

    #[Route('/io/{ip}/{unit}', name: 'io', defaults: ['ip' => '192.168.1.205', 'unit' => 1])]
    public function digitalIO(string $ip, int $unit): JsonResponse
    {
        try {
            $result = $this->modbusApi->readDigitalIO($ip, $unit);
            return $this->json($result);
        } catch (\Exception $e) {
            return $this->json(['error' => $e->getMessage()], 500);
        }
    }

    #[Route('/health', name: 'health')]
    public function health(): JsonResponse
    {
        return $this->json($this->modbusApi->checkHealth());
    }
}
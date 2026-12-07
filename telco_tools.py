import json

RED_TELEMETRIA = {
    "RTR-CORE-UIO01": {
        "estado": "UP",
        "cpu_uso": "24%",
        "interfaces": {
            "GigabitEthernet0/0/1": {"estado": "UP", "ospf_vecino": "RTR-EDGE-NORTE", "ospf_estado": "EXSTART", "mtu": 1400},
            "GigabitEthernet0/0/2": {"estado": "UP", "ospf_vecino": "RTR-EDGE-SUR", "ospf_estado": "FULL", "mtu": 1500}
        },
        "logs_recientes": [
            "%OSPF-5-ADJCHG: Process 1, Nbr 10.255.0.2 on GigabitEthernet0/0/1 from EXSTART to DOWN, Too many retransmissions",
            "%OSPF-4-ERRRCV: Mismatched MTU detected on interface GigabitEthernet0/0/1 (local 1400, remote 1500)"
        ]
    },
    "OLT-GPON-04": {
        "estado": "UP",
        "puertos_pon": {
            "0/1/1": {"onts_activas": 31, "onts_caidas": 1, "ont_afectada": "ONT-4582", "rx_power_dbm": -31.4, "tx_power_dbm": 2.1, "alarma": "LOS / High Attenuation"}
        }
    }
}

def consultar_estado_router(router_id: str) -> str:
    """Consulta el estado operativo, interfaces, adyacencias OSPF y logs recientes de un router de red."""
    nodo = RED_TELEMETRIA.get(router_id.upper())
    if not nodo:
        return json.dumps({"error": f"Nodo {router_id} no encontrado en el inventario."})
    return json.dumps(nodo, ensure_ascii=False)

def verificar_enlace_gpon(olt_id: str, puerto_pon: str) -> str:
    """Verifica la potencia óptica RX/TX en dBm y alarmas de capa física de un puerto PON en una OLT GPON."""
    olt = RED_TELEMETRIA.get(olt_id.upper())
    if not olt or "puertos_pon" not in olt:
        return json.dumps({"error": f"OLT {olt_id} no encontrada."})
    puerto = olt["puertos_pon"].get(puerto_pon)
    if not puerto:
        return json.dumps({"error": f"Puerto PON {puerto_pon} no registrado en {olt_id}."})
    return json.dumps(puerto, ensure_ascii=False)

def generar_ticket_remediacion(nodo_afectado: str, severidad: str, causa_raiz: str, comando_sugerido: str) -> str:
    """Genera un borrador de ticket NOC y propone el comando CLI de remediación sujeto a aprobación humana."""
    ticket = {
        "ticket_id": "INC-2026-8841",
        "estado": "PENDIENTE_APROBACION_HUMANA",
        "nodo": nodo_afectado,
        "severidad": severidad,
        "causa_raiz": causa_raiz,
        "plan_accion_cli": comando_sugerido,
        "nota_gobernanza": "Ejecución bloqueada por política Human-in-the-Loop hasta validación del ingeniero de guardia."
    }
    return json.dumps(ticket, ensure_ascii=False)

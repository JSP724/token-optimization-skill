---
name: token-optimization
description: Medir o reducir tokens de Codex y elegir modelo o esfuerzo cuando se solicite.
---

# Optimizar sin perder calidad

- Fija alcance, prueba de aceptación y parada. Reutiliza el hilo y su caché. Busca símbolos y fragmentos antes de ampliar contexto.
- Automatiza lo determinista. Resume salidas largas con estado, fallos y contexto. Indica omisiones y conserva el original local.
- Sugiere modelo ligero y esfuerzo bajo para tareas rutinarias, medio para varios pasos y alto para ambigüedad o riesgo. Si falla la prueba, amplía evidencia antes de escalar. Cambios de modelo, esfuerzo, proveedor o configuración requieren autorización.
- Delega solo trabajo independiente autorizado, con alcance, prueba y entrega acotados. Evita copiar historiales y enviar datos privados a modelos externos.
- Mide registros completos con `python3 scripts/codex_usage.py LOG.jsonl`. Las instantáneas no cuentan llamadas ni reintentos.
- Compara sesiones independientes con idéntica tarea sintética y prueba. Varía un factor por vez (pautas, esfuerzo, modelo). Registra entrada nueva, caché, salida, tiempo y fallos. Exige aceptación, compara por tarea correcta y evita extrapolar a cuota, dinero o ahorro general.

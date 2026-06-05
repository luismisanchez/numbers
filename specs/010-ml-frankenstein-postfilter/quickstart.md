# Quickstart: ML Frankenstein Post-Filter

**Phase**: 1 — Design & Contracts
**Date**: 2026-06-05
**Spec**: [spec.md](spec.md)

## Prerequisites

- FastAPI sidecar corriendo
- Modelo cacheado

## Validation Scenarios

### Scenario 1: La predicción respeta zona ideal

```bash
curl -s "http://localhost:8000/api/py/predict?method=temporal" | python3 -c "
import sys, json
from eurodreams.engine.generator import score_combo
d = json.load(sys.stdin)
nums = d['prediction'][0]['numbers']
total = score_combo(nums)
print(f'Combinación: {nums}')
print(f'Puntuación Frankenstein: {total}/42')
print(f'Zona ideal (25-35): {\"✅ SÍ\" if 25 <= total <= 35 else \"❌ NO\"}')"
```

**Esperado**: Puntuación Frankenstein entre 25 y 35.

### Scenario 2: Sin cambios en formato

```bash
curl -s "http://localhost:8000/api/py/predict?method=temporal" | python3 -m json.tool | head -10
```

**Esperado**: Mismo formato JSON que antes.

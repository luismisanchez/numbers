# API Contracts: ML Frankenstein Post-Filter

**Phase**: 1 — Design & Contracts
**Date**: 2026-06-05

## No Changes

Esta feature **no introduce cambios en los contratos de la API**. El endpoint `GET /api/py/predict?method=temporal` devuelve el mismo formato de respuesta. La única diferencia es que la combinación devuelta ha sido filtrada por puntuación Frankenstein.

Formato de respuesta (sin cambios):

```json
{
  "prediction": [{
    "numbers": [10, 16, 17, 23, 26, 35],
    "confidence": [0.33, 0.52, 0.46, 0.41, 0.38, 0.35]
  }],
  "dream": {"number": 3, "confidence": 0.31},
  "report": {"mean_hits": 0.93, ...},
  "provenance": {"source_url": "...", ...},
  "disclaimer": "..."
}
```

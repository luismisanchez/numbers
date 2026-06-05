# Implementation Plan: Predicción Temporal con ML

**Branch**: `004-temporal-ml-predict` | **Date**: 2026-06-05 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `/specs/004-temporal-ml-predict/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/plan-template.md` for the execution workflow.

## Summary

Añadir un comando `uv run eurodreams predict` que prediga los 6 números y el Número Sueño más probables para el próximo sorteo de EuroDreams. Usa un modelo multi-output Random Forest entrenado con walk-forward validation sobre los ~270 sorteos históricos en SQLite. El modelo predice probabilidades individuales para cada número [1-40] basándose en features temporales (gaps, frecuencias recientes, autocorrelación). Incluye comparación contra línea base de frecuencia histórica y flag `--min-improvement` para umbral configurable.

## Technical Context

**Language/Version**: Python 3.14 (via uv)  
**Primary Dependencies**: scikit-learn (RandomForestClassifier para 40 salidas binarias), pandas, numpy, scipy  
**Storage**: SQLite (datos históricos existentes) + pickle (modelo entrenado)  
**Testing**: pytest via uv  
**Target Platform**: Linux (dev environment actual)  
**Project Type**: CLI (extiende CLI existente `eurodreams`)  
**Performance Goals**: Sin límite de tiempo (por clarificación). Progreso continuo obligatorio durante entrenamiento.  
**Constraints**: Debe coexistir con comandos existentes. El modelo se guarda en `backend/eurodreams/models/`.  
**Scale/Scope**: ~270 sorteos históricos. Predicción del próximo sorteo + walk-forward validation.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- [x] **Statistical Foundation**: El proyecto es educativo (Principio I). Usa análisis temporal de frecuencias y gaps, no predice resultados futuros con precisión útil para apuestas.
- [x] **Historical Alignment**: Los pesos del modelo se calibran contra la frecuencia histórica real. La línea base de comparación usa las frecuencias empíricas. (Principio II)
- [x] **Overfitting Prevention**: Walk-forward validation evita look-ahead bias. El modelo predice números concretos (no maximiza score Frankenstein). Reporte de MAE y comparación con línea base. (Principio III)
- [x] **Responsible Disclosure**: FR-008 exige disclaimer obligatorio en cada salida de `predict`. (Principio IV)
- [x] **Formal Validation**: Walk-forward con train/test split temporal, reporte de aciertos, MAE, y comparación contra baseline de frecuencia histórica. (Principio V)
- [x] **Data Integrity**: FR-009 exige documentar proveniencia de datos (source_url, retrieved_at, parser_version). (Principio VI)

## Project Structure

### Documentation (this feature)

```text
specs/004-temporal-ml-predict/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
├── spec.md              # Feature specification
└── tasks.md             # Phase 2 output (/speckit.tasks command)
```

### Source Code (repository root)

```text
backend/
└── eurodreams/
    ├── cli/
    │   └── commands.py      # + predict subcommand
    ├── ml/
    │   ├── train.py          # + build_temporal_features(), train_temporal_model()
    │   ├── predict.py        # NUEVO: predict_combination(), predict_dream()
    │   ├── evaluate.py       # + walk_forward_validation()
    │   └── persistence.py    # + load_model_version_info()
    ├── data/
    │   └── loader.py         # reutilizado para carga de datos
    └── models/               # modelos persistentes
```

**Structure Decision**: Se extiende la estructura existente de `backend/eurodreams/ml/`. Se añade `predict.py` como nuevo módulo. El feature engineering temporal va en `train.py`.

## Complexity Tracking

> No se requieren — todas las violaciones de la Constitution Check están justificadas o no aplican.

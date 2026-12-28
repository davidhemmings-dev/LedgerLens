# LedgerLens Frontend

UI minimalista y tipada de punta a punta para **LedgerLens** (React 19 + TypeScript estricto + Vite + Tailwind CSS v4), sincronizada con el contrato real de FastAPI mediante `openapi-typescript`.

## Funcionalidades

- **Carga de comprobantes (`POST /audits`)**: Drag & drop de PDF/JPEG/PNG, validación en cliente de tipo MIME y tamaño (máx. 10 MB), soporte de cancelación (`AbortController`) y mapeo claro de errores HTTP (`400`, `413`, `415`, `502`).
- **Tarjeta de veredicto**: Formateo seguro de montos `Decimal` serializados como `string`, cita exacta de la política recuperada por **RAG (`pgvector`)**, razonamiento del modelo y alerta destacada ante **`suspected_prompt_injection`**.
- **Historial Human-in-the-Loop (`GET /audits`)**: Filtro por estado (`approved`, `pending_human_review`, `rejected`), prevención de _race conditions_ con `AbortSignal`, estados explícitos (`loading`, `error` con reintento, `empty`, `success`) y selección por teclado.

## Desarrollo local

```bash
cp .env.example .env.local
pnpm install
pnpm dev
```

Abre `http://localhost:5173` (asegúrate de que `CORS_ORIGINS` en el backend incluya `http://localhost:5173`).

## Sincronizar contratos OpenAPI

Con el backend FastAPI corriendo en `http://127.0.0.1:8000`:

```bash
pnpm gen:api
```

> `src/types/api.d.ts` es autogenerado y nunca se edita a mano.

## Calidad y tests

```bash
pnpm peers check
pnpm typecheck
pnpm lint
pnpm format:check
pnpm test
pnpm build
```

## Docker (producción non-root)

```bash
docker build --build-arg VITE_API_URL=http://127.0.0.1:8000 -t ledgerlens-frontend:local .
docker run --rm -p 8080:8080 ledgerlens-frontend:local
```

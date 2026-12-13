# IoTGuard IDS — redesigned frontend

Restore your original `.env` locally (do not commit it). Keep your existing Python environment and GNS3 VM configuration. From the project root run `python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000`. In a second terminal run `cd frontend`, `npm ci`, then `npm run dev`. Open http://localhost:5173.

The overview has six metrics, compact topology, traffic charts and five recent alerts. Sidebar pages expose the existing device and packet tables, full topology and traffic charts, and alert/investigation history. Investigation reports open separately and retain their existing polling logic. System indicators reflect only the existing WebSocket and capture flags, not independent broker/worker health checks.

Backend, trained model, SQLite and RAG files are unchanged. Existing pending-event recovery limitations remain. JSX syntax was checked; full Vite build and live GNS3 tests were not performed in the Linux sandbox (uploaded dependencies target Windows). Restore dependencies with npm ci. Test navigation, live traffic, controlled anomaly and report opening on your laptop.

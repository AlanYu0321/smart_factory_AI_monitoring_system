# Dashboard Test Notes

Run dashboard type and smoke checks with:

```bash
npm --prefix dashboard test
```

The dashboard is intentionally thin: it uses `dashboard/src/api/client.ts` for all
backend interactions and does not call model internals or storage paths directly.

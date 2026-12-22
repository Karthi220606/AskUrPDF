# Ask your PDF (frontend)

1. In the backend folder: `uvicorn main:app --reload` (port 8000, with GROQ_API_KEY in .env)
2. In this folder: `npm install` then `npm run dev`
3. Open http://localhost:5173

The /api proxy in vite.config.js works only with the dev server. For a deployed
build, proxy /api to FastAPI on your host, or change the URL in src/api.js and add CORS.

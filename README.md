# CacheDocs (v2)

## Local Run
1. Backend:
   cd backend
   copy .env.example .env  (add your GROQ_API_KEY)
   pip install -r requirements.txt
   uvicorn main:app --reload

2. Frontend (new terminal):
   cd frontend
   npm install
   npm run dev

3. Benchmark:
   Upload a PDF or add a URL in the browser, then click **Run Benchmark (100)** right in the UI.
   (You can also run `python benchmark.py` from `backend/`.)

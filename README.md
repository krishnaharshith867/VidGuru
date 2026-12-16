VidGuru — Multimodal AI Video TutorVidGuru is a full-stack AI tutoring application for engineering and computer science students. Paste any YouTube lecture or coding tutorial link and VidGuru extracts the transcript, detects key visual scene changes from the video stream, analyzes code/diagrams/slides with a vision LLM, indexes everything into ChromaDB, and lets you chat with a professor-style AI tutor or generate practice exercises grounded in exact video timestamps.Key FeaturesAutomated Multimodal Ingestion Pipeline: Extracts YouTube transcripts (youtube-transcript-api), streams video frames via yt-dlp and OpenCV without downloading full video files, and adaptively selects scene-change thresholds for screen recordings, lecture slides, whiteboards, or real-world demos.Vision-to-Text Frame Analysis: Uses Groq's meta-llama/llama-4-scout-17b-16e-instruct vision model with multi-key rotation to extract on-screen code, terminal output, diagrams, slide text, and core concepts from detected keyframes.Per-User Semantic Search (RAG): Embeds transcript chunks and timestamped vision extracts using all-MiniLM-L6-v2 (sentence-transformers) into isolated per-user ChromaDB collections (user_<user_id>) with cosine similarity search and timestamp-window retrieval.Interactive AI Tutor & Practice Exercises: Powered by Groq's llama-3.3-70b-versatile, the tutor explains underlying intuition first, cites exact moments from the video, walks through on-screen code, and generates difficulty-tiered practice exercises (easy, medium, hard).Multi-Client Frontend: Includes both a React + Vite web interface (frontend/) and a cross-platform Flutter client (lib/main.dart) backed by JWT authentication and PostgreSQL persistence.Tech StackLayerTechnologiesBackend APIPython, FastAPI, Uvicorn, PydanticAI & VisionGroq API (llama-3.3-70b-versatile, meta-llama/llama-4-scout-17b-16e-instruct), OpenCV, yt-dlp, youtube-transcript-apiVector Store & EmbeddingsChromaDB (persistent local store), sentence-transformers (all-MiniLM-L6-v2)Database & AuthPostgreSQL (psycopg2), JWT (python-jose), bcrypt (passlib)Web FrontendReact 19, Vite 8Mobile / Desktop ClientFlutter (Dart, Material Design, http)Project StructureVidGuru/
├── backend/
│   ├── api.py               # FastAPI routes (auth, video processing, chat, exercises, health)
│   ├── auth.py              # PostgreSQL schema init, bcrypt password hashing, JWT auth
│   ├── config.py            # Environment variables, model names, chunking & ChromaDB config
│   ├── pipeline.py          # End-to-end 4-step ingestion pipeline & AI tutor sessions
│   ├── transcript.py        # YouTube URL parser & transcript fetcher
│   ├── video_processor.py   # Stream extraction & adaptive OpenCV scene-change detection
│   ├── vision_extractor.py  # Multi-key Groq Vision frame analysis with rate-limit handling
│   ├── embedder.py          # Sentence-aware chunking & ChromaDB embedding storage
│   └── retriever.py         # Semantic & timestamp-window retrieval for RAG context
├── frontend/                # React + Vite web application
│   ├── src/App.jsx
│   └── package.json
├── lib/
│   └── main.dart            # Flutter client application
└── pubspec.yaml             # Flutter dependencies
API EndpointsMethodEndpointDescriptionPOST/auth/registerRegister a new user and return a JWT access tokenPOST/auth/loginAuthenticate an existing user and return a JWT access tokenGET/auth/meReturn the authenticated user's profileGET/videosList all videos processed by the current userPOST/video/processRun the 4-step pipeline on a YouTube URL ({"url": "..."})DELETE/video/{video_id}Remove a video from the user's library and end its sessionGET/video/{video_id}/exercisesGenerate practice exercises (?difficulty=easy|medium|hard)POST/chatAsk the AI tutor a question about a processed videoGET/chat/{video_id}/historyRetrieve saved chat history for a videoDELETE/chat/{video_id}/sessionClear the active chat session and history for a videoGET/healthHealth check endpointLocal Setup1. Environment VariablesCreate a .env file in backend/ with the following variables:DATABASE_URL=postgresql://postgres:<password>@127.0.0.1:5432/vidguru
SECRET_KEY=<strong-random-jwt-secret>

# Groq API keys (supports rotating across up to 6 keys for vision extraction)
GROQ_API_KEY_1=<your-groq-api-key>
GROQ_API_KEY_2=<optional-additional-key>
GROQ_API_KEY_3=<optional-additional-key>
GROQ_API_KEY_4=<optional-additional-key>
GROQ_API_KEY_5=<optional-additional-key>
GROQ_API_KEY_6=<optional-additional-key>
2. Run the FastAPI Backendcd backend
pip install fastapi uvicorn pydantic python-dotenv groq youtube-transcript-api yt-dlp opencv-python numpy chromadb sentence-transformers psycopg2-binary python-jose passlib bcrypt
uvicorn api:app --reload --host 0.0.0.0 --port 8000
Tables (users, videos, chat_history) are initialized automatically on startup via init_db().3. Run the React Web Frontendcd frontend
npm install
npm run dev
Update API in frontend/src/App.jsx if your backend runs on a different host or port (defaults to http://localhost:8000).4. Run the Flutter Client (Optional)flutter pub get
flutter run
Update kApiBase in lib/main.dart to point to your local backend or deployed Railway URL.Deployment on RailwayThis project was previously deployed on Railway (Live URL: [Add your Railway URL here if active]). To redeploy the backend on Railway:Create a new Railway project from this GitHub repository and add a PostgreSQL plugin service.Set the Root Directory for the backend service to backend.Add a requirements.txt in backend/ with the Python dependencies listed above, and set the Start Command to:uvicorn api:app --host 0.0.0.0 --port $PORT
Configure the environment variables in Railway's Variables tab:DATABASE_URL (reference the Railway PostgreSQL service variable ${{Postgres.DATABASE_URL}})SECRET_KEYGROQ_API_KEY_1 (and optional GROQ_API_KEY_2–GROQ_API_KEY_6)(Recommended for persistence) Attach a Railway Volume mounted at /app/chromadb_store so ChromaDB embeddings persist across redeploys.Update API in frontend/src/App.jsx and kApiBase in lib/main.dart to your Railway service URL (e.g., https://<your-app>.up.railway.app).AuthorManchala Krishna Harshith — B.Tech. Artificial Intelligence & Data Analytics, IIT MadrasGitHub · LinkedIn

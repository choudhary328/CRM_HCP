<div align="center">
  <img src="https://img.shields.io/badge/AI--First-CRM_HCP_Module-4F46E5?style=for-the-badge&logo=openai&logoColor=white" alt="Project Banner" />
  <br/>
  <h1>🚀 AI-Powered Healthcare Professional (HCP) CRM</h1>
  <p>
    <strong>A next-generation CRM experience where you just talk, and the AI does the typing.</strong>
  </p>
  
  <p>
    <img src="https://img.shields.io/badge/LangGraph-Agent-7c3aed?style=flat-square&logo=python" alt="LangGraph" />
    <img src="https://img.shields.io/badge/FastAPI-0.115-009688?style=flat-square&logo=fastapi" alt="FastAPI" />
    <img src="https://img.shields.io/badge/React-18-61DAFB?style=flat-square&logo=react" alt="React" />
    <img src="https://img.shields.io/badge/Tailwind-CSS-38B2AC?style=flat-square&logo=tailwind-css" alt="Tailwind" />
    <img src="https://img.shields.io/badge/Groq-gemma2--9b--it-f97316?style=flat-square&logo=groq" alt="Groq" />
    <img src="https://img.shields.io/badge/PostgreSQL-16-4169E1?style=flat-square&logo=postgresql" alt="Postgres" />
    <img src="https://img.shields.io/badge/Docker-Ready-2496ED?style=flat-square&logo=docker" alt="Docker" />
  </p>
</div>

<div align="center">
  <h3>🟢 Live Demo</h3>
  <p>
    <strong>Backend API:</strong> <a href="https://crm-hcp-backend-ar0t.onrender.com/docs">https://crm-hcp-backend-ar0t.onrender.com/docs</a><br/>
    <strong>Frontend App:</strong> <i>(Deploying to Vercel...)</i>
  </p>
</div>

<hr/>

## ✨ The Vision
Traditional CRMs require pharmaceutical sales representatives to spend hours doing manual data entry. **This project changes that.** By utilizing a **LangGraph Agent** and the blazing-fast **Groq API**, users simply type or dictate natural language, and the AI automatically extracts, structures, and updates the CRM interface in real-time.

## 📸 Interface Overview
The application utilizes a highly productive split-screen architecture:
- 📝 **Left Panel (70%)** — The **HCP Interaction Form**. Fully controlled by the AI, it remains read-only to the user.
- 💬 **Right Panel (30%)** — The **AI Assistant Chat**. Engage in a natural conversation, see streaming responses, and watch the AI execute background tools live.

---

## 🧠 The AI Agent Architecture (LangGraph)
The brain of the backend is a state-based LangGraph agent equipped with 5 specialized tools to handle the complexities of CRM management.

| Tool Name | Trigger Example | What it does |
|-----------|-----------------|--------------|
| ✍️ `log_interaction` | *"I met Dr. Smith today..."* | Extracts entities and populates the entire JSON form. |
| 🔄 `edit_interaction` | *"Change sentiment to positive"* | Patches specific fields without touching the rest. |
| 📊 `summarize_interaction` | *"Give me a summary"* | Generates a professional CRM compliance paragraph. |
| 🎯 `recommend_followup` | *"What's next?"* | Suggests 3-5 prioritized follow-up actions. |
| 🔍 `search_hcp` | *"Who is Dr. Smith?"* | Performs a database lookup for HCP history and profiles. |

---

## ⚡ Quick Start & Deployment

### 🐳 The Easiest Way: Docker (Recommended)
You don't need to install Python or Node.js manually. You just need Docker installed.

1. **Clone the repository:**
   ```bash
   git clone https://github.com/choudhary328/CRM_HCP.git
   cd CRM_HCP
   ```
2. **Configure your Environment:**
   Create a `.env` file in the root directory (you can copy from `.env.example`).
   ```env
   GROQ_API_KEY=your_free_api_key_here
   ```
3. **Launch the Stack:**
   ```bash
   docker compose up -d --build
   ```
4. **Access the Application:**
   - 💻 Frontend: [http://localhost:3000](http://localhost:3000)
   - 🔌 Backend API: [http://localhost:8000](http://localhost:8000)
   - 📖 API Docs: [http://localhost:8000/docs](http://localhost:8000/docs)

---

### ☁️ Cloud Hosting Deployment (Vercel & Render)

You can host this project online for free! 
We have pre-configured `render.yaml` and `vercel.json` for automatic deployment.

**1. Deploy the Backend & Database (Render)**
- Go to [Render Dashboard](https://dashboard.render.com/blueprints).
- Click **New > Blueprint**.
- Connect this GitHub repository.
- Render will automatically create the PostgreSQL Database and FastAPI Web Service.
- *Important:* Go to your Web Service settings in Render and manually add the `GROQ_API_KEY` environment variable.
- Once deployed, copy your Render Web Service URL (e.g., `https://crm-hcp-backend.onrender.com`).

**2. Deploy the Frontend (Vercel)**
- Go to [Vercel Dashboard](https://vercel.com/new).
- Import this GitHub repository.
- Ensure the Framework Preset is set to **Vite**.
- Root Directory: `frontend`
- Add Environment Variable:
  - Name: `VITE_API_BASE_URL`
  - Value: `https://crm-hcp-backend-ar0t.onrender.com`
- Click **Deploy**!

---

### 🛠️ Manual Installation (For Local Development)

#### 1. Database Setup
```bash
# Run Postgres via Docker quickly
docker compose up postgres -d
```
*(Tables will auto-create on backend startup)*

#### 2. Backend Setup
```bash
cd backend
python -m venv venv
# Activate the venv (Windows: venv\Scripts\activate, Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

#### 3. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

---

## 🎬 Try this 10-Minute Demo Script

Want to see the magic? Type these commands into the AI chat interface sequentially:

1. **Initial Log:** 
   > *"Today I met Dr. Sarah Smith at City Hospital. We discussed Product X efficacy and safety data. The sentiment was very positive. I shared clinical study brochures and Product X 10mg samples."*
   *(Watch the form auto-fill!)*
2. **Correction:** 
   > *"Actually, the sentiment was just neutral, can you update that?"*
   *(Watch only the sentiment field update)*
3. **Actionable Insights:** 
   > *"What follow-up actions do you recommend?"*
4. **Data Export:** 
   > *"Generate a professional CRM summary of this interaction."*

Hit **Save Interaction** at the top when you are done!

---

## 🏗️ Tech Stack Deep Dive

- **Frontend:** React 18, TypeScript, Vite, Tailwind CSS, Redux Toolkit, Lucide Icons.
- **Backend:** Python 3.11, FastAPI, SQLAlchemy (Async).
- **AI Framework:** LangGraph 0.2, LangChain.
- **LLM Provider:** Groq (Model: `gemma2-9b-it`).
- **Database:** PostgreSQL 16.
- **Streaming:** Server-Sent Events (SSE) for zero-latency token streaming.

<div align="center">
  <p><i>Designed and Built for the Modern Pharmaceutical Sales Workflow</i></p>
</div>

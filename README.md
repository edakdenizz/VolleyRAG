# VolleyRAG - Volleyball RAG Assistant

## 📌 Project's Purpose
VolleyRAG is a specialized Retrieval-Augmented Generation (RAG) assistant designed to provide accurate, up-to-date, and interactive information about International Women's Volleyball (2014-2024). The project aims to serve as a comprehensive knowledge base for volleyball enthusiasts, allowing users to query data regarding tournaments (VNL, EuroVolley, World Championship, Olympics), match results, MVP awards, and national team rosters seamlessly through an AI-powered chat interface.

## ⚙️ How It Works
The application uses a client-side architecture where the RAG (Retrieval-Augmented Generation) logic and user interface run entirely in the browser. 

- **Data Layer:** Instead of a complex vector database backend, VolleyRAG utilizes structured JavaScript objects (`TOURNAMENTS`, `MATCHES`, `ROSTERS`) for instant retrieval.
- **UI & Presentation:** The interface is built with Vanilla JavaScript, HTML5, and CSS3, adopting a professional, modern "Dark Mode" aesthetic inspired by ChatGPT.
- **Dynamic Content:** It integrates external assets dynamically, such as SVG icons (Lucide) and real-time country flags (FlagCDN). Player rosters and photos (like the Turkish National Team) are scraped and injected directly into the application state.
- **Assistant Integration:** The chat assistant retrieves contextual data from the predefined datasets based on the user's queries, enabling fast and localized answers without heavy backend overhead.

## 🚀 Instructions to Run the App

### 1. Set Up the Environment
You do not need a complex backend environment like Node.js or Python virtual environments to run the UI. You simply need a local web server to serve the static files.

**Prerequisites:**
- Python 3.x installed on your machine.

**Setup Steps:**
1. Clone the repository or navigate to the project directory:
   ```bash
   cd volleyball_rag_scraper/ui
   ```
2. Start a local Python HTTP server:
   ```bash
   python -m http.server 8080
   ```

### 2. Using the Assistant
1. Open your web browser and navigate to `http://localhost:8080`.
2. **Chat Interface:** Type any volleyball-related question in the chat box (e.g., "2023 VNL şampiyonu kim?") or click on one of the suggested chips.
3. **Data Explorer Tabs:** Use the sidebar menu to navigate through various sections:
   - **Genel Bakış (Dashboard):** View overall statistics, championship timeline, and the MVP honor roll.
   - **Turnuvalar (Tournaments):** Search and filter historical tournament data.
   - **Maçlar (Matches):** Browse head-to-head match results.
   - **Kadrolar (Rosters):** Select a country (e.g., Türkiye) to view the current national team roster complete with player photos.

## 💡 Design Decisions & Limitations

### Design Decisions
- **Client-Side RAG:** To ensure zero-latency retrieval and eliminate the need for cloud vector database hosting, the initial dataset was embedded directly into the frontend (`app.js`).
- **Aesthetic:** A minimalist dark theme was chosen to reduce eye strain and provide a premium, modern feel similar to leading AI chatbots. Emojis were replaced with high-quality SVG icons and FlagCDN images to maintain professional consistency.
- **Responsive Layout:** The UI is designed with a sidebar-main layout, utilizing CSS Grid and Flexbox for seamless adaptation to different screen sizes.

### Limitations
- **Static Dataset:** Currently, the match and tournament data is hardcoded into the application state. Real-time updates require manual extraction (e.g., scraping TVF or Flashscore) and updating the JavaScript objects.
- **Local Context:** Since the RAG pipeline is client-side, the assistant relies on the injected static context. It cannot dynamically search the live web for events that occurred after the dataset was last updated.
- **Bot Protections on External Sites:** Automated web scraping for real-time scores (e.g., Flashscore) was restricted by Cloudflare and heavy JavaScript obfuscation, necessitating the manual or semi-automated pipeline for data ingestion.

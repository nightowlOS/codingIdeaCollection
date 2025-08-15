# AI Insights SaaS

Lade Text/Chat/Audio hoch → Transkribiere → Analysiere (TL;DR, Sentiment-Timeline, Keywords) → Exportiere → Monetarisiere.

This is the monorepo for the AI Insights application, a SaaS platform for analyzing audio, text, and chat files. This project was built in a single run by a large language model agent.

## Tech Stack

- **Backend:** Python, FastAPI, SQLAlchemy, Alembic
- **Frontend:** Next.js (App Router), TypeScript, Tailwind CSS
- **Database:** PostgreSQL
- **Auth:** Clerk (via manual JWT validation)
- **AI:** OpenAI (Whisper, GPT-4o)
- **Payments:** Stripe
- **Infrastructure:** Docker Compose

## Project Structure

- **/apps/backend**: The Python FastAPI backend.
- **/apps/frontend**: The Next.js frontend.
- **/packages/shared**: Shared resources like prompts and OpenAPI schemas.
- **/infra**: Infrastructure configurations like Docker Compose.
- **/.github/workflows**: CI/CD workflows.

## Getting Started

This guide will help you get the full application running locally.

### Prerequisites

- [Docker](https://www.docker.com/get-started) and Docker Compose
- [Node.js](https://nodejs.org/en/) (v20+) and npm
- An account with [Clerk](https://clerk.com/), [OpenAI](https://openai.com/), and [Stripe](https://stripe.com/).

### 1. Clone the repository

```bash
git clone <repository_url>
cd ai-insights
```

### 2. Configure Environment Variables

The project uses a single `.env` file at the root to manage all secrets and configurations.

1.  **Copy the example file:**
    ```bash
    cp .env.example .env
    ```

2.  **Edit the `.env` file:**
    Open the `.env` file in your editor and fill in all the required values. See `.env.example` for a full list of variables and their purpose.

### 3. Run the Backend

The backend (FastAPI API and PostgreSQL database) runs in Docker.

```bash
# From the root of the ai-insights directory
docker-compose -f infra/docker-compose.yml up --build
```

The backend API will be available at `http://localhost:8000`. You can visit `http://localhost:8000/docs` to see the interactive API documentation.

### 4. Run the Frontend

The frontend runs on your host machine.

```bash
# From the root of the ai-insights directory
cd apps/frontend
npm install
npm run dev
```

The frontend will be available at `http://localhost:3000`.

### 5. Run Database Migrations

To apply database migrations, you need to run `alembic` inside the running backend container.

1.  **Find the container ID:**
    ```bash
    docker ps
    ```
    Look for the container with the name `ai_insights_backend`.

2.  **Run the migration:**
    ```bash
    docker exec -it <your_container_id> alembic upgrade head
    ```

## Testing

To run the backend tests:

```bash
# From the ai-insights/apps/backend directory
pytest
```

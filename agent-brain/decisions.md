# Decisions Made (Phases 1–6)

## Stack Choice & Versioning
- **FastAPI**: Chosen over Flask/Django for its native async support, automatic OpenAPI docs generation, and high performance.
- **SQLModel**: Chosen because it merges Pydantic and SQLAlchemy, eliminating the need to write separate schema and database model classes.
- **PostgreSQL**: Standard robust relational database. To bypass permissions lock on pre-installed instances, we started a custom instance of PostgreSQL 16 on port **5434** inside the workspace.
- **React + TS + Vite**: Modern, high-performance SPA environment.
- **Tailwind CSS v4**: Utility-first CSS using `@tailwindcss/vite` for faster building and clean UI styling.

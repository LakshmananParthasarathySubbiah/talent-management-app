# Conventions in Use

## Folder Structure
```
talent-management-app/
├── agent-brain/           # Agent context and API contract
├── study-notes/           # Concept learning queue
├── backend/               # FastAPI project folder
│   ├── db_data/           # Custom local Postgres cluster
│   ├── main.py            # API entry point
│   ├── database.py        # SQLModel engine & session config
│   ├── models.py          # SQLModel database models
│   └── requirements.txt   # Backend requirements
└── frontend/              # Vite React app
    ├── src/
    │   ├── main.tsx
    │   ├── App.tsx
    │   └── index.css      # Core styles + Tailwind imports
    └── vite.config.ts     # Vite configurations
```

## Naming & Styles
- **Backend**: Snake_case for Python variables, functions, and file names; PascalCase for classes.
- **Frontend**: CamelCase for variables/functions; PascalCase for Component files and React Components.
- **Database**: PascalCase for models; columns use snake_case.

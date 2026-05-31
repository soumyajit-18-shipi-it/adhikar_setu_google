# Project Structure

This repository contains a backend API and a nested frontend workspace.

```text
adhikarsetu/
├── README.md
├── requirements.txt
├── PROJECT_STRUCTURE.md
├── backend/
│   ├── .env.example
│   ├── app/
│   │   ├── api/
│   │   │   └── routes/
│   │   ├── core/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── main.py
│   ├── data/
│   │   ├── districts.json
│   │   ├── mock_msmes.json
│   │   └── schemes.json
│   └── tests/
├── docs/
└── frontend/
    ├── package.json
    ├── vercel.json
    ├── README.md
    ├── requirements.txt
    ├── app/
    ├── backend/
    ├── docs/
    └── frontend/
        ├── .env.example
        ├── .env.local
        ├── app/
        │   ├── calculator/
        │   ├── dashboard/
        │   ├── policymaker/
        │   ├── profile/
        │   └── rejection/
        ├── components/
        │   ├── common/
        │   ├── dashboard/
        │   ├── forms/
        │   └── ui/
        ├── data/
        ├── dev-mocks/
        ├── hooks/
        ├── lib/
        ├── public/
        ├── services/
        └── styles/
```

## Notes

- The actual Next.js app lives in `frontend/frontend`.
- The backend FastAPI app lives in `backend/app`.
- Generated folders such as `.next`, `node_modules`, `__pycache__`, and virtual environments are omitted from this tree.

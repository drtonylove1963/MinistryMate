# MinistryMate Agent Guidelines

## Build/Lint/Test Commands

### Frontend (React/TypeScript)
- `cd frontend && npm run dev` - Start development server
- `cd frontend && npm run build` - Build for production  
- `cd frontend && npm run lint` - Run ESLint
- `cd frontend && npm run type-check` - Run TypeScript type checking

### Backend (Python/FastAPI)
- `cd backend && pytest` - Run all tests
- `cd backend && pytest tests/test_auth.py` - Run single test file
- `cd backend && pytest -v` - Run tests with verbose output
- `cd backend && pytest tests/test_auth.py::test_login_success` - Run specific test

## Code Style Guidelines

### Frontend (React/TypeScript)
- Use TypeScript with strict mode enabled
- Import aliases: `@/components`, `@/pages`, `@/hooks`, `@/store`, `@/lib`, `@/types`, `@/styles`
- Functional components with hooks
- Use Tailwind CSS for styling
- ESLint rules: no unused locals/parameters, strict null checks

### Backend (Python/FastAPI)
- Follow PEP 8 style guidelines
- Use type hints consistently
- Pydantic models for data validation
- SQLAlchemy ORM with async support
- pytest for testing with fixtures
- Use dependency injection pattern
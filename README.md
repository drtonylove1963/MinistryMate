# MinistryMate

A comprehensive church management system built with modern web technologies. MinistryMate helps churches manage their members, donations, finances, and operations through an intuitive web interface.

## 🚀 Features

### 🏛️ Multi-Tenant Architecture
- **Subdomain-based Isolation**: Each church gets its own subdomain (e.g., `your-church.ministrymate.app`)
- **Complete Data Separation**: Tenant-isolated databases with robust security
- **Customizable Branding**: Church-specific themes, colors, and logos
- **Role-based Access Control**: Hierarchical permissions for different user roles

### 👥 Member Management
- **Complete Member Directory**: Searchable member profiles with contact information
- **Member Statistics**: Demographics, attendance tracking, and engagement metrics
- **Communication Tools**: Email integration and member notifications
- **Family Management**: Family groupings and relationship tracking

### 💰 Donations & Giving
- **Online Giving**: Secure donation processing with Stripe/PayPal integration
- **Recurring Donations**: Automated giving schedules for members
- **Donation Tracking**: Comprehensive donation history and reporting
- **Tax Receipts**: Automated receipt generation for tax purposes

### 📊 Financial Management
- **Budget Tracking**: Church budget management and monitoring
- **Financial Reports**: Balance sheets, income statements, and custom reports
- **Expense Tracking**: Categorized expense management
- **Auditing Tools**: Complete financial audit trails

### 🛡️ Security & Compliance
- **JWT Authentication**: Secure token-based authentication
- **Data Encryption**: End-to-end encryption for sensitive data
- **GDPR Compliance**: Data privacy and protection features
- **Regular Backups**: Automated data backup and recovery

## 🛠️ Technology Stack

### Backend
- **FastAPI**: Modern, fast web framework for building APIs
- **Python 3.11**: Robust, scalable backend language
- **PostgreSQL 15**: Reliable, feature-rich database
- **SQLAlchemy 2.0**: Powerful ORM with async support
- **Alembic**: Database migration management
- **JWT**: Secure authentication system
- **Redis**: High-performance caching
- **Celery**: Background task processing
- **Docker**: Containerized deployment

### Frontend
- **React 18**: Modern UI framework with concurrent features
- **TypeScript**: Type-safe JavaScript development
- **Vite**: Lightning-fast build tool and development server
- **Tailwind CSS**: Utility-first CSS framework
- **Zustand**: Lightweight state management
- **TanStack Query**: Server state management with caching
- **React Router**: Client-side routing
- **Headless UI**: Accessible UI components

## 🚀 Quick Start

### Prerequisites
- Node.js 18+
- Python 3.11+
- PostgreSQL 15+
- Docker & Docker Compose (optional)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/drtonylove1963/MinistryMate.git
   cd MinistryMate
   ```

2. **Backend Setup**
   ```bash
   cd backend
   pip install -r requirements.txt
   cp .env.example .env
   # Edit .env with your database credentials
   ```

3. **Database Setup**
   ```bash
   # Create database
   createdb ministrymate

   # Run migrations
   alembic upgrade head
   ```

4. **Frontend Setup**
   ```bash
   cd ../frontend
   npm install
   cp .env.example .env
   # Edit .env with your API URL
   ```

### Using Docker (Recommended)

1. **Clone and navigate to the project**
   ```bash
   git clone https://github.com/drtonylove1963/MinistryMate.git
   cd MinistryMate
   ```

2. **Start all services**
   ```bash
   docker-compose up --build
   ```

3. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

## 🏗️ Project Structure

```
MinistryMate/
├── backend/                    # FastAPI backend application
│   ├── app/
│   │   ├── main.py            # FastAPI application entry point
│   │   ├── config.py          # Configuration management
│   │   ├── api/v1/            # API endpoints
│   │   ├── core/              # Core utilities (security, permissions)
│   │   ├── crud/              # Database operations
│   │   ├── database/          # Database configuration
│   │   ├── middleware/        # Custom middleware
│   │   ├── models/            # SQLAlchemy models
│   │   └── schemas/           # Pydantic schemas
│   ├── alembic/               # Database migrations
│   ├── tests/                 # Test suite
│   └── docker-compose.yml     # Docker configuration
├── frontend/                  # React frontend application
│   ├── src/
│   │   ├── components/        # Reusable UI components
│   │   ├── hooks/             # Custom React hooks
│   │   ├── pages/             # Page components
│   │   ├── store/             # Zustand state stores
│   │   ├── lib/               # Utility libraries
│   │   ├── types/             # TypeScript type definitions
│   │   └── styles/            # Global styles
│   ├── public/                # Static assets
│   └── package.json           # Node.js dependencies
└── README.md                  # This file
```

## 🔧 Configuration

### Backend Environment Variables
```bash
# Database
DATABASE_URL=postgresql://username:password@localhost:5432/ministrymate
REDIS_URL=redis://localhost:6379

# Security
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# Application
ENVIRONMENT=development
DEBUG=true
```

### Frontend Environment Variables
```bash
VITE_API_BASE_URL=http://localhost:8000
VITE_APP_URL=http://localhost:3000
VITE_DEFAULT_CHURCH_SUBDOMAIN=demo
VITE_ENABLE_CHURCH_REGISTRATION=true
```

## 👥 User Roles

1. **Super Admin**: Full system access, can manage all churches
2. **Church Admin**: Manage single church, users, and settings
3. **Pastor**: Manage members, groups, and view reports
4. **Member**: Basic access, can view profile and make donations

## 📊 API Endpoints

### Authentication
- `POST /api/v1/auth/login` - User login
- `POST /api/v1/auth/register` - User registration
- `POST /api/v1/auth/register-church` - Church registration
- `POST /api/v1/auth/refresh` - Refresh access token

### Church Management
- `GET /api/v1/churches` - List churches
- `POST /api/v1/churches` - Create church
- `GET /api/v1/churches/{id}` - Get church details
- `PUT /api/v1/churches/{id}` - Update church

### Member Management
- `GET /api/v1/members` - List members
- `POST /api/v1/members` - Create member
- `GET /api/v1/members/{id}` - Get member details
- `PUT /api/v1/members/{id}` - Update member

### Donations
- `GET /api/v1/donations` - List donations
- `POST /api/v1/donations` - Create donation
- `GET /api/v1/donations/stats` - Get donation statistics

## 🧪 Testing

### Backend Tests
```bash
cd backend
pytest                          # Run all tests
pytest --cov=app               # Run with coverage
pytest tests/test_auth.py      # Run specific test file
```

### Frontend Tests
```bash
cd frontend
npm test                        # Run React tests
npm run test:coverage          # Run with coverage
```

## 🚀 Deployment

### Production Docker Setup
```bash
# Build and run production services
docker-compose --profile production up -d

# View logs
docker-compose logs -f
```

### Manual Deployment

#### Backend
1. Set up PostgreSQL database
2. Configure environment variables
3. Install Python dependencies
4. Run database migrations
5. Start the application with Gunicorn:
   ```bash
   gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker
   ```

#### Frontend
1. Build the React application:
   ```bash
   npm run build
   ```
2. Deploy the `dist/` folder to your web server
3. Configure environment variables in your hosting platform

## 🔒 Security Features

- **Password Hashing**: bcrypt with salt rounds
- **JWT Authentication**: Secure token-based authentication
- **Role-based Access Control**: Granular permissions
- **Data Encryption**: Sensitive data encryption at rest
- **SQL Injection Protection**: SQLAlchemy ORM
- **CORS**: Configurable cross-origin resource sharing
- **Rate Limiting**: API rate limiting protection

## 📈 Monitoring & Analytics

- **Health Checks**: Application health monitoring
- **Performance Metrics**: Response time and resource usage
- **Error Tracking**: Comprehensive error logging
- **User Analytics**: Usage statistics and reporting
- **Database Monitoring**: Query performance and connection pooling

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Commit your changes (`git commit -m 'Add amazing feature'`)
7. Push to the branch (`git push origin feature/amazing-feature`)
8. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Church Management Community**: For inspiration and feedback
- **Open Source Contributors**: For the amazing tools and libraries
- **Church Leaders**: For providing real-world requirements and use cases

## 📞 Support

For support and questions:
- Create an issue in the repository
- Check the API documentation at `/docs`
- Review the test files for usage examples

---

Built with ❤️ for churches and religious organizations worldwide.

MinistryMate © 2024 - All rights reserved.
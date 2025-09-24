# MinistryMate Frontend

A modern React application for church management, built with TypeScript, Vite, and Tailwind CSS.

## 🚀 Features

### Core Architecture
- **Multi-tenant Architecture**: Subdomain-based routing with church-specific branding
- **Modern Tech Stack**: React 18, TypeScript, Vite, React Router, TanStack Query, Zustand
- **Responsive Design**: Mobile-first approach with modern UI patterns
- **Type Safety**: Comprehensive TypeScript types matching backend schemas

### Authentication & Security
- **JWT Authentication**: Secure token-based authentication with refresh tokens
- **Role-Based Access Control**: Granular permissions for different user roles
- **Automatic Token Refresh**: Seamless session management
- **Protected Routes**: Secure routing with role-based access

### Church Management
- **Tenant Resolution**: Automatic subdomain detection and church identification
- **Dynamic Branding**: Church-specific colors, logos, and theming
- **Settings Management**: Configurable church preferences and settings

### User Interface
- **Modern UI Components**: Reusable, accessible components with Headless UI
- **Responsive Layout**: Adaptive design for all screen sizes
- **Dark Mode Support**: Built-in theme switching capabilities
- **Loading States**: Comprehensive loading indicators and error handling

### Data Management
- **State Management**: Zustand stores for global state management
- **API Integration**: Type-safe API client with comprehensive error handling
- **Caching**: Intelligent data caching with TanStack Query
- **Real-time Updates**: Optimistic updates and background synchronization

## 🛠️ Technology Stack

### Core Framework
- **React 18**: Modern React with hooks and concurrent features
- **TypeScript**: Full type safety with strict configuration
- **Vite**: Fast build tool and development server
- **React Router**: Client-side routing with nested routes

### State & Data Management
- **Zustand**: Lightweight state management
- **TanStack Query**: Server state management with caching
- **React Hook Form**: Performant form handling
- **Zod**: Schema validation

### Styling & UI
- **Tailwind CSS**: Utility-first CSS framework
- **Headless UI**: Accessible UI components
- **Heroicons**: Comprehensive icon library
- **CSS Variables**: Dynamic theming support

### Development Tools
- **ESLint**: Code linting and formatting
- **PostCSS**: CSS processing and autoprefixing
- **Path Aliases**: Clean import paths with `@/` prefix

## 📁 Project Structure

```
src/
├── components/           # Reusable UI components
│   ├── ui/              # Base UI components (Button, Input, etc.)
│   ├── layout/          # Layout components (Header, Sidebar, etc.)
│   ├── auth/            # Authentication components
│   ├── dashboard/       # Dashboard components
│   ├── members/         # Member management components
│   └── giving/          # Donation and giving components
├── hooks/               # Custom React hooks
├── pages/               # Page components
│   ├── auth/            # Authentication pages
│   ├── members/         # Member management pages
│   ├── giving/          # Giving and donation pages
│   ├── dashboard/       # Dashboard pages
│   └── settings/        # Settings pages
├── store/               # Zustand state stores
├── lib/                 # Utility libraries
├── types/               # TypeScript type definitions
└── styles/              # Global styles and CSS
```

## 🚀 Getting Started

### Prerequisites
- Node.js 18+
- npm, yarn, or pnpm

### Installation

1. **Install dependencies:**
```bash
npm install
# or
yarn install
# or
pnpm install
```

2. **Environment Setup:**
```bash
cp .env.example .env
```

Configure your environment variables in `.env`:
```env
VITE_API_BASE_URL=http://localhost:8000
VITE_APP_URL=http://localhost:3000
VITE_TOKEN_STORAGE_KEY=auth_token
VITE_REFRESH_TOKEN_STORAGE_KEY=refresh_token
VITE_DEFAULT_CHURCH_SUBDOMAIN=demo
VITE_ENABLE_CHURCH_REGISTRATION=true
```

3. **Development Server:**
```bash
npm run dev
# or
yarn dev
# or
pnpm dev
```

The application will be available at `http://localhost:3000`

### Building for Production

```bash
npm run build
# or
yarn build
# or
pnpm build
```

### Type Checking

```bash
npm run type-check
# or
yarn type-check
# or
pnpm type-check
```

### Linting

```bash
npm run lint
# or
yarn lint
# or
pnpm lint
```

## 🔐 Authentication

The application uses JWT-based authentication with the following flow:

1. **Login**: User submits credentials → Backend validates → Returns JWT tokens
2. **Storage**: Tokens stored securely in localStorage
3. **Auto-refresh**: Automatic token refresh before expiration
4. **Protected Routes**: Routes wrapped with authentication checks
5. **Role-based Access**: Different permissions based on user roles

### User Roles
- **Super Admin**: Full system access, can manage all churches
- **Church Admin**: Manage single church, users, and settings
- **Pastor**: Manage members, groups, and view reports
- **Member**: Basic access, can view profile and make donations

## 🏢 Multi-Tenant Architecture

### Subdomain Resolution
- Automatic detection of church subdomain from URL
- Fallback to environment variable for development
- Dynamic branding based on current church

### Church Branding
- Dynamic CSS variables for church colors
- Custom logos and favicon support
- Church-specific settings and preferences

### Tenant Isolation
- All API requests include tenant headers
- Data isolation between churches
- Church-specific user management

## 🎨 Styling & Theming

### Tailwind CSS Configuration
- Custom color system with CSS variables
- Responsive breakpoints and utilities
- Church-specific theming support

### Component Library
- Reusable UI components with consistent styling
- Accessible markup with ARIA labels
- Hover, focus, and disabled states

### Dark Mode Support
- Built-in dark mode toggle
- System preference detection
- Smooth theme transitions

## 📊 Data Management

### API Integration
- Type-safe API client with axios
- Automatic token injection
- Comprehensive error handling
- Request/response interceptors

### State Management
- Zustand stores for global state
- Persistent state with localStorage
- Type-safe actions and selectors

### Data Fetching
- TanStack Query for server state
- Automatic caching and background updates
- Optimistic updates and retry logic
- Pagination and infinite scrolling support

## 📱 Responsive Design

### Mobile-First Approach
- Optimized for mobile devices
- Touch-friendly interface
- Swipe gestures and mobile navigation

### Breakpoints
- **sm**: 640px and up
- **md**: 768px and up
- **lg**: 1024px and up
- **xl**: 1280px and up
- **2xl**: 1536px and up

### Adaptive Components
- Collapsible navigation sidebar
- Responsive data tables
- Mobile-optimized forms
- Touch-friendly buttons and controls

## 🔧 Configuration

### Environment Variables
- `VITE_API_BASE_URL`: Backend API URL
- `VITE_APP_URL`: Frontend application URL
- `VITE_TOKEN_STORAGE_KEY`: LocalStorage key for auth token
- `VITE_DEFAULT_CHURCH_SUBDOMAIN`: Default church subdomain for development
- `VITE_ENABLE_CHURCH_REGISTRATION`: Enable church registration feature

### Development Configuration
- Vite development server with proxy configuration
- Hot module replacement (HMR)
- Source maps for debugging
- Path aliases for clean imports

### Build Configuration
- Optimized production builds
- Code splitting and lazy loading
- Asset optimization and compression
- Service worker support (future)

## 📝 Development Guidelines

### Code Style
- Follow TypeScript strict mode
- Use functional components with hooks
- Prefer composition over inheritance
- Write descriptive component and function names

### File Organization
- Group related files together
- Use consistent naming conventions
- Keep components small and focused
- Separate concerns (UI, logic, data)

### Error Handling
- Comprehensive error boundaries
- User-friendly error messages
- Graceful fallbacks for failed operations
- Detailed error logging for debugging

### Performance
- Lazy load routes and components
- Optimize images and assets
- Use React.memo and useMemo appropriately
- Implement virtualization for large lists

## 🚀 Deployment

### Static Site Deployment
The application can be deployed to any static hosting service:
- Vercel
- Netlify
- GitHub Pages
- AWS S3 + CloudFront

### Build Process
1. Run `npm run build` to create optimized build
2. Upload `dist/` folder to your hosting service
3. Configure environment variables in hosting platform
4. Set up proper routing for client-side navigation

### Environment Configuration
- Production environment variables
- API endpoints configuration
- Church subdomain routing setup
- SSL/HTTPS configuration

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **React Team**: For the amazing React framework
- **Vite Team**: For the lightning-fast build tool
- **Tailwind CSS**: For the utility-first CSS framework
- **Headless UI**: For the accessible UI components
- **Church Management Community**: For inspiration and feedback

---

Built with ❤️ for churches and religious organizations worldwide.
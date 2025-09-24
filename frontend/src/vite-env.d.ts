/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_API_BASE_URL: string
  readonly VITE_APP_URL: string
  readonly VITE_TOKEN_STORAGE_KEY: string
  readonly VITE_REFRESH_TOKEN_STORAGE_KEY: string
  readonly VITE_TOKEN_EXPIRY_HOURS: string
  readonly VITE_DEFAULT_CHURCH_SUBDOMAIN: string
  readonly VITE_ENABLE_CHURCH_REGISTRATION: string
  readonly VITE_STRIPE_PUBLISHABLE_KEY: string
  readonly VITE_ENABLE_SANDBOX_MODE: string
  readonly VITE_DEV_MODE: string
  readonly VITE_ENABLE_DEBUG_LOGGING: string
}

interface ImportMeta {
  readonly env: ImportMetaEnv
}
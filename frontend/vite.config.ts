import { defineConfig, loadEnv } from 'vite'
import react from '@vitejs/plugin-react'
import path from 'path'

// https://vitejs.dev/config/
export default defineConfig(({ command, mode }) => {
  // Load environment variables based on mode
  const env = loadEnv(mode, process.cwd(), '')

  // Docker-specific configuration
  const isDocker = env.VITE_DOCKER_ENV === 'true'
  const isProduction = mode === 'production'

  return {
    plugins: [react()],
    resolve: {
      alias: {
        '@': path.resolve(__dirname, './src'),
        '@/components': path.resolve(__dirname, './src/components'),
        '@/pages': path.resolve(__dirname, './src/pages'),
        '@/hooks': path.resolve(__dirname, './src/hooks'),
        '@/store': path.resolve(__dirname, './src/store'),
        '@/lib': path.resolve(__dirname, './src/lib'),
        '@/types': path.resolve(__dirname, './src/types'),
        '@/styles': path.resolve(__dirname, './src/styles'),
      },
    },

    // Server configuration for development
    server: {
      port: 3000,
      host: '0.0.0.0', // Required for Docker
      strictPort: true,
      watch: {
        usePolling: isDocker, // Required for Docker on some systems
      },
      proxy: {
        // API proxy configuration - works in both Docker and local development
        '/api': {
          target: env.VITE_API_BASE_URL || 'http://localhost:8000',
          changeOrigin: true,
          secure: false,
          rewrite: (path) => path,
          configure: (proxy, _options) => {
            proxy.on('error', (err, _req, _res) => {
              console.log('proxy error', err)
            })
            proxy.on('proxyReq', (proxyReq, req, _res) => {
              if (env.VITE_ENABLE_DEBUG_LOGGING === 'true') {
                console.log('Sending Request to the Target:', req.method, req.url)
              }
            })
            proxy.on('proxyRes', (proxyRes, req, _res) => {
              if (env.VITE_ENABLE_DEBUG_LOGGING === 'true') {
                console.log('Received Response from the Target:', proxyRes.statusCode, req.url)
              }
            })
          },
        },
      },
    },

    // Build configuration for production
    build: {
      outDir: 'dist',
      sourcemap: !isProduction, // Only generate sourcemaps in development
      minify: isProduction,
      rollupOptions: {
        output: {
          manualChunks: {
            vendor: ['react', 'react-dom'],
            router: ['react-router-dom'],
            state: ['zustand'],
            query: ['@tanstack/react-query'],
            forms: ['react-hook-form'],
          },
        },
      },
      // Generate manifest for better caching
      manifest: true,
      chunkSizeWarningLimit: 1000,
    },

    // Optimize dependencies
    optimizeDeps: {
      include: ['react', 'react-dom', 'react-router-dom', 'zustand', '@tanstack/react-query'],
    },

    // CSS configuration
    css: {
      devSourcemap: !isProduction,
    },

    // Preview server configuration
    preview: {
      port: 3000,
      host: '0.0.0.0',
    },

    // Define global constants for build time
    define: {
      __APP_ENV__: JSON.stringify(env.VITE_APP_ENV || mode),
      __DOCKER_ENV__: JSON.stringify(isDocker),
    },
  }
})
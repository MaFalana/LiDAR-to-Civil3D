/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  async rewrites() {
    return [
      {
        source: '/api/process/:path*',
        destination: process.env.PROCESSING_API_URL || 'http://localhost:8000/api/process/:path*',
      },
    ];
  },
}

module.exports = nextConfig
import Head from 'next/head'
import Image from 'next/image'

interface LayoutProps {
  children: React.ReactNode
  title?: string
}

export default function Layout({ children, title = 'LiDAR to Civil3D' }: LayoutProps) {
  return (
    <>
      <Head>
        <title>{title}</title>
        <meta name="description" content="Convert LiDAR point clouds to Civil3D surfaces" />
        <link rel="icon" href="/favicon.ico" />
      </Head>
      
      <div className="min-h-screen flex flex-col">
        <header className="bg-gradient-to-r from-hwc-dark to-gray-900 text-white shadow-2xl">
          <div className="container mx-auto px-6 py-6">
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-6">
                <div className="bg-white rounded-xl p-2 shadow-lg">
                  <Image 
                    src="/HWC Logo_4c.png" 
                    alt="HWC Logo" 
                    width={100} 
                    height={40}
                    className="h-8 w-auto"
                  />
                </div>
                <div>
                  <h1 className="text-2xl font-bold tracking-wide">LiDAR Surface Generator</h1>
                  <p className="text-sm text-gray-300 mt-1">Professional Point Cloud Processing</p>
                </div>
              </div>
            </div>
          </div>
        </header>
        
        <main className="flex-1 container mx-auto px-6 py-12">
          {children}
        </main>
        
        <footer className="bg-gradient-to-r from-hwc-gray to-gray-800 text-white py-8 mt-12">
          <div className="container mx-auto px-6 text-center">
            <p className="text-sm opacity-80">© {new Date().getFullYear()} HWC Engineering. All rights reserved.</p>
            <p className="text-xs mt-2 opacity-60">Transforming LiDAR data into actionable surfaces</p>
          </div>
        </footer>
      </div>
    </>
  )
}
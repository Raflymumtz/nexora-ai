import Link from 'next/link'
import { Button } from '@/components/ui/button'
import { MessageSquare, Bot, Zap, Shield, BarChart, Globe } from 'lucide-react'

export default function LandingPage() {
  return (
    <div className="flex flex-col min-h-screen">
      <header className="border-b">
        <div className="container mx-auto px-4 py-4 flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <MessageSquare className="h-8 w-8" />
            <span className="text-2xl font-bold">Nexora AI</span>
          </div>
          <nav className="flex items-center space-x-6">
            <Link href="/login" className="text-sm font-medium hover:underline">
              Login
            </Link>
            <Link href="/register">
              <Button>Get Started</Button>
            </Link>
          </nav>
        </div>
      </header>

      <main className="flex-1">
        <section className="py-20 md:py-32">
          <div className="container mx-auto px-4 text-center">
            <h1 className="text-4xl md:text-6xl font-bold tracking-tight mb-6">
              AI Customer Support That Actually<br />Knows Your Business
            </h1>
            <p className="text-xl text-muted-foreground mb-8 max-w-2xl mx-auto">
              Resolve customer questions automatically using your documents, data, orders and tools — 
              while keeping humans in control.
            </p>
            <div className="flex items-center justify-center space-x-4">
              <Link href="/register">
                <Button size="lg">Start Free Trial</Button>
              </Link>
              <Link href="/demo">
                <Button size="lg" variant="outline">View Demo</Button>
              </Link>
            </div>
          </div>
        </section>

        <section className="py-20 bg-muted/50">
          <div className="container mx-auto px-4">
            <h2 className="text-3xl font-bold text-center mb-12">
              Omnichannel AI Support
            </h2>
            <div className="grid md:grid-cols-3 gap-8">
              <div className="bg-card p-6 rounded-lg border">
                <Globe className="h-12 w-12 mb-4 text-primary" />
                <h3 className="text-xl font-semibold mb-2">Website Chat</h3>
                <p className="text-muted-foreground">
                  Embeddable widget that responds instantly to customer questions using your knowledge base.
                </p>
              </div>
              <div className="bg-card p-6 rounded-lg border">
                <MessageSquare className="h-12 w-12 mb-4 text-primary" />
                <h3 className="text-xl font-semibold mb-2">WhatsApp & Telegram</h3>
                <p className="text-muted-foreground">
                  Connect your messaging channels and provide AI support where your customers are.
                </p>
              </div>
              <div className="bg-card p-6 rounded-lg border">
                <Bot className="h-12 w-12 mb-4 text-primary" />
                <h3 className="text-xl font-semibold mb-2">Human Handoff</h3>
                <p className="text-muted-foreground">
                  Seamlessly escalate to human agents when AI confidence is low or customer requests it.
                </p>
              </div>
            </div>
          </div>
        </section>

        <section className="py-20">
          <div className="container mx-auto px-4">
            <h2 className="text-3xl font-bold text-center mb-12">
              Powerful Features
            </h2>
            <div className="grid md:grid-cols-2 gap-12">
              <div className="flex space-x-4">
                <Zap className="h-8 w-8 text-primary flex-shrink-0" />
                <div>
                  <h3 className="text-xl font-semibold mb-2">RAG-Powered Knowledge</h3>
                  <p className="text-muted-foreground">
                    Upload PDFs, documents, and FAQs. AI retrieves and cites accurate information automatically.
                  </p>
                </div>
              </div>
              <div className="flex space-x-4">
                <Shield className="h-8 w-8 text-primary flex-shrink-0" />
                <div>
                  <h3 className="text-xl font-semibold mb-2">Enterprise Security</h3>
                  <p className="text-muted-foreground">
                    Multi-tenant architecture, role-based access control, and complete data isolation.
                  </p>
                </div>
              </div>
              <div className="flex space-x-4">
                <BarChart className="h-8 w-8 text-primary flex-shrink-0" />
                <div>
                  <h3 className="text-xl font-semibold mb-2">Analytics & Insights</h3>
                  <p className="text-muted-foreground">
                    Track AI resolution rates, customer satisfaction, and identify knowledge gaps.
                  </p>
                </div>
              </div>
              <div className="flex space-x-4">
                <MessageSquare className="h-8 w-8 text-primary flex-shrink-0" />
                <div>
                  <h3 className="text-xl font-semibold mb-2">Business Tools Integration</h3>
                  <p className="text-muted-foreground">
                    Check orders, create tickets, manage bookings - all through natural conversation.
                  </p>
                </div>
              </div>
            </div>
          </div>
        </section>
      </main>

      <footer className="border-t py-8">
        <div className="container mx-auto px-4 text-center text-muted-foreground">
          <p>&copy; 2024 Nexora AI. Built for modern customer service.</p>
        </div>
      </footer>
    </div>
  )
}

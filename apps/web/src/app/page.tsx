import Link from 'next/link'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import {
  MessageSquare,
  Bot,
  Zap,
  Shield,
  BarChart,
  Globe,
  ArrowRight,
  Sparkles,
  CheckCircle2,
} from 'lucide-react'

const channels = [
  {
    icon: Globe,
    title: 'Website Chat',
    description: 'An embeddable widget that answers customer questions instantly using your knowledge base.',
  },
  {
    icon: MessageSquare,
    title: 'WhatsApp & Telegram',
    description: 'Connect your messaging channels and provide AI support where your customers already are.',
  },
  {
    icon: Bot,
    title: 'Human Handoff',
    description: 'Seamlessly escalate to human agents when AI confidence is low or a customer requests it.',
  },
]

const features = [
  {
    icon: Zap,
    title: 'RAG-Powered Knowledge',
    description: 'Upload PDFs, documents, and FAQs. The AI retrieves and cites accurate information automatically.',
  },
  {
    icon: Shield,
    title: 'Enterprise Security',
    description: 'Multi-tenant architecture, role-based access control, and complete data isolation.',
  },
  {
    icon: BarChart,
    title: 'Analytics & Insights',
    description: 'Track AI resolution rates, customer satisfaction, and identify knowledge gaps over time.',
  },
  {
    icon: MessageSquare,
    title: 'Business Tools Integration',
    description: 'Check orders, create tickets, manage bookings — all through natural conversation.',
  },
]

export default function LandingPage() {
  return (
    <div className="flex flex-col min-h-screen">
      <header className="sticky top-0 z-40 border-b bg-background/80 backdrop-blur">
        <div className="container mx-auto px-4 py-4 flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-gradient-brand">
              <MessageSquare className="h-5 w-5 text-white" />
            </div>
            <span className="text-xl font-bold">Nexora AI</span>
          </div>
          <nav className="flex items-center space-x-6">
            <Link href="/login" className="text-sm font-medium text-muted-foreground hover:text-foreground transition-colors">
              Login
            </Link>
            <Link href="/register">
              <Button>
                Get Started
                <ArrowRight className="ml-1.5 h-4 w-4" />
              </Button>
            </Link>
          </nav>
        </div>
      </header>

      <main className="flex-1">
        <section className="relative overflow-hidden py-24 md:py-36">
          <div className="absolute inset-0 bg-grid-pattern [mask-image:radial-gradient(ellipse_60%_50%_at_50%_0%,black,transparent)]" />
          <div className="container relative mx-auto px-4 text-center">
            <div className="mx-auto mb-6 inline-flex items-center gap-2 rounded-full border bg-card px-4 py-1.5 text-sm font-medium shadow-sm">
              <Sparkles className="h-3.5 w-3.5 text-primary" />
              RAG-powered, human-in-the-loop customer service
            </div>
            <h1 className="text-4xl md:text-6xl font-bold tracking-tight mb-6">
              AI Customer Support That<br />
              <span className="text-gradient-brand">Actually Knows Your Business</span>
            </h1>
            <p className="text-xl text-muted-foreground mb-8 max-w-2xl mx-auto">
              Resolve customer questions automatically using your documents, data, orders and tools —
              while keeping humans in control.
            </p>
            <div className="flex items-center justify-center gap-4">
              <Link href="/register">
                <Button size="lg" className="shadow-lg shadow-primary/20">
                  Start Free Trial
                  <ArrowRight className="ml-1.5 h-4 w-4" />
                </Button>
              </Link>
              <Link href="/login">
                <Button size="lg" variant="outline">View Dashboard</Button>
              </Link>
            </div>
            <div className="mt-10 flex flex-wrap items-center justify-center gap-x-8 gap-y-2 text-sm text-muted-foreground">
              {['No credit card required', 'Multi-channel from day one', 'Deploy with Docker in minutes'].map((item) => (
                <div key={item} className="flex items-center gap-1.5">
                  <CheckCircle2 className="h-4 w-4 text-primary" />
                  {item}
                </div>
              ))}
            </div>
          </div>
        </section>

        <section className="py-20 bg-muted/40 border-y">
          <div className="container mx-auto px-4">
            <div className="text-center mb-12">
              <Badge variant="secondary" className="mb-3">Omnichannel</Badge>
              <h2 className="text-3xl font-bold">One AI agent, every channel</h2>
            </div>
            <div className="grid md:grid-cols-3 gap-6">
              {channels.map((channel) => (
                <div key={channel.title} className="group bg-card p-6 rounded-xl border shadow-sm transition-all hover:shadow-md hover:-translate-y-0.5">
                  <div className="mb-4 flex h-12 w-12 items-center justify-center rounded-lg bg-gradient-brand text-white transition-transform group-hover:scale-105">
                    <channel.icon className="h-6 w-6" />
                  </div>
                  <h3 className="text-xl font-semibold mb-2">{channel.title}</h3>
                  <p className="text-muted-foreground">{channel.description}</p>
                </div>
              ))}
            </div>
          </div>
        </section>

        <section className="py-20">
          <div className="container mx-auto px-4">
            <div className="text-center mb-12">
              <Badge variant="secondary" className="mb-3">Platform</Badge>
              <h2 className="text-3xl font-bold">Powerful features, out of the box</h2>
            </div>
            <div className="grid md:grid-cols-2 gap-x-12 gap-y-10">
              {features.map((feature) => (
                <div key={feature.title} className="flex space-x-4">
                  <div className="flex h-11 w-11 flex-shrink-0 items-center justify-center rounded-lg bg-accent text-accent-foreground">
                    <feature.icon className="h-5 w-5" />
                  </div>
                  <div>
                    <h3 className="text-xl font-semibold mb-2">{feature.title}</h3>
                    <p className="text-muted-foreground">{feature.description}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </section>

        <section className="py-20">
          <div className="container mx-auto px-4">
            <div className="rounded-2xl bg-gradient-brand px-8 py-14 text-center text-white shadow-xl">
              <h2 className="text-3xl font-bold mb-3">Ready to automate your customer support?</h2>
              <p className="text-white/80 mb-8 max-w-xl mx-auto">
                Create your organization, connect a knowledge base, and go live in minutes.
              </p>
              <Link href="/register">
                <Button size="lg" variant="secondary" className="shadow-lg">
                  Start Free Trial
                  <ArrowRight className="ml-1.5 h-4 w-4" />
                </Button>
              </Link>
            </div>
          </div>
        </section>
      </main>

      <footer className="border-t py-8">
        <div className="container mx-auto px-4 flex flex-col sm:flex-row items-center justify-between gap-4 text-sm text-muted-foreground">
          <div className="flex items-center space-x-2">
            <MessageSquare className="h-4 w-4" />
            <span>Nexora AI</span>
          </div>
          <p>&copy; {new Date().getFullYear()} Nexora AI. Built for modern customer service.</p>
        </div>
      </footer>
    </div>
  )
}

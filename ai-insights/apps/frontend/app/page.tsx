import { Header } from "@/components/header";
import { Button } from "@/components/ui/button";
import Link from "next/link";

export default function Home() {
  return (
    <div className="flex flex-col min-h-screen">
      <Header />
      <main className="flex-1 flex flex-col items-center justify-center text-center p-4">
        <h1 className="text-4xl md:text-6xl font-bold tracking-tighter mb-4">
          Unlock Insights from Your Conversations
        </h1>
        <p className="max-w-2xl text-lg text-muted-foreground mb-8">
          Upload audio, video, or text files. We'll transcribe and analyze them
          to give you summaries, sentiment analysis, and key topics.
        </p>
        <Link href="/dashboard">
          <Button size="lg">Get Started for Free</Button>
        </Link>
      </main>
      <footer className="text-center p-4 border-t">
        <p className="text-sm text-muted-foreground">© 2025 AI Insights. All rights reserved.</p>
      </footer>
    </div>
  );
}

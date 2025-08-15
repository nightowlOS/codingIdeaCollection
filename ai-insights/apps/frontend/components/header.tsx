import Link from "next/link";
import { UserButton, SignedIn, SignedOut } from "@clerk/nextjs";
import { Button } from "@/components/ui/button";
import { useAuth } from "@clerk/nextjs";
import axios from "axios";
import { useState } from "react";

export function Header() {
  const { getToken } = useAuth();
  const [isRedirecting, setIsRedirecting] = useState(false);

  const handleUpgrade = async () => {
    setIsRedirecting(true);
    try {
      const token = await getToken();
      const response = await axios.post(
        "/api/v1/payments/create-checkout-session",
        {},
        {
          headers: { Authorization: `Bearer ${token}` },
          baseURL: process.env.NEXT_PUBLIC_API_BASE_URL,
        }
      );
      window.location.href = response.data.url;
    } catch (error) {
      console.error("Failed to create checkout session:", error);
      setIsRedirecting(false);
      // TODO: Show an error toast to the user
    }
  };

  return (
    <header className="border-b">
      <div className="container mx-auto flex items-center justify-between p-4">
        <Link href="/" className="text-2xl font-bold tracking-tight">
          AI Insights
        </Link>
        <div className="flex items-center gap-4">
          <SignedIn>
            <Button onClick={handleUpgrade} disabled={isRedirecting}>
              {isRedirecting ? "Redirecting..." : "Upgrade to Pro"}
            </Button>
            <Link href="/dashboard">
              <Button variant="ghost">Dashboard</Button>
            </Link>
            <UserButton afterSignOutUrl="/" />
          </SignedIn>
          <SignedOut>
            <Link href="/sign-in">
              <Button variant="ghost">Sign In</Button>
            </Link>
            <Link href="/sign-up">
              <Button>Get Started</Button>
            </Link>
          </SignedOut>
        </div>
      </div>
    </header>
  );
}

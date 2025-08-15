"use client"

import { useAuth, useUser } from '@clerk/nextjs'
import posthog from 'posthog-js'
import { PostHogProvider } from 'posthog-js/react'
import { useEffect } from 'react'

if (typeof window !== 'undefined') {
  posthog.init(process.env.NEXT_PUBLIC_POSTHOG_KEY!, {
    api_host: process.env.NEXT_PUBLIC_POSTHOG_HOST,
    person_profiles: 'identified_only', // or 'always' to create profiles for anonymous users
  })
}

export function CSPostHogProvider({ children }: { children: React.ReactNode }) {
    return (
        <PostHogProvider client={posthog}>
            <PostHogAuthWrapper>
                {children}
            </PostHogAuthWrapper>
        </PostHogProvider>
    )
}

function PostHogAuthWrapper({ children }: { children: React.ReactNode }) {
    const { user } = useUser();
    const { isSignedIn } = useAuth();

    useEffect(() => {
        if (isSignedIn && user) {
            posthog.identify(user.id, {
                email: user.primaryEmailAddress?.emailAddress,
                name: user.fullName,
            });
        } else if (!isSignedIn) {
            posthog.reset();
        }
    }, [user, isSignedIn]);

    return children;
}

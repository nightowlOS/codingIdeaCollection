"use client";

import { useEffect, useState } from "react";
import { useAuth } from "@clerk/nextjs";
import axios from "axios";
import { usePostHog } from "posthog-js/react";
import { Header } from "@/components/header";
import { notFound } from "next/navigation";
import { SentimentChart } from "@/components/charts/sentiment-chart";
import { Keywords } from "@/components/keywords";
import { Summary } from "@/components/summary";
import { Button } from "@/components/ui/button";

// Define a type for our analysis results
interface Analysis {
    kind: "summary" | "sentiment" | "keywords";
    payload: any;
}

interface DocumentStatus {
    id: string;
    status: string;
    analyses: Analysis[];
}

export default function DocumentPage({ params }: { params: { id: string } }) {
    const [documentStatus, setDocumentStatus] = useState<DocumentStatus | null>(null);
    const [isLoading, setIsLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);
    const { getToken } = useAuth();
    const posthog = usePostHog();

    useEffect(() => {
        const fetchStatus = async () => {
            try {
                const token = await getToken();
                const response = await axios.get(`/api/v1/documents/${params.id}/status`, {
                    headers: { Authorization: `Bearer ${token}` },
                    baseURL: process.env.NEXT_PUBLIC_API_BASE_URL,
                });
                setDocumentStatus(response.data);
                if (response.data.status === 'DONE') {
                    posthog.capture('analysis_done', { document_id: params.id });
                }
            } catch (err: any) {
                if (err.response?.status === 404) {
                    notFound();
                }
                setError(err.response?.data?.detail || "Failed to fetch document status.");
            } finally {
                setIsLoading(false);
            }
        };

        fetchStatus();
        // TODO: Add polling here to refresh the data automatically
    }, [params.id, getToken, posthog]);

    if (isLoading) {
        return (
            <div className="flex flex-col min-h-screen">
                <Header />
                <main className="flex-1 container mx-auto p-4">
                    <p>Loading analysis...</p>
                </main>
            </div>
        );
    }

    if (error) {
        return (
            <div className="flex flex-col min-h-screen">
                <Header />
                <main className="flex-1 container mx-auto p-4">
                    <p className="text-red-500">{error}</p>
                </main>
            </div>
        );
    }

    if (!documentStatus) {
        return notFound();
    }

    const summaryData = documentStatus.analyses.find(a => a.kind === 'summary')?.payload;
    const sentimentData = documentStatus.analyses.find(a => a.kind === 'sentiment')?.payload;
    const keywordsData = documentStatus.analyses.find(a => a.kind === 'keywords')?.payload;

    const handleExport = () => {
        if (!sentimentData && !keywordsData) {
            alert("No data to export.");
            return;
        }

        posthog.capture('export_csv', { document_id: params.id });

        let csvContent = "data:text/csv;charset=utf-8,";

        // Add sentiment data
        if (sentimentData) {
            csvContent += "Sentiment Analysis\nTimestamp (s),Score\n";
            sentimentData.forEach((row: any) => {
                csvContent += `${row.ts},${row.score}\n`;
            });
            csvContent += "\n"; // Add a blank line for separation
        }

        // Add keywords data
        if (keywordsData) {
            csvContent += "Keywords\n";
            keywordsData.forEach((keyword: string) => {
                csvContent += `${keyword}\n`;
            });
        }

        const encodedUri = encodeURI(csvContent);
        const link = document.createElement("a");
        link.setAttribute("href", encodedUri);
        link.setAttribute("download", `ai-insights-export-${params.id}.csv`);
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
    }

    return (
        <div className="flex flex-col min-h-screen">
            <Header />
            <main className="flex-1 container mx-auto p-4">
                <div className="flex justify-between items-center mb-4">
                    <h1 className="text-3xl font-bold">Analysis Results</h1>
                    <Button onClick={handleExport}>Export to CSV</Button>
                </div>
                <p className="mb-8">Status: {documentStatus.status}</p>

                <div className="space-y-8">
                    {summaryData && (
                        <section>
                            <h2 className="text-2xl font-semibold border-b pb-2 mb-4">Summary</h2>
                            <Summary markdownContent={summaryData.summary_markdown} />
                        </section>
                    )}

                    {keywordsData && (
                        <section>
                            <h2 className="text-2xl font-semibold border-b pb-2 mb-4">Keywords</h2>
                            <Keywords keywords={keywordsData} />
                        </section>
                    )}

                    {sentimentData && (
                        <section>
                            <h2 className="text-2xl font-semibold border-b pb-2 mb-4">Sentiment Analysis</h2>
                            <SentimentChart data={sentimentData} />
                        </section>
                    )}
                </div>
            </main>
        </div>
    );
}

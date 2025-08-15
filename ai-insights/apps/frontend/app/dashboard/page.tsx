"use client";

import { Header } from "@/components/header";
import { Uploader } from "@/components/uploader";
import { DocumentList } from "@/components/document-list";
import { useState } from "react";

export default function DashboardPage() {
  // This state is used to trigger a refresh of the DocumentList
  const [uploadCount, setUploadCount] = useState(0);

  const handleUploadSuccess = () => {
    setUploadCount(prev => prev + 1);
  };

  return (
    <div className="flex flex-col min-h-screen">
      <Header />
      <main className="flex-1 container mx-auto p-4">
        <h1 className="text-3xl font-bold mb-4">Dashboard</h1>
        <div className="grid gap-8">
            <Uploader onUploadSuccess={handleUploadSuccess} />
            {/* The key prop is a trick to force a re-render and re-fetch of the component */}
            <DocumentList key={uploadCount} />
        </div>
      </main>
    </div>
  );
}

"use client";

import { useEffect, useState } from "react";
import { useAuth } from "@clerk/nextjs";
import axios from "axios";
import { FileText, Clock, CheckCircle, XCircle } from "lucide-react";

// Define a type for our document
interface Document {
  id: string;
  filename: string;
  status: "UPLOADED" | "QUEUED" | "PROCESSING" | "DONE" | "ERROR";
  created_at: string;
}

export function DocumentList() {
  const [documents, setDocuments] = useState<Document[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const { getToken } = useAuth();

  const fetchDocuments = async () => {
    try {
      const token = await getToken();
      const response = await axios.get("/api/v1/documents/", {
        headers: {
          Authorization: `Bearer ${token}`,
        },
        baseURL: process.env.NEXT_PUBLIC_API_BASE_URL,
      });
      setDocuments(response.data);
    } catch (err: any) {
      setError(err.response?.data?.detail || "Failed to fetch documents.");
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchDocuments();
  }, []);

  if (isLoading) return <p>Loading documents...</p>;
  if (error) return <p className="text-red-500">{error}</p>;

  const getStatusIcon = (status: Document['status']) => {
    switch (status) {
      case "PROCESSING":
      case "QUEUED":
        return <Clock className="h-4 w-4 text-yellow-500" />;
      case "DONE":
        return <CheckCircle className="h-4 w-4 text-green-500" />;
      case "ERROR":
        return <XCircle className="h-4 w-4 text-red-500" />;
      default:
        return <Clock className="h-4 w-4 text-gray-500" />;
    }
  }

  return (
    <div className="mt-8">
        <h2 className="text-2xl font-bold mb-4">Your Documents</h2>
        {documents.length === 0 ? (
            <p>You haven't uploaded any documents yet.</p>
        ) : (
            <ul className="space-y-4">
            {documents.map((doc) => (
                <Link href={`/dashboard/document/${doc.id}`} key={doc.id}>
                    <li className="flex items-center justify-between p-4 border rounded-lg hover:bg-accent transition-colors">
                        <div className="flex items-center gap-4">
                            <FileText className="h-6 w-6 text-primary" />
                            <div>
                                <p className="font-medium">{doc.filename}</p>
                                <p className="text-sm text-muted-foreground">
                                    Uploaded on {new Date(doc.created_at).toLocaleDateString()}
                                </p>
                            </div>
                        </div>
                        <div className="flex items-center gap-2 text-sm text-muted-foreground">
                            {getStatusIcon(doc.status)}
                            <span>{doc.status}</span>
                        </div>
                    </li>
                </Link>
            ))}
            </ul>
        )}
    </div>
  );
}

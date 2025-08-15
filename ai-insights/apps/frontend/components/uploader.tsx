"use client";

import { useState } from "react";
import { useAuth } from "@clerk/nextjs";
import axios from "axios";
import { Button } from "@/components/ui/button";
import { Upload } from "lucide-react";
import { usePostHog } from "posthog-js/react";

// This component will need a way to trigger a refresh of the document list
// We can pass a function as a prop to do this.
type UploaderProps = {
  onUploadSuccess: () => void;
};

export function Uploader({ onUploadSuccess }: UploaderProps) {
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const { getToken } = useAuth();
  const posthog = usePostHog();

  const handleFileChange = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    setIsUploading(true);
    setError(null);
    posthog.capture("upload_started", { file_size: file.size, file_type: file.type });

    try {
      const token = await getToken();
      const formData = new FormData();
      formData.append("file", file);

      await axios.post("/api/v1/documents/upload", formData, {
        headers: {
          "Content-Type": "multipart/form-data",
          Authorization: `Bearer ${token}`,
        },
        baseURL: process.env.NEXT_PUBLIC_API_BASE_URL,
      });

      onUploadSuccess();
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || "An error occurred during upload.";
      setError(errorMessage);
      if (err.response?.status === 402) {
        posthog.capture("paywall_view", { source: "upload_attempt" });
      }
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <div className="p-6 border-2 border-dashed rounded-lg text-center">
      <label htmlFor="file-upload" className="cursor-pointer">
        <Upload className="mx-auto h-12 w-12 text-muted-foreground" />
        <p className="mt-2 text-sm text-muted-foreground">
          Drag 'n' drop a file here, or click to select a file
        </p>
        <p className="text-xs text-muted-foreground">
          MP3, WAV, MP4, M4A, TXT, MD, PDF
        </p>
      </label>
      <input
        id="file-upload"
        name="file-upload"
        type="file"
        className="sr-only"
        onChange={handleFileChange}
        disabled={isUploading}
        accept=".mp3,.wav,.mp4,.m4a,.txt,.md,.pdf"
      />
      {isUploading && <p className="mt-4 text-sm">Uploading...</p>}
      {error && <p className="mt-4 text-sm text-red-500">{error}</p>}
    </div>
  );
}

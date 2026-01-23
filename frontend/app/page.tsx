"use client";

import { useState } from "react";
import { motion } from "framer-motion";
import { Upload, FileText, ArrowRight, CheckCircle, AlertTriangle } from "lucide-react";
import { useRouter } from "next/navigation";

export default function Home() {
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const router = useRouter();

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
    }
  };

  const handleUpload = async () => {
    if (!file) return;

    setUploading(true);
    const formData = new FormData();
    formData.append("file", file);

    try {
      // 1. Upload File
      const uploadRes = await fetch("http://localhost:8000/api/upload", {
        method: "POST",
        body: formData,
      });

      if (!uploadRes.ok) throw new Error("Upload failed");
      const uploadData = await uploadRes.json();
      const textContent = uploadData.text_content;

      // 2. Start Validation
      const validateRes = await fetch("http://localhost:8000/api/validate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          text_content: textContent,
          venture_name: file.name.replace(/\.[^/.]+$/, "")
        }),
      });

      if (!validateRes.ok) throw new Error("Validation start failed");
      const validateData = await validateRes.json();

      // 3. Redirect to Report
      router.push(`/report/${validateData.report_id}`);

    } catch (error) {
      console.error(error);
      alert("Something went wrong. Please check the backend is running.");
      setUploading(false);
    }
  };

  return (
    <div className="min-h-screen bg-black text-white flex flex-col items-center justify-center p-4">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="max-w-2xl w-full text-center space-y-8"
      >
        <h1 className="text-6xl font-black tracking-tighter bg-gradient-to-r from-blue-400 to-purple-600 bg-clip-text text-transparent">
          VentureLogic AI
        </h1>
        <p className="text-xl text-gray-400">
          The "Truth Layer" for your startup. Stress-test your business model in seconds.
        </p>

        <div className="bg-gray-900 border border-gray-800 rounded-2xl p-10 mt-10 shadow-2xl">
          <div className="flex flex-col items-center justify-center space-y-6">
            <div className={`p-6 rounded-full ${file ? 'bg-green-500/10 text-green-500' : 'bg-gray-800 text-gray-400'}`}>
              {file ? <CheckCircle size={48} /> : <Upload size={48} />}
            </div>

            <div className="text-center">
              <label className="cursor-pointer bg-white text-black px-6 py-3 rounded-full font-bold hover:bg-gray-200 transition-colors">
                <input type="file" className="hidden" accept=".pdf,.docx,.txt" onChange={handleFileChange} />
                {file ? "Change File" : "Select Pitch Deck (PDF)"}
              </label>
            </div>

            {file && (
              <div className="text-sm text-gray-400 mt-2">
                Selected: {file.name}
              </div>
            )}

            <button
              onClick={handleUpload}
              disabled={!file || uploading}
              className={`w-full py-4 rounded-xl font-bold text-lg flex items-center justify-center space-x-2 transition-all
                    ${!file || uploading ? 'bg-gray-800 text-gray-500 cursor-not-allowed' : 'bg-gradient-to-r from-blue-600 to-purple-600 hover:scale-[1.02] active:scale-[0.98]'}`}
            >
              {uploading ? (
                <span className="animate-pulse">Shredding Your Logic...</span>
              ) : (
                <><span>Run Validation</span> <ArrowRight /></>
              )}
            </button>
          </div>
        </div>

        <div className="grid grid-cols-3 gap-4 text-sm text-gray-500">
          <div className="flex items-center justify-center gap-2">
            <CheckCircle size={16} /> Data Sovereignty
          </div>
          <div className="flex items-center justify-center gap-2">
            <CheckCircle size={16} /> 2026 Market Data
          </div>
          <div className="flex items-center justify-center gap-2">
            <CheckCircle size={16} /> &lt; 180s Latency
          </div>
        </div>
      </motion.div>
    </div>
  );
}

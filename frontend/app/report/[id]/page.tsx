"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { motion } from "framer-motion";
import { AlertTriangle, CheckCircle, Shield, TrendingUp, Users, Loader2 } from "lucide-react";
import { Pie } from "react-chartjs-2";
import { Chart as ChartJS, ArcElement, Tooltip, Legend } from "chart.js";

ChartJS.register(ArcElement, Tooltip, Legend);

interface ValidationReport {
    status: string;
    error?: string;
    data?: {
        vcs_score: number;
        components: {
            market_validity: number;
            economic_viability: number;
            defensibility: number;
        };
        final_summary: string;
        logic_failures: Array<{
            severity: string;
            title: string;
            description: string;
        }>;
        verification_results: any;
        simulation_results: any;
    };
}

export default function ReportPage() {
    const params = useParams();
    const id = params?.id as string;
    const [report, setReport] = useState<ValidationReport | null>(null);
    const [loading, setLoading] = useState(true);
    const [activeTab, setActiveTab] = useState("overview");

    useEffect(() => {
        if (!id) return;

        const pollReport = async () => {
            try {
                const res = await fetch(`http://localhost:8000/api/report/${id}`);
                if (res.ok) {
                    const data = await res.json();
                    if (data.status === "COMPLETED" || data.status === "FAILED") {
                        setReport(data);
                        setLoading(false);
                        return true; // Stop polling
                    }
                }
            } catch (error) {
                console.error("Polling error:", error);
            }
            return false;
        };

        const interval = setInterval(async () => {
            const stop = await pollReport();
            if (stop) clearInterval(interval);
        }, 2000);

        return () => clearInterval(interval);
    }, [id]);

    if (loading) {
        return (
            <div className="min-h-screen bg-black text-white flex flex-col items-center justify-center p-4">
                <Loader2 className="animate-spin text-blue-500 mb-4" size={48} />
                <h2 className="text-2xl font-bold animate-pulse">Shredding Business Logic...</h2>
                <p className="text-gray-500 mt-2">Consulting with AI Agents (Skeptic, Quant, Strategist)</p>
            </div>
        );
    }

    if (!report || report.status === "FAILED") {
        return (
            <div className="min-h-screen bg-black text-white flex items-center justify-center">
                <div className="bg-red-900/20 p-8 rounded-xl border border-red-500/50 text-center">
                    <AlertTriangle className="mx-auto text-red-500 mb-4" size={48} />
                    <h1 className="text-2xl font-bold">Validation Failed</h1>
                    <p className="mt-2 text-gray-400">{report?.error || "Unknown error occurred"}</p>
                </div>
            </div>
        );
    }

    const { data } = report;
    if (!data) return null;

    const getScoreColor = (score: number) => {
        if (score >= 70) return "text-green-500";
        if (score >= 50) return "text-yellow-500";
        return "text-red-500";
    };

    return (
        <div className="min-h-screen bg-black text-white p-6 md:p-12 font-sans">
            <header className="max-w-6xl mx-auto mb-12 flex justify-between items-center">
                <h1 className="text-2xl font-bold bg-gradient-to-r from-blue-400 to-purple-600 bg-clip-text text-transparent">
                    VentureLogic AI
                </h1>
                <div className="text-sm text-gray-500">Report ID: {id}</div>
            </header>

            <main className="max-w-6xl mx-auto grid grid-cols-1 lg:grid-cols-3 gap-8">
                {/* Left Column: Score & Summary */}
                <div className="lg:col-span-1 space-y-8">
                    {/* VCS Score Card */}
                    <div className="bg-gray-900 rounded-2xl p-8 border border-gray-800 relative overflow-hidden">
                        <div className="absolute top-0 right-0 p-4 opacity-10">
                            <Shield size={100} />
                        </div>
                        <h2 className="text-gray-400 font-medium mb-4">Venture Confidence Score</h2>
                        <div className={`text-8xl font-black tracking-tighter ${getScoreColor(data.vcs_score)}`}>
                            {data.vcs_score}
                        </div>
                        <div className="mt-4 flex gap-2">
                            <span className="bg-gray-800 px-3 py-1 rounded text-xs font-mono">MVP</span>
                            <span className="bg-gray-800 px-3 py-1 rounded text-xs font-mono">PRE-SEED</span>
                        </div>
                    </div>

                    {/* Component Breakdown */}
                    <div className="bg-gray-900 rounded-2xl p-6 border border-gray-800 space-y-4">
                        <div className="flex justify-between items-center">
                            <div className="flex items-center gap-2 text-gray-300"><Users size={16} /> Market</div>
                            <span className="font-bold">{data.components.market_validity}/100</span>
                        </div>
                        <div className="w-full bg-gray-800 h-2 rounded-full overflow-hidden">
                            <div className="bg-blue-500 h-full" style={{ width: `${data.components.market_validity}%` }}></div>
                        </div>

                        <div className="flex justify-between items-center pt-2">
                            <div className="flex items-center gap-2 text-gray-300"><TrendingUp size={16} /> Economics</div>
                            <span className="font-bold">{data.components.economic_viability}/100</span>
                        </div>
                        <div className="w-full bg-gray-800 h-2 rounded-full overflow-hidden">
                            <div className="bg-green-500 h-full" style={{ width: `${data.components.economic_viability}%` }}></div>
                        </div>

                        <div className="flex justify-between items-center pt-2">
                            <div className="flex items-center gap-2 text-gray-300"><Shield size={16} /> Defensibility</div>
                            <span className="font-bold">{data.components.defensibility}/100</span>
                        </div>
                        <div className="w-full bg-gray-800 h-2 rounded-full overflow-hidden">
                            <div className="bg-purple-500 h-full" style={{ width: `${data.components.defensibility}%` }}></div>
                        </div>
                    </div>
                </div>

                {/* Right Column: Findings & Failures */}
                <div className="lg:col-span-2 space-y-8">

                    {/* Critical Failures (Hidden Killers) */}
                    {data.logic_failures.length > 0 && (
                        <div className="bg-red-950/30 border border-red-500/30 rounded-2xl p-6">
                            <h3 className="text-red-400 font-bold flex items-center gap-2 mb-4">
                                <AlertTriangle size={20} /> Critical Logic Failures Detected
                            </h3>
                            <div className="space-y-3">
                                {data.logic_failures.map((fail, idx) => (
                                    <div key={idx} className="bg-red-900/20 p-4 rounded-lg border border-red-500/20">
                                        <div className="font-bold text-red-200">{fail.title}</div>
                                        <div className="text-sm text-red-300/80 mt-1">{fail.description}</div>
                                        <div className="mt-2 inline-block px-2 py-0.5 bg-red-500/20 text-red-400 text-xs rounded border border-red-500/30">
                                            {fail.severity}
                                        </div>
                                    </div>
                                ))}
                            </div>
                        </div>
                    )}

                    {/* Findings Tabs */}
                    <div className="bg-gray-900 border border-gray-800 rounded-2xl overflow-hidden min-h-[400px]">
                        <div className="flex border-b border-gray-800">
                            {['overview', 'verification', 'simulation'].map(tab => (
                                <button
                                    key={tab}
                                    onClick={() => setActiveTab(tab)}
                                    className={`flex-1 py-4 text-sm font-medium capitalize transition-colors
                                        ${activeTab === tab ? 'bg-gray-800 text-white' : 'text-gray-500 hover:text-gray-300'}`}
                                >
                                    {tab}
                                </button>
                            ))}
                        </div>
                        <div className="p-6">
                            {activeTab === 'overview' && (
                                <div className="prose prose-invert max-w-none">
                                    <h3 className="text-xl font-bold mb-4">Executive Summary</h3>
                                    <p className="text-gray-300 leading-relaxed">
                                        {data.final_summary}
                                    </p>
                                </div>
                            )}
                            {activeTab === 'verification' && (
                                <div className="space-y-4">
                                    <h3 className="font-bold text-lg mb-4">Market Verification (Exa.ai)</h3>
                                    <div className="grid gap-4">
                                        {data.verification_results.market_data?.map((comp: any, idx: number) => (
                                            <div key={idx} className="bg-black p-4 rounded-lg border border-gray-800">
                                                <div className="font-bold text-blue-400">{comp.name}</div>
                                                <div className="text-sm text-gray-400 mt-1 line-clamp-2">{comp.summary}</div>
                                                <a href={comp.url} target="_blank" className="text-xs text-gray-500 hover:text-white mt-2 block underline">
                                                    Source: {new URL(comp.url).hostname}
                                                </a>
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            )}
                            {activeTab === 'simulation' && (
                                <div className="space-y-4">
                                    <h3 className="font-bold text-lg mb-4">Economic Simulation</h3>
                                    <div className="grid grid-cols-2 gap-4">
                                        <div className="p-4 bg-gray-800 rounded-lg">
                                            <div className="text-gray-400 text-xs uppercase">Est. Cost Per User</div>
                                            <div className="text-2xl font-mono">${data.simulation_results.cost_per_user}</div>
                                        </div>
                                        <div className="p-4 bg-gray-800 rounded-lg">
                                            <div className="text-gray-400 text-xs uppercase">Proj. Gross Margin</div>
                                            <div className={`text-2xl font-mono ${data.simulation_results.margin_percent < 0 ? 'text-red-500' : 'text-green-500'}`}>
                                                {data.simulation_results.margin_percent}%
                                            </div>
                                        </div>
                                    </div>
                                    {data.simulation_results.risks?.length > 0 && (
                                        <div className="mt-4">
                                            <h4 className="text-sm font-bold text-gray-400 mb-2">Detected Economic Risks</h4>
                                            <ul className="list-disc list-inside text-sm text-gray-300">
                                                {data.simulation_results.risks.map((r: string, i: number) => <li key={i}>{r}</li>)}
                                            </ul>
                                        </div>
                                    )}
                                </div>
                            )}
                        </div>
                    </div>
                </div>
            </main>
        </div>
    );
}

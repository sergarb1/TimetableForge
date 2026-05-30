"use client";

import { useState } from "react";
import { api } from "@/lib/api";
import { Send, Brain, AlertTriangle, FileText } from "lucide-react";

export function AIPanel() {
  const [nlInput, setNlInput] = useState("");
  const [parsedConstraint, setParsedConstraint] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [summary, setSummary] = useState("");
  const [summaryId, setSummaryId] = useState("");
  const [error, setError] = useState("");

  const handleParse = async () => {
    if (!nlInput.trim()) return;
    setLoading(true);
    setError("");
    setParsedConstraint(null);
    try {
      const result = await api.ai.parseConstraint(nlInput);
      setParsedConstraint(result);
    } catch (e: any) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  };

  const handleAddConstraint = async () => {
    if (!parsedConstraint) return;
    try {
      await api.constraints.create(parsedConstraint.constraint);
      setParsedConstraint(null);
      setNlInput("");
      alert("Restricción añadida correctamente");
    } catch (e: any) {
      setError(e.message);
    }
  };

  const handleSummarize = async () => {
    const id = parseInt(summaryId);
    if (isNaN(id)) return;
    setLoading(true);
    try {
      const result = await api.ai.summarize(id);
      setSummary(result.summary);
    } catch (e: any) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="p-6 space-y-6">
      <h2 className="text-xl font-bold text-gray-800 flex items-center gap-2">
        <Brain className="w-5 h-5" />
        Asistente IA
      </h2>

      <div className="bg-white rounded-xl border border-gray-200 p-4 space-y-3">
        <h3 className="font-semibold text-gray-700 flex items-center gap-2">
          <Send className="w-4 h-4" />
          Lenguaje Natural → Restricción
        </h3>
        <textarea
          value={nlInput}
          onChange={(e) => setNlInput(e.target.value)}
          placeholder="Ej: El profesor 1 no puede dar clases los lunes por la mañana"
          className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm h-20 resize-none"
        />
        <button
          onClick={handleParse}
          disabled={loading}
          className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 text-sm"
        >
          {loading ? "Procesando..." : "Interpretar"}
        </button>

        {parsedConstraint && (
          <div className="bg-green-50 border border-green-200 rounded-lg p-3 text-sm space-y-2">
            <p><strong>Tipo:</strong> {parsedConstraint.constraint.type}</p>
            <p><strong>Hard:</strong> {parsedConstraint.constraint.is_hard ? "Sí" : "No"}</p>
            <p><strong>Datos:</strong> {JSON.stringify(parsedConstraint.constraint.data)}</p>
            <button onClick={handleAddConstraint} className="px-3 py-1 bg-green-600 text-white rounded text-xs">
              Añadir esta restricción
            </button>
          </div>
        )}
      </div>

      <div className="bg-white rounded-xl border border-gray-200 p-4 space-y-3">
        <h3 className="font-semibold text-gray-700 flex items-center gap-2">
          <FileText className="w-4 h-4" />
          Resumir Horario
        </h3>
        <div className="flex gap-2">
          <input
            type="number"
            value={summaryId}
            onChange={(e) => setSummaryId(e.target.value)}
            placeholder="ID del horario"
            className="border border-gray-300 rounded px-2 py-1.5 text-sm w-32"
          />
          <button
            onClick={handleSummarize}
            disabled={loading}
            className="px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 disabled:opacity-50 text-sm"
          >
            Resumir
          </button>
        </div>
        {summary && (
          <div className="bg-purple-50 border border-purple-200 rounded-lg p-3 text-sm text-gray-700 whitespace-pre-wrap">
            {summary}
          </div>
        )}
      </div>

      {error && (
        <div className="bg-red-50 border border-red-200 rounded-xl p-3 text-sm text-red-700 flex items-center gap-2">
          <AlertTriangle className="w-4 h-4" />
          {error}
        </div>
      )}
    </div>
  );
}

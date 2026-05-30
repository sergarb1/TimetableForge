"use client";

import { useEffect, useState } from "react";
import { AgGridReact } from "ag-grid-react";
import { ColDef } from "ag-grid-community";
import "ag-grid-community/styles/ag-grid.css";
import "ag-grid-community/styles/ag-theme-alpine.css";
import { api } from "@/lib/api";
import { Plus, Trash2, Info } from "lucide-react";

export function ConstraintManager() {
  const [constraints, setConstraints] = useState<any[]>([]);
  const [types, setTypes] = useState<string[]>([]);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ type: "", data: "{}", is_hard: true, weight: 1.0 });
  const [explanation, setExplanation] = useState("");

  const loadConstraints = async () => {
    try {
      const data = await api.constraints.list();
      setConstraints(data);
    } catch (e) {
      console.error(e);
    }
  };

  const loadTypes = async () => {
    try {
      const data = await api.constraints.getTypes();
      setTypes(data);
    } catch (e) {
      console.error(e);
    }
  };

  useEffect(() => {
    loadConstraints();
    loadTypes();
  }, []);

  const handleCreate = async () => {
    try {
      const data = JSON.parse(form.data);
      await api.constraints.create({ type: form.type, data, is_hard: form.is_hard, weight: form.weight });
      setShowForm(false);
      setForm({ type: "", data: "{}", is_hard: true, weight: 1.0 });
      loadConstraints();
    } catch (e) {
      console.error(e);
    }
  };

  const handleDelete = async (id: number) => {
    try {
      await api.constraints.delete(id);
      loadConstraints();
    } catch (e) {
      console.error(e);
    }
  };

  const handleExplain = async (row: any) => {
    try {
      const result = await api.constraints.explain({ type: row.type, data: row.data, is_hard: row.is_hard, weight: row.weight });
      setExplanation(result.explanation);
    } catch (e) {
      console.error(e);
    }
  };

  const colDefs: ColDef[] = [
    { field: "id", headerName: "ID", width: 60 },
    { field: "type", headerName: "Tipo", flex: 1 },
    {
      field: "is_hard",
      headerName: "Hard",
      width: 80,
      cellRenderer: (params: any) => (
        <span className={params.value ? "text-red-600 font-bold" : "text-blue-600"}>
          {params.value ? "Sí" : "No"}
        </span>
      ),
    },
    { field: "weight", headerName: "Peso", width: 80 },
    { field: "enabled", headerName: "Activa", width: 80 },
    {
      headerName: "Acciones",
      width: 120,
      cellRenderer: (params: any) => (
        <div className="flex gap-2">
          <button onClick={() => handleExplain(params.data)} className="text-blue-500 hover:text-blue-700" title="Explicar">
            <Info className="w-4 h-4" />
          </button>
          <button onClick={() => handleDelete(params.data.id)} className="text-red-500 hover:text-red-700" title="Eliminar">
            <Trash2 className="w-4 h-4" />
          </button>
        </div>
      ),
    },
  ];

  return (
    <div className="p-6 space-y-4">
      <div className="flex items-center justify-between">
        <h2 className="text-xl font-bold text-gray-800">Restricciones</h2>
        <button
          onClick={() => setShowForm(!showForm)}
          className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 text-sm"
        >
          <Plus className="w-4 h-4" />
          Nueva Restricción
        </button>
      </div>

      {showForm && (
        <div className="bg-white p-4 rounded-xl border border-gray-200 space-y-3">
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs text-gray-500 mb-1">Tipo</label>
              <select
                value={form.type}
                onChange={(e) => setForm({ ...form, type: e.target.value })}
                className="w-full border border-gray-300 rounded px-2 py-1.5 text-sm"
              >
                <option value="">Seleccionar</option>
                {types.map((t) => (
                  <option key={t} value={t}>{t}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs text-gray-500 mb-1">Peso</label>
              <input
                type="number"
                value={form.weight}
                onChange={(e) => setForm({ ...form, weight: parseFloat(e.target.value) })}
                step="0.1"
                className="w-full border border-gray-300 rounded px-2 py-1.5 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs text-gray-500 mb-1">Hard</label>
              <input
                type="checkbox"
                checked={form.is_hard}
                onChange={(e) => setForm({ ...form, is_hard: e.target.checked })}
                className="rounded"
              />
            </div>
            <div>
              <label className="block text-xs text-gray-500 mb-1">Datos (JSON)</label>
              <input
                type="text"
                value={form.data}
                onChange={(e) => setForm({ ...form, data: e.target.value })}
                className="w-full border border-gray-300 rounded px-2 py-1.5 text-sm font-mono"
                placeholder='{"teacher_id": 1, "forbidden_slots": [1, 2]}'
              />
            </div>
          </div>
          <div className="flex gap-2">
            <button onClick={handleCreate} className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 text-sm">
              Guardar
            </button>
            <button onClick={() => setShowForm(false)} className="px-4 py-2 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300 text-sm">
              Cancelar
            </button>
          </div>
        </div>
      )}

      {explanation && (
        <div className="bg-blue-50 border border-blue-200 rounded-xl p-4 text-sm text-blue-800">
          <strong>Explicación:</strong> {explanation}
          <button onClick={() => setExplanation("")} className="ml-2 text-blue-500 hover:text-blue-700">Cerrar</button>
        </div>
      )}

      <div className="ag-theme-alpine" style={{ height: 400 }}>
        <AgGridReact
          rowData={constraints}
          columnDefs={colDefs}
          defaultColDef={{ flex: 1, minWidth: 80 }}
          animateRows
          pagination
          paginationPageSize={50}
        />
      </div>
    </div>
  );
}

"use client";

import { useEffect, useState } from "react";
import { AgGridReact } from "ag-grid-react";
import { ColDef } from "ag-grid-community";
import "ag-grid-community/styles/ag-grid.css";
import "ag-grid-community/styles/ag-theme-alpine.css";
import { api } from "@/lib/api";
import { Plus, Trash2 } from "lucide-react";

interface Props {
  entity: string;
}

const entityFields: Record<string, { label: string; fields: { key: string; label: string; type: string; required?: boolean }[] }> = {
  teachers: {
    label: "Profesor",
    fields: [
      { key: "name", label: "Nombre", type: "text", required: true },
      { key: "code", label: "Código", type: "text", required: true },
      { key: "max_hours_per_week", label: "Horas/semana", type: "number" },
      { key: "max_hours_per_day", label: "Horas/día", type: "number" },
    ],
  },
  subjects: {
    label: "Asignatura",
    fields: [
      { key: "name", label: "Nombre", type: "text", required: true },
      { key: "code", label: "Código", type: "text", required: true },
      { key: "hours_per_week", label: "Horas/semana", type: "number" },
      { key: "requires_lab", label: "Requiere laboratorio", type: "boolean" },
    ],
  },
  groups: {
    label: "Grupo",
    fields: [
      { key: "name", label: "Nombre", type: "text", required: true },
      { key: "code", label: "Código", type: "text", required: true },
      { key: "size", label: "Tamaño", type: "number" },
      { key: "year", label: "Curso", type: "number" },
    ],
  },
  rooms: {
    label: "Aula",
    fields: [
      { key: "name", label: "Nombre", type: "text", required: true },
      { key: "code", label: "Código", type: "text", required: true },
      { key: "capacity", label: "Capacidad", type: "number" },
      { key: "is_lab", label: "Es laboratorio", type: "boolean" },
    ],
  },
  timeslots: {
    label: "Franja",
    fields: [
      { key: "day", label: "Día", type: "select", options: ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY"] },
      { key: "start_hour", label: "Hora inicio", type: "number" },
      { key: "start_minute", label: "Minuto inicio", type: "number" },
      { key: "end_hour", label: "Hora fin", type: "number" },
      { key: "end_minute", label: "Minuto fin", type: "number" },
    ],
  },
  lessons: {
    label: "Lección",
    fields: [
      { key: "subject_id", label: "Subject ID", type: "number" },
      { key: "teacher_id", label: "Teacher ID", type: "number" },
      { key: "group_id", label: "Group ID", type: "number" },
      { key: "hours_per_week", label: "Horas/semana", type: "number" },
    ],
  },
};

export function DataTable({ entity }: Props) {
  const [rows, setRows] = useState<any[]>([]);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState<Record<string, any>>({});
  const [loading, setLoading] = useState(false);

  const config = entityFields[entity];
  if (!config) return <div className="p-6">Entity not found: {entity}</div>;

  const loadData = async () => {
    setLoading(true);
    try {
      // @ts-ignore
      const data = await api[entity].list();
      setRows(data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, [entity]);

  const handleCreate = async () => {
    try {
      // @ts-ignore
      await api[entity].create(form);
      setShowForm(false);
      setForm({});
      loadData();
    } catch (e) {
      console.error(e);
    }
  };

  const handleDelete = async (id: number) => {
    try {
      // @ts-ignore
      await api[entity].delete(id);
      loadData();
    } catch (e) {
      console.error(e);
    }
  };

  const colDefs: ColDef[] = [
    ...config.fields.map((f) => ({ field: f.key, headerName: f.label, sortable: true, filter: true })),
    {
      headerName: "Acciones",
      width: 100,
      cellRenderer: (params: any) => (
        <button
          onClick={() => handleDelete(params.data.id)}
          className="text-red-500 hover:text-red-700 p-1"
        >
          <Trash2 className="w-4 h-4" />
        </button>
      ),
    },
  ];

  return (
    <div className="p-6 space-y-4">
      <div className="flex items-center justify-between">
        <h2 className="text-xl font-bold text-gray-800 capitalize">{entity}</h2>
        <button
          onClick={() => setShowForm(!showForm)}
          className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 text-sm"
        >
          <Plus className="w-4 h-4" />
          Nuevo {config.label}
        </button>
      </div>

      {showForm && (
        <div className="bg-white p-4 rounded-xl border border-gray-200 grid grid-cols-2 md:grid-cols-4 gap-3">
          {config.fields.map((f) => (
            <div key={f.key}>
              <label className="block text-xs text-gray-500 mb-1">{f.label}</label>
              {f.type === "boolean" ? (
                <input
                  type="checkbox"
                  checked={form[f.key] || false}
                  onChange={(e) => setForm({ ...form, [f.key]: e.target.checked })}
                  className="rounded"
                />
              ) : f.type === "select" ? (
                <select
                  value={form[f.key] || ""}
                  onChange={(e) => setForm({ ...form, [f.key]: e.target.value })}
                  className="w-full border border-gray-300 rounded px-2 py-1.5 text-sm"
                >
                  <option value="">Seleccionar</option>
                  {f.options?.map((o) => (
                    <option key={o} value={o}>{o}</option>
                  ))}
                </select>
              ) : (
                <input
                  type={f.type}
                  value={form[f.key] || ""}
                  onChange={(e) => setForm({ ...form, [f.key]: e.target.value })}
                  className="w-full border border-gray-300 rounded px-2 py-1.5 text-sm"
                  required={f.required}
                />
              )}
            </div>
          ))}
          <div className="flex items-end gap-2">
            <button onClick={handleCreate} className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 text-sm">
              Guardar
            </button>
            <button onClick={() => setShowForm(false)} className="px-4 py-2 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300 text-sm">
              Cancelar
            </button>
          </div>
        </div>
      )}

      <div className="ag-theme-alpine" style={{ height: 500 }}>
        <AgGridReact
          rowData={rows}
          columnDefs={colDefs}
          defaultColDef={{ flex: 1, minWidth: 100 }}
          animateRows
          pagination
          paginationPageSize={50}
        />
      </div>
    </div>
  );
}

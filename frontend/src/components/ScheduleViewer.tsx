"use client";

import { useEffect, useState } from "react";
import { AgGridReact } from "ag-grid-react";
import { ColDef } from "ag-grid-community";
import "ag-grid-community/styles/ag-grid.css";
import "ag-grid-community/styles/ag-theme-alpine.css";
import { api } from "@/lib/api";
import { Play, Trash2, Eye } from "lucide-react";

export function ScheduleViewer() {
  const [schedules, setSchedules] = useState<any[]>([]);
  const [selectedSchedule, setSelectedSchedule] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [generating, setGenerating] = useState(false);

  const loadSchedules = async () => {
    try {
      const data = await api.schedules.list();
      setSchedules(data);
    } catch (e) {
      console.error(e);
    }
  };

  useEffect(() => {
    loadSchedules();
  }, []);

  const handleGenerate = async () => {
    setGenerating(true);
    try {
      const result = await api.schedules.generate(`Horario ${new Date().toLocaleDateString()}`);
      setSelectedSchedule(result);
      loadSchedules();
    } catch (e) {
      console.error(e);
    } finally {
      setGenerating(false);
    }
  };

  const handleView = async (id: number) => {
    try {
      const data = await api.schedules.get(id);
      setSelectedSchedule(data);
    } catch (e) {
      console.error(e);
    }
  };

  const handleDelete = async (id: number) => {
    try {
      await api.schedules.delete(id);
      if (selectedSchedule?.id === id) setSelectedSchedule(null);
      loadSchedules();
    } catch (e) {
      console.error(e);
    }
  };

  const scheduleColDefs: ColDef[] = [
    { field: "id", headerName: "ID", width: 60 },
    { field: "name", headerName: "Nombre", flex: 1 },
    { field: "score", headerName: "Puntuación", width: 120 },
    {
      headerName: "Acciones",
      width: 120,
      cellRenderer: (params: any) => (
        <div className="flex gap-2">
          <button onClick={() => handleView(params.data.id)} className="text-blue-500 hover:text-blue-700" title="Ver">
            <Eye className="w-4 h-4" />
          </button>
          <button onClick={() => handleDelete(params.data.id)} className="text-red-500 hover:text-red-700" title="Eliminar">
            <Trash2 className="w-4 h-4" />
          </button>
        </div>
      ),
    },
  ];

  const lessonColDefs: ColDef[] = [
    { field: "day", headerName: "Día", width: 100 },
    { field: "start_time", headerName: "Inicio", width: 80 },
    { field: "end_time", headerName: "Fin", width: 80 },
    { field: "subject_name", headerName: "Asignatura", flex: 1 },
    { field: "teacher_name", headerName: "Profesor", flex: 1 },
    { field: "group_name", headerName: "Grupo", flex: 1 },
    { field: "room_name", headerName: "Aula", flex: 1 },
  ];

  return (
    <div className="p-6 space-y-4">
      <div className="flex items-center justify-between">
        <h2 className="text-xl font-bold text-gray-800">Horarios</h2>
        <button
          onClick={handleGenerate}
          disabled={generating}
          className="flex items-center gap-2 px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:opacity-50 text-sm"
        >
          <Play className="w-4 h-4" />
          {generating ? "Generando..." : "Generar Horario"}
        </button>
      </div>

      <div className="bg-white rounded-xl border border-gray-200 p-4">
        <h3 className="font-semibold text-gray-700 mb-2">Horarios guardados</h3>
        <div className="ag-theme-alpine" style={{ height: 200 }}>
          <AgGridReact
            rowData={schedules}
            columnDefs={scheduleColDefs}
            defaultColDef={{ flex: 1, minWidth: 80 }}
            animateRows
            pagination
            paginationPageSize={10}
          />
        </div>
      </div>

      {selectedSchedule && (
        <div className="bg-white rounded-xl border border-gray-200 p-4">
          <h3 className="font-semibold text-gray-700 mb-2">
            {selectedSchedule.name} - Puntuación: {selectedSchedule.score?.toFixed(2)}
          </h3>
          <div className="ag-theme-alpine" style={{ height: 400 }}>
            <AgGridReact
              rowData={selectedSchedule.lessons}
              columnDefs={lessonColDefs}
              defaultColDef={{ flex: 1, minWidth: 80 }}
              animateRows
              pagination
              paginationPageSize={100}
            />
          </div>
        </div>
      )}
    </div>
  );
}

"use client";

import { useState } from "react";
import {
  Calendar, Users, BookOpen, DoorOpen, Clock, ListChecks, Brain,
  GraduationCap, Settings, School, ChevronRight, Sparkles,
  Layers, Table2, Download,
} from "lucide-react";
import { ScheduleViewer } from "@/components/ScheduleViewer";
import { DataTable } from "@/components/DataTable";
import { ConstraintManager } from "@/components/ConstraintManager";
import { AIPanel } from "@/components/AIPanel";

type Tab = "dashboard" | "teachers" | "subjects" | "groups" | "rooms" | "timeslots" | "lessons" | "schedules" | "constraints" | "ai";

const tabs: { id: Tab; label: string; icon: React.ReactNode; desc: string }[] = [
  { id: "dashboard", label: "Dashboard", icon: <Layers className="w-4 h-4" />, desc: "Visión general" },
  { id: "teachers", label: "Profesores", icon: <GraduationCap className="w-4 h-4" />, desc: "Gestionar plantilla" },
  { id: "subjects", label: "Asignaturas", icon: <BookOpen className="w-4 h-4" />, desc: "Plan de estudios" },
  { id: "groups", label: "Grupos", icon: <Users className="w-4 h-4" />, desc: "Clases y cursos" },
  { id: "rooms", label: "Aulas", icon: <DoorOpen className="w-4 h-4" />, desc: "Espacios disponibles" },
  { id: "timeslots", label: "Franjas", icon: <Clock className="w-4 h-4" />, desc: "Horario del centro" },
  { id: "lessons", label: "Lecciones", icon: <ListChecks className="w-4 h-4" />, desc: "Carga lectiva" },
  { id: "schedules", label: "Horarios", icon: <Calendar className="w-4 h-4" />, desc: "Ver y exportar" },
  { id: "constraints", label: "Restricciones", icon: <Settings className="w-4 h-4" />, desc: "Reglas del solver" },
  { id: "ai", label: "Asistente IA", icon: <Brain className="w-4 h-4" />, desc: "Ayuda inteligente" },
];

export default function Home() {
  const [activeTab, setActiveTab] = useState<Tab>("dashboard");

  return (
    <div className="flex h-screen">
      <aside className="w-64 bg-white/95 backdrop-blur-sm border-r border-slate-200/70 flex flex-col shrink-0">
        <div className="p-5 border-b border-slate-100">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 bg-gradient-to-br from-blue-600 to-indigo-600 rounded-xl flex items-center justify-center shadow-sm">
              <Calendar className="w-5 h-5 text-white" />
            </div>
            <div>
              <h1 className="text-lg font-bold text-slate-800 leading-tight">TimetableForge</h1>
              <p className="text-[11px] text-slate-400 font-medium tracking-wide">GENERADOR CP-SAT</p>
            </div>
          </div>
        </div>
        <nav className="flex-1 p-3 space-y-0.5 overflow-y-auto">
          {tabs.map((tab) => {
            const isActive = activeTab === tab.id;
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm transition-all duration-150 group ${
                  isActive
                    ? "bg-gradient-to-r from-blue-50 to-indigo-50/50 text-blue-700 font-medium shadow-sm"
                    : "text-slate-500 hover:bg-slate-50 hover:text-slate-700"
                }`}
              >
                <span className={`${isActive ? "text-blue-600" : "text-slate-400 group-hover:text-slate-500"} transition-colors`}>
                  {tab.icon}
                </span>
                <div className="flex-1 text-left">
                  <div className={isActive ? "text-blue-700" : ""}>{tab.label}</div>
                  <div className={`text-[10px] ${isActive ? "text-blue-400" : "text-slate-400"} font-medium`}>{tab.desc}</div>
                </div>
                {isActive && <ChevronRight className="w-3.5 h-3.5 text-blue-400" />}
              </button>
            );
          })}
        </nav>
        <div className="p-4 border-t border-slate-100">
          <div className="flex items-center gap-2 text-[11px] text-slate-400">
            <School className="w-3.5 h-3.5" />
            <span>IES Politécnico</span>
          </div>
        </div>
      </aside>

      <main className="flex-1 overflow-y-auto">
        {activeTab === "dashboard" && <DashboardView />}
        {activeTab === "teachers" && <DataTable entity="teachers" />}
        {activeTab === "subjects" && <DataTable entity="subjects" />}
        {activeTab === "groups" && <DataTable entity="groups" />}
        {activeTab === "rooms" && <DataTable entity="rooms" />}
        {activeTab === "timeslots" && <DataTable entity="timeslots" />}
        {activeTab === "lessons" && <DataTable entity="lessons" />}
        {activeTab === "schedules" && <ScheduleViewer />}
        {activeTab === "constraints" && <ConstraintManager />}
        {activeTab === "ai" && <AIPanel />}
      </main>
    </div>
  );
}

function DashboardView() {
  return (
    <div className="p-8 space-y-8 max-w-6xl">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-slate-800 flex items-center gap-2">
            <Sparkles className="w-6 h-6 text-blue-500" />
            Panel de Control
          </h2>
          <p className="text-sm text-slate-400 mt-1">TimetableForge — Gestiona y genera horarios escolares inteligentes</p>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
        <FeatureCard
          icon={<GraduationCap className="w-5 h-5" />}
          title="Datos del Centro"
          description="Gestiona profesores, asignaturas, grupos, aulas y franjas horarias."
          color="blue"
        />
        <FeatureCard
          icon={<Settings className="w-5 h-5" />}
          title="Restricciones"
          description="Define reglas hard y soft para personalizar la generación del horario."
          color="indigo"
        />
        <FeatureCard
          icon={<Brain className="w-5 h-5" />}
          title="Optimización CP-SAT"
          description="Ejecuta el solver OR-Tools para generar horarios válidos y optimizados."
          color="violet"
        />
        <FeatureCard
          icon={<Calendar className="w-5 h-5" />}
          title="Visualización Semanal"
          description="Explora los horarios generados en vista de tabla semanal por grupo y profesor."
          color="emerald"
        />
        <FeatureCard
          icon={<Brain className="w-5 h-5" />}
          title="Asistente IA"
          description="Usa lenguaje natural para crear restricciones y analizar conflictos."
          color="amber"
        />
        <FeatureCard
          icon={<Download className="w-5 h-5" />}
          title="Exportación"
          description="Exporta horarios a PDF con diseño profesional y a Excel para editar."
          color="rose"
        />
      </div>

      <div className="card p-6">
        <h3 className="font-semibold text-slate-700 flex items-center gap-2">
          <Layers className="w-4 h-4 text-blue-500" />
          Resumen del Centro
        </h3>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mt-4">
          <StatBox label="Profesores" value="31" color="text-blue-600" />
          <StatBox label="Grupos" value="22" color="text-indigo-600" />
          <StatBox label="Asignaturas" value="73" color="text-violet-600" />
          <StatBox label="Lecciones" value="583" color="text-emerald-600" />
        </div>
      </div>
    </div>
  );
}

function FeatureCard({ icon, title, description, color }: { icon: React.ReactNode; title: string; description: string; color: string }) {
  const colorMap: Record<string, string> = {
    blue: "from-blue-500/10 to-blue-600/5 border-blue-200/50 text-blue-600",
    indigo: "from-indigo-500/10 to-indigo-600/5 border-indigo-200/50 text-indigo-600",
    violet: "from-violet-500/10 to-violet-600/5 border-violet-200/50 text-violet-600",
    emerald: "from-emerald-500/10 to-emerald-600/5 border-emerald-200/50 text-emerald-600",
    amber: "from-amber-500/10 to-amber-600/5 border-amber-200/50 text-amber-600",
    rose: "from-rose-500/10 to-rose-600/5 border-rose-200/50 text-rose-600",
  };
  return (
    <div className={`card p-5 bg-gradient-to-br ${colorMap[color] || colorMap.blue}`}>
      <div className="flex items-start gap-4">
        <div className="mt-0.5">{icon}</div>
        <div>
          <h3 className="font-semibold text-slate-800">{title}</h3>
          <p className="text-sm text-slate-500 mt-1 leading-relaxed">{description}</p>
        </div>
      </div>
    </div>
  );
}

function StatBox({ label, value, color }: { label: string; value: string; color: string }) {
  return (
    <div className="bg-slate-50/80 rounded-xl p-4 text-center">
      <div className={`text-2xl font-bold ${color}`}>{value}</div>
      <div className="text-xs text-slate-400 font-medium mt-0.5">{label}</div>
    </div>
  );
}

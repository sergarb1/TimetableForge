import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "TimetableForge - Generador Inteligente de Horarios",
  description: "Generador de horarios escolares mediante optimización CP-SAT. Gestiona profesores, grupos, asignaturas y restricciones.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="es">
      <body className="min-h-screen antialiased">{children}</body>
    </html>
  );
}

"use client";

import { useParams } from "next/navigation";
import { useEffect, useState } from "react";

import { PersonaForm } from "@/components/persona-form";
import { fetchPersona, type Persona } from "@/lib/persona";

export default function EditPersonaPage() {
  const params = useParams<{ id: string }>();
  const [persona, setPersona] = useState<Persona | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    void fetchPersona(params.id)
      .then(setPersona)
      .catch((caught: unknown) => {
        setError(caught instanceof Error ? caught.message : String(caught));
      });
  }, [params.id]);

  return (
    <main className="mx-auto flex min-h-screen max-w-xl flex-col gap-6 px-6 py-16">
      <div>
        <p className="text-sm font-medium text-neutral-500">Persona Studio</p>
        <h1 className="mt-1 text-3xl font-semibold tracking-tight">编辑角色</h1>
      </div>
      {error ? <p className="text-sm text-red-600">{error}</p> : null}
      {persona ? <PersonaForm mode="update" initial={persona} /> : null}
    </main>
  );
}

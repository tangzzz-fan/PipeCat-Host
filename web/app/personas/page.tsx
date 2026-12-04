"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { Button, buttonVariants } from "@/components/ui/button";
import {
  BACKEND_URL,
  copyPersona as copyPersonaRequest,
  deletePersona as deletePersonaRequest,
  fetchPersonas,
  type Persona,
} from "@/lib/persona";

export default function PersonasPage() {
  const router = useRouter();
  const [personas, setPersonas] = useState<Persona[]>([]);
  const [error, setError] = useState<string | null>(null);

  async function load() {
    try {
      setPersonas(await fetchPersonas());
      setError(null);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : String(caught));
    }
  }

  useEffect(() => {
    void load();
  }, []);

  async function copyPersona(id: string) {
    try {
      await copyPersonaRequest(id);
      await load();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : String(caught));
    }
  }

  async function deletePersona(id: string) {
    try {
      await deletePersonaRequest(id);
      await load();
      router.refresh();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : String(caught));
    }
  }

  return (
    <main className="mx-auto flex min-h-screen max-w-2xl flex-col gap-6 px-6 py-16">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-sm font-medium text-neutral-500">Persona Studio</p>
          <h1 className="mt-1 text-3xl font-semibold tracking-tight">角色</h1>
        </div>
        <Link href="/personas/new" className={buttonVariants()}>
          新建
        </Link>
      </div>
      {error ? (
        <p className="text-sm text-red-600" role="alert">
          {error}
        </p>
      ) : null}
      <ul className="flex flex-col gap-3">
        {personas.map((persona) => (
          <li
            key={persona.id}
            className="flex items-start justify-between gap-4 rounded-lg border border-neutral-200 p-4"
          >
            <div className="flex gap-3">
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img
                src={`${BACKEND_URL}${persona.avatar}`}
                alt=""
                className="h-12 w-12 rounded-full bg-neutral-100 object-cover"
              />
              <div>
                <p className="font-medium">{persona.name}</p>
                <p className="text-sm text-neutral-600">{persona.bio}</p>
              </div>
            </div>
            <div className="flex gap-2">
              <Link
                href={`/personas/${persona.id}`}
                className={buttonVariants({ variant: "outline" })}
              >
                编辑
              </Link>
              <Button variant="outline" onClick={() => void copyPersona(persona.id)}>
                复制
              </Button>
              <Button variant="outline" onClick={() => void deletePersona(persona.id)}>
                删除
              </Button>
            </div>
          </li>
        ))}
      </ul>
    </main>
  );
}

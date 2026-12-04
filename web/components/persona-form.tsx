"use client";

import { useRouter } from "next/navigation";
import { useState, type FormEvent } from "react";

import { Button } from "@/components/ui/button";
import {
  savePersona,
  type FieldError,
  type Persona,
} from "@/lib/persona";

const emptyPersona: Persona = {
  id: "",
  name: "",
  bio: "",
  avatar: "/static/avatars/xiaocheng.png",
  language: "zh-CN",
  system_prompt: "",
  greeting: "",
};

export function PersonaForm({
  initial,
  mode,
}: {
  initial?: Persona;
  mode: "create" | "update";
}) {
  const router = useRouter();
  const [persona, setPersona] = useState<Persona>(initial ?? emptyPersona);
  const [errors, setErrors] = useState<FieldError[]>([]);
  const [saving, setSaving] = useState(false);

  async function onSubmit(event: FormEvent) {
    event.preventDefault();
    setSaving(true);
    setErrors([]);
    try {
      const result = await savePersona(persona, mode);
      if (!result.ok) {
        setErrors(result.errors);
        return;
      }
      router.push("/personas");
      router.refresh();
    } catch (caught) {
      setErrors([
        {
          field: "",
          message: caught instanceof Error ? caught.message : String(caught),
        },
      ]);
    } finally {
      setSaving(false);
    }
  }

  function field(name: keyof Persona, label: string, multiline = false) {
    const value = persona[name];
    const invalid = errors.filter((item) => item.field === name);
    return (
      <label className="flex flex-col gap-1 text-sm">
        <span className="font-medium text-neutral-800">{label}</span>
        {multiline ? (
          <textarea
            className="min-h-24 rounded-md border border-neutral-200 px-3 py-2"
            value={value}
            onChange={(event) =>
              setPersona({ ...persona, [name]: event.target.value })
            }
            disabled={name === "id" && mode === "update"}
          />
        ) : (
          <input
            className="h-10 rounded-md border border-neutral-200 px-3"
            value={value}
            onChange={(event) =>
              setPersona({ ...persona, [name]: event.target.value })
            }
            disabled={name === "id" && mode === "update"}
          />
        )}
        {invalid.map((item) => (
          <span key={item.message} className="text-red-600">
            {item.message}
          </span>
        ))}
      </label>
    );
  }

  return (
    <form className="flex flex-col gap-4" onSubmit={onSubmit}>
      {field("id", "标识")}
      {field("name", "名称")}
      {field("bio", "简介", true)}
      {field("avatar", "头像")}
      {field("language", "语言")}
      {field("system_prompt", "人设提示词", true)}
      {field("greeting", "开场白", true)}
      {errors
        .filter((item) => !item.field || !(item.field in persona))
        .map((item) => (
          <p key={item.message} className="text-sm text-red-600">
            {item.message}
          </p>
        ))}
      <Button type="submit" disabled={saving}>
        {saving ? "保存中…" : "保存"}
      </Button>
    </form>
  );
}

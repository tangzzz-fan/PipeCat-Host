export type Persona = {
  id: string;
  name: string;
  bio: string;
  avatar: string;
  language: string;
  system_prompt: string;
  greeting: string;
};

export type FieldError = {
  field: string;
  message: string;
};

export const BACKEND_URL =
  process.env.NEXT_PUBLIC_BACKEND_URL ?? "http://localhost:7860";

export function personaFromUnknown(value: unknown): Persona {
  if (typeof value !== "object" || value === null) {
    throw new Error("persona must be an object");
  }
  const record = value as Record<string, unknown>;
  for (const field of [
    "id",
    "name",
    "bio",
    "avatar",
    "language",
    "system_prompt",
    "greeting",
  ] as const) {
    if (typeof record[field] !== "string") {
      throw new Error(`persona.${field} must be a string`);
    }
  }
  return {
    id: record.id as string,
    name: record.name as string,
    bio: record.bio as string,
    avatar: record.avatar as string,
    language: record.language as string,
    system_prompt: record.system_prompt as string,
    greeting: record.greeting as string,
  };
}

export async function fetchPersonas(): Promise<Persona[]> {
  const response = await fetch(`${BACKEND_URL}/api/personas`);
  if (!response.ok) {
    throw new Error(`failed to list personas (${response.status})`);
  }
  const payload: unknown = await response.json();
  if (!Array.isArray(payload)) {
    throw new Error("persona list must be an array");
  }
  return payload.map(personaFromUnknown);
}

export async function fetchPersona(id: string): Promise<Persona> {
  const response = await fetch(`${BACKEND_URL}/api/personas/${id}`);
  if (!response.ok) {
    throw new Error(`failed to load persona (${response.status})`);
  }
  return personaFromUnknown(await response.json());
}

export async function copyPersona(id: string): Promise<Persona> {
  const response = await fetch(`${BACKEND_URL}/api/personas/${id}/copy`, {
    method: "POST",
  });
  if (!response.ok) {
    throw new Error(`failed to copy persona (${response.status})`);
  }
  return personaFromUnknown(await response.json());
}

export async function deletePersona(id: string): Promise<void> {
  const response = await fetch(`${BACKEND_URL}/api/personas/${id}`, {
    method: "DELETE",
  });
  if (!response.ok) {
    throw new Error(`failed to delete persona (${response.status})`);
  }
}

export async function savePersona(
  persona: Persona,
  mode: "create" | "update",
): Promise<{ ok: true; persona: Persona } | { ok: false; errors: FieldError[] }> {
  const response = await fetch(
    mode === "create"
      ? `${BACKEND_URL}/api/personas`
      : `${BACKEND_URL}/api/personas/${persona.id}`,
    {
      method: mode === "create" ? "POST" : "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(persona),
    },
  );
  const payload: unknown = await response.json().catch(() => null);
  if (response.ok) {
    return { ok: true, persona: personaFromUnknown(payload) };
  }
  if (
    typeof payload === "object" &&
    payload !== null &&
    "errors" in payload &&
    Array.isArray((payload as { errors: unknown }).errors)
  ) {
    return {
      ok: false,
      errors: (payload as { errors: FieldError[] }).errors,
    };
  }
  throw new Error(`failed to save persona (${response.status})`);
}

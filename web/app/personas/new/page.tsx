import { PersonaForm } from "@/components/persona-form";

export default function NewPersonaPage() {
  return (
    <main className="mx-auto flex min-h-screen max-w-xl flex-col gap-6 px-6 py-16">
      <div>
        <p className="text-sm font-medium text-neutral-500">Persona Studio</p>
        <h1 className="mt-1 text-3xl font-semibold tracking-tight">新建角色</h1>
      </div>
      <PersonaForm mode="create" />
    </main>
  );
}

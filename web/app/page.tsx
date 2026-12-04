import { Playground } from "@/components/playground";

export default function HomePage() {
  return (
    <main className="mx-auto flex min-h-screen max-w-xl flex-col justify-start gap-6 px-6 py-16">
      <div>
        <p className="text-sm font-medium text-neutral-500">Persona Studio</p>
        <h1 className="mt-1 text-3xl font-semibold tracking-tight">试聊</h1>
        <p className="mt-2 text-neutral-600">
          选择角色后点击连接。开场白和人设来自控制台里保存的配置；插话会打断角色，也可以随时静音。
        </p>
      </div>
      <Playground />
    </main>
  );
}

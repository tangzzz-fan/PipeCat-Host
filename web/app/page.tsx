import { Playground } from "@/components/playground";

export default function HomePage() {
  return (
    <main className="mx-auto flex min-h-screen max-w-xl flex-col justify-center gap-6 px-6 py-16">
      <div>
        <p className="text-sm font-medium text-neutral-500">Persona Studio</p>
        <h1 className="mt-1 text-3xl font-semibold tracking-tight">试聊</h1>
        <p className="mt-2 text-neutral-600">
          点击连接后，小澄会先打招呼。允许麦克风后直接开口说话。
        </p>
      </div>
      <Playground />
    </main>
  );
}

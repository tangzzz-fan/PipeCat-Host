import Link from "next/link";

export function AppNav() {
  return (
    <nav className="flex gap-4 text-sm">
      <Link className="text-neutral-700 hover:underline" href="/">
        试聊
      </Link>
      <Link className="text-neutral-700 hover:underline" href="/personas">
        角色
      </Link>
    </nav>
  );
}

"use client";

import { PipecatClient } from "@pipecat-ai/client-js";
import {
  PipecatClientAudio,
  PipecatClientProvider,
  usePipecatClient,
  usePipecatClientTransportState,
  usePipecatConversation,
  type BotOutputText,
} from "@pipecat-ai/client-react";
import { SmallWebRTCTransport } from "@pipecat-ai/small-webrtc-transport";
import { useCallback, useEffect, useState } from "react";

import { Button } from "@/components/ui/button";
import { BACKEND_URL, fetchPersonas, type Persona } from "@/lib/persona";

const STATUS_LABEL: Record<string, string> = {
  idle: "未连接",
  initializing: "初始化中",
  initialized: "已初始化",
  authenticating: "鉴权中",
  authenticated: "已鉴权",
  connecting: "连接中",
  connected: "已连接",
  ready: "角色已就绪",
  disconnecting: "断开中",
  disconnected: "已断开",
  error: "出错",
};

function isBotOutputText(value: unknown): value is BotOutputText {
  return (
    typeof value === "object" &&
    value !== null &&
    "spoken" in value &&
    "unspoken" in value
  );
}

function CaptionText({ value }: { value: unknown }) {
  const spoken = isBotOutputText(value) ? value.spoken : "";
  const [highlight, setHighlight] = useState({ before: "", current: "" });

  useEffect(() => {
    setHighlight((prev) => {
      const previousSpoken = prev.before + prev.current;
      if (!spoken) {
        return { before: "", current: "" };
      }
      if (spoken === previousSpoken) {
        return prev;
      }
      if (spoken.startsWith(previousSpoken)) {
        return {
          before: previousSpoken,
          current: spoken.slice(previousSpoken.length),
        };
      }
      return { before: "", current: spoken };
    });
  }, [spoken]);

  if (typeof value === "string") {
    return <span>{value}</span>;
  }
  if (!isBotOutputText(value)) {
    return null;
  }
  const { before, current } = highlight;
  return (
    <>
      <span>{before}</span>
      {current ? (
        <mark className="rounded-sm bg-amber-200 px-0.5 text-neutral-900">
          {current}
        </mark>
      ) : null}
      <span className="text-neutral-400">{value.unspoken}</span>
    </>
  );
}

function Transcripts({ personaName }: { personaName: string }) {
  const { messages } = usePipecatConversation();

  if (messages.length === 0) {
    return (
      <p className="text-sm text-neutral-400">
        连接后，这里会显示你的转写和角色正在说的句子。
      </p>
    );
  }

  return (
    <ol className="flex flex-col gap-3">
      {messages.map((message) => {
        const isUser = message.role === "user";
        return (
          <li
            key={`${message.role}-${message.createdAt}`}
            className={
              isUser
                ? "rounded-lg bg-neutral-100 px-3 py-2 text-sm text-neutral-800"
                : "rounded-lg bg-amber-50 px-3 py-2 text-sm text-neutral-900"
            }
          >
            <p className="mb-1 text-xs font-medium text-neutral-500">
              {isUser ? "你" : personaName}
            </p>
            <p>
              {message.parts.map((part, index) => (
                <CaptionText key={index} value={part.text} />
              ))}
            </p>
          </li>
        );
      })}
    </ol>
  );
}

function PlaygroundControls({
  personaId,
  personas,
  onPersonaIdChange,
}: {
  personaId: string;
  personas: Persona[];
  onPersonaIdChange: (id: string) => void;
}) {
  const client = usePipecatClient();
  const transportState = usePipecatClientTransportState();
  const [error, setError] = useState<string | null>(null);
  const [muted, setMuted] = useState(false);

  const isReady = transportState === "ready";
  const isConnecting = [
    "initializing",
    "initialized",
    "authenticating",
    "authenticated",
    "connecting",
    "connected",
  ].includes(transportState);
  const canMute = isReady;

  const handleConnect = useCallback(async () => {
    if (!client) {
      return;
    }
    setError(null);
    setMuted(false);
    try {
      await client.connect({
        webrtcRequestParams: {
          endpoint: `${BACKEND_URL}/api/offer`,
          requestData: { persona_id: personaId },
        },
      });
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : String(caught));
    }
  }, [client, personaId]);

  const handleDisconnect = useCallback(async () => {
    if (!client) {
      return;
    }
    setError(null);
    setMuted(false);
    await client.disconnect();
  }, [client]);

  const handleMuteToggle = useCallback(() => {
    if (!client) {
      return;
    }
    const nextMuted = !muted;
    client.enableMic(!nextMuted);
    setMuted(nextMuted);
  }, [client, muted]);

  const statusText = STATUS_LABEL[transportState] ?? transportState;

  return (
    <div className="flex flex-col gap-4">
      <label className="flex flex-col gap-1 text-sm">
        <span className="font-medium text-neutral-800">角色</span>
        <select
          className="h-10 rounded-md border border-neutral-200 bg-white px-3"
          value={personaId}
          onChange={(event) => onPersonaIdChange(event.target.value)}
          disabled={isConnecting || isReady}
        >
          {personas.length === 0 ? (
            <option value={personaId}>{personaId}</option>
          ) : (
            personas.map((persona) => (
              <option key={persona.id} value={persona.id}>
                {persona.name}
              </option>
            ))
          )}
        </select>
      </label>
      <p className="text-sm text-neutral-600">
        状态：<span className="font-medium text-neutral-900">{statusText}</span>
        <span className="ml-2 font-mono text-xs text-neutral-400">
          {transportState}
        </span>
      </p>
      <div className="flex flex-wrap gap-3">
        <Button onClick={handleConnect} disabled={isConnecting || isReady}>
          {isConnecting ? "连接中…" : "连接"}
        </Button>
        <Button
          variant="outline"
          onClick={handleDisconnect}
          disabled={!isReady && !isConnecting}
        >
          断开
        </Button>
        <Button
          variant="outline"
          onClick={handleMuteToggle}
          disabled={!canMute}
          aria-pressed={muted}
        >
          {muted ? "取消静音" : "静音"}
        </Button>
      </div>
      {error ? (
        <p className="text-sm text-red-600" role="alert">
          {error}
        </p>
      ) : null}
    </div>
  );
}

export function Playground() {
  const [client, setClient] = useState<PipecatClient | null>(null);
  const [personas, setPersonas] = useState<Persona[]>([]);
  const [personaId, setPersonaId] = useState("xiaocheng");

  useEffect(() => {
    const instance = new PipecatClient({
      transport: new SmallWebRTCTransport({
        iceServers: [{ urls: "stun:stun.l.google.com:19302" }],
      }),
      enableMic: true,
      enableCam: false,
    });
    setClient(instance);
    return () => {
      void instance.disconnect();
    };
  }, []);

  useEffect(() => {
    void fetchPersonas()
      .then((items) => {
        setPersonas(items);
        setPersonaId((current) =>
          items.some((item) => item.id === current)
            ? current
            : (items[0]?.id ?? current),
        );
      })
      .catch(() => {
        setPersonas([]);
      });
  }, []);

  if (!client) {
    return <p className="text-sm text-neutral-500">正在准备试聊页…</p>;
  }

  const personaName =
    personas.find((item) => item.id === personaId)?.name ?? personaId;

  return (
    <PipecatClientProvider client={client}>
      <div className="flex flex-col gap-6">
        <PlaygroundControls
          personaId={personaId}
          personas={personas}
          onPersonaIdChange={setPersonaId}
        />
        <Transcripts personaName={personaName} />
      </div>
      <PipecatClientAudio />
    </PipecatClientProvider>
  );
}

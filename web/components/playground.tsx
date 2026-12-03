"use client";

import { PipecatClient } from "@pipecat-ai/client-js";
import {
  PipecatClientAudio,
  PipecatClientProvider,
  usePipecatClient,
  usePipecatClientTransportState,
} from "@pipecat-ai/client-react";
import { SmallWebRTCTransport } from "@pipecat-ai/small-webrtc-transport";
import { useCallback, useMemo, useState } from "react";

import { Button } from "@/components/ui/button";

const BACKEND_URL =
  process.env.NEXT_PUBLIC_BACKEND_URL ?? "http://localhost:7860";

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

function PlaygroundControls() {
  const client = usePipecatClient();
  const transportState = usePipecatClientTransportState();
  const [error, setError] = useState<string | null>(null);

  const isReady = transportState === "ready";
  const isConnecting = [
    "authenticating",
    "authenticated",
    "connecting",
    "connected",
  ].includes(transportState);

  const handleConnect = useCallback(async () => {
    if (!client) {
      return;
    }
    setError(null);
    try {
      await client.connect({
        webrtcRequestParams: {
          endpoint: `${BACKEND_URL}/api/offer`,
        },
      });
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : String(caught));
    }
  }, [client]);

  const handleDisconnect = useCallback(async () => {
    if (!client) {
      return;
    }
    setError(null);
    await client.disconnect();
  }, [client]);

  const statusText = STATUS_LABEL[transportState] ?? transportState;

  return (
    <div className="flex flex-col gap-4">
      <p className="text-sm text-neutral-600">
        状态：<span className="font-medium text-neutral-900">{statusText}</span>
        <span className="ml-2 font-mono text-xs text-neutral-400">
          {transportState}
        </span>
      </p>
      <div className="flex gap-3">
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
  const client = useMemo(
    () =>
      new PipecatClient({
        transport: new SmallWebRTCTransport({
          iceServers: [{ urls: "stun:stun.l.google.com:19302" }],
        }),
        enableMic: true,
        enableCam: false,
      }),
    [],
  );

  return (
    <PipecatClientProvider client={client}>
      <PlaygroundControls />
      <PipecatClientAudio />
    </PipecatClientProvider>
  );
}

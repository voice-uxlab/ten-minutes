import * as Dialog from "@radix-ui/react-dialog";
import { useState } from "react";
import { getVoiceOutput, setVoiceOutput } from "./voice-output";
import "./dev-voice-control.css";

export function DevVoiceControl() {
  const [voiceOutput, selectVoiceOutput] = useState(getVoiceOutput);
  const realtime = voiceOutput === "realtime";
  return (
    <Dialog.Root>
      <Dialog.Trigger asChild>
        <button
          className="dev-voice-fab"
          type="button"
          aria-label="개발용 음성 설정 열기"
        >
          <span aria-hidden="true">⚙</span>
          <span>DEV</span>
        </button>
      </Dialog.Trigger>
      <Dialog.Portal>
        <Dialog.Overlay className="dev-voice-overlay" />
        <Dialog.Content className="dev-voice-popover">
          <div className="dev-voice-title-row">
            <Dialog.Title>개발용 음성</Dialog.Title>
            <Dialog.Close asChild>
              <button
                type="button"
                className="dev-voice-close"
                aria-label="음성 설정 닫기"
              >
                ×
              </button>
            </Dialog.Close>
          </div>
          <div className="dev-voice-option">
            <div>
              <span id="realtime-voice-label">OpenAI Realtime</span>
              <small>
                {realtime ? "Realtime 음성 사용 중" : "Typecast 음성 사용 중"}
              </small>
            </div>
            <button
              type="button"
              role="switch"
              aria-checked={realtime}
              aria-labelledby="realtime-voice-label"
              className="dev-voice-switch"
              onClick={() => {
                const next = realtime ? "typecast" : "realtime";
                setVoiceOutput(next);
                selectVoiceOutput(next);
              }}
            >
              <span />
            </button>
          </div>
          <Dialog.Description>
            다음 상담 연결부터 적용돼요. 진행 중인 통화는 바뀌지 않아요.
            새로고침하면 Typecast로 돌아가요.
          </Dialog.Description>
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
}

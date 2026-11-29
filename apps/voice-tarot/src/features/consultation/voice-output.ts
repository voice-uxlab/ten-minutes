export type VoiceOutput = "typecast" | "realtime";
// Temporary development preference; never stored with a user's consultation.
let selected: VoiceOutput = "typecast";
export function getVoiceOutput(): VoiceOutput {
  return import.meta.env.DEV ? selected : "typecast";
}
export function setVoiceOutput(value: VoiceOutput) {
  selected = import.meta.env.DEV ? value : "typecast";
}

"use client";

import { useCallback, useEffect, useState } from "react";
import { api, ApiError } from "@/lib/api";

interface Video { date: string; box: "morning" | "evening"; url: string; by: string; sent_to: number }
const SLOTS = { morning: "Morning box", evening: "Evening box" } as const;

/** One video link per slot. Families whose box is marked delivered get it on WhatsApp, once. */
export function CookingVideos({ token, date, today, onError }: { token: string; date: string; today: string; onError: (e: unknown) => void }) {
  const [rows, setRows] = useState<Video[]>([]);
  const [drafts, setDrafts] = useState({ morning: "", evening: "" });
  const [busy, setBusy] = useState("");
  const [note, setNote] = useState("");

  const load = useCallback(() => {
    api<Video[]>(`/api/v1/kitchen/videos?date=${date}`, { token }).then(setRows).catch(onError);
  }, [date, token, onError]);
  useEffect(() => { setNote(""); load(); }, [load]);

  if (date > today) return null; // a video is added on the day it is cooked

  async function save(box: "morning" | "evening") {
    setBusy(box);
    setNote("");
    try {
      const v = await api<Video>("/api/v1/kitchen/videos", { method: "POST", token, body: JSON.stringify({ date, box, url: drafts[box].trim() }) });
      setDrafts((d) => ({ ...d, [box]: "" }));
      setNote(`${SLOTS[box]} video saved. Queued for ${v.sent_to === 1 ? "1 family" : `${v.sent_to} families`} so far; the rest get it when their box is marked delivered.`);
      load();
    } catch (err) {
      if (err instanceof ApiError && err.status !== 401) setNote(err.message);
      else onError(err);
    } finally {
      setBusy("");
    }
  }

  return (
    <section className="no-print mt-5 border border-line bg-white p-4">
      <h3 className="text-lg font-bold">Cooking video</h3>
      <p className="text-[0.9375rem] text-mute">Film the pot and hands only: no faces of families, no names, no labels. Upload it (YouTube unlisted or Drive) and paste the link.</p>
      {note && <p role="status" className="mt-2 border border-line p-2.5">{note}</p>}
      <div className="mt-3 grid gap-3 md:grid-cols-2">
        {(["morning", "evening"] as const).map((box) => {
          const saved = rows.find((r) => r.box === box);
          return (
            <form key={box} onSubmit={(e) => { e.preventDefault(); void save(box); }} className="space-y-2">
              <label className="block"><span className="label">{SLOTS[box]}</span>
                <input className="field" type="url" required placeholder={saved ? "Paste a corrected link" : "https://..."} value={drafts[box]}
                  onChange={(e) => setDrafts((d) => ({ ...d, [box]: e.target.value }))} />
              </label>
              {saved && <p className="text-sm break-all">Saved by {saved.by}: <a className="underline" href={saved.url} target="_blank" rel="noreferrer noopener">{saved.url}</a>. Sent to {saved.sent_to}.</p>}
              <button type="submit" disabled={busy === box} className="btn btn-line">{busy === box ? "Saving..." : saved ? "Replace link" : "Save and send"}</button>
            </form>
          );
        })}
      </div>
    </section>
  );
}

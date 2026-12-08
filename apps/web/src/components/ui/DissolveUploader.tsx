import { useCallback, useMemo, useRef, useState, type ChangeEvent } from "react";
import {
  UploadTray,
  type UploadFile,
  type UploadFn,
} from "../leibox/upload-tile/UploadTray";

type LocalFile = UploadFile & { id: string; raw: File };

export function DissolveUploader({
  onFiles,
  multiple = false,
  accept = "image/*,.pdf",
}: {
  onFiles: (files: File[]) => void;
  multiple?: boolean;
  accept?: string;
}) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [items, setItems] = useState<LocalFile[]>([]);

  const upload = useCallback<UploadFn>(async (file, onProgress) => {
    onProgress(0.35);
    await new Promise((r) => setTimeout(r, 180));
    onProgress(1);
    // file already in local state via onAdd path; ensure parent gets raw File
    setItems((prev) => {
      const hit = prev.find((p) => p.id === file.id || (p.name === file.name && p.size === file.size));
      if (hit) onFiles(multiple ? prev.map((p) => p.raw) : [hit.raw]);
      return prev;
    });
  }, [multiple, onFiles]);

  const onAdd = useCallback(() => {
    inputRef.current?.click();
  }, []);

  const onPick = useCallback(
    (e: ChangeEvent<HTMLInputElement>) => {
      const list = Array.from(e.target.files ?? []);
      e.target.value = "";
      if (!list.length) return;
      const next: LocalFile[] = list.map((raw, i) => ({
        id: `${Date.now()}-${i}-${raw.name}`,
        name: raw.name,
        size: raw.size,
        uri: URL.createObjectURL(raw),
        raw,
      }));
      setItems((prev) => {
        const merged = multiple ? [...prev, ...next] : next.slice(0, 1);
        onFiles(merged.map((m) => m.raw));
        return merged;
      });
    },
    [multiple, onFiles],
  );

  const options = useMemo(
    () => ({
      files: items.map(({ id, name, size, uri }) => ({ id, name, size, uri })),
      upload,
      onAdd,
      onRemove: (file: UploadFile) => {
        setItems((prev) => {
          const next = prev.filter((p) => p.id !== file.id && !(p.name === file.name && p.size === file.size));
          onFiles(next.map((n) => n.raw));
          return next;
        });
      },
      locale: "zh" as const,
      maxSize: 20 * 1024 * 1024,
      height: 140,
    }),
    [items, upload, onAdd, onFiles],
  );

  return (
    <div className="rounded-panel border border-ink-line/70 bg-ink-bg/40 p-3">
      <input
        ref={inputRef}
        type="file"
        className="hidden"
        accept={accept}
        multiple={multiple}
        onChange={onPick}
      />
      <UploadTray options={options} className="min-h-[120px] w-full" />
    </div>
  );
}
import { useRef, useState, type ChangeEvent } from "react";

/** 透明玻璃上传区（轻量特效，不�?LeiBox 整组件） */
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
  const [names, setNames] = useState<string[]>([]);

  function onPick(e: ChangeEvent<HTMLInputElement>) {
    const list = Array.from(e.target.files ?? []);
    e.target.value = "";
    if (!list.length) return;
    setNames(list.map((f) => f.name));
    onFiles(list);
  }

  return (
    <div className="glass-panel p-4">
      <input
        ref={inputRef}
        type="file"
        className="hidden"
        accept={accept}
        multiple={multiple}
        onChange={onPick}
      />
      <button type="button" className="ghost-btn" onClick={() => inputRef.current?.click()}>
        选择文件
      </button>
      {names.length ? (
        <ul className="mt-3 grid gap-1 text-sm text-ink-mute">
          {names.map((n) => (
            <li key={n} className="font-mono text-xs">
              {n}
            </li>
          ))}
        </ul>
      ) : (
        <p className="mt-3 text-sm text-ink-mute">图片 / PDF</p>
      )}
    </div>
  );
}
import { ChangeEvent, DragEvent, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  AlertTriangle,
  CheckCircle,
  FileText,
  Loader2,
  Upload as UploadIcon,
  X,
} from "lucide-react";
import { ingestDocument } from "@/api/documents";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import {
  Card,
  CardBody,
  CardFooter,
  CardHeader,
  CardTitle,
} from "@/components/ui/Card";
import { cn } from "@/lib/utils";

const acceptedMimeTypes = [
  "application/pdf",
  "image/jpeg",
  "image/png",
  "image/webp",
  "image/tiff",
];

const acceptedExtensions = [".pdf", ".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff"];

function asString(value: unknown, fallback = "—") {
  return typeof value === "string" && value.length > 0 ? value : fallback;
}

function asStringArray(value: unknown) {
  return Array.isArray(value)
    ? value.filter((item): item is string => typeof item === "string")
    : [];
}

function asMetadata(value: unknown) {
  if (!value || typeof value !== "object" || Array.isArray(value)) {
    return [] as [string, unknown][];
  }

  return Object.entries(value as Record<string, unknown>);
}

function formatBytes(bytes: number) {
  if (bytes === 0) return "0 B";
  const units = ["B", "KB", "MB", "GB"];
  const index = Math.min(Math.floor(Math.log(bytes) / Math.log(1024)), units.length - 1);
  return `${(bytes / 1024 ** index).toFixed(index === 0 ? 0 : 1)} ${units[index]}`;
}

function formatMetadataValue(value: unknown) {
  if (value === null || value === undefined || value === "") return "—";
  if (typeof value === "string" || typeof value === "number" || typeof value === "boolean") {
    return String(value);
  }
  return JSON.stringify(value);
}

export default function Upload() {
  const navigate = useNavigate();
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [isDragging, setIsDragging] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<Record<string, unknown> | null>(null);

  function selectFile(file: File | undefined) {
    setError(null);
    setResult(null);

    if (!file) return;

    const lowerName = file.name.toLowerCase();
    const hasAcceptedType = acceptedMimeTypes.includes(file.type);
    const hasAcceptedExtension = acceptedExtensions.some((ext) => lowerName.endsWith(ext));

    if (!hasAcceptedType && !hasAcceptedExtension) {
      setSelectedFile(null);
      setError("Unsupported file type. Upload a PDF, JPG, PNG, WEBP, or TIFF document.");
      return;
    }

    setSelectedFile(file);
  }

  function handleInputChange(event: ChangeEvent<HTMLInputElement>) {
    selectFile(event.target.files?.[0]);
    event.target.value = "";
  }

  function handleDrop(event: DragEvent<HTMLDivElement>) {
    event.preventDefault();
    setIsDragging(false);
    selectFile(event.dataTransfer.files?.[0]);
  }

  async function handleUpload() {
    if (!selectedFile) {
      setError("Choose a document before starting ingestion.");
      return;
    }

    setIsUploading(true);
    setError(null);
    setResult(null);

    try {
      const response = await ingestDocument(selectedFile);
      setResult(response);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed.");
    } finally {
      setIsUploading(false);
    }
  }

  const tags = asStringArray(result?.tags);
  const metadata = asMetadata(result?.document_specific_metadata);
  const documentId = asString(result?.document_id, "");
  const status = asString(result?.processing_status);

  return (
    <div className="max-w-3xl">
      <div className="mb-10">
        <div className="eyebrow text-ink-2 mb-4">Web UI Upload</div>
        <h1 className="font-display text-5xl font-bold tracking-tight text-ink mb-4">
          Add document to vault
        </h1>
        <p className="font-body text-lg text-ink-2 max-w-2xl leading-relaxed">
          Drop a PDF or image here. DocVault sends it to the ingestion pipeline,
          waits for processing, then shows the extracted metadata inline.
        </p>
      </div>

      <div className="max-w-xl">
        <div className="flex flex-col gap-6">
          <div
            role="button"
            tabIndex={0}
            onClick={() => fileInputRef.current?.click()}
            onKeyDown={(event) => {
              if (event.key === "Enter" || event.key === " ") fileInputRef.current?.click();
            }}
            onDragEnter={(event) => {
              event.preventDefault();
              setIsDragging(true);
            }}
            onDragOver={(event) => event.preventDefault()}
            onDragLeave={() => setIsDragging(false)}
            onDrop={handleDrop}
            className={cn(
              "border-2 border-dashed border-ink bg-paper-pure px-8 py-14 text-center cursor-pointer",
              isDragging ? "bg-paper-alt" : "hover:bg-paper-alt"
            )}
            style={{ transition: "background-color 80ms ease" }}
          >
            <input
              ref={fileInputRef}
              type="file"
              className="hidden"
              accept={[...acceptedMimeTypes, ...acceptedExtensions].join(",")}
              onChange={handleInputChange}
            />
            <div className="inline-flex border-2 border-ink bg-ink p-4 text-paper-pure mb-6">
              <UploadIcon size={32} />
            </div>
            <p className="font-display text-2xl font-semibold text-ink mb-2">
              Drop files into the vault
            </p>
            <p className="font-body text-base text-ink-2 mb-6">
              or click to browse · PDF, JPG, PNG, WEBP, TIFF
            </p>
            <Button type="button" variant="secondary" size="sm">
              Browse Files
            </Button>
          </div>

          {selectedFile && (
            <Card shadow="md" accent="slate">
              <CardBody className="flex items-center gap-4">
                <div className="flex h-12 w-12 shrink-0 items-center justify-center border-2 border-ink bg-ink text-paper-pure">
                  <FileText size={20} />
                </div>
                <div className="min-w-0 flex-1">
                  <p className="font-display text-base font-semibold text-ink truncate">
                    {selectedFile.name}
                  </p>
                  <p className="font-mono text-2xs text-ink-2 mt-1">
                    {selectedFile.type || "type inferred from extension"} · {formatBytes(selectedFile.size)}
                  </p>
                </div>
                <Button
                  type="button"
                  variant="ghost"
                  size="icon"
                  aria-label="Remove selected file"
                  disabled={isUploading}
                  onClick={() => setSelectedFile(null)}
                >
                  <X size={16} />
                </Button>
              </CardBody>
              <CardFooter>
                <Button type="button" onClick={handleUpload} disabled={isUploading}>
                  {isUploading ? <Loader2 size={15} className="animate-spin" /> : <UploadIcon size={15} />}
                  {isUploading ? "Processing..." : "Start Ingestion"}
                </Button>
                <p className="font-mono text-2xs text-ink-2">
                  Processing can take a moment.
                </p>
              </CardFooter>
            </Card>
          )}

          {error && (
            <div
              style={{
                display: "flex",
                gap: "14px",
                alignItems: "flex-start",
                padding: "16px 20px",
                backgroundColor: "#FFFFFF",
                border: "2px solid #0A0A0A",
                borderLeft: "5px solid #E84A4A",
                boxShadow: "4px 4px 0 0 #E84A4A",
              }}
            >
              <AlertTriangle size={18} style={{ color: "#E84A4A", flexShrink: 0, marginTop: 1 }} />
              <div>
                <p className="font-display text-sm font-semibold text-ink">Upload failed</p>
                <p className="font-body text-sm text-ink-2 mt-1 break-words">{error}</p>
              </div>
            </div>
          )}
        </div>

      </div>

      {result && (
        <Card shadow="lg" accent={status === "error" ? "accent" : "ink"} className="mt-10">
          <CardHeader>
            <div className="flex flex-wrap items-center justify-between gap-3">
              <CardTitle>Ingestion result</CardTitle>
              <Badge variant={status === "error" ? "accent" : "ink"}>
                {status === "error" ? <AlertTriangle size={10} /> : <CheckCircle size={10} />}
                {status}
              </Badge>
            </div>
          </CardHeader>
          <CardBody className="flex flex-col gap-6">
            {result.error_message ? (
              <div className="border-2 border-ink bg-paper-alt p-4">
                <p className="eyebrow text-accent mb-2">Pipeline Error</p>
                <p className="font-body text-sm text-ink-2">{asString(result.error_message)}</p>
              </div>
            ) : null}

            <div>
              <p className="eyebrow text-ink-2 mb-2">Summary</p>
              <p className="font-body text-base text-ink leading-relaxed">
                {asString(result.summary)}
              </p>
            </div>

            <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
              <div className="border-2 border-ink bg-paper-alt p-4">
                <p className="eyebrow text-ink-2 mb-2">Category</p>
                <p className="font-display text-lg font-semibold text-ink">
                  {asString(result.category)}
                </p>
              </div>
              <div className="border-2 border-ink bg-paper-alt p-4">
                <p className="eyebrow text-ink-2 mb-2">Document Date</p>
                <p className="font-display text-lg font-semibold text-ink">
                  {asString(result.document_date)}
                </p>
              </div>
              <div className="border-2 border-ink bg-paper-alt p-4">
                <p className="eyebrow text-ink-2 mb-2">Document ID</p>
                <p className="font-mono text-xs font-semibold text-ink break-all">
                  {documentId || "—"}
                </p>
              </div>
            </div>

            <div>
              <p className="eyebrow text-ink-2 mb-3">Tags</p>
              {tags.length > 0 ? (
                <div className="flex flex-wrap gap-2">
                  {tags.map((tag) => (
                    <Badge key={tag} variant="slate">{tag}</Badge>
                  ))}
                </div>
              ) : (
                <p className="font-body text-sm text-ink-2">No tags returned.</p>
              )}
            </div>

            <div>
              <p className="eyebrow text-ink-2 mb-3">Document Specific Metadata</p>
              {metadata.length > 0 ? (
                <div className="border-2 border-ink">
                  {metadata.map(([key, value], index) => (
                    <div
                      key={key}
                      className={cn(
                        "grid grid-cols-1 gap-2 bg-paper-pure p-4 md:grid-cols-[220px_1fr]",
                        index > 0 && "border-t-2 border-ink"
                      )}
                    >
                      <p className="font-mono text-xs font-semibold uppercase tracking-ultra text-ink">
                        {key}
                      </p>
                      <p className="font-body text-sm text-ink-2 break-words">
                        {formatMetadataValue(value)}
                      </p>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="font-body text-sm text-ink-2">No metadata returned.</p>
              )}
            </div>
          </CardBody>
          {documentId && (
            <CardFooter>
              <Button
                type="button"
                variant="secondary"
                onClick={() => navigate(`/documents/${documentId}`)}
              >
                Open Document
              </Button>
            </CardFooter>
          )}
        </Card>
      )}
    </div>
  );
}

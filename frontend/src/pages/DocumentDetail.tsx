// TODO: implement per FRONTEND_STYLE.md
// Shows full metadata, document_specific_metadata, OCR text, link to original file
import { useParams } from "react-router-dom";

export default function DocumentDetail() {
  const { id } = useParams<{ id: string }>();
  return (
    <div>
      <h1 className="text-2xl font-semibold mb-6">Document</h1>
      <p className="text-gray-500">Document detail for ID: {id}</p>
    </div>
  );
}
